"""R6 crystal study. Run through check_crystal.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '5d9ab2f48282399b11d164cc43cd5737d68727bd00640d01ec50b2238e8863e1'
G = '/GND'
RP='/RP2350B and support/'
XI,XO,XT=[RP+n for n in ('RP_XIN','RP_XOUT','XTAL_OUT')]
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified rail-power-01 candidate.')
    board=k.LoadBoard(str(pcb(d)))
    def trace(net,width,*points,back=False):
        for p,q in zip(points,points[1:]):
            t=k.PCB_TRACK(board)
            t.SetStart(vec(p))
            t.SetEnd(vec(q))
            t.SetLayer(k.B_Cu if back else k.F_Cu)
            t.SetWidth(round(width*1e6))
            t.SetNet(board.FindNet(net))
            board.Add(t)
    def via(net,x,y):
        v=k.PCB_VIA(board)
        v.SetPosition(vec((x,y)))
        v.SetWidth(450000)
        v.SetDrill(200000)
        v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetNet(board.FindNet(net))
        board.Add(v)
    keep=list(board.GetTracks())
    for t in keep:
        if t.GetNetname() in (XI,XO,XT) or (t.GetNetname()==G and t.GetLayer()==k.F_Cu and (53e6<=t.GetStart().x<=63e6 and 46e6<=t.GetStart().y<52e6)):
            require(not t.IsLocked(),'Locked item')
            board.Remove(t)
    trace(XI,.18,(60.725,48.9),(58.85,48.9),(58.85,49.45),(57.86,50.44),(57.86,53.22),(58.2,53.56),(58.2,55.1))
    trace(XO,.18,(53.6,50.825),(54.32,50.825),(54.995,50.15),(56.95,50.15),(57.48,50.68),(57.48,53.49),(57.8,53.81),(57.8,55.1))
    trace(XT,.2,(57.15,46.7),(54.775,46.7),(54.775,48),(53.6,49.175))
    for x,y,u,v in [(53.225,46.7,52.78,47.60),(57.15,48.9,56.05,48.9),(58.85,46.7,57.8,47.75),(62.275,48.9,63.125,48.9),(58.6,51.225,58.96,50.42),(60.6,51.225,60.10,50.42)]:
        rise=abs(x-u)
        if rise and abs(v-y)>rise+1e-6:
            trace(G,.32,(x,y),(u,y+rise*(1 if v>y else -1)),(u,v))
        else:
            trace(G,.32,(x,y),(u,v))
        via(G,u,v)
    trace(G,.3,(56.2,51.225),(56.2,51.5625),(55.15,52.6125))
    k.SaveBoard(str(pcb(d)),board)
