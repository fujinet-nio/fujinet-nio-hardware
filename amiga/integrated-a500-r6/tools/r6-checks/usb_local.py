"""R6 usb_local study. Run through check_usb_local.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '1978d3159311dd2741009f601d25c9bd6cb839ac77098292ea22467fdae95ef2'
G = '/GND'
V="/VBUS_C"
USB="/USB routing and physical recovery/"
P,M=USB+"PC_DP",USB+"PC_DM"
E="/ESP32-S3 module and microSD/"
EP,EM=E+"ESP_USB_DP",E+"ESP_USB_DM"
A,H="/ESP_DP","/ESP_DM"
NETS=(P,M,EP,EM,A,H)
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified qspi-01 candidate.')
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
    orig=list(board.GetTracks())
    removed=set()
    def cut(n,*points):
        keys={tuple(vec(p)) for p in points}
        for i,t in enumerate(orig):
            if i not in removed and t.GetNetname()==n and (not keys or tuple(t.GetStart()) in keys or tuple(t.GetEnd()) in keys):
                require(not t.IsLocked(),'locked')
                board.Remove(t)
                removed.add(i)
    trace(EP,.2,(12.25,38.75),(12.25,39.95),(12.5,40.20),(12.5,41.175))
    trace(EM,.2,(10.98,38.75),(10.98,39.835),(10.5,40.315),(10.5,41.175))
    cut(V,(-.17,80.05),(-.17,83.987652),(.28,79.6),(.242348,84.4))
    trace(V,.32,(.68,79.6),(.22,79.6),(-.82,80.64),(-.82,83.36),(.22,84.4),(.68,84.4))
    cut(G,(1.8875,80.75),(1.8875,83.25),(2.1875,83.55),(3.93,83.55),(3.862693,81.017307),(3.862693,81.367307),(3.862693,81.65),(3.23,82))
    cut(G,(2.1875,80.45),(2.5375,80.45))
    trace(G,.3,(2.5375,80.35),(2.95,80.35))
    via(G,2.95,80.35)
    via(G,3.925,82)
    trace(G,.35,(2.8625,82),(3.925,82))
    trace(G,.28,(5.33,79.55),(5.112693,79.332693),(5.112693,79.307187))
    trace(P,.2,(.68,82.75),(-.08,82.75),(-.36,82.47),(-.36,82.03),(-.08,81.75),(.68,81.75),(1.89,81.75),(2.59,81.05),(2.8625,81.05),(5.1375,81.05))
    via(M,1.73,81.25)
    via(M,1.73,82.25)
    trace(M,.2,(.68,81.25),(1.73,81.25))
    trace(M,.2,(1.73,81.25),(1.73,82.25),back=True)
    trace(M,.2,(.68,82.25),(1.73,82.25),(1.89,82.25),(2.59,82.95),(2.8625,82.95),(5.1375,82.95))
    # ESP32 series resistors to U2
    a,h=A,H
    def uv(n,x,y):
        via(n,x,y)
        v=next(t for t in board.GetTracks() if isinstance(t,k.PCB_VIA) and tuple(t.GetStart())==tuple(vec((x,y))))
        v.SetWidth(600000)
        v.SetDrill(300000)
    for n,x,y in [(a,29.65,50.35),(h,29,51),(a,31.65,70.85),(h,30.75,71.12)]:uv(n,x,y)
    trace(a,.2,(12.5,42.825),(12.5,43.45),(13.45,44.4),(23.3,44.4),(29.25,50.35),(29.65,50.35))
    trace(h,.2,(10.5,42.825),(10.5,43.4),(11.85,44.75),(23.155025,44.75),(29,50.594975),(29,51))
    trace(a,.2,(29.65,50.35),(29.65,51.1),(29.5,51.25),(29.5,69.1),(31.25,70.85),(31.65,70.85),back=True)
    trace(h,.2,(29,51),(29.15,51.15),(29.15,69.244975),(30.75,70.844975),(30.75,71.12),back=True)
    cut(G,(35.15,74),(35.15,74.025),(32.7,75.2),(32.675,75.175),(32.5,75.175),(36.975,75.2),(36.975,70.75))
    via(G,35.22,73.4)
    trace(G,.25,(33.9,74),(34.9,74),(35.22,73.68),(35.22,73.4))
    trace(G,.3,(36.475,70.25),(36.18,70.545))
    via(G,36.18,70.545)
    via(G,31.13,75.35)
    trace(G,.28,(32,75.175),(31.305,75.175),(31.13,75.35))
    trace(a,.2,(31.65,70.85),(31.65,71.25),(31.4,71.5),(31.4,72.555025),(32.344975,73.5),(33.9,73.5))
    trace(h,.2,(30.75,71.12),(31.05,71.42),(31.05,72.7),(32.9,74.55),(36.98,74.55),(37.53,74),(38.1,74))
    # Stitch adjacent ground references near both pairs of layer transitions.
    for x,y in [(28.26,51.12),(30.36,50.24),(29.95,71.08),(32.5,70.95)]:
        via(G,x,y)
    k.SaveBoard(str(pcb(d)),board)
