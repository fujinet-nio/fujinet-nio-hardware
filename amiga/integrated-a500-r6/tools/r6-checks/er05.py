"""Read-only RP2350 regulator audit. Run with KiCad 10 Python bindings."""
from pathlib import Path
import math,json,sys,hashlib,heapq
from collections import defaultdict
import pcbnew as k

def check(ok,why):
    if not ok:raise ValueError(why)
def audit(path):
    b=k.LoadBoard(str(path))
    pads={f.GetReference()+'.'+p.GetNumber():p for f in b.GetFootprints() for p in f.Pads()}
    def pt(v,l=0):return (*v,l)
    def ref(x):return pt(pads[x].GetPosition())
    def mm(p):return [p[0]/1e6,p[1]/1e6]
    planes=[[z for z in b.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l) and z.HasFilledPolysForLayer(l)] for l in [k.In1_Cu,k.In2_Cu]]
    check(all(planes),'missing stored planes')
    def hit(p,s):return any(z.HitTestFilledArea((k.In1_Cu,k.In2_Cu)[s],k.VECTOR2I(*p[:2])) for z in planes[s])
    graph=defaultdict(lambda:defaultdict(list))
    vias={}
    def edge(n,a,c,w):
        graph[n][a].append((c,w))
        graph[n][c].append((a,w))
    for t in b.GetTracks():
        n=t.GetNetname()
        if isinstance(t,k.PCB_VIA):
            a=pt(t.GetPosition())
            vias[a]=n
            edge(n,a,pt(t.GetPosition(),1),0)
        elif t.GetLayer() in (k.F_Cu,k.B_Cu):
            side=int(t.GetLayer()==k.B_Cu)
            a,c=[pt(v,side) for v in (t.GetStart(),t.GetEnd())]
            # Host 01 has a tee inside the pad-51 supply track.
            tee=(53650000,60200000,0)
            if n.endswith("/RP_DVDD") and a[1:]==c[1:]==tee[1:] and min(a[0],c[0])<tee[0]<max(a[0],c[0]):
                edge(n,a,tee,t.GetWidth())
                a=tee
            # Split the horizontal ground track where C23's via spur meets it.
            mid=(51790000,66025000,0)
            if n=='/GND' and a[1:]==c[1:]==mid[1:] and min(a[0],c[0])<mid[0]<max(a[0],c[0]):
                edge(n,a,mid,t.GetWidth())
                a=mid
            edge(n,a,c,t.GetWidth())
    def trace(src,dst):
        n=pads[src].GetNetname()
        start=ref(src)
        end=ref(dst) if isinstance(dst,str) else dst
        check(n==(pads[dst].GetNetname() if isinstance(dst,str) else vias[end]),src+' net')
        q=[(0,start,[])]
        seen=set()
        while q:
            length,p,walk=heapq.heappop(q)
            if p==end:break
            if p in seen:continue
            seen.add(p)
            for c,w in graph[n][p]:
                if c in seen:continue
                heapq.heappush(q,(length+math.dist(p[:2],c[:2]),c,walk+[(p,c,w)]))
        else:raise ValueError('no explicit path '+src+' to '+str(dst))
        gap=0
        widths=[]
        items=[]
        for a,c,w in walk:
            items.append([mm(a),mm(c),a[2],w/1e6])
            if not w:continue
            widths.append(w/1e6)
            d=math.dist(a[:2],c[:2])/1e6
            steps=math.ceil(d/.025)
            for i in range(steps):
                xy=tuple(round(x+(y-x)*(i+.5)/steps) for x,y in zip(a[:2],c[:2]))
                if not hit(xy,a[2]):gap+=d/steps
        return dict(net=n,mm=round(length/1e6,4),min_width_mm=min(widths),transitions=len(walk)-len(widths),
                    outside_mm=round(gap,4),geometry=items)
    pairs=[('U20.64','C24.1'),('U20.62','C24.2'),('U20.62','C25.2'),('U20.63','L20.1'),('L20.2','C25.1'),
           ('U20.65','C25.1'),('U20.61','C23.1'),('R24.2','C23.1')]+[('L20.2','U20.'+i) for i in ('10','32','51')]
    paths={a+'-'+c:trace(a,c) for a,c in pairs}
    ground={}
    for name,x,y in [('C24.2',53.88,66.06),('C25.2',53.88,67),('C23.2',51.79,66.31),('U20.62',53.75,64.35)]:
        p=(round(x*1e6),round(y*1e6),0)
        ground[name]=dict(via=mm(p),plane_hits=[hit(p,i) for i in (0,1)],path=trace(name,p))
    fps={s:b.FindFootprintByReference(s) for s in ('U20','C23','R24','C24','C25','L20')}
    markers={o.GetLayerName():mm(tuple(o.GetCenter())) for o in fps['L20'].GraphicalItems()
             if o.GetClass()=='PCB_SHAPE' and o.GetShape()==k.SHAPE_T_CIRCLE}
    check(len(markers)==2 and all(p[0]>55 for p in markers.values()),'L20 markers')
    check(pads['L20.2'].GetNetname().endswith('/RP_DVDD') and pads['L20.1'].GetNetname().endswith('/RP_LX'),'L20 nets')
    # Project the 2.00 x 1.60 mm fabrication outline onto the rear layer.
    rects=[o.GetBoundingBox() for o in fps['L20'].GraphicalItems() if o.GetClass()=='PCB_SHAPE' and o.GetLayer()==k.F_Fab and o.GetShape()==k.SHAPE_T_RECT]
    rect=max(rects,key=lambda z:z.GetWidth())
    check(abs(rect.GetWidth()-2000000)<25000 and abs(rect.GetHeight()-1600000)<25000 and mm(tuple(rect.GetCenter()))==[55,68.65],'check L20 outline')
    under={}
    for t in b.GetTracks():
        if isinstance(t,k.PCB_VIA) or t.GetLayer()!=k.B_Cu:continue
        a,c=tuple(t.GetStart()),tuple(t.GetEnd())
        if min(a[0],c[0])>56000000 or max(a[0],c[0])<54000000 or min(a[1],c[1])>69450000 or max(a[1],c[1])<67850000:continue
        d=math.dist(a,c)/1e6
        steps=math.ceil(d/.005)
        for i in range(steps):
            xy=tuple(round(x+(y-x)*(i+.5)/steps) for x,y in zip(a,c))
            if not (54000000<=xy[0]<=56000000 and 67850000<=xy[1]<=69450000):continue
            u=under.setdefault(t.GetNetname(),dict(mm=0,missing_In1_mm=0,missing_In2_mm=0,both_missing_mm=0))
            hits=[hit(xy,s) for s in (0,1)]
            u['mm']+=d/steps
            for s in range(2):
                if not hits[s]:u['missing_In%d_mm'%(s+1)]+=d/steps
            if not any(hits):u['both_missing_mm']+=d/steps
    for item in under.values():
        for key in item:item[key]=round(item[key],4)
    return dict(under_L20=under,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),paths=paths,ground=ground,markers=markers,
                parts={n:[f.GetValue(),mm(tuple(f.GetPosition())),f.GetOrientationDegrees(),f.GetFPIDAsString()] for n,f in fps.items()})
if __name__=='__main__':
    reports=[audit(Path(p)) for p in sys.argv[1:]]
    last=reports[-1]
    last['comparisons']=[dict(sha256=r['sha256'],under_L20=r['under_L20'],prior_paths={n:v['mm'] for n,v in r['paths'].items() if v!=last['paths'][n]},prior_ground={n:v for n,v in r['ground'].items() if v!=last['ground'][n]},differences={k:[n for n,v in last[k].items() if r[k].get(n)!=v] for k in ('paths','ground','parts','markers')}) for r in reports[:-1]]
    print(json.dumps(last,indent=2))
