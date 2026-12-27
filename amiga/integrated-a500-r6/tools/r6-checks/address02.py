"""Add the measured address routes to an isolated address-01 copy."""
from pathlib import Path
import pcbnew as k
import json
from r6 import require,sha,pcb
SEED='db58b30895c196d8935f3518c7fe29afb97107199ac3179a4d6a65aca74b9785'
ROUTES=json.loads(Path(__file__).with_name('address02-routes.json').read_text())
NETS=tuple(ROUTES)
def vec(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source board')
    b=k.LoadBoard(str(pcb(d)))
    for t in list(b.GetTracks()):
        n=t.GetNetname()
        ends=(tuple(t.GetStart()),tuple(t.GetEnd()))
        x,y=ends[0]
        if ((n in ('/Z_A4','/Z_A5','/Z_A6','/Z_A9','/Z_A10') and x<67000000)
            or (n=='/BUS_PERMIT' and t.GetClass()=='PCB_TRACK' and ends[0]==(73837500,58600000) and ends[1]==(75387500,57050000))
            or (n=='/Z_A3' and x in (72300000,72700000))
            or (n.endswith('/RP_SWDIO') and (x,y) in ((74900000,58350000),(74900000,59350000),(74550000,59700000),(74900000,48425214)))
            or (n.endswith('/AMIGA_A19') and ((75112500,59875000) in ends or (x,y)==(76612500,61375000)))):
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
                actual=width
                if n in ("/Z_A5","/Z_A6") and (not l or x>=65.35):actual=.15
                if n=="/Z_A9" and l:actual=.15
                t.SetWidth(round(actual*1e6))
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
