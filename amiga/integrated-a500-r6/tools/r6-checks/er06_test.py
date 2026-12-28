"""Sanity checks for the DC model on a known strip and R6 transfer resistances."""
from er06 import solve
import json,sys
from pathlib import Path
for h in [.025,.015]:
    strip=dict(polys=[[0,[[0,0],[11,0],[11,.3],[0,.3]]]],vias=[],pads={'s':[0,.5,.15],'a':[0,1,.15],'b':[0,10,.15],'t':[0,10.5,.15]})
    r,_=solve(strip,h,'s',{'test':{'t':1.}})
    mv=r['test']['mV']
    pred=.01724/.035*9/.3
    print('9 mm strip',h,mv['b']-mv['a'],pred)
    assert abs((mv['b']-mv['a'])/pred-1)<.005
for name in ('3V3','RP_DVDD'):
    data=json.load(open(Path(sys.argv[1])/(name+'.json')))
    for step in ['0.015','0.025']:
        r=data[step]
        single=[(next(iter(v['amps'])),next(iter(v['amps'].values())),v['mV']) for k,v in r.items() if k!='combined']
        for a,i,x in single:
            for b,j,y in single:
                assert abs(x[b]/i-y[a]/j)<.002
        if name=='RP_DVDD':
            for n,v in r['combined']['mV'].items():
                assert abs(v-sum(x[n] for _,_,x in single)/3)<.0002
print('Reciprocity and core superposition passed')
