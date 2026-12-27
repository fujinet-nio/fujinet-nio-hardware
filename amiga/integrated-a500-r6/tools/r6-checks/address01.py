"""Add the measured address routes to an isolated control-01 copy."""
from pathlib import Path
import pcbnew as k
import json
from r6 import require,sha,pcb
SEED='9f93584622e6f2486fae019116add6f93237842da541129c6d570f0641bbe894'
ROUTES=json.loads(Path(__file__).with_name('address01-routes.json').read_text())
NETS=tuple(ROUTES)
def vec(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source board')
    b=k.LoadBoard(str(pcb(d)))
    for t in list(b.GetTracks()):
        n=t.GetNetname()
        ends=(tuple(t.GetStart()),tuple(t.GetEnd()))
        if (n in ('/Z_A12','/Z_A13','/Z_A9') or
            (n=='/Z_A6' and (64900000,60350000) in ends) or
            (n=='/Z_A3' and ends[0] in {(58900000,64096504),(63896504,59100000),
                                        (64850000,59100000),(67150000,56800000)})):
            require(not t.IsLocked(),'locked')
            b.Remove(t)
    for n,(width,path) in ROUTES.items():
        net=b.FindNet(n)
        require(net and width>=.125,'route net or width')
        for (x,y,l),(u,v,m) in zip(path,path[1:]):
            if l==m:
                t=k.PCB_TRACK(b)
                t.SetLayer([k.F_Cu,k.B_Cu][l])
                t.SetStart(vec(x,y))
                t.SetEnd(vec(u,v))
                t.SetWidth(round(width*1e6))
            else:
                require((x,y)==(u,v),'via mismatch')
                t=k.PCB_VIA(b)
                t.SetPosition(vec(x,y))
                t.SetLayerPair(k.F_Cu,k.B_Cu)
                t.SetDrill(200000)
                t.SetWidth(450000)
            t.SetNet(net)
            b.Add(t)
    k.SaveBoard(str(pcb(d)),b)
