"""Ozzy's toes. The skin his fur grows from ends in four smooth mittens: this splits it into small triangles there and shapes four toes on each foot, as in 5623, 7989 and 8190.
Points are cm in his own frame: his left +x, forward -y, up z"""
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
TOES=((-1.38,.55),(-.50,.05),(.50,.05),(1.38,.55))      # how far each toe lies to the side, and how far it stays behind the longest
FEET=[]
def find(co):
    """the middle line and the foremost point of each foot"""
    low=co[co[:,2]<1.2]; FEET[:]=[((p[:,0].min()+p[:,0].max())/2,p[:,1].min()) for sx in (1,-1) for sy in (-1,1) for p in [low[(low[:,0]*sx>0)&(low[:,1]*sy>0)]]]; print('feet, middle and tip',np.round(FEET,2).tolist())
def local(p):
    """points measured from the middle and the tip of the foot they belong to: side, back from the tip, up"""
    F=np.array(FEET); k=2*(p[:,0]<0)+(p[:,1]>0); return np.stack([p[:,0]-F[k,0],p[:,1]-F[k,1],p[:,2]],1),k
def zone(p): l,_=local(p); return ss(2.75,1.75,l[:,1])*ss(2.7,2.1,l[:,2])*(l[:,1]>-1.5)      # 1 on the toes, 0 on the rest of the leg
def _toe(l,s): return np.array([(l*.72,2.9,1.28),(l*.93,1.15+s,1.20),(l,.54+s,.55)]),np.array([.56,.58,.54])
def toes(l):
    """distance from each of the four toes"""
    out=[]
    for a in TOES:
        c,r=_toe(*a); d=np.full(l.shape[:-1],9.)
        for i in (0,1): v=c[i+1]-c[i]; t=(((l-c[i])@v)/(v@v)).clip(0,1); d=np.minimum(d,np.linalg.norm(l-c[i]-t[...,None]*v,axis=-1)-(r[i]+(r[i+1]-r[i])*t))
        out.append(d)
    return np.stack(out,-1)
def groove(p): l,_=local(p); d=np.sort(toes(l),-1); return ss(.20,.03,d[:,1]-d[:,0])*ss(1.55,.95,l[:,1])*ss(1.55,1.15,l[:,2])*ss(.0,.25,l[:,2])      # 1 deep between two toes, only at the front of the paw: the top is one smooth dome (7997, 8264)
def flow(p): l,_=local(p); a=np.array(TOES); k=toes(l).argmin(-1); return np.stack([a[k,0]*.16,-1+.75*ss(1.0,.2,l[:,1]),-.25-.55*ss(1.4,.3,l[:,1])-.7*ss(.9,.1,l[:,1])],1)      # the fur runs down along each toe and rounds its end
def _solid(l): core=(np.linalg.norm((l-[0,2.35,.80])/[1.70,2.0,1.08],axis=-1)-1)*.95; d=np.concatenate([toes(l),core[...,None]],-1); k=.05; return -k*np.log(np.exp(-(d-d.min(-1,keepdims=True))/k).sum(-1))+d.min(-1)
def refine(D,size=.19):
    """D: the arrays of his skin; every array with one row per point gets rows for the new points"""
    n0=len(D['co']); per=[k for k in D if D[k].ndim and len(D[k])==n0]; T,U=D['tri'],D['uv']
    for _ in range(4):
        P=D['co']; e=np.stack([T,np.roll(T,-1,1)],2); near=(P[:,2]<3.)&(local(P)[0][:,1]<3.1); cut=near[e].all(2)&(np.linalg.norm(P[e[...,0]]-P[e[...,1]],axis=2)>size)
        if not cut.any(): break
        k=np.sort(e,2); key=k[...,0].astype(np.int64)*len(P)+k[...,1]; uq,first=np.unique(key[cut],return_index=True); a,b=k[cut][first].T; hit=np.searchsorted(uq,key).clip(0,len(uq)-1); ix=np.where(uq[hit]==key,len(P)+hit,-1)
        for n in per: D[n]=np.concatenate([D[n],D[n][a]&D[n][b] if D[n].dtype==bool else (D[n][a]+D[n][b])/2])
        c=(ix>=0).sum(1); q=np.nonzero(c==0)[0]; nT,nU=[T[q]],[U[q]]
        for t in np.nonzero(c)[0]:
            pol=[]
            for j in range(3):
                pol.append((T[t,j],U[t,j]))
                if ix[t,j]>=0: pol.append((ix[t,j],(U[t,j]+U[t,(j+1)%3])/2))
            m=len(pol); s=0 if c[t]==3 else [j for j in range(m) if pol[j][0]>=len(P)][0]; tr=[(0,1,5),(1,2,3),(3,4,5),(1,3,5)] if c[t]==3 else [(s,(s+i)%m,(s+i+1)%m) for i in range(1,m-1)]
            nT.append(np.array([[pol[j][0] for j in w] for w in tr])); nU.append(np.array([[pol[j][1] for j in w] for w in tr]))
        T,U=np.concatenate(nT),np.concatenate(nU)
    D['tri'],D['uv']=T,U; print('paw skin split:',len(D['co'])-n0,'new points'); return D
def shape(co):
    """move the skin of the front of each foot onto the toes, outward or inward from the inside of the foot"""
    l,_=local(co); i=np.nonzero(zone(co)>.001)[0]; O=np.array([0,2.9,.70]); d=l[i]-O; r0=np.linalg.norm(d,axis=1); d/=r0[:,None]; t=np.linspace(.3,4.6,130); f=_solid(O+d[:,None]*t[None,:,None]); j=(f<0)[:,::-1].argmax(1); j=(len(t)-1-j).clip(0,len(t)-2); a,b=f[np.arange(len(i)),j],f[np.arange(len(i)),j+1]; r=t[j]+(t[1]-t[0])*(a/(a-b)).clip(0,1)
    w=zone(co[i])*(1-ss(.35,.75,-d[:,2])); out=co.copy(); m=(d*(r-r0)[:,None])*w[:,None]; out[i]+=m; out[i,2]=np.maximum(out[i,2],np.minimum(co[i,2],.02)); print('toes shaped: skin moved out at most %.2f cm, in %.2f'%(((r-r0)*w).max(),-((r-r0)*w).min())); return out
def make(D): find(D['co']); D=refine(D); D['co']=shape(D['co']); return D
