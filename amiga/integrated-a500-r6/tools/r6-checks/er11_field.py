"""2D electrostatic estimate for the straight symmetric USB cross section.
Half domain. Zero potential on symmetry axis, ground plane and remote boundaries.
Each conductor is at +/-1 V. Energy gives the odd-mode capacitance per length.
"""
import numpy as np,json
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
def axis(bounds,step):
    return np.concatenate([np.linspace(a,b,int(np.ceil((b-a)/step)),endpoint=False) for a,b in zip(bounds,bounds[1:])]+[np.array(bounds[-1:])])
def solve(step,gap=.15,w=.2,h=.1855,t=.035,er=4.74,bound=1.6,mask=0):
    x=axis(sorted(set([0,gap/2-mask,gap/2,gap/2+w,gap/2+w+mask,bound])),step)
    y=axis(sorted(set([0,h,h+mask,h+t,h+t+mask,bound])),step)
    X,Y=np.meshgrid(x,y)
    hot=(X>=gap/2)&(X<=gap/2+w)&(Y>=h)&(Y<=h+t)
    free=(~hot)&(X>0)&(Y>0)&(X<bound)&(Y<bound)
    z=np.arange(X.size).reshape(X.shape)
    a=z[:-1,:-1].ravel()
    dx,dy=[v.ravel() for v in np.meshgrid(np.diff(x),np.diff(y))]
    i=np.r_[a,a+len(x),a,a+1]
    j=i+np.repeat([1,1,len(x),len(x)],len(a))
    def cap(dk):
        eps=np.where(Y[:-1,:-1].ravel()<h,dk,1.)
        if dk!=1 and mask:
            midx=X[:-1,:-1].ravel()+dx/2
            midy=Y[:-1,:-1].ravel()+dy/2
            cover=(midy>=h)&((midy<h+mask)|((midx>gap/2-mask)&(midx<gap/2+w+mask)&(midy<h+t+mask)))
            eps[cover]=3.8
        g=.5*np.r_[dy/dx*eps,dy/dx*eps,dx/dy*eps,dx/dy*eps]
        A=coo_matrix((np.r_[g,g,-g,-g],(np.r_[i,j,i,j],np.r_[i,j,j,i])),shape=(X.size,X.size)).tocsc()
        u=hot.astype(float).ravel()
        f=free.ravel()
        u[f]=spsolve(A[f,:][:,f],-(A@u)[f])
        return 8.8541878128e-12*np.dot(g,(u[i]-u[j])**2)
    c0,c=cap(1),cap(er)
    return dict(mask_mm=mask,step_mm=step,gap_mm=gap,box_mm=bound,odd_pF_m=round(c*1e12,3),differential_ohms=round(2/(299792458*np.sqrt(c*c0)),3))
if __name__=='__main__':
    print(json.dumps([solve(.01),solve(.005),solve(.005,bound=2.4),solve(.005,.25),solve(.005,mask=.02),solve(.005,.25,mask=.02)],indent=2))
