"""Add the measured control routes to an isolated usb-rp-01 copy."""
from pathlib import Path
import pcbnew as k
import json
from r6 import require,sha,pcb
SEED='cbc4b7870c6b260d8e4b1be24b67fa9e9ec32435e3a69640909134eadc34b704'
ROUTES=json.loads(Path(__file__).with_name('control-routes.json').read_text())
NETS=tuple(ROUTES)
def vec(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source board')
    b=k.LoadBoard(str(pcb(d)))
    for t in list(b.GetTracks()):
        if (t.GetNetname()=="/Hardware bus interlocks/HI_ACTIVE" and (70862500,88550000) in (tuple(t.GetStart()),tuple(t.GetEnd()))) or (t.GetNetname()=="/GND" and tuple(t.GetStart())==(68312500,99100000) and tuple(t.GetEnd())==(65012500,95800000)) or (t.GetNetname()=="/Z_READ" and (70387500,88200000) in (tuple(t.GetStart()),tuple(t.GetEnd()))) or (t.GetNetname()=="/Z_READ" and tuple(t.GetStart())==(70537500,88200000)):
            require(not t.IsLocked(),"locked")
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
