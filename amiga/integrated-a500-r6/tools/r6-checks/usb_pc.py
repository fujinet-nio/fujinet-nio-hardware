"""R6 usb_pc study. Run through check_usb_pc.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = 'abc18c644217cfd9c5096fbd30cb8bbfbd640838ddf1e347d3368d9cc921c55c'
G = '/GND'
V="/3V3"
USB="/USB routing and physical recovery/"
P,M=USB+"PC_DP",USB+"PC_DM"
E="/ESP32-S3 module and microSD/"
EP,EM=E+"ESP_USB_DP",E+"ESP_USB_DM"
A,H="/ESP_DP","/ESP_DM"
LP,LM=USB+'LINK_DP',USB+'LINK_DM'
NETS=(P,M)
FR,FE,PU=USB+'FLASH_RP',USB+'FLASH_ESP',USB+'RP_BOOT_PULL'
D,BD,HI='/AMIGA_D12','/BUS_DISABLE','/Hardware bus interlocks/HI_ACTIVE'
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified usb-mux-01 candidate.')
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
    def f(n,*points): trace(n,.2,*points)
    def r(n,*points): trace(n,.2,*points,back=True)
    via(P,32.72,72.56)
    r(P,(30.3,72.56),(32.72,72.56))
    f(P,(32.72,72.56),(33.16,73),(33.9,73))
    r(M,(30.3,72.91),(32.1,72.91),(32.3,73.11),(33.18,73.11),(33.38,72.91),(34.86,72.91),(34.94,72.83),(35.66,72.83),(36.54,73.71),(36.74,73.71))
    # Control crossings
    cut(FR,(24.5195,75.482))
    r(FR,(9.5625,60.525),(20.0375,71),(23.75,71),(24.25,71.5))
    def bridge(n,x,y,z):
        via(n,x,y)
        via(n,x,z)
        f(n,(x,y),(x,z))
    bridge(FR,24.25,71.5,73.65)
    r(FR,(24.25,73.65),(24.5195,73.9195),(24.5195,75.5))
    cut('/RP_RUN',(23.7,72.310572))
    f('/RP_RUN',(23.7,78.4),(23.7,71),(25.8,68.9),(27.110572,68.9))
    cut(PU,(25.0035,72.234),(25.5375,71.7),(29.61,72.465),(29.9875,73.95),(29.61,71.61))
    bridge(PU,24.91,71.4,73.65)
    r(PU,(24.91,71.4),(26,71.4),(26.3,71.7),(28.77,71.7))
    r(PU,(24.91,73.65),(25.0035,73.7435),(25.0035,80))
    cut(G,(29.325,73),(29.8,72.975))
    f(PU,(29.5,71.5),(29.9875,71.9875),(29.9875,73.95),(26.9375,77))
    cut(HI,(25.3625,72.367862),(25.680362,72.05))
    bridge(HI,25.505,71.94,73.65)
    r(HI,(25.505,71.94),(26,71.94),(26.11,72.05),(29.08,72.05))
    r(HI,(25.505,73.65),(25.3625,73.7925),(25.3625,79.25))
    cut('/RUN_MODE',(25.85,72.55))
    via('/RUN_MODE',26.095,73.55)
    f('/RUN_MODE',(27.175,71.225),(26.095,72.305),(26.095,73.55))
    r('/RUN_MODE',(26.095,73.55),(26.095,73.8),(25.85,74.045),(25.85,75))
    cut(FE,(27.85,71.2))
    f(FE,(27.85,69.85),(27.85,71.2),(26.55,72.5),(26.55,73.85),(26.05,74.35),(24.7,74.35),(24.05,75))
    S='/Hardware bus interlocks/SAFE'
    cut(S,(28.0625,72.65),(28.3125,72.4),(29.080147,73.667647),(29.080147,74.132353))
    cut(G,(28.825,70.5))
    f(S,(28.3125,70.75),(28.3125,70.97),(29.5,72.1575),(29.5,73.7125),(27.3625,75.85))
    f(G,(32.0625,69.95),(32.5,70.3875),(32.5,70.95))
    via(G,26.43,76.048216)
    # D2
    cut('/CC2',(3.62,79.75),(6.62,82.49))
    r('/CC2',(2.4125,82.7),(5.0625,85.35),(6.75,85.35))
    via('/CC2',6.75,85.35)
    f('/CC2',(6.75,85.35),(6.75,82.29),(6.62,82.16))
    cut('/CC1',(5.5625,80.05),(4.6125,79.1),(4.6125,78.85))
    via('/CC1',4.5,79.1)
    f('/CC1',(3.6125,77.85),(4.5,78.7375),(4.5,79.1))
    r('/CC1',(4.5,79.1),(4.5,83.65),(5.08,84.23),(6.12,84.23),(7,83.35),(7,80.15),(7.16,79.99),(7.965,79.99),(8.025,80.05))
    T='/ESP_BOOT_N'
    cut(T,(4.2875,77.2375),(4.0375,78.861827),(4.374327,79.675),(4.72788,79.675),(7.5,82.44712))
    r(T,(3.1,76.05),(3.1,76.1),(4.45,77.45),(4.45,78.15),(3.45,79.15),(3.45,83.13),(4.92,84.6),(6.55,84.6),(7.05,84.1),(7.5,84.55),(7.5,85.2))
    N='/ESP_EN'
    cut(N,(3.5625,73.212716))
    r(N,(3.5625,51.75),(3.5625,72),(7.5625,76))
    via(N,7.5625,76)
    f(N,(7.5625,76),(10.3,76),(12,77.7))
    via(N,12,77.7)
    r(N,(12,77.7),(13.5125,79.2125),(13.5125,83.162716))
    via(P,5.10,80.3)
    f(P,(5.1375,81.05),(5.1375,80.3375),(5.10,80.3))
    via(M,6.22,82.95)
    f(M,(5.1375,82.95),(6.22,82.95))
    r(P,(5.10,80.3),(5.10,79.25),(11.79,72.56),(30.3,72.56))
    r(M,(6.22,82.95),(6.22,78.624975),(11.934975,72.91),(30.3,72.91))
    via(G,5.58,79.55)
    via(G,5.51,83.65)
    k.SaveBoard(str(pcb(d)),board)
