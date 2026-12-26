import pcbnew as k, json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=root/'review/routing-readiness'
def xy(p):return [p.x,p.y]
def snap(path):
 b=k.LoadBoard(str(path)); fs={}
 for f in b.GetFootprints():
  fs[f.GetReference()]={'uuid':f.m_Uuid.AsString(),'position':xy(f.GetPosition()),'angle':f.GetOrientationDegrees(),'layer':f.GetLayer(),'locked':f.IsLocked(),'library':f.GetFPID().GetUniStringLibId(),'value':f.GetValue(),'path':f.GetPath().AsString(),'pads':sorted([(p.m_Uuid.AsString(),p.GetNumber(),p.GetNetname(),xy(p.GetPosition()),xy(p.GetSize()),xy(p.GetDrillSize()),p.GetOrientationDegrees(),p.GetShape(),p.GetAttribute(),p.GetLayerSet().FmtHex()) for p in f.Pads()]),'reference':{'position':xy(f.Reference().GetPosition()),'size':xy(f.Reference().GetTextSize()),'thickness':f.Reference().GetTextThickness(),'angle':f.Reference().GetTextAngle().AsDegrees(),'layer':f.Reference().GetLayer(),'visible':f.Reference().IsVisible()}}
 groups=sorted((g.m_Uuid.AsString(),g.GetName(),g.IsLocked(),sorted(i.m_Uuid.AsString() for i in g.GetItems())) for g in b.Groups())
 shapes=sorted((g.m_Uuid.AsString(),g.GetClass(),g.GetLayer(),xy(g.GetPosition()),getattr(g,'GetText',lambda:'' )()) for g in b.GetDrawings())
 return b,{'footprints':fs,'groups':groups,'graphics':shapes,'zones':[(z.m_Uuid.AsString(),z.GetIsRuleArea(),z.GetNetname(),z.GetLayerSet().FmtHex()) for z in b.Zones()]}
a,sa=snap(root/'integrated-a500-r5.kicad_pcb'); b,sb=snap(out/'candidate/integrated-a500-r5.kicad_pcb')
changed=[]
for f in b.GetFootprints():
 t=f.Reference()
 assert t.IsVisible() and t.GetLayer()==k.F_SilkS
 assert t.GetTextHeight()==k.FromMM(.8) and t.GetTextWidth()==k.FromMM(.6) and t.GetTextThickness()==k.FromMM(.15)
for r in sa['footprints']:
 if sa['footprints'][r]['reference'] != sb['footprints'][r]['reference']:changed.append(r)
 sa['footprints'][r].pop('reference');sb['footprints'][r].pop('reference')
assert sa==sb,'Unexpected non-reference change'
assert len(b.GetTracks())==0
files=[]
for p in (out/'candidate').iterdir():
 if p.is_file() and p.suffix not in ('.kicad_pcb','.kicad_prl') and (root/p.name).exists():
  assert p.read_bytes()==(root/p.name).read_bytes(),p
  files.append(p.name)
j={'baseline_sha256':hashlib.sha256((root/'integrated-a500-r5.kicad_pcb').read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256((out/'candidate/integrated-a500-r5.kicad_pcb').read_bytes()).hexdigest(),'footprints':len(b.GetFootprints()),'front_side':sum(f.GetLayer()==k.F_Cu for f in b.GetFootprints()),'groups':len(b.Groups()),'tracks_vias':len(b.GetTracks()),'airwires_uncapped':b.GetConnectivity().GetUnconnectedCount(False),'footprint_geometry_pad_nets_locks_groups_graphics_preserved':sa==sb,'reference_changes':sorted(changed),'identical_project_and_schematic_files':files}
(out/'verification.json').write_text(json.dumps(j,indent=2)+'\n')
print({key:value for key,value in j.items() if key not in ('reference_changes','identical_project_and_schematic_files')})
