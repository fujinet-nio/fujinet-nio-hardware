import pcbnew as p,math,json,os
from pathlib import Path
f=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review/routing-f1531ed6/candidate/integrated-a500-r5.kicad_pcb');b=p.LoadBoard(str(f));net='/USB routing and physical recovery/PC_DP';ts=[t for t in b.GetTracks() if t.GetNetname()==net and t.GetLayer()==p.B_Cu and not isinstance(t,p.PCB_VIA)];vs=[t for t in b.GetTracks() if t.GetNetname()==net and isinstance(t,p.PCB_VIA)];zs={l:next(z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='/GND' and z.GetLayer()==l).GetFilledPolysList(l) for l in [p.In1_Cu,p.In2_Cu]};xy=lambda v:(p.ToMM(v.x),p.ToMM(v.y));missing=[];count=0
for t in ts:
 a,z=xy(t.GetStart()),xy(t.GetEnd());dx,dy=z[0]-a[0],z[1]-a[1];length=math.hypot(dx,dy);steps=math.ceil(length/.05)
 for i in range(steps+1):
  for off in [0,-.175,.175,-.4,.4,-.6,.6]:
   x=a[0]+dx*i/steps-dy/length*off;y=a[1]+dy*i/steps+dx/length*off
   if any(math.hypot(x-xy(v.GetPosition())[0],y-xy(v.GetPosition())[1])<.65 for v in vs):continue
   count+=1
   if not zs[p.In2_Cu].Contains(p.VECTOR2I(p.FromMM(x),p.FromMM(y))):missing.append([x,y])
gv=[v for v in b.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname()=='/GND'];returns=[]
for v in vs:
 near=min(gv,key=lambda q:(q.GetPosition()-v.GetPosition()).EuclideanNorm());returns.append({'signal_via':xy(v.GetPosition()),'ground_via':xy(near.GetPosition()),'distance_mm':p.ToMM((near.GetPosition()-v.GetPosition()).EuclideanNorm()),'ground_in_both_planes':all(poly.Contains(near.GetPosition()) for poly in zs.values())})
pads=[a for f in b.GetFootprints() for a in f.Pads() if a.IsOnLayer(p.F_Paste) or a.IsOnLayer(p.B_Paste)];hits=[(xy(v.GetPosition()),a.GetParentFootprint().GetReference(),a.GetNumber()) for v in vs for a in pads if a.HitTest(v.GetPosition(),p.FromMM(.225))];j={'reference_samples':count,'missing_reference_samples':missing,'return_stitches':returns,'signal_via_paste_margin_failures':hits,'B_track_widths_mm':sorted(set(p.ToMM(t.GetWidth()) for t in ts)),'B_length_mm':sum(p.ToMM(t.GetLength()) for t in ts),'signal_via_count':len(vs),'all_through':all(v.GetViaType()==p.VIATYPE_THROUGH for v in vs),'via_diameter_drill_mm':[(p.ToMM(v.GetWidth(p.F_Cu)),p.ToMM(v.GetDrillValue())) for v in vs]};Path('/tmp/r5-f1531ed6/crossover-final.json').write_text(json.dumps(j,indent=2));print(json.dumps(j),flush=True);os._exit(0)
