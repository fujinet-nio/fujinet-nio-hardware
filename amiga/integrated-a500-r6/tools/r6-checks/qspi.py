"""R6 qspi study. Run through check_qspi.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '07c1b176da89ed07853650482af916466af72fdd543c0df85d7fb01407db6ee7'
G = '/GND'
RP='/RP2350B and support/'
CLK,D0,D1,D2,D3=[RP+'QSPI_'+n for n in ('SCLK','SD0','SD1','SD2','SD3')]
CS='/RP_BOOT_N'
NETS=(CLK,D0,D1,D2,D3,CS)
V='/3V3'
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified crystal-01 candidate.')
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
    cut(CLK)
    cut(D0)
    cut(G,(58.99,68.125),(58,68.375),(59.75,73.775),(59.75,72.575),(60.15,72.175))
    trace(G,.28,(58,68.375),(58,67.68))
    via(G,58,67.68)
    cut(V,(58,66.825),(58.265,73.26))
    trace(V,.3,(57.425,66.25),(58,66.825))
    trace(V,.30,(55.297789,70.292789),(56.255,71.25),(57.87,71.25))
    via(V,57.87,71.25)
    trace(V,.5,(57.87,71.25),(59.725,71.25),back=True)
    via(V,59.725,71.25)
    trace(V,.3,(59.725,72.5),(60.485,73.26),(61.74,73.26))
    bus='/AMIGA_D15'
    cut(bus,(58.966,68.899999),(58.674786,68.899999),(58.966,69.299999))
    via(bus,58.05,69.53)
    trace(bus,.2,(57.174786,70.399999),(58.044785,69.53),(58.05,69.53))
    trace(bus,.2,(58.05,69.53),(58.169999,69.649999),(59.316,69.649999),back=True)
    trace(CLK,.16,(58.2,64.9),(58.2,65.92),(58.73,66.45),(58.73,70.15),(58.66,70.22),(58.66,73.22),(59.75,74.31),(61.42,74.31),(63.78,76.67),(64.6,76.67),(65.365,75.905),(65.365,75.5875))
    trace(D0,.16,(58.6,64.9),(58.6,65.31),(58.51,65.40),(58.51,65.81),(59.05,66.35),(59.05,70.3),(58.99,70.36),(58.99,73.08),(59.77,73.86),(62.3675,73.86),(64.095,75.5875))
    cut(V,(59.5,66.225),(59.5,69.175))
    via(V,59.72,66.225)
    via(V,59.78,69.175)
    trace(V,.3,(59.72,66.225),(59.78,66.285),(59.78,69.175),back=True)
    trace(V,.3,(59.72,66.225),(60,66.505),(60,66.725))
    trace(V,.3,(59.78,69.175),(59.725,69.23),(59.725,69.4))
    via(V,57.56,66.12)
    trace(V,.26,(57.56,66.12),(57.56,66.385),(58,66.825))
    trace(V,.34,(57.56,66.12),(57.665,66.225),(59.72,66.225),back=True)
    cut(D3,(57.8,65.3),(57.5,65.6))
    trace(D3,.2,(57.8,64.25),(57.105,64.945),(57.105,71.995),(57.5,72.39),(57.5,73.192126),back=True)
    via(G,60.85,68.375)
    via(G,66.73,65.25)
    cut(D2,(59,65.55),(59.051568,65.55),(59.451568,65.15))
    via(D2,59.03,65.61)
    trace(D2,.18,(59,64.9),(59,65.58),(59.03,65.61))
    trace(D2,.2,(59.03,65.61),(59.49,65.15),(65.2,65.15),back=True)
    pull='/USB routing and physical recovery/RP_BOOT_PULL'
    cut(pull,(61.4,75.025))
    via(pull,61.15,75.275)
    trace(pull,.2,(59.25,75.025),(60.9,75.025),(61.15,75.275))
    trace(pull,.2,(61.15,75.275),(64.9,71.525),back=True)
    k.SaveBoard(str(pcb(d)),board)
