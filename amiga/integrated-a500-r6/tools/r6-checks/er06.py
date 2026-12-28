"""R6 positive supply DC sheet model. Usage: python er06.py rails.json output_dir"""
from pathlib import Path
import numpy as np,sys,json
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from matplotlib.path import Path as Polygon

def solve(d,h,source,loads):
    # Sparse global cell IDs with 200 mm row stride, 200 mm layer stride.
    N=int(200/h)
    def key(l,x,y):return (l*N+np.rint(y/h-.37).astype(int)+int(20/h))*N+np.rint(x/h-.27).astype(int)+int(20/h)
    def grid(lo,hi):
        a,b=[np.arange(np.floor(x/h),np.ceil(y/h)+1)*h for x,y in zip(lo,hi)]
        return np.repeat(a,len(b))+.27*h,np.tile(b,len(a))+.37*h
    ids=[]
    for l,points in d['polys']:
        p=np.array(points)
        x,y=grid(p.min(0),p.max(0))
        ids.append(key(l,x,y)[Polygon(p).contains_points(np.c_[x,y],radius=1e-9)])
    holes=[]
    rings=[]
    for x,y,w,b in d['vias']:
        u,v=grid(np.array([x,y])-w/2,np.array([x,y])+w/2)
        r=np.hypot(u-x,v-y)
        ring=[]
        for l in [0,1]:
            i=key(l,u,v)
            ids.append(i[r<=w/2])
            holes.append(i[r<b/2])
            ring.append(i[(r>=b/2)&(r<b/2+h)])
        rings.append((*ring,b))
    cells=np.setdiff1d(np.concatenate(ids),np.concatenate(holes) if holes else [])
    m=len(cells)
    edges=[]
    for delta in (1,N):
        j=np.searchsorted(cells,cells+delta)
        i=np.flatnonzero(cells[j.clip(max=m-1)]==cells+delta)
        edges.append((i,j[i],np.ones(len(i))))
    # Equipotential hole wall at each face, joined by a plated barrel.
    for q,(a,b,diam) in enumerate(rings):
        for k,r in enumerate((a,b)):
            edges.append((np.searchsorted(cells,r),np.full(len(r),m+2*q+k),np.full(len(r),100.)))
        edges.append(([m+2*q],[m+2*q+1],[np.pi*diam*.020/1.6/.035]))
    i,j,g=map(np.concatenate,zip(*edges))
    M=m+2*len(rings)
    A=coo_matrix((np.r_[g,g,-g,-g],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(M,M)).tocsc()
    contacts={}
    for name,(l,x,y) in d['pads'].items():
        if name.startswith(('J2.','J20.','J60.')):continue
        u,v=grid(np.array([x,y])-.06,np.array([x,y])+.06)
        idx=key(l,u,v)[np.hypot(u-x,v-y)<=.06]
        contacts[name]=np.searchsorted(cells,idx)
        assert (cells[contacts[name]]==idx).all(),name
    root=contacts[source]
    A[root,root]=A.diagonal()[root]+100.
    B=np.zeros((M,len(loads)))
    for col,load in enumerate(loads.values()):
        for name,amps in load.items():
            nodes=contacts[name]
            B[nodes,col]+=amps/len(nodes)
    V=splu(A).solve(B)
    assert abs(A@V-B).max()<1e-8 and V.min()>-1e-7
    V*=.01724/.035 # mOhm per square times amperes -> mV
    result={}
    for col,(case,load) in enumerate(loads.items()):
        result[case]=dict(amps=load,mV={n:round(float(V[r,col].mean()),4) for n,r in sorted(contacts.items())})
    return result,((cells%N-int(20/h)+.27)*h,(cells//N%N-int(20/h)+.37)*h,cells//(N*N),V[:m,0])

if __name__=='__main__':
    inp=json.load(open(sys.argv[1]))
    dest=Path(sys.argv[2])
    for rail,d in inp['rails'].items():
        if rail=='3V3':
            src='L1.2'
            io=[n for n in d['pads'] if n.startswith('U20.') and n!='U20.64']
            loads={'combined':{'U30.2':.35,'J30.4':.1,'U20.64':.1,**{n:.05/len(io) for n in io},**{'U%d.20'%i:.01 for i in [40,41,42,43,46,47]}},
                   'esp_only':{'U30.2':.35},'rp_only':{'U20.64':.1},'sd_only':{'J30.4':.1}}
        else:
            src='L20.2'
            pins=['U20.10','U20.32','U20.51']
            loads={'combined':dict.fromkeys(pins,.05),**{n:{n:.15} for n in pins}}
        report=dict(board=inp['sha256'],source=src)
        for h in [.025,.015]:
            report[str(h)],plot=solve(d,h,src,loads)
            print(rail,h,sorted(report[str(h)]['combined']['mV'].items(),key=lambda t:-t[1])[:4],flush=True)
        np.savez_compressed(dest/(rail+'.npz'),*plot)
        (dest/(rail+'.json')).write_text(json.dumps(report,indent=2)+'\n')
