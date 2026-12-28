"""Python with KiCad 10 pcbnew. Write a fresh presentation-only copy."""
import sys,pcbnew as k,hashlib,shutil,json,re,math,collections
from pathlib import Path
src,out=map(Path,sys.argv[1:3])
pcb=lambda d:next(d.glob('*.kicad_pcb'))
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(pcb(src))=='245d558709208b7e96407a1765dd32742e9195cd01890744fa4ccf4d8031ffdd'
d=out/'candidate'
shutil.copytree(src,d,ignore=shutil.ignore_patterns('*.kicad_prl','~*','*.lck','*-backups','*.bak','fp-info-cache'))
b=k.LoadBoard(str(pcb(src)))
def pt(p):return tuple(round(x/1e6,6) for x in p)
def box(a):
 q=a.GetBoundingBox()
 return (*pt(q.GetOrigin()),*pt(q.GetEnd()))
def grow(a,w):return a[0]-w,a[1]-w,a[2]+w,a[3]+w
def touch(a,c):return a[0]<c[2] and a[1]<c[3] and a[2]>c[0] and a[3]>c[1]
def cells(a):
 for x in range(math.floor(a[0]/4),math.floor(a[2]/4)+1):
  for y in range(math.floor(a[1]/4),math.floor(a[3]/4)+1):yield x,y
grid=collections.defaultdict(list)
def add(a):
 for t in cells(a):grid[t].append(a)
def clear(a):
 return a[0]>=-5.65 and a[1]>=3.85 and a[2]<=104.65 and a[3]<=120.15 and not any(touch(a,c) for t in cells(a) for c in grid[t])
fs={f.GetReference():f for f in b.GetFootprints()}
fp=fs['U30']
lib=Path(sys.argv[3])
g=k.FootprintLoad(str(lib.parent),lib.stem)
g.SetOrientation(fp.GetOrientation());g.SetPosition(fp.GetPosition())
def pads(f):
 return sorted((p.GetNumber(),pt(p.GetPosition()),pt(p.GetSize()),pt(p.GetDrillSize()),p.GetLayerSet().FmtHex(),p.GetShape(),p.GetOrientationDegrees()) for p in f.Pads())
assert pads(fp)==pads(g)
def lines(o):return set((i.GetLayerName(),pt(i.GetStart()),pt(i.GetEnd())) for i in o.GraphicalItems() if i.GetClass()=='PCB_SHAPE')
diff=sorted(lines(fp)-lines(g))
assert len(diff)==3
name='ESP32-S3-WROOM-1_R6'
m=lib.read_text().replace('(footprint "ESP32-S3-WROOM-1"',f'(footprint "{name}"')
for x in ['-9.2','9.2']:
 m=m.replace(f'(start {x} -12.9)\n\t\t(end {x} -6.7)',f'(start {x} -6.75)\n\t\t(end {x} -6.7)')
i=m.index('(start -9.2 -12.9)\n\t\t(end 9.2 -12.9)')
m=m[:i]+m[i:].replace('(layer "F.SilkS")','(layer "F.Fab")',1)
(d/'candidate.pretty'/(name+'.kicad_mod')).write_text(m)
sch=d/'esp.kicad_sch'
s=sch.read_text()
i=s.rindex('(property "Footprint" "RF_Module:ESP32-S3-WROOM-1"')
sch.write_text(s[:i]+s[i:].replace('RF_Module:ESP32-S3-WROOM-1','candidate:'+name,1))
s=pcb(d).read_text().replace('(footprint "RF_Module:ESP32-S3-WROOM-1"','(footprint "candidate:'+name+'"',1)
violations=json.loads((src.parent/'drc.json').read_text())['violations']
move={i['description'].split()[-1] for v in violations if 'silk' in v['type'] for i in v['items'] if i['description'].startswith('Reference field of ')}
move.update(["H1","H2","C91","C127"])
for f in fs.values():
 for p in f.Pads():
  if p.IsOnLayer(k.F_Mask):add(grow(box(p),.14))
 for a in f.GraphicalItems():
  if a.GetLayer()==k.F_SilkS:add(grow(box(a),.08))
  if a.GetLayer()==k.F_Fab and a.GetClass()=='PCB_SHAPE':add(box(a))
 if f.GetReference().startswith('H'):add(grow(box(next(iter(f.Pads()))),1.65))
 if f.GetReference() not in move:add(grow(box(f.Reference()),.06))
for a in b.GetDrawings():
 if a.GetLayer()==k.F_SilkS:add(grow(box(a),.08))
log={}
for ref in sorted(move,key=lambda r:(-len(r),r)):
 f=fs[ref];r=f.Reference()
 x,y=pt(f.GetPosition());u,v=pt(r.GetPosition())
 choices=[]
 for size in [1,.9,.8]:
  bb=r.GetBoundingBox();w,h=pt(bb.GetSize())
  if abs(r.GetDrawRotation().AsDegrees())%180==90:w,h=h,w
  w=w*size/2;h=h*size/2
  for angle in [0,90]:
   a,c=(h,w) if angle else (w,h)
   for ii in range(-24,25):
    for jj in range(-24,25):
     xx,yy=x+ii*.2,y+jj*.2
     score=math.hypot(xx-x,yy-y)+.45*math.hypot(xx-u,yy-v)+(1-size)*5+angle/300
     if choices and score>=choices[0][0]:continue
     rect=(xx-a,yy-c,xx+a,yy+c)
     if clear(rect):choices=[(score,xx,yy,size,angle,rect)]
 if choices:
  _,xx,yy,size,angle,rect=choices[0]
  if math.hypot(xx-u,yy-v)>5 or (ref[0] in 'RC' and math.hypot(xx-x,yy-y)>3.5):choices=[]
 i=s.index('(property "Reference" "'+ref+'"')
 j=s.index('(property "Value"',i)
 block=s[i:j]
 if choices:
  add(grow(rect,.06))
  theta=math.radians(f.GetOrientationDegrees())
  dx,dy=xx-x,yy-y
  X=round(dx*math.cos(theta)-dy*math.sin(theta),5)
  Y=round(dx*math.sin(theta)+dy*math.cos(theta),5)
  block=re.sub(r'\(at [^()]+\)',f'(at {X} {Y} {angle})',block,count=1)
  block=block.replace('(size 1 1)',f'(size {size} {size})').replace('(thickness 0.15)',f'(thickness {round(.15*size,3)})')
  log[ref]=[u,v,round(xx,6),round(yy,6),size,angle]
 else:
  block=block.replace('(layer "F.SilkS")','(layer "F.Fab")')
  log[ref]=[u,v,'F.Fab']
 s=s[:i]+block+s[j:]
pcb(d).write_text(s)
def stripped(s):
 s=s.replace('candidate:'+name,'RF_Module:ESP32-S3-WROOM-1')
 return re.sub(r'\(property "Reference" "[^"]+"\n.*?(?=\(property "Value")','',s,flags=re.S)
assert stripped(s)==stripped(pcb(src).read_text())
new=k.LoadBoard(str(pcb(d)))
for f in new.GetFootprints():
 key=f.GetReference()
 assert pads(f)==pads(fs[key])
 if key in log and len(log[key])==6:assert list(pt(f.Reference().GetPosition()))==log[key][2:4],key
data=dict(source=digest(pcb(src)),result=digest(pcb(d)),module=digest(lib),changed_lines=diff,refs=log)
(out/'changes.json').write_text(json.dumps(data,indent=2)+'\n')
print(len(log),[r for r,v in log.items() if len(v)==3])
