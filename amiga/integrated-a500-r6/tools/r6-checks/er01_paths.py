"""Measure the strobe trees from the actual board, in mm, excluding via barrels."""
from collections import defaultdict
import sys,json,math
import pcbnew as k
from r6 import require

def paths(board,net,planes):
    graph=defaultdict(list)
    def edge(a,b):
        graph[a].append(b)
        graph[b].append(a)
    def pt(t,l):return (*t,l)
    for t in board.GetTracks():
        if t.GetNetname()!=net:continue
        if isinstance(t,k.PCB_VIA):
            edge(pt(t.GetStart(),0),pt(t.GetStart(),1))
            continue
        l=int(t.GetLayer()==k.B_Cu)
        a,b=pt(t.GetStart(),l),pt(t.GetEnd(),l)
        # LDS has a T junction within an unsplit rear segment.
        if l and a[1]==b[1]==89050000 and min(a[0],b[0])<71750000<max(a[0],b[0]):
            c=(71750000,89050000,l)
            edge(a,c)
            edge(c,b)
        else:edge(a,b)
    # Host 10 ends 12.5 um off the UDS junction centre, within its annulus.
    off=(76600000,88150000,0)
    if off in graph:edge(off,(76612500,88150000,0))
    pads={p.GetParentFootprint().GetReference()+'.'+p.GetNumber():pt(p.GetPosition(),0)
          for p in board.GetPads() if p.GetNetname()==net}
    start,rp,logic=('U43.18','U20.49','U64.9') if net=='/Z_UDS_N' else ('U43.17','U20.52','U64.5')
    require(set(pads)=={start,rp,logic},net+' endpoints')
    todo=[pads[start]]
    walks={todo[0]:todo[:]}
    for a in todo:
        for b in graph[a]:
            if b not in walks:
                walks[b]=walks[a]+[b]
                todo.append(b)
    require(len(graph)==len(walks)==1+sum(map(len,graph.values()))//2,net+' disconnected or cyclic')
    vias=[a[:2] for a in graph if a[2]==0 and (*a[:2],1) in graph[a]]
    def measure(path):
        length=holes=gap=longest=far=run=0
        for (x,y,l),(u,v,m) in zip(path,path[1:]):
            if l!=m:
                holes+=1
                run=0
                continue
            d=math.hypot(u-x,v-y)/1e6
            length+=d
            steps=math.ceil(d/.025)
            layer=(k.In1_Cu,k.In2_Cu)[l]
            for j in range(steps):
                f=(j+.5)/steps
                p=round(x+(u-x)*f),round(y+(v-y)*f)
                if any(z.HitTestFilledArea(layer,k.VECTOR2I(*p)) for z in planes[l]):
                    run=0
                    continue
                run+=d/steps
                longest=max(longest,run)
                gap+=d/steps
                if all(math.dist(p,h)>800000 for h in vias):far+=d/steps
        return dict(mm=round(length,3),transitions=holes,outside_mm=round(gap,3),
                    longest_mm=round(longest,3),outside_beyond_0_8mm=round(far,3))
    a,b=walks[pads[rp]],walks[pads[logic]]
    i=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
    return dict(driver=start,shared=measure(a[:i]),junction_nm_layer=a[i-1],
                branches={rp:measure(a[i-1:]),logic:measure(b[i-1:])},
                full={rp:measure(a),logic:measure(b)})

def review(path):
    board=k.LoadBoard(path)
    planes=[[z for z in board.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l)
             and z.HasFilledPolysForLayer(l)] for l in (k.In1_Cu,k.In2_Cu)]
    require(all(planes),'missing ground fill')
    return {n:paths(board,n,planes) for n in ('/Z_UDS_N','/Z_LDS_N')}
if __name__=='__main__':print(json.dumps(review(sys.argv[1]),indent=2))
