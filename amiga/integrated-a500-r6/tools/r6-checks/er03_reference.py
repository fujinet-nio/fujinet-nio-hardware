"""Compare refilled planes near changed vias and measure the three edited nets."""
import sys,math,json
import pcbnew as k
from r6 import require
def compare(source,dest):
    boards=[k.LoadBoard(path) for path in (source,dest)]
    names={'/TX_LO_N','/A500 socket and input buffers/AMIGA_A11','/A500 socket and input buffers/AMIGA_A22'}
    vias=[{tuple(t.GetStart()) for t in b.GetTracks() if isinstance(t,k.PCB_VIA)} for b in boards]
    changes=vias[0]^vias[1]
    results={}
    edited=[{n:dict(mm=0,vias=0,outside_mm=0) for n in names} for b in boards]
    for side,layer in [(k.F_Cu,k.In1_Cu),(k.B_Cu,k.In2_Cu)]:
        planes=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer)] for b in boards]
        require(all(planes),'missing ground fill')
        for index,b in enumerate(boards):
            for t in b.GetTracks():
                n=t.GetNetname()
                if isinstance(t,k.PCB_VIA):
                    if n in names and side==k.F_Cu:edited[index][n]['vias']+=1
                    continue
                if t.GetLayer()!=side or n=='/GND' or (index and n not in names):continue
                a,c=tuple(t.GetStart()),tuple(t.GetEnd())
                d=math.dist(a,c)/1e6
                if n in names:edited[index][n]['mm']+=d
                else:
                    low=[min(x,y)-1500000 for x,y in zip(a,c)]
                    high=[max(x,y)+1500000 for x,y in zip(a,c)]
                    near=[(x,y) for x,y in changes if low[0]<=x<=high[0] and low[1]<=y<=high[1]]
                    if not near:continue
                count=math.ceil(d/.025)
                for i in range(count):
                    x,y=(round(u+(v-u)*(i+.5)/count) for u,v in zip(a,c))
                    if n not in names and not any(math.hypot(x-u,y-v)<=1500000 for u,v in near):continue
                    p=k.VECTOR2I(x,y)
                    if n in names:
                        if not any(z.HitTestFilledArea(layer,p) for z in planes[index]):edited[index][n]['outside_mm']+=d/count
                    else:
                        r=results.setdefault(n,dict(samples=0,lost_mm=0,gained_mm=0))
                        r['samples']+=1
                        old,new=[any(z.HitTestFilledArea(layer,p) for z in zs) for zs in planes]
                        if old!=new:r['lost_mm' if old else 'gained_mm']+=d/count
    for rows in [*edited,results]:
        for record in rows.values():
            for key in record:record[key]=round(record[key],4)
    return dict(before=edited[0],after=edited[1],nearby=results,changed_via_sites=len(changes))
if __name__=='__main__':print(json.dumps(compare(*sys.argv[1:]),indent=2))
