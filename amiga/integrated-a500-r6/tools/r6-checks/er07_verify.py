"""Read-only ER 07 checks after refill, using ER 06 extraction."""
from pathlib import Path
import subprocess,sys,json,math
import pcbnew as k
from er07 import SPURS,vec
from r6 import require
def read(board):
    return json.loads(subprocess.check_output([sys.executable,str(Path(__file__).with_name('er06_extract.py')),board]))
src,dest=sys.argv[1:]
a,b=map(read,[src,dest])
require(a['rails']==b['rails'],'3V3 or DVDD geometry changed')
require(a['returns']['C39']==b['returns']['C39'],'C39 change')
board=k.LoadBoard(dest)
report=dict(before=a['returns'],after=b['returns'],positive_rail_geometry_identical=True,sites={})
for ref,(start,end) in zip(('C37','C38'),SPURS):
    r=b['returns'][ref]
    require(r['mm']<a['returns'][ref]['mm'] and all(r['planes']) and r['path'][-2:]==[list(start),list(end)],'return path')
    pads=[p for p in board.GetPads() if p.IsOnLayer(k.F_Paste) or p.IsOnLayer(k.B_Paste)]
    require(not any(p.HitTest(vec(end),225000) for p in pads),'via annulus at pasted pad')
    hits=[]
    for layer in (k.In1_Cu,k.In2_Cu):
        zones=[z for z in board.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(layer)]
        pts=[vec((end[0]+.28*math.cos(i*math.pi/36),end[1]+.28*math.sin(i*math.pi/36))) for i in range(72)]
        hits.append(sum(any(z.HitTestFilledArea(layer,p) for z in zones) for p in pts))
    require(min(hits)>0,'missing ground around via')
    report['sites'][ref]=dict(via_xy=end,pasted_pad_intersection=False,ground_hits_of_72_at_radius_0_28_mm=hits)
print(json.dumps(report,indent=2))
