"""Compare the two U1 approaches against Host 10 at 5 um intervals or finer."""
import pcbnew as k,sys,json,math
from r6 import require
def compare(source,dest):
    boards=[k.LoadBoard(path) for path in (source,dest)]
    results={}
    for suffix,side,layer in [('RP_DM',k.F_Cu,k.In1_Cu),('LINK_DP',k.B_Cu,k.In2_Cu)]:
        sets=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer)] for b in boards]
        require(all(sets),'missing ground fill')
        rows={}
        for offset in [-.1,0,.1]:
            total=lost=gained=outside=0
            sites=[]
            for t in boards[0].GetTracks():
                if not t.GetNetname().endswith('/'+suffix) or t.GetLayer()!=side or isinstance(t,k.PCB_VIA):continue
                a,v=list(t.GetStart()),list(t.GetEnd())
                if max(a[0],v[0])<45e6 or min(a[0],v[0])>47.5e6:continue
                dx,dy=[y-x for x,y in zip(a,v)]
                d=math.hypot(dx,dy)/1e6
                count=math.ceil(d/.005)
                for i in range(count):
                    f=(i+.5)/count
                    x=round(a[0]+dx*f-offset*dy/d)
                    y=round(a[1]+dy*f+offset*dx/d)
                    if not (45e6<=x<=47.5e6 and 71e6<=y<=73e6):continue
                    p=k.VECTOR2I(x,y)
                    old,new=[any(z.HitTestFilledArea(layer,p) for z in planes) for planes in sets]
                    total+=d/count
                    if not new:outside+=d/count
                    if old and not new:
                        lost+=d/count
                        sites.append((x/1e6,y/1e6))
                    if new and not old:gained+=d/count
            require(total>0,'missing track')
            rows[str(offset)]=dict(mm=round(total,5),lost_mm=round(lost,5),gained_mm=round(gained,5),outside_mm=round(outside,5),first_loss=sites[:1])
        results[suffix]=rows
    return results
if __name__=='__main__':print(json.dumps(compare(*sys.argv[1:]),indent=2))
