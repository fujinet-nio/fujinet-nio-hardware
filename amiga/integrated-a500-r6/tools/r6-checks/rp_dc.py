"""First-order 3V3 DC screening, using KiCad 10 connectivity. No board writes."""
import sys,json,math
import pcbnew as k
import numpy as np

def model(path,via_mohm):
    b=k.LoadBoard(path)
    b.BuildConnectivity()
    c=b.GetConnectivity()
    assert not any(z.GetNetname()=='/3V3' for z in b.Zones())
    uid=lambda obj:obj.m_Uuid.AsString()
    pads={f.GetReference()+'.'+p.GetNumber():p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='/3V3'}
    tracks={uid(t):t for t in b.GetTracks() if t.GetNetname()=='/3V3'}
    parent={}
    def root(a):
        parent.setdefault(a,a)
        while a!=parent[a]:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    def join(a,b):
        parent[root(a)]=root(b)
    splits={i:{0.,1.} for i in tracks}
    def via(t):return isinstance(t,k.PCB_VIA)
    def ends(t):return np.array(tuple(t.GetStart()),float),np.array(tuple(t.GetEnd()),float)
    def project(t,x):
        a,b=ends(t)
        return round(float(np.clip((x-a)@(b-a)/((b-a)@(b-a)),0,1)),8)
    def attach(t,x,layer):
        i=uid(t)
        f=float(layer==k.B_Cu) if via(t) else project(t,x)
        splits[i].add(f)
        return (i,f)
    for name,p in pads.items():
        for t in c.GetConnectedTracks(p):
            t=tracks[uid(t)]
            join(name,attach(t,np.array(tuple(p.GetPosition())),p.GetLayer()))
        for q in c.GetConnectedPads(p):
            join(name,q.GetParentFootprint().GetReference()+'.'+q.GetNumber())
    for i,t in tracks.items():
        for u in c.GetConnectedTracks(t):
            j=uid(u)
            u=tracks[j]
            if j<=i:continue
            if via(t) or via(u):
                v,r=(t,u) if via(t) else (u,t)
                assert not via(r)
                x=ends(v)[0]
                layer=r.GetLayer()
            else:
                layer=t.GetLayer()
                # Endpoint or T junction. Track interiors crossing at X are not modelled.
                choices=[]
                for h,r in ((t,u),(u,t)):
                    a,d=ends(r)
                    for pt in ends(h):
                        choices.append((np.linalg.norm(pt-a-project(r,pt)*(d-a)),pt))
                dist,x=min(choices,key=lambda a:a[0])
                assert dist<=(t.GetWidth()+u.GetWidth())/2+1
            join(attach(t,x,layer),attach(u,x,layer))
    edges=[]
    for i,t in tracks.items():
        cuts=sorted(splits[i])
        resistance=via_mohm if via(t) else 0.01724/0.035*t.GetLength()/t.GetWidth()
        for l,h in zip(cuts,cuts[1:]):
            edges.append((root((i,l)),root((i,h)),resistance*(h-l)))
    nodes={root('C8.1'):0}
    for a,d,r in edges:
        for x in (a,d):nodes.setdefault(x,len(nodes))
    M=np.zeros((len(nodes),len(nodes)))
    for a,d,r in edges:
        x,y=nodes[a],nodes[d]
        if x==y:continue
        M[x,x]+=1/r; M[y,y]+=1/r; M[x,y]-=1/r; M[y,x]-=1/r
    P={s:nodes[root(s)] for s in pads}
    names=['R24.1','U1.10','U2.10','U30.2','J30.4','U20.64','U20.5','U21.8','U40.20','U42.20','U61.14','U5.14','R7.1']
    cases={'esp_only':{'U30.2':.35},'sd_only':{'J30.4':.1},'r24_screen':{'R24.1':.01},'mixed':{'U30.2':.35,'J30.4':.1,'U20.64':.15,'U21.8':.025,'U40.20':.025,'U1.10':.005,'U2.10':.005}}
    report={}
    for case,loads in cases.items():
        currents=np.zeros(len(nodes))
        for s,I in loads.items():currents[P[s]]+=I
        V=np.r_[0,np.linalg.solve(M[1:,1:],currents[1:])]
        assert max(abs((M@V-currents)[1:]))<1e-6
        report[case]=dict(load_A=loads,drop_mV={s:round(float(V[P[s]]),3) for s in names})
    return dict(board_pads=len(P),via_mohm=via_mohm,results=report)
if __name__=='__main__':
    print(json.dumps({key:[model(path,r) for r in (1.0,2.0)] for key,path in zip(['before','after'],sys.argv[1:3])},indent=2))
