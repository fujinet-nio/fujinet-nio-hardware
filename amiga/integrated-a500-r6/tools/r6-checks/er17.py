"""KiCad 10.0.8 regression. Work on temporary copies, leaving both projects untouched."""
import csv, hashlib, json, shutil, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[2]
repo = root.parents[1]
trial = root / 'trials/er-15'
dev = root / 'development'
library = repo / 'kicad/libraries/fujinet-amiga.kicad_sym'
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
if not __debug__:
    raise SystemExit("Run without Python optimisation")
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def run(*args):
    subprocess.run(['kicad-cli', *args], check=True)
def read(path):
    return json.loads(path.read_text())
def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))
def files(folder):
    return {str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and (p.suffix in {'.kicad_pcb','.kicad_pro','.kicad_sch','.kicad_dru',
                '.kicad_mod','.kicad_sym'} or p.name.endswith('-lib-table'))}
def netlist(path):
    doc = ET.parse(path)
    return {tag: ET.tostring(doc.find(tag)) for tag in ['components','libparts','nets']}
def erc(doc):
    return Counter((s['uuid_path'],json.dumps(v,sort_keys=True)) for s in doc['sheets'] for v in s['violations'])

version = subprocess.check_output(['kicad-cli','version'],text=True).strip()
assert version == '10.0.8', version
baseline = read(trial/'j1-erc.json')
pins = Counter((r['type'],r['reported_pin']) for r in rows(trial/'erc-dispositions.csv'))
summary = {'KiCad':version, 'release':'HOLD', 'library_sha256':sha(library)}
with tempfile.TemporaryDirectory() as temp:
    work = Path(temp).resolve()
    target = work/library.relative_to(repo)
    target.parent.mkdir(parents=True)
    shutil.copyfile(library,target)
    for tag,folder,stem in [('source',trial/'j1-trial','integrated-a500-r5'),
                             ('development',dev,'integrated-a500-r6')]:
        dest = work/folder.relative_to(repo)
        manifest = files(folder)
        assert len(manifest)==25, manifest.keys()
        for rel in manifest:
            (dest/rel).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(folder/rel,dest/rel)
        pcb,sch = [dest/(stem+'.kicad_'+ext) for ext in ('pcb','sch')]
        assert sha(pcb)=='6d0bb993d35f7b0c55bff5e8c5fc2d1833f78163a2aef64205c1b7f304bb39c7'
        for state,flags in [('saved',[]),('refill',['--refill-zones'])]:
            report=out/f'{tag}-{state}.json'
            run('pcb','drc','--all-track-errors','--schematic-parity','--severity-all',
                '--format','json',*flags,'-o',report,pcb)
            d=read(report)
            assert all(d[key]==[] for key in ('violations','unconnected_items','schematic_parity')),report
            assert d['ignored_checks']==read(trial/'j1-drc.json')['ignored_checks']
        report=out/f'{tag}-erc.json'
        run('sch','erc','--severity-all','--format','json','-o',report,sch)
        e=read(report)
        assert erc(e)==erc(baseline) and e['ignored_checks']==baseline['ignored_checks'],report
        assert Counter((v['type'],v['items'][0]['description']) for s in e['sheets']
                       for v in s['violations'])==pins and sum(pins.values())==31
        run('sch','export','bom','-o',out/f'{tag}.csv',sch)
        run('sch','export','netlist','--format','kicadxml','-o',work/f'{tag}.xml',sch)
        summary[tag]=manifest
    a,b=[netlist(work/f'{t}.xml') for t in ('source','development')]
    assert a==b, [k for k in a if a[k]!=b[k]]
    nets=ET.fromstring(a['nets'])
    bom=rows(out/'development.csv')
    assert bom==rows(out/'source.csv')==rows(root/'trials/er-16/kicad.csv') and len(bom)==210
    assert {r['Refs'] for r in bom if r['Value'].startswith('HOLD ')}=={'U60','U90','U91'}
    assert next((dev.glob('*.kicad_pro'))).read_text()==next((trial/'j1-trial').glob('*.kicad_pro')).read_text().replace('integrated-a500-r5','integrated-a500-r6')
    assert summary['source']['integrated-a500-r5.kicad_dru']==summary['development']['integrated-a500-r6.kicad_dru']
    summary.update(nets=len(nets),nodes=len(nets.findall('net/node')),bom_rows=len(bom),
                   erc_matched=31,drc=0,opens=0,parity=0)
    pinned=root/'trials/er-17/verified.json'
    assert summary==read(pinned),'Checkpoint differs from ER17. Review changes separately.'
    (out/'verified.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print('ER17 native checks passed. Release remains on hold.')
