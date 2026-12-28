"""Measure TX_LO_N and WAIT_SINK from the actual board, in mm, excluding via barrels."""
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
        edge(a,b)
    pads={p.GetParentFootprint().GetReference()+'.'+p.GetNumber():pt(p.GetPosition(),0)
          for p in board.GetPads() if p.GetNetname()==net}
    # Join trace endpoints to pad centres only within the named pads.
    def centre(ref,x,y):
        a=(x,y,0)
        require(a in graph and math.dist(a,pads[ref])<=30000,ref)
        edge(a,pads[ref])
    if net=='/TX_LO_N':
        start='U72.4'
        centre(start,72150000,99950000)
        centre('U44.1',60900000,24150000)
        require(set(pads)=={start,'R50.2','U44.1'},net)
    else:
        start='U71.8'
        centre(start,63850000,90950000)
        require(set(pads)=={start,'U93.2'},net)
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
    targets={}
    for ref,p in pads.items():
        if ref==start:continue
        targets[ref]=measure(walks[p])
        targets[ref]['direct_mm']=round(math.dist(p,pads[start])/1e6,3)
    return dict(start=start,paths=targets)
def review(path):
    board=k.LoadBoard(path)
    planes=[[z for z in board.Zones() if z.GetNetname()=='/GND' and z.IsOnLayer(l)
             and z.HasFilledPolysForLayer(l)] for l in (k.In1_Cu,k.In2_Cu)]
    require(all(planes),'missing ground fill')
    return {n:paths(board,n,planes) for n in ('/TX_LO_N','/WAIT_SINK')}
if __name__=='__main__':print(json.dumps(review(sys.argv[1]),indent=2))
