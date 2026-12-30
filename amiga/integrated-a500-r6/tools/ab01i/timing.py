"""AB01i. Parts-only timing screen in ns, conditional on data-sheet test loads."""
from pathlib import Path
import subprocess
import tempfile
import json
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
SCH = HERE.parents[1] / 'development/integrated-a500-r6.kicad_sch'
REFS = set('U100 U61 U85 U42 U43 U64 U66 U79 U84 U86 U98 U71 U93 U94'.split())
PINS = set('J40.74 J40.72 J40.70 J40.68 J40.18 J40.54 J40.56 J40.58 J40.57 J40.59 U20.77 U20.49 U20.52 U20.53 U20.55 U20.58'.split())

def extract(xml):
    tree = ET.parse(xml)
    values = {c.get('ref'):c.findtext('value') for c in tree.findall('components/comp')
              if c.get('ref') in REFS | {'U20','R64','R118'}}
    nets = {}
    for net in tree.findall('nets/net'):
        name = net.get('name')
        if name.startswith("unconnected-"):
            continue
        nodes = sorted(n.get('ref')+'.'+n.get('pin') for n in net.findall('node'))
        if any(p.split('.')[0] in REFS or p in PINS for p in nodes):
            nets[name] = [p for p in nodes if p.split('.')[0] in REFS or p in PINS] if name in ('/GND','/3V3','/3V3_BUS') else nodes
    return dict(parts=values,nets=nets)

def verify(live):
    known = json.loads((HERE/'reviewed.json').read_text())
    for group, expected in known.items():
        for key in sorted(set(expected) | set(live[group])):
            if live[group].get(key)!=expected.get(key):
                raise ValueError(f'{key} changed. Review schematic and paths before rebaselining')
    print(f"PASS KiCad netlist matches {len(known['parts'])} parts and {len(known['nets'])} reviewed nets")

# Low and high limits at 3.3 V, -40 to 85 C. None means no published minimum.
LIMITS = dict(safe=(1,4.5), buf=(1.5,5.1), inv=(1,4.5), gate=(None,4.1), lane=(1.1,4.5),
              schmitt=(1,5.7), qbar=(2.6,6.2), nand=(2,6), disable=(1.4,4.6),
              enable=(1.2,4.7))
PATHS = {
    'AS to GP0 / strobes to GP40,41':'buf',
    'AS to CYCLE_OK':'buf inv gate',
    'A23:21 to CYCLE_OK':'buf gate gate gate',
    'A20 to CYCLE_OK':'buf inv gate gate',
    'A19 to CYCLE_OK':'buf gate gate',
    'UDS or LDS to ANY_LANE':'buf inv lane',
    'BERR to CYCLE_OK':'schmitt buf safe gate',
    'RESET to CYCLE_OK':'schmitt buf gate gate safe gate',
    'BERR to XRDY sink disabled':'schmitt buf safe gate gate nand disable',
    'RESET to XRDY sink disabled':'schmitt buf gate gate safe gate gate nand disable',
    'GP44 to U84 CLK':'schmitt',
    'GP47 to U86 CLK':'schmitt',
    'AS to XRDY sink enabled':'buf inv gate gate nand enable',
    'GP44 to XRDY sink disabled':'schmitt qbar gate nand disable',
    'AS end to XRDY sink disabled':'buf inv gate gate nand disable',
}

def bounds(path):
    terms = [LIMITS[t] for t in path.split()]
    lo = None if any(x is None for x,y in terms) else sum(x for x,y in terms)
    return lo, sum(y for x,y in terms)

def screen(mhz, periods):
    # Hypothetical ideal pad separation. A late rising edge and early falling
    # edge give the most conservative high time under independent limits.
    lo,hi = LIMITS['schmitt']
    return periods*1000/mhz - (hi-lo) - 2.7

def report():
    print('Parts only (ns)                         min     max')
    for label,path in PATHS.items():
        lo,hi = bounds(path)
        print(f"{label:37} {('?' if lo is None else f'{lo:.1f}'):>5} {hi:7.1f}")
    early,late = LIMITS['schmitt']
    lane = bounds(PATHS['UDS or LDS to ANY_LANE'])[1]
    clear = bounds(PATHS['AS to CYCLE_OK'])[1]
    print(f'GP44 rise earliest after lane assertion (setup only) {lane+1.3-early:.1f} ns')
    print(f'GP44 rise earliest after AS assertion (window stable) {clear+1.2-early:.1f} ns')
    print(f'GP44 high and low screening target {2.7+late-early:.1f} ns before extra margin')
    failed = False
    for mhz in (125,150):
        for width in (1,2):
            slack = screen(mhz,width)
            if width==1 and slack<0:
                failed=True
            print(f"{'FAIL' if slack<0 else 'PASS'} conditional {mhz} MHz {width} period pulse slack {slack:+.2f} ns")
        for count in (7,4,11):
            used = LIMITS['buf'][1] + count*1000/mhz + late
            print(f'Illustrative {mhz} MHz {count:2} intervals + U42/U98 {used:.2f} ns, unused from 150 ns {150-used:.2f} ns')
    print('UNVERIFIED host gap, RP timing, electrical loads, pulse shape, XRDY rise and abort safety')
    return int(failed)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        xml = Path(d)/'r6.xml'
        subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',str(xml),str(SCH)],check=True)
        verify(extract(xml))
    if report():
        raise SystemExit(10)
