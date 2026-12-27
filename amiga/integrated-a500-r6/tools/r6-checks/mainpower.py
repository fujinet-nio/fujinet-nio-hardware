"""R6 input and buck study. Run through check_mainpower.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = 'bea8af1bcbc901a44fa434326ac7cee82aa82e7f4299604b5c67862a76370a9b'
G = '/GND'
VIN = '/3V3'
USB='/USB-C power and qualification/'
FIVE=USB+'5V_MAIN'
SW=USB+'BUCK_SW'
SAFE='/Hardware bus interlocks/SAFE'
PROT='/VBUS_PROTECTED'
LIMIT='/Protected USB input/VBUS_LIMITED'
def vec(point):
    return k.VECTOR2I(*(round(x*1e6) for x in point))

def edit(d):
    require(sha(pcb(d))==SEED,'Expected unmodified rp-regulator-01 candidate.')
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

    # U8 to U9 via C102. Replace crossing ground branches with plane connections.
    remove=[(14.7625,95.95),(14.725,95.95),(14.7625,96.409022),(15.753478,97.4),(12.1,97.125),(12.1,97.375),(11.9,97.575)]
    cut(G,*remove)
    def clear(net):
        for t in keep:
            if t.GetNetname()==net:
                require(not t.IsLocked(),'Locked trace')
                board.Remove(t)
    clear(LIMIT)
    trace(G,.25,(9.65,97.575),(12.25,97.575))
    via(G,12.25,97.575)
    trace(G,.25,(16.1625,97.4),(15.05,97.4))
    via(G,15.05,97.4)
    trace(G,.25,(14,95.225),(14.85,95.225))
    via(G,14.85,95.225)
    trace(LIMIT,.6,(10.78,96.905),(11.5,96.905),(11.63,96.775),(14,96.775))
    trace(LIMIT,.45,(14,96.775),(14.9,96.775),(14.925,96.75),(15.4,96.75))
    trace(LIMIT,.35,(15.4,96.75),(16.1625,96.75))
    # Short direct load path on the front from the ideal diode to load switch.
    cut(PROT,(18.6375,94.85),(19.8875,93.6),(19.8875,93.5),(19.8875,93.7625),(20.01875,93.89375),
        (17.4375,96.05),(17.4375,96.374),(17.4635,96.4),(17.4875,96.4))
    trace(PROT,.35,(17.8375,96.75),(17.8375,96.20))
    trace(PROT,.50,(17.8375,96.2),(17.8375,95.4),(19.1875,94.05),(19.8625,94.05))
    cut(G,(19.8625,92.75),(18.905062,93.707438),(18.905062,94.392562),(19.5125,95),(19.775,94.9125))
    trace(G,.3,(19.8625,90.95),(19.8625,91.7))
    via(G,19.8625,91.7)
    via(G,18.6625,95.797798)
    # U4 to the input reservoir. Keep the discharge resistor on a branch.
    clear(FIVE)
    trace(FIVE,.55,(22.1375,94.05),(23.05,94.05))
    trace(FIVE,.85,(23.05,94.05),(25.65,94.05),(26.175,93.525),(27,93.525))
    trace(FIVE,.28,(24.5,94.05),(24.5,94.875))
    trace(FIVE,.90,(27,93.525),(28.82,93.525))
    for y in (93.25,93.75):
        trace(FIVE,.25,(28.82,y),(29.5375,y))
    trace(FIVE,.30,(29.5375,93.75),(29.5375,92.75),(29.059042,92.75),(28.075,91.765958),(28.075,91))
    trace(FIVE,.25,(29.5375,93.75),(30.25,94.4625))
    # Move SAFE north of the inductor, with a local ground via at U61.
    cut(SAFE,(33.1625,94.05),(33.0125,94.20),(37.3625,94.20))
    cut(G,(32.24,91.76),(37.7325,91.76),(38.1375,91.355))
    trace(G,.25,(38.1375,90.95),(37.06,90.95))
    via(G,37.06,90.95)
    trace(SAFE,.20,(33.1625,89.45),(33.04,89.5725),(33.04,90.83),back=True)
    via(SAFE,33.04,90.83)
    trace(SAFE,.20,(33.04,90.83),(33.41,91.20),(36.4,91.20),(36.78,91.58),(39.9825,91.58),(40.7625,90.8))
    # Short LX fan-in and wide common switching trunk.
    clear(SW)
    for y in (92.75,93.25,93.75):
        trace(SW,.25,(32.4625,y),(33.32,y))
    trace(SW,.98,(33.32,93.25),(33.92,93.25),(34.355,92.815),(36,92.815))
    # Sense the divider directly from C8 instead of branching at the VOS pin.
    cut(VIN,(32.76375,89.73875),(32.76375,93.44875),(31,95.2125),(30.75,94.9625))
    trace(VIN,.18,(32,88.975),(32.42,89.395),(32.42,95.8),(32.96,96.34),(32.96,98),back=True)
    via(VIN,32.96,98)
    trace(VIN,.18,(32.96,98),(34.475,98))
    # VOS to the capacitor independently from the inductor output.
    cut(VIN,(30.75,95.4625),(30.75,96.9932),(30.65,97.0932),(30.65,98.8625),
        (31.025193,99.237693),(33.3,99.237693),(33.3,99.175),(33.975,98.50),(33.975,98),
        (35.75,95.435),(36,95.685),(36,96.425),(36.025,96.45))
    cut(G,(31.525,94.6875),(31.6375,94.575))
    via(G,31.8,95.29)
    trace(G,.34,(31.75,94.575),(31.75,95.24),(31.8,95.29))
    trace(G,.6,(31.525,98),(31.525,96.63))
    via(G,31.525,96.63)
    trace(G,.4,(31.525,96.63),(32.17,96.63))
    via(G,32.17,96.63)
    trace(VIN,.18,(30.75,94.4625),(30.75,94.9625),(31,95.2125),(31,95.60),(31.35,95.95),(32.67,95.95),(34.475,97.755),(34.475,98))
    trace(VIN,1.1,(36,95.185),(36,96.475),(34.475,98))
    # Separate the USB power trunk from the qualification branch.
    vc='/VBUS_C'
    cut(vc,(10.97,89.355),(10.97,91.705),(11.52,89.355),(6.32,96.355),(5.77,96.355),
        (1.025,84.4),(2.5375,85.9125),(5.22,98.145))
    trace(vc,.5,(.68,84.4),(1.8,84.4))
    via(vc,1.8,84.4)
    via(vc,2.4,85.0)
    trace(vc,.46,(1.8,84.4),(2.4,85.0))
    trace(vc,.2,(2.4,85.0),(3.3125,85.9125),(8.4125,85.9125))
    trace(vc,.72,(1.8,84.4),(2.4,85),(6.55,89.15),(6.55,97.02),back=True)
    via(vc,6.55,97.02)
    via(vc,6.55,97.65)
    trace(vc,.5,(6.55,97.02),(6.55,97.65),back=True)
    trace(vc,.45,(6.55,97.65),(5.85,97.65),(5.22,97.02))
    trace(vc,.5,(6.55,97.02),(6.15,97.02),(6.035,96.905),(5.22,96.905),(5.22,98.145),(6,98.925))
    # Local input and bias returns.
    via(G,27.0,95.45)
    trace(G,.55,(27,96.475),(27.0,95.45))
    via(G,26.1,95.45)
    trace(G,.4,(26.1,95.45),(27,95.45))
    via(G,30.2,89.85)
    # Complete CC2 from the D3 branch to U3, retaining level and data nets.
    aon='/3V3_AON'
    cc='/CC2'
    cut(G,(7.4875,81.9),(7.4875,80.856824),(5.8375,83.55),(7.07442,80.443743))
    via(G,7.02,79.45)
    trace(G,.3,(2.1875,83.55),(3.93,83.55))
    via(G,3.93,83.55)
    via(G,3.862693,81.65)
    trace(G,.28,(3.862693,81.367307),(3.862693,81.65))
    cut(aon,(7.449807,79.811747),(7.449807,80.288253),(8.1,80.938446),(8.1,82.275))
    via(aon,7.48,80.55)
    trace(aon,.2,(7.786747,79.474807),(7.48,79.781554),(7.48,80.55))
    trace(aon,.2,(7.48,80.55),(7.48,81.41),(7.94,81.87),back=True)
    via(aon,7.94,81.87)
    trace(aon,.2,(7.94,81.87),(7.94,82.115),(10.05,84.225))
    trace(cc,.2,(2.4125,79.75),(3.62,79.75),(6.36,82.49),(6.62,82.49),back=True)
    via(cc,6.62,82.49)
    trace(cc,.18,(6.62,82.49),(6.62,82.16),(7.58,81.2),(8.775,81.2))
    k.SaveBoard(str(pcb(d)),board)
