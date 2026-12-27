"""R6 3V3 study. Run through check_railpower.py on an isolated project."""
from pathlib import Path
import pcbnew as k
from r6 import sha, require, pcb
SEED = '703163bc82c6bcd32fed1634df697629cd5ea44c5670e4a338cf73647a6ce27b'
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
    require(sha(pcb(d))==SEED,'Expected unmodified main-power-01 candidate.')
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

    boot='/USB routing and physical recovery/RP_BOOT_PULL'
    cut(boot,(25.0035,89.766))
    flash=boot.replace("RP_BOOT_PULL","FLASH_RP")
    cut(flash,(24.54,81.99),(24.516,81.966))
    trace(flash,.2,(24.516,76.59),(24.516,78.5),(19.5,83.516),(19.5,87.03),(13.985797,92.544203),back=True)
    cut(boot,(29.0375,103.05))
    trace(boot,.2,(25.0035,72.234),(25.0035,80),(21.35,83.6535),(21.35,85.55),(24.9,89.1),(25.4,89.1),(27.68,91.38),(27.68,97.93),(29.0375,99.2875),(29.0375,103.05),(33.0375,107.05),back=True)
    for y in (84.65,85.25):via(VIN,22.35,y)
    trace(VIN,1.15,(22.35,85.25),(22.35,52.5))
    trace(VIN,.70,(22.35,84.65),(22.35,85.25),(25.15,88.05),(26,88.05),(28.4,90.45),(28.4,96.55),(30.8,98.95),(32.96,98.95),back=True)
    via(VIN,32.96,98.95)
    via(VIN,32.96,99.6)
    trace(VIN,.58,(32.96,98.95),(32.96,99.6),back=True)
    trace(VIN,.80,(32.96,98.95),(33.525,98.95),(34.475,98))
    trace(VIN,.58,(32.96,99.6),(32.96,98.95))
    for t in board.GetTracks():
        if t.GetNetname()!=VIN or isinstance(t,k.PCB_VIA) or t.GetLayer()!=k.F_Cu: continue
        x,y=[i/1e6 for i in t.GetStart()]
        if t.GetWidth()!=300387:continue
        if x<=2.775 and 38<=y<43 or 16<=x<=32 and 51.8<=y<=52.7:
            require(not t.IsLocked(),'locked width')
            t.SetWidth(720000 if x<10 else 975000)
    cut(VIN,(15.825,52.5))
    trace(VIN,.33,(5.275,41.95),(6.025,42.7))
    trace(VIN,.96,(6.025,42.7),(15.825,52.5),(16.325,52.5))
    trace(VIN,.300387,(15.012307,53.312693),(15.825,52.5))
    k.SaveBoard(str(pcb(d)),board)
