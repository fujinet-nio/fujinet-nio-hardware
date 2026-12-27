"""R6 Trial 01 regulator study. Run through check_regulator.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '994a2ca86f55076a0a93a2bdfbfef6e5ae2480f98aa787d4084f0cf061de9989'
G = '/GND'
VIN = '/3V3'
RP = '/RP2350B and support/RP_'
LX, OUT, AV = (RP+s for s in ('LX','DVDD','VREG_AVDD'))
ADDR = '/Z_A12'

def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified 79264627 trial 01 checked-project.')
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
    def cut(net,*points):
        keys={tuple(vec(p)) for p in points}
        for t in keep:
            if t.GetNetname()==net and (tuple(t.GetStart()) in keys or tuple(t.GetEnd()) in keys):
                require(not t.IsLocked(),'locked copper')
                board.Remove(t)

    cut(G,(54.485,67.425193),(54.910193,67.425193),(55.035,67.55),(55.035,69.6),
        (55.239903,69.804903),(56.585,69.804903),(56.585,69.79),(52.835,66.06))
    cut(VIN,(56.765,67.31))
    trace(VIN,.300387,(60.25,67.075),(60.485,67.31),(64.465,67.31))
    cut(OUT,(56.1,65.7),(55.8,65.4),(55.7,67.185))
    cut(AV,(53.55,65.55),(53.3,66.6),(53.175,66.6),(53.55,66.35))
    # Short local returns on the C24 and C25 ground side.
    for y in (66.06,67):
        trace(G,.38,(54.485,y),(53.88,y))
        via(G,53.88,y)
    trace(G,.30,(58.74,68.375),(58.99,68.125))
    via(G,58.99,68.125)
    trace(G,.26,(51.79,66.025),(51.79,66.31))
    via(G,51.79,66.31)
    trace(AV,.18,(54.2,64.9),(54.2,65.02),(53.32,65.9),(53.32,66.66),(53.005,66.975),(52.8,66.975))
    trace(LX,.23,(55,64.9),(55,66.14))
    trace(LX,.28,(55,66.14),(55,67.43),(54.53,67.9))
    trace(LX,.45,(54.53,67.9),(54.3,68.13),(54.3,68.65))
    trace(OUT,.44,(55.515,67),(55.515,67.55),(55.7,67.735),(55.7,68.65))
    # Keep the feedback pickoff on the capacitor side, separate from the distribution via.
    trace(OUT,.15,(55.8,64.9),(55.8,65.48),(56,65.68),(56,66.41),(55.515,66.895),(55.515,67))
    trace(OUT,.38,(55.515,67),(56.12,67))
    via(OUT,56.12,67)
    trace(OUT,.34,(55.515,67.55),(56.12,67.55))
    via(OUT,56.12,67.55)
    trace(OUT,.34,(56.12,67.55),(56.12,67),back=True)
    trace(OUT,.32,(56.12,67),(56.12,63.67),(56.1,63.65),back=True)
    # Reassign the two local crossings at the right-hand I/O row.
    cut(ADDR,(61.65,62),(61.65,60.05),(63.95,59.7),(63.85,59.8))
    trace(ADDR,.2,(62.9,59.8),(62.05,59.8))
    via(ADDR,62.05,59.8)
    trace(ADDR,.2,(62.05,59.8),(62.05,59.65),(73.05,48.65),back=True)
    cut(VIN,(62.1875,58.3625),(62.1875,62.0375),(62.275,58.275),(62.275,62.125))
    trace(VIN,.30,(62.199613,58.2),(62.199613,58.300387),(61.45,59.05))
    via(VIN,61.45,59.05)
    trace(VIN,.3,(61.45,59.05),(61.45,60.82),back=True)
    via(VIN,61.45,60.82)
    trace(VIN,.3,(61.45,60.82),(61.45,61.450387),(62.199613,62.2))
    trace(OUT,.21,(62.9,60.2),(62.45,60.2),(62.32,60.33),(61.14,60.33))
    trace(OUT,.30,(61.14,60.33),(60.60,60.87),(60.60,61.65),(59.80,62.45),(57.3,62.45),(56.1,63.65))
    k.SaveBoard(str(pcb(d)),board)
