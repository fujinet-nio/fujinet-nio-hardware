"""One-shot R6 milestone-1 placement from clean c6c43fbf. Do not rerun on moved board."""
from pathlib import Path
import pcbnew as p,json,math,os
r=Path(__file__).resolve().parents[1];b=p.LoadBoard(str(r/'integrated-a500-r5.kicad_pcb'));fs={f.GetReference():f for f in b.GetFootprints()};plan=json.loads((r/'evidence/placement-plan.json').read_text());assert fs['U20'].GetPosition()==p.VECTOR2I(p.FromMM(42),p.FromMM(60)),'Already placed: do not initialise again'
changes=[]
for cell in plan['cells']:
 anchors=[n for n in cell['refs'] if n in plan['targets']]
 if not anchors:continue
 assert len(anchors)==1,(cell['name'],anchors)
 a=fs[anchors[0]];old=a.GetPosition();x,y,angle=plan['targets'][anchors[0]];delta=p.VECTOR2I(p.FromMM(x),p.FromMM(y))-old;rot=angle-a.GetOrientationDegrees()
 for ref in cell['refs']:
  f=fs[ref];before=[p.ToMM(f.GetPosition().x),p.ToMM(f.GetPosition().y),f.GetOrientationDegrees()];f.Rotate(old,p.EDA_ANGLE(rot,p.DEGREES_T));f.SetPosition(f.GetPosition()+delta);changes.append({'ref':ref,'before':before,'after':[p.ToMM(f.GetPosition().x),p.ToMM(f.GetPosition().y),f.GetOrientationDegrees()]})
for ref,(x,y,ang) in plan['local_overrides'].items():
 f=fs[ref];f.SetOrientationDegrees(ang);f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
for f in fs.values():
 f.SetLocked(f.GetReference()=='J40');t=f.Reference();t.SetTextSize(p.VECTOR2I(p.FromMM(1),p.FromMM(1)));t.SetTextThickness(p.FromMM(.15));t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
p.SaveBoard(str(r/'integrated-a500-r5.kicad_pcb'),b);(r/'evidence/placement-transforms.json').write_text(json.dumps(changes,indent=2));print('moved cell members',len(changes),flush=True);os._exit(0)
