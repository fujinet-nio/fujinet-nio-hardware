"""Two local return vias on an isolated copy of ER 04."""
import pcbnew as k
from pathlib import Path
from r6 import require,sha,pcb
SEED='469be47eaf42b981ef2f0a562869f3f03aa5afbd4a85105743afe98cecec07fb'
NETS=('/GND',)
SPURS=[((66.275,60.7),(67.25,61.675)),((49.225,58.3),(48.4,58.3))]
def vec(p):return k.VECTOR2I(*(round(x*1e6) for x in p))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source')
    b=k.LoadBoard(str(pcb(d)))
    for start,end in SPURS:
        t=k.PCB_TRACK(b)
        t.SetLayer(k.F_Cu)
        t.SetStart(vec(start))
        t.SetEnd(vec(end))
        t.SetWidth(300000)
        v=k.PCB_VIA(b)
        v.SetPosition(vec(end))
        v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetDrill(200000)
        v.SetWidth(450000)
        for item in [t,v]:
            item.SetNet(b.FindNet('/GND'))
            b.Add(item)
    k.SaveBoard(str(pcb(d)),b)
