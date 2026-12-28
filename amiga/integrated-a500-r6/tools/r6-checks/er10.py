"""Ground taps on an isolated ER07 copy. None means a via on existing copper."""
import pcbnew as k
from pathlib import Path
from r6 import require,sha,pcb
SEED='2d16ede3510ce5d3a05a93968bd5e60c8a30a75b15b7a109762d2be95895ec9c'
NETS=('/GND',)
SITES={
'U96.2':((50.475,10),(51.1875,10)),
'U95.2':(None,(65.1875,10)),
'C110.2':((67.575,11),(68.425,11)),
'C111.2':((52,14.975),(51.1,14.975)),
'C112.2':(None,(44.225,10.1)),
'C113.2':(None,(78.2,8.8)),
'C117.2':((47.3,96),(46.1,94.8)),
'C124.2':(None,(25.675,91)),
'U6.2':(None,(14.82,86.275)),
'C5.2':((20.2,86.275),(21.35,87.425)),
'U8.1':(None,(3.6,93.095)),
'C100.2':((6,100.475),(6,101.325)),
'C118.2':(None,(41.1375,14.375)),
'C119.2':((71.1375,14.5625),(71.1375,13.175)),
'U60.2':((28.460298,20),(27.8125,20)),
'U90.2':((38.175,20),(37.8125,20)),
'U91.2':((68.1625,20.35),(67.3625,20.35))}
def vec(p):return k.VECTOR2I(*(round(x*1e6) for x in p))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong source')
    b=k.LoadBoard(str(pcb(d)))
    for start,end in SITES.values():
        if start:
            t=k.PCB_TRACK(b)
            t.SetLayer(k.F_Cu)
            t.SetStart(vec(start))
            t.SetEnd(vec(end))
            t.SetWidth(300000)
            t.SetNet(b.FindNet('/GND'))
            b.Add(t)
        v=k.PCB_VIA(b)
        v.SetPosition(vec(end))
        v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetDrill(200000)
        v.SetWidth(450000)
        v.SetNet(b.FindNet('/GND'))
        b.Add(v)
    k.SaveBoard(str(pcb(d)),b)
