"""Combine trace paths by mode. Sample nearest opposite conductor on the same layer."""
import numpy as np,json,sys
from pathlib import Path
d=json.load(open(sys.argv[1]))['paths']
keys=list(d)[:18]
def leg(ids):
    row=[d[keys[i]] for i in ids]
    return dict(mm=round(sum(r['mm'] for r in row),4),vias=sum(r['vias'] for r in row),parts=[keys[i] for i in ids],outside_mm=round(sum(r['outside_mm'] for r in row),4),far_mm=round(sum(r['far_mm'] for r in row),4))
def segments(ids):
    return [(np.array(a),np.array(b),w) for i in ids for a,b,w in d[keys[i]]['segments']]
def coupled(a,b):
    matched=0
    for p,q,w in segments(a):
        assert w==.2
        v=q-p
        length=np.linalg.norm(v)
        steps=int(np.ceil(length/.025))
        pts=p+(np.arange(steps)[:,None]+.5)*v/steps
        hit=np.zeros(steps,bool)
        for u,z,h in segments(b):
            if u[2]!=p[2]:continue
            s=z-u
            if abs(s[0]*v[1]-s[1]*v[0])>1e-5*np.linalg.norm(s)*length:continue
            t=(pts-u)@s/(s@s)
            gap=np.linalg.norm(pts-u-t[:,None]*s,axis=1)-(w+h)/2
            hit|=(t>=0)&(t<=1)&(abs(gap-.15)<=.025)
        matched+=hit.sum()*length/steps
    return round(float(matched),4)
modes={'RP A':[0,10,12],'RP B':[4,10,12],'ESP A':[2,14,16],'ESP B':[6,14,16],'RUN':[12,10,8,14,16]}
out={}
for n,index in modes.items():
    other=[i+1 for i in index]
    p,m=leg(index),leg(other)
    p['parallel_mm']=coupled(index,other)
    m['parallel_mm']=coupled(other,index)
    out[n]=dict(DP=p,DM=m,DP_minus_DM_mm=round(p['mm']-m['mm'],4))
print(json.dumps(out,indent=2))
