"""Validate the review variant against ER14 native reports. No CAD writes."""
import csv,hashlib,json,math,sys
from pathlib import Path
base,t,bom=map(Path,sys.argv[1:])
read=lambda p:json.loads(p.read_text())
x=read(t/'changes.json')
pcb=next((t/'candidate').glob('*.kicad_pcb'))
assert hashlib.sha256(pcb.read_bytes()).hexdigest()==x['trial']
with bom.open() as f:parts={row['Refs']:row['Value'] for row in csv.DictReader(f)}
for r,(sheet,before,after) in x['changes'].items():assert parts[r]==after,r
drc=read(t/'drc.json')
assert not drc['unconnected_items'] and not drc['schematic_parity']
assert drc['violations']==read(base/'drc14.json')['violations']
assert read(t/'erc.json')['sheets']==read(base/'erc14c.json')['sheets']
def limits(r,a,b,tol,i):
    return [round(v*(1+r*(1+k*tol)/(10000*(1-k*tol)))+k*i*r*(1+k*tol),6) for k,v in [(-1,a),(1,b)]]
def ov(r,tol):
    on=limits(r,1.17,1.22,tol,1e-7)
    off=limits(r,1.08,1.13,tol,1e-7)
    return dict(trip_V=on,recover_V=off,headroom_mV=round((5.5-on[1])*1000,2))
tolerance=.001+65*25e-6
cases={str(r):ov(r,tolerance) for r in [34000,34400,34800,37400]}
assert cases['34400']['trip_V'][0]>5.15 and cases['34400']['trip_V'][1]<5.5
# Whole-rail sensitivity. C24 included as a shunt at low frequency.
rest=22+4.7+2*10+39*.1
resistance=1.724e-8/(35e-6)*(6.046/.300387+1.697/.3)
def lc(L,C):return 1000/(2*math.pi*math.sqrt(L*C))
def cap(c,esr):
    low=.5*rest+.8*c
    high=1.2*(rest+c)
    return dict(total_uF=round(rest+c,2),charge_A=round((rest+c)*3.296/1650,4),
       effective_uF=[round(low,2),round(high,2)],
       LC_kHz=[round(lc(2.64,high),3),round(lc(1.76,low),3)],
       ideal_droop_mV_500mA_10us=round(5000/low,2),
       bulk_only_step_mV_500mA=round((esr+resistance*1000)*.5,2) if c else None,
       ideal_us_from_3V062648_to_3V_at_1A=round(.062648*low,3))
report=dict(trial=x['trial'],native_matches=True,values_checked={r:parts[r] for r in x['changes']},
    initial={str(r):ov(r,.001) for r in [34400,37400]},temperature_screen=cases,
    bulk_branch_mOhm=round(resistance*1000,3),C117={str(c):cap(c,e) for c,e in [(0,0),(100,24),(220,27)]})
(t/'screen.json').write_text(json.dumps(report,indent=2)+'\n')
