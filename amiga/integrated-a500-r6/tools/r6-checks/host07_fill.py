"""Sample added track centrelines over their adjacent inner ground layer."""
import pcbnew as k, math,sys,json
from host07 import ROUTES
def check(path):
    b=k.LoadBoard(path)
    planes=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l)] for l in [k.In1_Cu,k.In2_Cu]]
    assert all(planes)
    result={}
    for name,sections in ROUTES.items():
      for idx,(width,route) in enumerate(sections):
        total=gap=far=0.
        holes=[a[:2] for a,c in zip(route,route[1:]) if a[2]!=c[2]]
        for (x,y,l),(u,v,m) in zip(route,route[1:]):
            if l!=m:continue
            d=math.hypot(u-x,v-y)
            steps=math.ceil(d/.025)
            total+=d
            for j in range(steps):
                t=(j+.5)/steps
                p=(x+(u-x)*t,y+(v-y)*t)
                pt=k.VECTOR2I(*(round(i*1e6) for i in p))
                layer=[k.In1_Cu,k.In2_Cu][l]
                if not any(z.HitTestFilledArea(layer,pt) for z in planes[l]):
                    gap+=d/steps
                    if all(math.dist(p,h)>.8 for h in holes):far+=d/steps
        result[name if len(sections)==1 else f"{name}_{idx}"]=dict(mm=round(total,3),vias=len(holes),outside_mm=round(gap,3),outside_beyond_0_8mm=round(far,3))
    return result
if __name__=='__main__':print(json.dumps(check(sys.argv[1]),indent=2))
