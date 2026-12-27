"""R6 usb_rp study. Run through check_usb_rp.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '597e6be9f6e9e8eef886449f2fc402857800e49baad50c0cddb6266af00b4781'
G = '/GND'
V="/3V3"
USB="/USB routing and physical recovery/"
P,M='/RP_DP','/RP_DM'
U='/RP2350B and support/RP_USB_D'
A,H=U+'P',U+'M'
NETS=(P,M,A,H)
D='/AMIGA_D15'
FR,FE,PU=USB+'FLASH_RP',USB+'FLASH_ESP',USB+'RP_BOOT_PULL'
BD,HI='/BUS_DISABLE','/Hardware bus interlocks/HI_ACTIVE'
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified usb-pc-01 candidate.')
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
    def f(n,*points): trace(n,.2,*points)
    def r(n,*points): trace(n,.2,*points,back=True)
    for ref,x in [('R22',57),('R23',54.82)]:
        part=board.FindFootprintByReference(ref)
        require(not part.IsLocked() and not part.GetParentGroup(),ref)
        part.SetOrientationDegrees(-90)
        part.SetPosition(vec((x,73)))
    f(H,(56.2,64.9),(56.2,65.454975),(56.61,65.864975),(56.61,66.624975),(56.74,66.754975),(56.74,69.21),(55.5,70.45))
    f(A,(56.6,64.9),(56.6,65.36),(56.96,65.72),(56.96,66.48),(57.09,66.61),(57.09,69.354975),(56.15,70.294975),(56.15,70.45))
    for n,x in [(H,55.5),(A,56.15)]:
        via(n,x,70.45)
        via(n,x,72.16)
    r(H,(55.5,70.45),(55.65,70.6),(55.65,72.01),(55.5,72.16))
    r(A,(56.15,70.45),(56,70.6),(56,72.01),(56.15,72.16))
    f(H,(55.5,72.16),(55.485,72.175),(54.82,72.175))
    f(A,(56.15,72.16),(56.165,72.175),(57,72.175))
    cut(D,(56.166,70.399999),(57.174786,70.399999),(55.616,70.949999))
    via(D,54.81,70.45)
    f(D,(54.81,70.45),(55.31,70.95),(57.05,70.95),(58.044785,69.955215),(58.044785,69.53))
    r(D,(54.81,70.45),(54.81,72.60),(55.616,73.406),(55.616,76.149999))
    cut(V,(54.267789,70.292789),(55.297789,70.292789),(56.255,71.25))
    trace(V,.3,(53.153553,69.178553),(53.153553,69.58),(55.043553,71.47),(57.65,71.47),(57.87,71.25))
    Z="/Z_CFGIN_N"
    cut(Z,(55.25,72.25),(55.839124,73.15),(56.75,73.15))
    f(Z,(52.45,69.45),(53.65,70.65),(53.65,72.35),(54.2,72.9),(54.98,72.9),(55.24,73.16),(57.61,73.16),(58.2,73.75),(58.2,74.6))
    X='/RX_HI_N'
    cut(X,(54.0375,73.025),(53.685572,73.025))
    via(X,54.015,73.36)
    f(X,(51.9875,71.326928),(51.9875,71.3325),(54.015,73.36))
    r(X,(54.015,73.36),(54.7425,74.0875),(55.1,74.0875))
    cut(G,(46.875,72))
    via(G,46.89,72)
    f(G,(46.89,72),(48.1,72))
    cut(FR,(47.6,70.3),(49.1,71.8),(48.88033,74))
    via(FR,47.85,70.3)
    f(FR,(46.825,70.3),(47.85,70.3))
    via(FR,49.22,74.07)
    r(FR,(47.85,70.3),(47.85,73.18),(48.74,74.07),(49.22,74.07))
    f(FR,(48.1,74),(49.15,74),(49.22,74.07))
    cut(HI,(47.3705,69.55),(53.4705,75.65))
    via(HI,48.48,70.47)
    f(HI,(39.7625,69.55),(47.55,69.55),(47.7,69.4),(47.95,69.4),(48.48,69.93),(48.48,70.47))
    via(HI,49.22,73.36)
    r(HI,(48.48,70.47),(48.48,71.15),(49.22,71.89),(49.22,73.36))
    f(HI,(49.22,73.36),(51.51,75.65),(57.1125,75.65))
    cut(PU,(53.15,74.675),(49.05,72.95))
    cut(PU,(49.05,70.575))
    via(PU,49.86,73.06)
    r(PU,(49.86,73.06),(49.86,74.44),(48.125,76.175),(45.825,76.175))
    f(PU,(49.86,73.06),(51.8,75),(57.275,75),(57.6,74.675))
    I='/IRQ_REQ'
    cut(I,(49.55,64.175))
    r(I,(50.425,63.3),(49.55,64.175),(49.55,69.2),(50.36,70.01),(50.36,76),(49.55,76.81),(49.55,78.85))
    B='/BUS_READY'
    cut(B,(50.65,64.6))
    r(B,(52.2,63.05),(50.65,64.6),(50.65,68.7),(51.45,69.5),(51.45,76.35),(50.65,77.15),(50.65,77.85))
    cut(D,(50.016,70.849999),(50.016,72.849999))
    via(D,50.91,71)
    via(D,50.91,75.8)
    f(D,(40.116,60.949999),(50.166001,71),(50.91,71))
    r(D,(50.91,71),(50.91,75.8))
    f(D,(50.91,75.8),(51.259999,76.149999),(53.316,76.149999))
    f(M,(43.9,72),(44.66,72),(44.86,71.8),(46.01,71.8),(46.39,71.42),(49.1,71.42),(49.68,72),(51.45,72),(53.425,73.975),(54.67,73.975),(54.82,73.825))
    f(P,(48.1,72.5),(48.85,72.5),(49,72.35),(51.305025,72.35),(53.525025,74.57),(56.255,74.57),(57,73.825))
    via(G,55.36,69.88)
    via(G,55.9,72.69)
    k.SaveBoard(str(pcb(d)),board)
