"""Check for changed adjacent fill beneath unchanged LDS and USB track centrelines."""
import pcbnew as k,sys,json,math
from r6 import require

def compare(source,dest):
    before,after=[k.LoadBoard(p) for p in (source,dest)]
    result={}
    for layer,side in [(k.In1_Cu,k.F_Cu),(k.In2_Cu,k.B_Cu)]:
        def planes(d):
            return [z for z in d.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(layer) and z.HasFilledPolysForLayer(layer)]
        old,new=planes(before),planes(after)
        require(old and new,'missing planes')
        for t in before.GetTracks():
            n=t.GetNetname()
            if n!='/Z_LDS_N' and not n.endswith(('_DP','_DM')):continue
            if t.GetLayer()!=side or isinstance(t,k.PCB_VIA):continue
            r=result.setdefault(n,dict(samples=0,lost_mm=0,gained_mm=0))
            a,v=list(t.GetStart()),list(t.GetEnd())
            length=math.dist(a,v)/1e6
            count=math.ceil(length/.025)
            r['samples']+=count
            for i in range(count):
                p=k.VECTOR2I(*(round(x+(y-x)*(i+.5)/count) for x,y in zip(a,v)))
                x,y=[any(z.HitTestFilledArea(layer,p) for z in planeset) for planeset in (old,new)]
                if x!=y:r['lost_mm' if x else 'gained_mm']+=length/count
    return result
if __name__=='__main__':print(json.dumps(compare(*sys.argv[1:]),indent=2))
