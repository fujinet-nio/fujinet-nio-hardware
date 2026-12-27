import pcbnew as p,os,math,json
from pathlib import Path
r=Path('repos/fujinet-nio-hardware/amiga/integrated-a500-r5/review');b=p.LoadBoard(str(r/'routing-2c269d3b/candidate/integrated-a500-r5.kicad_pcb'));n=p.LoadBoard(str(r/'routing-f1531ed6/candidate/integrated-a500-r5.kicad_pcb'));polys=[next(z for z in q.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='/GND' and z.GetLayer()==p.In1_Cu).GetFilledPolysList(p.In1_Cu) for q in [b,n]];nets={'/RP_DP','/RP_DN','/RP2350B and support/RP_USB_DP','/RP2350B and support/RP_USB_DN'};miss=[];samples=0;alreadyabsent=0
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA) or t.GetNetname() not in nets or t.GetLayer()!=p.F_Cu:continue
 a,z=t.GetStart(),t.GetEnd();dx,dy=p.ToMM(z.x-a.x),p.ToMM(z.y-a.y);le=math.hypot(dx,dy)
 if le<.001:continue
 for i in range(math.ceil(le/.1)+1):
  f=i/math.ceil(le/.1)
  for off in [0,-p.ToMM(t.GetWidth())/2-.15,p.ToMM(t.GetWidth())/2+.15]:
   x=p.ToMM(a.x)+dx*f-dy/le*off;y=p.ToMM(a.y)+dy*f+dx/le*off;v=p.VECTOR2I(p.FromMM(x),p.FromMM(y));samples+=1
   if not polys[0].Contains(v):alreadyabsent+=1;continue
   if not polys[1].Contains(v):miss.append([str(t.GetNetname()),round(x,4),round(y,4)])
j={'samples':samples,'already_absent_in_baseline':alreadyabsent,'new_reference_gaps':miss};(r/'routing-f1531ed6/evidence/rp-reference-comparison.json').write_text(json.dumps(j,indent=2));print(json.dumps(j),flush=True);os._exit(0)
