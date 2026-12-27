"""Check new or moved ground vias and adjacent filled planes after refill."""
import json,sys
import pcbnew as k
from host02 import ROUTES,vec
from r6 import require

def inspect(path):
    board=k.LoadBoard(path)
    layers=[k.In1_Cu,k.In2_Cu]
    vias={tuple(t.GetPosition()) for t in board.GetTracks()
          if isinstance(t,k.PCB_VIA) and t.GetNetname()=='/GND'}
    result=[]
    for width,route in ROUTES['/GND']:
        for a,b in zip(route,route[1:]):
            if a[2]==b[2]:
                continue
            point=vec(*a[:2])
            require(tuple(point) in vias,'missing ground via')
            hits=[any(z.GetNetname()=='/GND' and z.IsOnLayer(layer)
                      and z.HasFilledPolysForLayer(layer) and z.HitTestFilledArea(layer,point)
                      for z in board.Zones()) for layer in layers]
            require(all(hits),'ground fill missing at via')
            result.append(dict(x=a[0],y=a[1],inner_ground=hits))
    require(len(result)==3,'expected three ground transitions')
    return result

if __name__=='__main__':
    print(json.dumps(inspect(sys.argv[1]),indent=2))
