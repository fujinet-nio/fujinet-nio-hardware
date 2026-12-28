"""Shorten D2's supply path and D3's ground return on an ER10 copy."""
import pcbnew as k
from pathlib import Path
from r6 import require,sha,pcb
SEED='305bc7a9220dcd49aafd53d6a1469803f687b2aa0be65231a5cd480f1048caeb'
V,G=NETS=('/VBUS_PROTECTED','/GND')
def vec(p):return k.VECTOR2I(*(round(x*1e6) for x in p))
def edit(d):
    require(sha(pcb(d))==SEED,'Wrong board')
    b=k.LoadBoard(str(pcb(d)))
    old=[(5.1375,82),(5.425,82),(6.05,81.375),(6.05,77.901008),(4.523992,76.375),(-.65,76.375),(-1.55,77.275),(-1.55,86.725),(1.55,89.825),(12.214428,89.825),(12.45,89.589428),(12.45,86.075),(13.8,84.725)]
    def key(n,l,a,c):return (n,l,frozenset([tuple(a),tuple(c)]))
    cuts={key(V,k.F_Cu,vec(a),vec(c)) for a,c in zip(old,old[1:])}
    for t in list(b.GetTracks()):
        row=key(t.GetNetname(),t.GetLayer(),t.GetStart(),t.GetEnd())
        if row in cuts:
            require(not t.IsLocked(),'locked')
            cuts.remove(row)
            b.Remove(t)
    require(not cuts,'missing copper')
    def add(t,n):
        t.SetNet(b.FindNet(n))
        b.Add(t)
    def track(n,l,w,*pts):
        for a,c in zip(pts,pts[1:]):
            t=k.PCB_TRACK(b)
            t.SetLayer(l)
            t.SetStart(vec(a))
            t.SetEnd(vec(c))
            t.SetWidth(round(w*1e6))
            add(t,n)
    def via(n,c):
        v=k.PCB_VIA(b)
        v.SetPosition(vec(c))
        v.SetLayerPair(k.F_Cu,k.B_Cu)
        v.SetDrill(200000)
        v.SetWidth(450000)
        add(v,n)
    a,c=(9.15,76.9),(12.65,84.25)
    track(V,k.F_Cu,.26,old[0],(5.59,82),(6.31,81.28),(6.31,77.66),(7.07,76.9),a)
    via(V,a)
    track(V,k.B_Cu,.35,a,(12.65,80.4),c)
    via(V,c)
    track(V,k.F_Cu,.35,c,(13.125,84.725),old[-1])
    track(G,k.F_Cu,.30,(4.8875,78),(5.2075,77.68),(5.76,77.68))
    via(G,(5.76,77.68))
    via(G,(9.95,76.7))
    via(G,(12.05,84.85))
    k.SaveBoard(str(pcb(d)),b)
