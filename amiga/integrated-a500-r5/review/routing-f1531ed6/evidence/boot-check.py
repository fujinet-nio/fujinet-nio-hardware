import pcbnew as p,json,math,os
from pathlib import Path
r=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review');out={}
for key,folder in [('baseline','routing-2c269d3b'),('candidate','routing-f1531ed6')]:
 b=p.LoadBoard(str(r/folder/'candidate/integrated-a500-r5.kicad_pcb'));ts=[t for t in b.GetTracks() if t.GetNetname()=='/RP_BOOT_N' and not isinstance(t,p.PCB_VIA)];poly=next(z for z in b.Zones() if not z.GetIsRuleArea() and z.GetLayer()==p.In1_Cu).GetFilledPolysList(p.In1_Cu);missing=[];samples=0
 for t in ts:
  if t.GetLayer()!=p.F_Cu:continue
  a,z=t.GetStart(),t.GetEnd();steps=max(1,math.ceil(p.ToMM(t.GetLength())/.1))
  for i in range(steps+1):
   pos=p.VECTOR2I(int(a.x+(z.x-a.x)*i/steps),int(a.y+(z.y-a.y)*i/steps));samples+=1
   if not poly.Contains(pos):missing.append([round(p.ToMM(pos.x),4),round(p.ToMM(pos.y),4)])
 out[key]={'length_mm':sum(p.ToMM(t.GetLength()) for t in ts),'layers':sorted(set(b.GetLayerName(t.GetLayer()) for t in ts)),'centerline_reference_samples':samples,'missing_reference':missing}
(r/'routing-f1531ed6/evidence/boot-reference.json').write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True);os._exit(0)
