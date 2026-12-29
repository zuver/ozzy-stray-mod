"""The last stroke of the brush. The coat on his sides is built in layers that each scatter their hairs a little; on top of one another they cross and the side looks harsh.
In the photos (6273, 4951) long hair lies in broad soft locks, all swept the same way. Here every dark hair takes over part of the course, the shading and the shade of black of the hairs that grow around it"""
import numpy as np; from scipy.spatial import cKDTree
_s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
_u=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
DARK=(0,1,2,3,4,6,7,14)
# how far below level the hair of his side runs toward his tail, in degrees, measured in 6273 with him standing turned as he is there (16 degrees toward the camera): nearly level along his back and over his hips, steep from his shoulder down to his belly
AF,AU=np.array([9.8,5.3,.8,-3.7]),np.array([21.7,18.4,15.2,11.9]); ANG=np.array([[30,36,-6,-10],[57,66,16,4],[76,82,47,50],[80,89,64,62]],float)
def angle(o):
    a=lambda v,g:np.clip(np.interp(v,g[::-1],np.arange(len(g))[::-1]),0,len(g)-1); from scipy.ndimage import map_coordinates; return np.radians(map_coordinates(ANG,[a(o[:,2],AU),a(o[:,0],AF)],order=1))
def where(o):      # o: roots (forward, left, up) from the head's origin; forward 22 is his face, -10 the root of his tail
    f,l,u=o.T; return _s(17.5,13.5,f)*_s(-13.,-9.5,f)*_s(1.0,2.4,np.abs(l))*np.maximum(_s(11.5,14.,u),0)
def comb(CV,CN,CU,CF,CI,hs,POS,skip=(),course=.5,steer=1.,gather=.7,shade=.6,tone=.5,near=.85,locks=170,round_=1.,low=.5,wave=.6,lift=.5,rear=.6,seed=5201):
    inv={int(p):c for c,p in enumerate(POS)}; r=np.random.default_rng(seed); N=8; t=np.linspace(0,1,N+1); A=[]
    for i,(c0,m,s) in enumerate(CI):
        if i in skip or s>9 or m<30: continue
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2); w=where(c[:,0]-hs); h=(np.asarray(CF[i])[:,0]-c0)//(2*s+2); uv=np.asarray(CU[i]).reshape(len(h),-1,2); um=np.zeros((m,2)); n_=np.bincount(h,minlength=m)
        for a in (0,1): um[:,a]=np.bincount(h,uv[...,a].mean(1),m)/np.maximum(n_,1)
        lo=1-um[:,1]; ce=(np.floor(um[:,0]*8)+8*np.floor(lo*2)).astype(int); cell=np.array([inv.get(int(x),-1) if 0<=x<16 else -1 for x in ce]); w=w*np.isin(cell,DARK)*(um[:,0]<1)*(um[:,0]>0); k=np.nonzero((w>.03)&(np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)>.08))[0]
        if len(k): A.append((i,k,w[k],c[k],cell[k],h,uv))
    def even(c):      # the same number of points on every hair, evenly by share of its length
        s=c.shape[1]-1; x=np.linspace(0,s,N+1); a=np.minimum(x.astype(int),s-1); f=(x-a)[None,:,None]; return c[:,a]*(1-f)+c[:,a+1]*f
    E=np.concatenate([even(a[3]) for a in A]); L=np.linalg.norm(np.diff(E,axis=1),axis=2); D=_u(np.diff(E,axis=1)); W=np.concatenate([a[2] for a in A]); CE=np.concatenate([a[4] for a in A]); n=len(E)
    NM=np.concatenate([_u(np.asarray(CN[i]).reshape(CI[i][1],-1,3)[k].mean(1)) for i,k,*_ in A]); bad=~np.isfinite(NM).all(1); NM[bad]=0; print('hairs without a direction to face',int(bad.sum())); key=np.c_[E[:,0],np.sign(E[:,0,1])*4]; dd,jj=cKDTree(key).query(key,k=24,workers=-1); g=np.exp(-(dd/near)**2)*L.sum(1)[jj]; g/=np.maximum(g.sum(1,keepdims=True),1e-12)
    before=(D*_u((D[jj]*g[...,None,None]).sum(1))).sum(2).mean(); D2=D
    for _ in range(2): M=_u((D2[jj]*g[...,None,None]).sum(1)); a=(course*W)[:,None,None]; D2=_u(D2*(1-a)+M*a)
    NN=_u((NM[jj]*g[...,None]).sum(1)); o=E[:,0]-hs; th=angle(o); flat=lambda d:_u(d-(d*NN).sum(1,keepdims=True)*NN)
    dt=flat(np.stack([-np.cos(th),np.zeros(n),-np.sin(th)],1)); dm=flat(_u((D2*L[...,None]).sum(1))); dm=flat((dm[jj]*g[...,None]).sum(1)); ph=np.arctan2((np.cross(dm,dt)*NN).sum(1),(dm*dt).sum(1)); ph=ph*steer*W*_s(.15,.5,np.linalg.norm(np.stack([-np.cos(th),0*th,-np.sin(th)],1)-(np.stack([-np.cos(th),0*th,-np.sin(th)],1)*NN).sum(1,keepdims=True)*NN,axis=1))
    ph=ph[:,None,None]*np.linspace(.75,1,N)[None,:,None]; K=NN[:,None]; D2=D2*np.cos(ph)+np.cross(np.broadcast_to(K,D2.shape),D2)*np.sin(ph)+K*(K*D2).sum(2,keepdims=True)*(1-np.cos(ph))
    Q=np.concatenate([E[:,:1],E[:,:1]+np.cumsum(D2*L[...,None],1)],1); print('turned to the way it lies in 6273 by %.0f degrees on average'%np.degrees(np.abs(ph[:,-1,0])[W>.5].mean()))
    # low: on his ribs and behind his elbow the locks are larger than along his back (6273)
    # rear: behind his ribs his coat is smoother, there the locks stand out about two thirds as much as at his shoulder (6273)
    # locks: hairs that grow around one spot run together toward their tips, share one black (never one of the two lightest: a whole lock of those looks grey) and are lit as one round strand
    mid=lambda e:e[:,0]*.6+e[:,3]*.4; lo_=_s(18.5,15.,o[:,2]); re_=1-rear*_s(3.5,-2.,o[:,0]); de=W*(1-low*lo_); lk=r.choice(n,max(int(n/locks*de.sum()/W.sum()),1),replace=False,p=de/de.sum()); own=cKDTree(np.c_[mid(Q)[lk],np.sign(Q[lk,0,1])*4]).query(np.c_[mid(Q),np.sign(Q[:,0,1])*4])[1]; nl=len(lk); cn=np.maximum(np.bincount(own,W,nl),1e-6); C=np.stack([np.bincount(own,W*Q[:,a,b],nl)/cn for a in range(N+1) for b in range(3)],1).reshape(nl,N+1,3)
    of=Q-C[own]; T=_u(np.gradient(C,axis=1))[own]; of-=(of*T).sum(2,keepdims=True)*T; far=np.linalg.norm(of[:,0],axis=1); amt=(gather+.2*low*lo_)*(.5+.5*re_)*W*_s(2.2,1.2,far); Q=Q-of*(amt[:,None]*_s(0,1.,t)[None])[...,None]; NN=_u(NN+(round_*re_)[:,None]*(of[:,3]-(of[:,3]*NN).sum(1,keepdims=True)*NN)/.6)
    # each lock bends its own way in a slight S, and some lie over the ones behind them, most of all on his ribs; his back stays smooth (6273, 6536)
    if wave or lift:
        rw=np.random.default_rng(seed+1); LL=L.sum(1); wl=rw.uniform(4.5,8.,nl)[own]; pw=rw.uniform(0,2*np.pi,nl)[own]; aw=wave*rw.uniform(.4,1.3,nl)[own]*W*_s(1.2,3.2,LL)*(.35+.65*lo_); al=lift*(rw.random(nl)<.45)[own]*rw.uniform(.5,1.2,nl)[own]*W*_s(1.2,3.2,LL)*(.3+.7*lo_); sd=_u(np.cross(T,NN[:,None])); x=2*np.pi*LL[:,None]*t[None]/wl[:,None]+pw[:,None]
        Q=Q+sd*(aw[:,None]*(np.sin(x)-np.sin(pw)[:,None])*t[None]**.8)[...,None]+NN[:,None]*(al[:,None]*np.sin(np.pi*np.clip(t*1.15,0,1))[None])[...,None]
    col=r.choice(CE[(W>.5)&~np.isin(CE,(3,6))],nl); new=np.where(r.random(n)<tone*W*re_,col[own],CE); p=0
    for i,k,w,c,ce,h,uv in A:
        c0,m,s=CI[i]; q=slice(p,p+len(k)); p+=len(k); v=np.asarray(CV[i],float).reshape(m,s+1,2,3).copy(); x=np.linspace(0,N,s+1); a=np.minimum(x.astype(int),N-1); f=(x-a)[None,:,None]; d=(Q[q]-E[q]); v[k]+=(d[:,a]*(1-f)+d[:,a+1]*f)[:,:,None]; CV[i]=v.reshape(-1,3)
        nn=np.nan_to_num(np.asarray(CN[i],float).reshape(m,-1,3)); b=(shade*w)[:,None,None]; nn[k]=_u(nn[k]*(1-b)+NN[q][:,None]*b); CN[i]=nn.reshape(-1,3)
        sh=np.zeros((m,2)); po=np.array([POS[x] for x in new[q]]); pa=np.array([POS[x] for x in ce]); sh[k,0]=(po%8-pa%8)/8; sh[k,1]=-(po//8-pa//8)*.5; CU[i]=(uv+sh[h][:,None]).reshape(np.asarray(CU[i]).shape)
    print('combed',n,'hairs; they lie like those around them: %.3f before, %.3f after'%(before,(D2*_u((D2[jj]*g[...,None,None]).sum(1))).sum(2).mean()),'locks',nl)
