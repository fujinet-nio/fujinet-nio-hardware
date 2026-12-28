"""Run after all native reports have been produced. KiCad 10.0.8 Python."""
import sys,json,hashlib,math,collections,csv,pcbnew as k
from pathlib import Path
base,out=map(Path,sys.argv[1:])
read=lambda p:json.loads(p.read_text())
def pt(v):return tuple(round(i/1e6,6) for i in v)
def pcb(p):return next(p.glob('*.kicad_pcb'))
def load(p):return k.LoadBoard(str(pcb(p)))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def poly(p):
 ps=p.GetEffectivePolygon(k.F_Cu)
 c=ps.Outline(0)
 return [pt(c.CPoint(i)) for i in range(c.PointCount())]
def dst(a,b,p):
 x,y=p;u,v=a;dx=b[0]-u;dy=b[1]-v
 t=max(0,min(1,((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy))) if dx or dy else 0
 return math.hypot(x-u-t*dx,y-v-t*dy)
def padrow(p):
 return (p.GetNumber(),pt(p.GetPosition()),pt(p.GetDrillSize()),p.GetNetname(),p.GetLayerSet().FmtHex(),pt(p.GetSize()),p.GetShape(),p.GetOrientationDegrees(),p.GetChamferPositions())
def state(b):
 return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.IsLocked(),sorted(map(padrow,f.Pads()))) for f in b.GetFootprints()}
src=load(base/'candidate')
initial=state(src)
summary={}
for sub,tag in [('candidate',''),('j1-trial','j1-')]:
 d=out/sub
 b=load(d)
 cur=state(b)
 assert set(cur)==set(initial)
 for ref,row in cur.items():
  if tag and ref=='J1':
   assert row[:4]==initial[ref][:4]
   diff=[]
   for a,c in zip(row[4],initial[ref][4],strict=True):
    if a!=c:
     assert a[:5]==c[:5] and a[5]==(.6,1.15) and c[5]==(.6,1.15)
     diff.append(a[0])
   assert sorted(diff)==['A1','A12','B1','B12']
  else:assert row==initial[ref],ref
 for ext in ['*.kicad_dru','*.kicad_pro']:
  assert digest(next(d.glob(ext)))==digest(next((base/'candidate').glob(ext)))
 def tracks(path):
  import re
  return sorted(re.findall(r'\n\t\((?:segment|arc|via|group|zone)\n.*?\n\t\)',pcb(path).read_text(),re.S))
 assert tracks(d)==tracks(base/'candidate') and len(tracks(d))>920
 drc=read(out/(tag+'drc.json'))
 assert not drc['unconnected_items'] and not drc['schematic_parity']
 assert drc['violations']==([] if tag else [v for v in read(base/'drc.json')['violations'] if v['type']=='hole_clearance'])
 assert read(out/(tag+'erc.json'))['sheets']==read(base/'erc.json')['sheets']
 fp=b.FindFootprintByReference
 j=fp('J1')
 holes=[pt(p.GetPosition()) for p in j.Pads() if not p.GetNumber()]
 lands={p.GetNumber():poly(p) for p in j.Pads() if p.GetNumber() in ['A1','A12','B1','B12']}
 assert lands['A1']==lands['B12'] and lands['A12']==lands['B1']
 gaps={n:round(min(dst(a,c,h) for a,c in zip(l,l[1:]+l[:1]) for h in holes)-.325,6) for n,l in lands.items()}
 if tag:assert min(gaps.values())>.25
 summary[sub]=dict(sha256=digest(pcb(d)),holes=holes,lands=lands,polygon_gap_mm=gaps,DRC=len(drc['violations']),footprints=len(cur))
f=fp('J40')
rows=[]
for p in sorted(f.Pads(),key=lambda p:int(p.GetNumber())):
 i=int(p.GetNumber());x,y=pt(p.GetPosition())
 assert p.IsOnLayer(k.F_Cu if i%2 else k.B_Cu) and not p.IsOnLayer(k.B_Cu if i%2 else k.F_Cu)
 assert not any(p.IsOnLayer(l) for l in [k.F_Paste,k.B_Paste])
 assert x==99.666 and abs(y-8.66-(i-1)//2*2.54)<1e-5 and pt(p.GetSize())==(9.5,1.65)
 rows.append([i,'F' if i%2 else 'B',x,y,p.GetNetname()])
assert len(rows)==86
with (out/'J40.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['pin','copper','x_mm','y_mm','net']);w.writerows(rows)
for ref in ['R37','R64']:
 ps=list(fp(ref).Pads())
 assert len(ps)==8 and all(pt(p.GetSize())==(.9,.4) for p in ps)
 xs,ys=[sorted(set(v)) for v in zip(*(pt(p.GetPosition()) for p in ps))]
 assert len(ys)==4 and all(abs(c-a-.8)<1e-6 for a,c in zip(ys,ys[1:])) and abs(max(xs)-min(xs)-1.7)<1e-6
mount={}
for h in ['H1','H2','H3','H4']:
 x,y=pt(fp(h).GetPosition())
 def closest(p):
  bb=p.GetBoundingBox();u,v=pt(bb.GetOrigin());a,c=pt(bb.GetEnd())
  return math.hypot(max(u-x,x-a,0),max(v-y,y-c,0))
 mount[h]=min((round(closest(p),3),f.GetReference()) for f in b.GetFootprints() if f.GetReference()!=h for p in f.Pads())
refs=[]
with (out/'assembly-index.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['ref','value','X_mm','Y_mm','deg','ref_layer','footprint'])
 for r in sorted(cur):
  a=fp(r);field=a.Reference()
  if field.GetLayer()==k.F_SilkS:
   bb=field.GetBoundingBox();x,y=pt(bb.GetOrigin());u,v=pt(bb.GetEnd())
   assert x>=-5.8 and y>=3.7 and u<=104.8 and v<=120.3,r
  else:refs.append(r)
  w.writerow([r,cur[r][2],*cur[r][0],cur[r][1],field.GetLayerName(),a.GetFPIDAsString()])
via=collections.Counter((round(t.GetWidth(k.F_Cu)/1e6,4),round(t.GetDrillValue()/1e6,4)) for t in b.GetTracks() if isinstance(t,k.PCB_VIA))
summary.update(vias=[[a,c,q] for (a,c),q in sorted(via.items())],fab_only=refs,mount_nearest_pad_box=mount)
(out/'mechanical.json').write_text(json.dumps(summary,indent=2)+'\n')
for k1,v in summary.items():print(k1,v.get('polygon_gap_mm') if k1 in ['candidate','j1-trial'] else v)
# Drill-screen only. U30 and other footprint-owned thermal holes are separate.
from collections import Counter
pasted=[];thermal=Counter();holes=[]
for f in b.GetFootprints():
 for p in f.Pads():
  r=f.GetReference()
  if p.GetDrillSize().x:
   holes.append([r,p.GetNumber(),pt(p.GetPosition()),pt(p.GetDrillSize())])
   if r.startswith('U'):thermal[r]+=1
  if p.IsOnLayer(k.F_Paste) or p.IsOnLayer(k.B_Paste):
   bb=p.GetBoundingBox();pasted.append((r,p,pt(bb.GetOrigin()),pt(bb.GetEnd())))
near=[]
for t in b.GetTracks():
 if not isinstance(t,k.PCB_VIA):continue
 x,y=pt(t.GetPosition())
 for r,p,(a,c),(u,v) in pasted:
  if math.hypot(max(a-x,x-u,0),max(c-y,y-v,0))<=t.GetDrillValue()/2e6:
   if p.HitTest(t.GetPosition(),int(t.GetDrillValue()/2)):near.append([r,p.GetNumber(),x,y])
print('paste screen',len(near),near[:3],thermal)
(out/'fit.json').write_text(json.dumps(dict(holes=holes,thermal=thermal,via_paste_flags=near),indent=2)+'\n')
