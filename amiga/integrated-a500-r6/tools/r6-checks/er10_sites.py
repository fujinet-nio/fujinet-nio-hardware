"""Verify all new ground vias, including annulus and plane sampling."""
from er10 import *
import json,sys,math
def read(p):
    b=k.LoadBoard(p)
    return b,[tuple(t.GetPosition()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA) and t.GetNetname()=='/GND']
base,old=read(sys.argv[1])
b,new=read(sys.argv[2])
require(set(new)-set(old)=={tuple(vec(c)) for a,c in SITES.values()},'sites')
result={}
for ref,(a,c) in SITES.items():
    hits=[]
    f,num=ref.split('.')
    pad=b.FindFootprintByReference(f).FindPadByNumber(num)
    p=tuple(pad.GetPosition())
    for l in (k.In1_Cu,k.In2_Cu):
        zs=[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l)]
        hits.append(sum(any(z.HitTestFilledArea(l,vec((c[0]+.28*math.cos(i*math.pi/36),c[1]+.28*math.sin(i*math.pi/36)))) for z in zs) for i in range(72)))
    require(hits==[72,72] and not any(q.HitTest(vec(c),225000) for q in b.GetPads() if q.IsOnLayer(k.F_Paste) or q.IsOnLayer(k.B_Paste)),ref)
    require(any(t.GetNetname()=='/GND' and t.GetClass()=='PCB_TRACK' and t.GetLayer()==k.F_Cu and t.HitTest(vec(c)) for t in b.GetTracks()),'missing trace')
    result[ref]=dict(pad_mm=[i/1e6 for i in p],via_mm=c,old_nearest_GND_via_mm=round(min(math.dist(p,t) for t in old)/1e6,4),new_direct_distance_mm=round(math.dist(p,tuple(vec(c)))/1e6,4),samples=hits)
print(json.dumps(result,indent=2))
