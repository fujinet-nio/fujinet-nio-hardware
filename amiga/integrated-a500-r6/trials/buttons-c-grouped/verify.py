"""Run from repo using KiCad 10 pcbnew Python. Arguments are the two exported XML files."""
import pcbnew as k,sys,hashlib,math,json,xml.etree.ElementTree as ET
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[1]/'development'
def nets(p):
    t=ET.parse(p)
    return {(x.get('ref'),x.get('pin')):n.get('name') for n in t.findall('nets/net') for x in n}
a,b=map(nets,sys.argv[1:])
assert set(a)==set(b)
diff={'.'.join(i):[a[i],b[i]] for i in sorted(a) if a[i]!=b[i]}
assert diff=={'SW2.1':['/USB routing and physical recovery/RP_BOOT_PULL','BTN_A_N'],
'SW4.1':['/ESP_BOOT_N','BTN_B_N'],'U30.6':['unconnected-(U30-IO6-Pad6)','BTN_A_N'],
'U30.7':['unconnected-(U30-IO7-Pad7)','BTN_B_N']}
def info(d):
    p=next(d.glob('*.kicad_pcb'))
    board=k.LoadBoard(str(p))
    tracks={}
    for t in board.GetTracks():
        via=isinstance(t,k.PCB_VIA)
        tracks[t.m_Uuid.AsString()]=(t.GetNetname(),t.GetLayerName(),tuple(t.GetStart()),tuple(t.GetEnd()),t.GetWidth(k.F_Cu) if via else t.GetWidth(),t.GetDrillValue() if via else 0)
    fixed={f.GetReference():(tuple(f.GetPosition()),f.GetOrientationDegrees(),f.IsLocked(),f.GetLayer(),str(f.GetFPID().GetLibItemName()),sorted((pad.GetNumber(),tuple(pad.GetPosition()),tuple(pad.GetSize())) for pad in f.Pads())) for f in board.GetFootprints()}
    return fixed,tracks,hashlib.sha256(p.read_bytes()).hexdigest()
f,t,h=info(base)
g,u,j=info(here/'candidate')
assert h=='6d0bb993d35f7b0c55bff5e8c5fc2d1833f78163a2aef64205c1b7f304bb39c7'
assert len(g)==214 and set(f)==set(g) and {i for i in g if f[i]!=g[i]}=={'SW2','SW3'}
assert f['SW2']==g['SW3'] and f['SW3']==g['SW2']
allowed=set(sum(diff.values(),[]))|{'/ESP_EN'}
assert {i:r for i,r in t.items() if r[0] not in allowed}=={i:r for i,r in u.items() if r[0] not in allowed}
def stats(routes):
    return {n:{'copper_mm':round(sum(math.dist(a,b)/1e6 for net,_,a,b,w,dr in routes.values() if net==n),2),'vias':sum(1 for net,_,a,b,w,dr in routes.values() if net==n and dr)} for n in sorted(allowed) if any(x[0]==n for x in routes.values())}
print(json.dumps(dict(baseline=h,candidate=j,changed_pins=diff,unchanged_placements=len(g)-2,unchanged_other_tracks_and_vias=sum(1 for x in u.values() if x[0] not in allowed),before=stats(t),after=stats(u)),indent=2))
