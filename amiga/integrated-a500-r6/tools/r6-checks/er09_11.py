"""Read-only ER 09–11 extraction, KiCad 10.0.8. Inputs saved ER07, ER10 or ER11 board, output directory."""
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
def save(name,data):
    (dest/(name+'.json')).write_text(json.dumps(dict(sha256=sha,**data),indent=2)+'\n')
qspi=paths([('U20.'+str(a),'U21.'+str(c)) for a,c in [(71,6),(72,5),(74,2),(73,3),(70,7),(75,1)]]+[('U21.1','R13.1'),('U21.1','R20.2'),('U21.8','C20.1'),('U21.8','C87.1'),('U21.4',None),('C20.2',None),('C87.2',None)])
save('flash',dict(paths=qspi,parts=pins('U20 U21 C20 C87 R20 R13 R10 SW1 SW2 Q2 Q3 Q5 J20')))
power=paths([(s,None) for s in ['U96.2','U95.2','U8.1','U6.2','C4.2','U60.2','U90.2','U91.2']]+[tuple(t.split('-')) for t in 'J1.A4-U8.4 U8.5-U9.1 U9.6-U4.1 U9.6-U6.1 U4.6-U5.11 C7.1-U5.11 C124.1-U5.10 U5.2-L1.1 L1.2-C8.1 L1.2-U5.14 U5.5-R7.2 L1.2-R7.1 L1.2-C117.1 J40.5-U95.1 U95.6-D4.2 D4.1-U96.1 U96.5-C112.1 U96.5-C113.1 U6.5-C5.1'.split()]+[(s+'.2',None) for s in 'C7 C8 C124 C110 C111 C112 C113 C117 C5'.split()])
caps={}
for f in b.GetFootprints():
    r=f.GetReference()
    if r.startswith('C') and r+'.1' in pads and net(pads[r+'.1']) in ('3V3','3V3_BUS','3V3_AON') and net(pads[r+'.2'])=='GND':
        v=f.GetValue().split()[0]
        caps[r]=[net(pads[r+'.1']),float(v[:-1])*{'u':1,'n':.001}[v[-1]]]
totals={n:round(sum(c for rail,c in caps.values() if rail==n),4) for n in ('3V3','3V3_BUS','3V3_AON')}
save('power',dict(paths=power,caps_uF=caps,total_uF=totals,parts=pins('U3 U4 U5 U6 U7 U8 U9 U95 U96 D4 C6 C7 C8 C9 C101 L1 R4 R5 R6 R7 R8 R14 R100 R101 R102 R103 R104 R105 R110')))
usb=paths([tuple(t.split('-')) for t in 'J1.A6-U1.3 J1.A7-U1.7 J1.A6-U2.3 J1.A7-U2.7 J1.B6-U1.3 J1.B7-U1.7 J1.B6-U2.3 J1.B7-U2.7 U1.2-U2.2 U1.8-U2.8 U1.4-R22.2 U1.6-R23.2 R22.1-U20.67 R23.1-U20.66 U2.4-R30.2 U2.6-R31.2 R30.1-U30.14 R31.1-U30.13 J1.A6-D2.1 J1.A7-D2.3 J1.A5-D3.1 J1.B5-D3.2'.split()]+[(s,None) for s in 'D2.2 D3.3 U1.5 U2.5'.split()])
save('usb',dict(paths=usb,clamp=path('D2.5','C4.1'),parts=pins('J1 J2 U1 U2 U3 U30 D2 D3 R1 R2 R3 R22 R23 R30 R31 Q1 Q2 Q3 Q4')))
