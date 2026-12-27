"""Read-only screen of host and processor data nets and adjacent GND fill."""
import math, sys, json
import pcbnew as k
NETS={p+str(i) for p in ("/AMIGA_D","/Z_D") for i in range(16)}
G="/GND"
def inspect(path):
    board=k.LoadBoard(path)
    counts={}
    for t in board.GetTracks():
        net=t.GetNetname()
        if net==G or net not in NETS or isinstance(t,k.PCB_VIA):continue
        layer=k.In1_Cu if t.GetLayer()==k.F_Cu else k.In2_Cu
        planes=[z for z in board.Zones() if z.GetNetname()==G and z.IsOnLayer(layer)]
        assert planes and all(z.HasFilledPolysForLayer(layer) for z in planes)
        record=counts.setdefault(net,dict(samples=0,outside=0))
        x,y=t.GetStart()
        u,v=t.GetEnd()
        length=math.hypot(u-x,v-y)
        steps=math.ceil(length/25000)
        for i in range(steps+1):
            for s in (-.5,0,.5):
                off=s*t.GetWidth()/length
                p=k.VECTOR2I(round(x+(u-x)*i/steps-(v-y)*off),round(y+(v-y)*i/steps+(u-x)*off))
                record['samples']+=1
                if not any(z.HitTestFilledArea(layer,p) for z in planes):record['outside']+=1
    return counts
if __name__=='__main__':print(json.dumps(dict(before=inspect(sys.argv[1]),after=inspect(sys.argv[2])),indent=2))
