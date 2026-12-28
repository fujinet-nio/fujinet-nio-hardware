"""KiCad 10 read-only crystal review. Run with Host 01, ER 04 and ER 07 PCBs."""
import pcbnew as k,sys,json,math,hashlib
from pathlib import Path
from collections import defaultdict
def mm(p):return tuple(x/1e6 for x in p)
def check(v,label):
    if not v:raise ValueError(label)
def sample(t):
    a,b=t.GetStart(),t.GetEnd()
    length=math.dist(tuple(a),tuple(b))/1e6
    count=math.ceil(length/.025)
    for i in range(count):
        yield k.VECTOR2I(*(round(x+(y-x)*(i+.5)/count) for x,y in zip(a,b))),length/count
def audit(path):
    b=k.LoadBoard(str(path))
    pads={p.GetParentFootprint().GetReference()+'.'+p.GetNumber():p for p in b.GetPads()}
    def pos(s):return mm(pads[s].GetPosition())
    def net(t):return t.GetNetname().split('/')[-1]
    routes={'RP_XIN':['U20.30','Y20.1','C21.1'],'RP_XOUT':['U20.31','R21.2'],'XTAL_OUT':['R21.1','C22.1','Y20.3']}
    planes=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l) and z.HasFilledPolysForLayer(l)] for l in (k.In1_Cu,k.In2_Cu)]
    check(all(planes),'missing planes')
    def hit(p):return [any(z.HitTestFilledArea(l,p) for z in zs) for zs,l in zip(planes,(k.In1_Cu,k.In2_Cu))]
    items=list(b.GetTracks())
    out={}
    for n,refs in routes.items():
        check(sorted(refs)==sorted(s for s,p in pads.items() if net(p)==n),n)
        ts=[t for t in items if net(t)==n]
        check(all(t.GetClass()=='PCB_TRACK' and t.GetLayer()==k.F_Cu for t in ts),n)
        edges=defaultdict(list)
        gaps=[0,0,0]
        for t in ts:
            a,c=mm(t.GetStart()),mm(t.GetEnd())
            edges[a].append(c)
            edges[c].append(a)
            for p,d in sample(t):
                h=hit(p)
                for i,v in enumerate(h+[any(h)]):
                    if not v:gaps[i]+=d
        pathpts=[pos(refs[0])]
        for _ in ts:
            nxt=[v for v in edges[pathpts[-1]] if v not in pathpts]
            check(len(nxt)==1,n+' branch')
            pathpts.extend(nxt)
        check(pathpts[-1]==pos(refs[-1]),n+' endpoint')
        lengths={}
        for s,e in zip(refs,refs[1:]):
            i,j=map(pathpts.index,[pos(s),pos(e)])
            check(i<j,n+' order')
            lengths[s+' to '+e]=round(sum(math.dist(pathpts[q],pathpts[q+1]) for q in range(i,j)),5)
        out[n]=dict(pieces_mm=lengths,points=pathpts,widths=sorted({t.GetWidth()/1e6 for t in ts}),outside_In1_mm=round(gaps[0],5),outside_In2_mm=round(gaps[1],5),outside_both_mm=round(gaps[2],5))
    ground={}
    for s in ['C21.2','C22.2','Y20.2','Y20.4']:
        check(net(pads[s])=='GND',s)
        p=pos(s)
        walk=[p]
        for _ in range(5):
            found=[t for t in items if net(t)=='GND' and isinstance(t,k.PCB_VIA) and mm(t.GetPosition())==p]
            if found:break
            ends=[v for t in items if net(t)=='GND' and t.GetLayer()==k.F_Cu for pair in [(mm(t.GetStart()),mm(t.GetEnd()))] if p in pair for v in pair if v not in walk]
            check(len(ends)==1,s)
            p=ends[0]
            walk.append(p)
        check(found,s)
        ground[s]=dict(path=walk,mm=round(sum(math.dist(a,c) for a,c in zip(walk,walk[1:])),5),planes=hit(found[0].GetPosition()))
    parts={r:b.FindFootprintByReference(r).GetValue() for r in ['U20','Y20','R21','C21','C22']}
    return b,dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),parts=parts,routes=out,ground=ground),hit

def exposure(b,hit):
    box=k.BOX2I(k.VECTOR2I(51000000,44000000),k.VECTOR2I(14500000,13000000))
    tracks=list(b.GetTracks())
    names={'RP_XIN','RP_XOUT','XTAL_OUT'}
    clock=[]
    others=[]
    cross=defaultdict(lambda:[0.,0.,0.])
    for t in tracks+list(b.GetPads()):
        if not box.Intersects(t.GetBoundingBox()):continue
        n=t.GetNetname().split('/')[-1]
        via=isinstance(t,k.PCB_VIA)
        if not via and t.GetLayer()!=k.F_Cu:continue
        poly=k.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(poly,k.F_Cu,0,1000,k.ERROR_OUTSIDE)
        if n in names:clock.append((n,poly))
        elif n!='GND':others.append((n,poly))
    def verts(poly):
        line=poly.Outline(0)
        return [line.CPoint(i) for i in range(line.PointCount())]
    near={}
    for n,p in clock:
        for m,q in others:
            dist=min(min(q.Distance(v) for v in verts(p)),min(p.Distance(v) for v in verts(q)))/1e6
            if dist<=1:
                key=n+' / '+m
                near[key]=min(near.get(key,2),dist)
    for t in tracks:
        if t.GetClass()!='PCB_TRACK' or t.GetLayer()!=k.B_Cu or not box.Intersects(t.GetBoundingBox()):continue
        for p,d in sample(t):
            if any(poly.Distance(p)<=t.GetWidth()/2 for _,poly in clock):
                v=cross[t.GetNetname()]
                h=hit(p)
                v[0]+=d
                v[1]+=d*(not all(h))
                v[2]+=d*(not any(h))
    # Distance to nearest non-GND copper for the local horizontal SWCLK run.
    from collections import Counter
    sw=[]
    for t in tracks:
        if t.GetNetname().endswith('/RP_SWCLK') and mm(t.GetStart())==(57.15,45.8) and mm(t.GetEnd())==(59.59,45.8):
            poly=k.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(poly,k.F_Cu,0,1000,k.ERROR_OUTSIDE)
            for n,q in others+clock:
                if n=='RP_SWCLK':continue
                dist=min(min(q.Distance(v) for v in verts(poly)),min(poly.Distance(v) for v in verts(q)))/1e6
                if dist<.4:sw.append([n,dist])
    check(sw,'local SWCLK not found')
    grid=Counter()
    f=b.FindFootprintByReference("Y20")
    check(mm(f.GetPosition())==(58.,47.8) and f.GetOrientationDegrees()==90,"rotated Y20 body")
    for i in range(125):
        for j in range(160):
            pt=k.VECTOR2I(56760000+20000*i,46210000+20000*j)
            h=hit(pt)
            grid['both' if all(h) else 'one' if any(h) else 'neither']+=1
    return dict(local_swclk_gaps_mm=sw,body_grid=grid,front_edge_gap_mm=near,rear_projection_mm={n:dict(overlap=round(a,4),either_plane_missing=round(c,4),both_missing=round(e,4)) for n,(a,c,e) in cross.items()})
if __name__=='__main__':
    prior=[]
    for p in sys.argv[1:]:
        b,r,hit=audit(Path(p))
        prior.append(r)
    last=prior.pop()
    last['prior']=[dict(sha256=q['sha256'],differences=[key for key in ('routes','parts','ground') if q[key]!=last[key]]) for q in prior]
    last.update(exposure(b,hit))
    print(json.dumps(last,indent=2))
