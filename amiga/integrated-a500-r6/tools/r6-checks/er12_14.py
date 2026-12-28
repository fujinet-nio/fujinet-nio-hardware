"""ER12-14 read-only measurements. Graph helpers from ER09-11."""
import pcbnew as k,sys,math,json,heapq,hashlib
from pathlib import Path
from collections import defaultdict
src=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=True)
sha=hashlib.sha256(src.read_bytes()).hexdigest()
if sha not in ('dcac52dfe420949615c8411a18c4c8924783ded0cb413c402b62426732fa8b02','2d16ede3510ce5d3a05a93968bd5e60c8a30a75b15b7a109762d2be95895ec9c','305bc7a9220dcd49aafd53d6a1469803f687b2aa0be65231a5cd480f1048caeb'):raise ValueError('Expected saved ER07, ER10 or ER11 PCB')
b=k.LoadBoard(str(src))
def net(t):return t.GetNetname().split('/')[-1]
def xyz(p,l=0):return (*p,l)
def mm(p):return [round(x/1e6,6) for x in p[:2]]+[p[2]]
pads={f.GetReference()+'.'+p.GetNumber():p for f in b.GetFootprints() for p in f.Pads()}
def pos(n):return xyz(pads[n].GetPosition())
items=defaultdict(list)
vias=defaultdict(set)
graph=defaultdict(lambda:defaultdict(list))
planes=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l) and z.HasFilledPolysForLayer(l)] for l in (k.In1_Cu,k.In2_Cu)]
if not all(planes):raise ValueError('Missing planes')
def hit(x,y,l):return any(z.HitTestFilledArea([k.In1_Cu,k.In2_Cu][l],k.VECTOR2I(round(x),round(y))) for z in planes[l])
def link(n,p,q,w):
    graph[n][p].append((q,w))
    graph[n][q].append((p,w))
for t in b.GetTracks():
    n=net(t)
    if isinstance(t,k.PCB_VIA):
        p=xyz(t.GetPosition())
        vias[n].add(p)
        link(n,p,(*p[:2],1),0)
    else:
        l=int(t.GetLayer()==k.B_Cu)
        p,q=xyz(t.GetStart(),l),xyz(t.GetEnd(),l)
        items[n].append((p,q,t.GetWidth()))
# Segment endpoints and collinear tee points. No fabricated shortcuts through planes.
for n,rows in items.items():
    pts={p for a,c,w in rows for p in (a,c)}|set(graph[n])
    for p,q,w in rows:
        mid=[a for a in pts if a[2]==p[2] and a not in (p,q) and min(p[0],q[0])<=a[0]<=max(p[0],q[0]) and min(p[1],q[1])<=a[1]<=max(p[1],q[1]) and (a[0]-p[0])*(q[1]-p[1])==(a[1]-p[1])*(q[0]-p[0])]
        walk=[p]+sorted(mid,key=lambda a:math.dist(a,p))+[q]
        for a,c in zip(walk,walk[1:]):link(n,a,c,w)
# The 0.9 mm wide 5V_MAIN trunk terminates between two touching PVIN fingers.
# Use the centreline across their copper overlap as a local path estimate.
for y in [93250000,93750000]:
    link("5V_MAIN",(28820000,93525000,0),(28820000,y,0),900000)
def length(p,q):return math.dist(p[:2],q[:2])/1e6
def path(s,e):
    n=net(pads[s])
    if e and net(pads[e])!=n:raise ValueError((s,e))
    start=pos(s)
    ends={pos(e)} if e else vias[n]
    todo=[(0,start,[])]
    seen=set()
    while todo:
        m,p,walk=heapq.heappop(todo)
        if p in ends:return describe(n,walk)
        if p in seen:continue
        seen.add(p)
        for q,w in graph[n][p]:
            if q not in seen:heapq.heappush(todo,(m+length(p,q),q,walk+[(p,q,w)]))
    return {'unresolved':True,'straight_mm':round(length(start,pos(e)),3) if e else None}
def describe(n,rows):
    total=0
    holes=[]
    widths=set()
    gap=[0.,0.,0.]
    far=0
    worst=run=0
    seg=[]
    for p,q,w in rows:
        if not w:
            holes.append([*mm(p)[:2],round(min(length(p,v) for v in vias['GND']),4)])
            run=0
            continue
        d=length(p,q)
        total+=d
        widths.add(w/1e6)
        seg.append([mm(p),mm(q),w/1e6])
        steps=math.ceil(d/.025)
        for i in range(steps):
            x,y=[a+(c-a)*(i+.5)/steps for a,c in zip(p[:2],q[:2])]
            for j,off in enumerate([0,-w/2,w/2]):
                if j and not n.endswith(('_DP','_DM')):continue
                if not hit(x-off*(q[1]-p[1])/(d*1e6),y+off*(q[0]-p[0])/(d*1e6),p[2]):
                    gap[j]+=d/steps
                    if j==0:
                        run+=d/steps
                        worst=max(worst,run)
                        if all(math.hypot(x-v[0],y-v[1])>800000 for v in vias[n]):far+=d/steps
                elif j==0:run=0
    return dict(net=n,mm=round(total,4),vias=len(holes),via_xy_nearest_gnd_mm=holes,widths=sorted(widths),outside_mm=round(gap[0],4),far_mm=round(far,4),longest_mm=round(worst,4),edges_mm=[round(v,4) for v in gap[1:]] if n.endswith(('_DP','_DM')) else None,segments=seg)
def paths(pairs):return {s+'-'+(e or 'GNDvia'):path(s,e) for s,e in pairs}
def pins(refs):
    return {f.GetReference():[f.GetValue(),[[p.GetNumber(),net(p)] for p in f.Pads() if p.GetNumber()]] for f in b.GetFootprints() if f.GetReference() in refs.split()}
def save(name,**data):
    (dest/(name+'.json')).write_text(json.dumps(dict(sha256=sha,**data),indent=2)+'\n')
assert sha.startswith("dcac52dfe4209496") and b.GetCopperLayerCount()==4
def pin(s): return net(pads[s])
assert all(pin('U%d.1'%i)=='GUARD_OK_RAW' for i in (60,90,91))
assert all(pin('U%d.19'%i)=='BUS_DISABLE' for i in range(44,48))
for i in range(16):
    a,c=2+i%8,18-i%8
    tx,rx=44+i//8,46+i//8
    assert pin(f'U{tx}.{a}')==pin(f'U{rx}.{c}')==f'Z_D{i}'
    assert pin(f'U{tx}.{c}')==pin(f'U{rx}.{a}')==f'AMIGA_D{i}'
pairs=[('U30.17','J30.7'),('U30.18','J30.2'),('U30.19','J30.3'),('U30.20','R36.1'),('R36.2','J30.5'),('U30.36','J31.3'),('U30.37','J31.2')]
save('esp',routes=paths(pairs),parts=pins('U30 J30 J31 J20 R32 R33 R34 R35 R36 R37 R41 R11 C10 R12'))
save('host',parts=pins(' '.join(['J40','J60','R63','R64','R116']+['U'+str(i) for i in range(40,101)])),routes=paths([('J40.74','U42.9'),('U42.11','U64.1'),('U64.2','U66.10'),('U66.8','U71.9'),('U71.8','U93.2'),('U93.7','U94.1'),('U94.6','J40.18'),('U94.3','J40.19')]))
rows={}
for n,tracks in sorted(items.items()):
    gaps=[]
    total=outside=far=0
    for p,q,w in tracks:
        d=length(p,q)
        total+=d
        steps=math.ceil(d/.05)
        for i in range(steps):
            x,y=[a+(c-a)*(i+.5)/steps for a,c in zip(p[:2],q[:2])]
            if not hit(x,y,p[2]):
                outside+=d/steps
                if all(math.hypot(x-v[0],y-v[1])>800000 for v in vias[n]):
                    far+=d/steps
                    gaps.append([round(x/1e6,3),round(y/1e6,3),p[2]])
    rows[n]=dict(mm=round(total,3),outside=round(outside,3),far=round(far,3),samples=gaps,vias=len(vias[n]),farthest_ground_via=round(max((min(length(p,v) for v in vias['GND']) for p in vias[n]),default=0),3))
save('screen',nets=rows)
