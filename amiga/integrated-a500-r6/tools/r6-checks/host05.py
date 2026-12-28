"""Add the measured host routes to an isolated host-04 copy."""
from pathlib import Path
import pcbnew as k
import json
from r6 import require,sha,pcb
SEED="bf7c489084f2dc82f69f60e98773a09bec1c89eb19e5bd30062eab3c9924bfca"
PLAN=json.loads(Path(__file__).with_name('host05-routes.json').read_text())
ROUTES=PLAN["routes"]
NETS=tuple(ROUTES)
def vec(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source board')
    b=k.LoadBoard(str(pcb(d)))
    cuts={(n,tuple(a),tuple(c)) for n,a,c in PLAN["remove"]}
    for t in list(b.GetTracks()):
        key=(t.GetNetname(),tuple(t.GetStart()),tuple(t.GetEnd()))
        if key in cuts:
            cuts.remove(key)
            require(not t.IsLocked(),'locked')
            b.Remove(t)
    require(not cuts,'missing source copper')
    for n,sections in ROUTES.items():
      for width,path in sections:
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
