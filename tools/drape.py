"""drape.py: long fur falls the way it would on a real cat. A hair is carried by up to eight bones; with those of the skin it grows on, the long fur of his thighs swings out like a skirt when he sits.
Here every lock is laid out in a set of Stray's own poses: it slides over the posed skin and past an edge it hangs. Then the bone weights of its tip are fitted so that the game puts it there. Standing he stays as modelled."""
import numpy as np, numba as nb, idlepose as IP, shorten
from scipy.spatial import cKDTree
from scipy.optimize import nnls
ss=lambda a,b,x:(lambda y:y*y*(3-2*y))(np.clip((x-a)/(b-a),0,1))
POSES=(('CAT_Stand_Idle',0,3.),('CAT_Sit_Idle',0,1.6),('CAT_SitBalled_Idle',0,1.3),('CAT_Sleeping_Idle',0,.7),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',4,1.3),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',14,1.3))      # animation, key, how much it counts
FLAT=(1.,2.)      # cm the tip of a hair stands off his skin: under the first it is left alone, over the second it hangs
def moves(S,name,k):
    G0=IP.glob(S['parents'],[IP.mat(t[:4],t[4:7]) for t in S['local']]); G1=IP.glob(S['parents'],IP.locals_(S,name,False,keep=shorten.BONES,k=k)); f=np.diag([1,-1,1,1.]); return (f@G1@np.linalg.inv(G0)@f)[:,:3]
@nb.njit(parallel=True,cache=True)
def put(p,I,W,M):      # points moved by the bones that hold them
    o=np.zeros((len(p),3))
    for i in nb.prange(len(p)):
        for k in range(I.shape[1]):
            if W[i,k]>0:
                for a in range(3): m=M[I[i,k],a]; o[i,a]+=W[i,k]*(m[0]*p[i,0]+m[1]*p[i,1]+m[2]*p[i,2]+m[3])
    return o
def normals(v,f):
    q=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); o=np.zeros_like(v); [np.add.at(o,f[:,a],q) for a in range(3)]; return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9)
def hang(line,I0,W0,M,skin,nrm,tree,rest,out0):
    """line: hairs at rest (n,10,3), carried by the bones of their roots, then laid over the posed skin; rest: how far each point stands off his skin when he stands;
    out0: how much of each piece of hair points away from his body, sideways, when he stands. It never points out more than that: past his knee it falls"""
    n,s,_=line.shape; c=np.stack([put(line[:,k],I0,W0,M) for k in range(s)],1); d=np.diff(c,axis=1); l=np.linalg.norm(d,axis=2,keepdims=True); d/=np.maximum(l,1e-9); d0=np.diff(line,axis=1); d0/=np.maximum(np.linalg.norm(d0,axis=2,keepdims=True),1e-9)
    a=np.degrees(np.arccos(np.clip((d*d0).sum(2),-1,1))); u=np.linspace(0,1,s)[1:]; o=c.copy(); down=np.array([0,0,-1.])
    for k in range(1,s):
        g=(.85*ss(12,55,a[:,k-1])*ss(0,.6,u[k-1]))[:,None]; e=d[:,k-1]*(1-g)+g*down; j=tree.query(o[:,k-1],workers=-1)[1]; w=nrm[j]*[1,1,0]; w/=np.maximum(np.linalg.norm(w,axis=1,keepdims=True),.2); x=(e*w).sum(1); e=e-w*(x-np.maximum(out0[:,k-1],.05)).clip(0)[:,None]*min(1,2*u[k-1]); e=e+down*(np.sqrt((1-(e*e).sum(1)).clip(0)))[:,None]
        e/=np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-9); x=o[:,k-1]+e*l[:,k-1]
        for _ in range(2): j=tree.query(x,workers=-1)[1]; h=((x-skin[j])*nrm[j]).sum(1); near=np.linalg.norm(x-skin[j],axis=1)<3.5; x=x+nrm[j]*(np.minimum(rest[:,k],.45)-h).clip(0,3)[:,None]*near[:,None]
        e=x-o[:,k-1]; o[:,k]=o[:,k-1]+e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-9)*l[:,k-1]
    return o
def fit(S,B,IB,WB,BF,line,I0,W0,I1,W1,locks=2400,per=6,keep=.1,most=40,seed=77):
    """-> bones and weights for the tips of these hairs. I0,W0: bones of their roots; I1,W1: of their tips as they are now"""
    rg=np.random.default_rng(seed); nb=len(S['names']); n=len(line); key=np.concatenate([line[:,0],line[:,-1]*.8],1); c=key[rg.choice(n,locks,replace=False)]
    for _ in range(4): own=cKDTree(c).query(key,workers=-1)[1]; m=np.bincount(own,minlength=len(c)); c=np.stack([np.bincount(own,key[:,a],len(c))/np.maximum(m,1) for a in range(6)],1); c=c[m>0]
    own=cKDTree(c).query(key,workers=-1)[1]; o=np.argsort(own,kind='stable'); at=np.searchsorted(own[o],np.arange(len(c)+1)); pick=[o[a+rg.permutation(b-a)[:per]] for a,b in zip(at[:-1],at[1:])]; s=np.concatenate(pick); s_at=np.r_[0,np.cumsum([len(p) for p in pick])]
    out=np.linalg.norm(normals(B,BF),axis=1)>.5; Ms=[moves(S,a,k) for a,k,_ in POSES]; sk=[put(B,IB,WB,M) for M in Ms]; nr=[normals(b,BF) for b in sk]; tr=[cKDTree(b[out]) for b in sk]; ix=np.nonzero(out)[0]
    M=Ms[0]; L0=np.stack([put(line[s][:,k],I0[s],W0[s],M) for k in range(line.shape[1])],1); q=tr[0].query(L0.reshape(-1,3),workers=-1)[1]; rest=((L0.reshape(-1,3)-sk[0][ix][q])*nr[0][ix][q]).sum(1).reshape(L0.shape[:2]).clip(.05)
    N0=nr[0][ix][q].reshape(L0.shape)*[1,1,0]; N0/=np.maximum(np.linalg.norm(N0,axis=2,keepdims=True),.2); e0=np.diff(L0,axis=1); e0/=np.maximum(np.linalg.norm(e0,axis=2,keepdims=True),1e-9); out0=(e0*N0[:,:-1]).sum(2); print('hair points outward, standing: median %.2f, 90%% %.2f'%tuple(np.percentile(out0,[50,90])))
    now=[put(line[s][:,-1],I1[s],W1[s],M) for M in Ms]; T=[now[0]]+[hang(line[s],I0[s],W0[s],Ms[k],sk[k][ix],nr[k][ix],tr[k],rest,out0)[:,-1] for k in range(1,len(Ms))]
    # bones that may carry a lock: those of its roots and tips, and of the skin its tip comes to lie on in any pose
    al=np.zeros((len(c),nb)); os_=own[s]; [np.add.at(al,(np.repeat(os_,x.shape[1]),x.reshape(-1)),w.reshape(-1)) for x,w in ((I0[s],W0[s]),(I1[s],W1[s]))]
    for k in range(len(Ms)): j=ix[tr[k].query(T[k],workers=-1)[1]]; np.add.at(al,(np.repeat(os_,IB.shape[1]),IB[j].reshape(-1)),WB[j].reshape(-1))
    # everything is measured from how he stands: standing() puts that back exactly, so only the other poses are fitted
    full=lambda M:np.concatenate([M,np.tile([[[0,0,0,1.]]],(nb,1,1))],1); iv=np.linalg.inv(full(M)); Mr=[(full(x)@iv)[:,:3] for x in Ms]; P1=np.c_[now[0],np.ones(len(s))]; R=np.zeros((len(c),nb)); err=np.zeros((len(c),2)); pw=[np.sqrt(x[2]) for x in POSES]; now_=np.zeros((len(c),nb)); [np.add.at(now_,(os_,I1[s][:,k]),W1[s][:,k]) for k in range(I1.shape[1])]; now_/=np.maximum(now_.sum(1,keepdims=True),1e-9)
    for i in range(len(c)):
        a,b=s_at[i],s_at[i+1]; bn=np.argsort(-al[i])[:most]; bn=bn[al[i][bn]>0]; p=P1[a:b]; r=np.sqrt(b-a)
        A=np.concatenate([np.einsum('bij,hj->hib',M[bn],p).reshape(-1,len(bn))*w for M,w in zip(Mr[1:],pw[1:])]); y=np.concatenate([t[a:b].reshape(-1)*w for t,w in zip(T[1:],pw[1:])]); y0=np.concatenate([t[a:b].reshape(-1)*w for t,w in zip(now[1:],pw[1:])])
        A=np.concatenate([A,np.full((1,len(bn)),300.*r),keep*2.*r*np.eye(len(bn))]); y=np.r_[y,300.*r,keep*2.*r*now_[i][bn]]; w=nnls(A,y)[0]; R[i,bn]=w/w.sum(); m=len(y0); err[i]=np.abs(A[:m]@w-y[:m]).mean(),np.abs(y0-y[:m]).mean()
    print('long fur hung in %d poses: %d locks, tips miss their place by %.2f cm on average, before %.2f'%(len(POSES),len(c),err[:,0].mean(),err[:,1].mean()))
    need=ss(.10,.35,err[:,1]-err[:,0]); print('locks that hung in the wrong place: %.0f%%'%(100*(need>.5).mean()))
    d,j=cKDTree(c).query(key,k=6,workers=-1); w=np.exp(-(d/np.maximum(d[:,2:3],1e-6))**2); w/=w.sum(1,keepdims=True); q,x=[],[]
    for a in range(0,len(j),8000): X=np.einsum('nk,nkb->nb',w[a:a+8000],R[j[a:a+8000]]); q.append(np.argsort(-X,1)[:,:8]); x.append(np.take_along_axis(X,q[-1],1))
    q,x=np.concatenate(q),np.concatenate(x); return q,x/x.sum(1,keepdims=True),(w*need[j]).sum(1)
def standing(p,Iold,Wold,Inew,Wnew,S):
    """points to model so that, carried by the new weights, he stands exactly as he did with the old ones"""
    M=moves(S,*POSES[0][:2]); want=put(p,Iold,Wold,M); T=np.zeros((len(p),3,4))
    for k in range(Inew.shape[1]): T+=Wnew[:,k,None,None]*M[Inew[:,k]]
    d=np.linalg.det(T[:,:,:3]); print('standing pose kept, least room %.2f'%d.min()); assert d.min()>.3; return np.linalg.solve(T[:,:,:3],(want-T[:,:,3])[...,None])[...,0]
def apply(S,V,CN,WW,CB,CI,BF,sunk=.35):
    """hangs the long fur of the finished cat. V, WW: points and dense weights, the first CB his skin; CI: groups of hairs as (first point after CB, hairs, pieces); CN: the hairs' normals. Changes V, CN and WW in place"""
    nm=S['names']; nb=len(nm); bad=np.array(['Tail' in n or 'JNT' in n or n in ('head','neck_02') for n in nm]); top=lambda w:(lambda q:(q,np.take_along_axis(w,q,1)))(np.argsort(-w,1,kind='stable')[:,:8]); T=np.linspace(0,1,10); K=[]
    for a,m,sg in CI:
        if sg>9: continue
        i=CB+a+np.arange(m*(sg+1)*2).reshape(m,sg+1,2); r,t=V[i[:,0]].mean(1),V[i[:,-1]].mean(1); L=np.linalg.norm(t-r,axis=1); k=np.nonzero((L>1.6)&(r[:,0]<13)&(r[:,2]>6))[0]; k=k[~bad[WW[i[k,0,0]].argmax(1)]] if len(k) else k
        if not len(k): continue
        for k in np.array_split(k,len(k)//4000+1):      # 4000 hairs at a time, for the sake of memory
            x=V[i[k]].mean(2); g=T*sg; b=np.floor(g).astype(int).clip(0,sg-1); f=(g-b)[None,:,None]; K.append((i[k],sg,x[:,b]*(1-f)+x[:,b+1]*f,*top(WW[i[k,0,0]]),*top(WW[i[k,-1,0]]),ss(13,10.5,r[k,0])*ss(1.6,2.3,L[k])))
    line,I0,W0,I1,W1,am=[np.concatenate([k[j] for k in K]) for j in (2,3,4,5,6,7)]; B=V[:CB].astype(float); IB,WB=top(WW[:CB]); q,x,need=fit(S,B,IB,WB,BF,line,I0,W0,I1,W1); am=am*need
    Ms=[moves(S,a,k) for a,k,_ in POSES]; M=Ms[0]; Ms.append(np.tile(np.eye(3,4)[None],(nb,1,1))); out=np.nonzero(np.linalg.norm(normals(B,BF),axis=1)>.5)[0]; SK=[]      # the last one is the model pose
    for m in Ms: b=put(B,IB,WB,m); SK.append((b[out],normals(b,BF)[out],cKDTree(b[out])))
    def over(p,J,w,k): b,n,t=SK[k]; y=put(p,J,w,Ms[k]); d,j=t.query(y,workers=-1); return ((y-b[j])*n[j]).sum(1)      # how far points lie over his skin in one pose
    am=am*ss(FLAT[0],FLAT[1],over(line[:,-1],I1,W1,0))      # fur that lies flat, as on his back, already moves with the skin under it
    at=0; mv=0; cnt=np.zeros(4,int); dn=lambda I,W:(lambda o:(np.add.at(o,(np.arange(len(I))[:,None],I),W),o)[1])(np.zeros((len(I),nb)))
    for i,sg,_,i0,w0,i1,w1,_ in K:
        n=len(i); f=am[at:at+n].copy(); tip=dn(q[at:at+n],x[at:at+n]); root=dn(i0,w0); at+=n; u=np.arange(1,sg+1)/sg; v=i[:,1:].reshape(-1,2); mid=V[v].mean(1).astype(float); o=WW[v[:,0]].astype(float); jo,wo=top(o); b=np.tile(ss(0,.75,u),n)[:,None]; g=np.repeat(root,sg,0)*(1-b)+np.repeat(tip,sg,0)*b
        A=np.einsum('nk,nkij->nij',wo,M[jo]); stand=np.einsum('nij,nj->ni',A[:,:,:3],mid)+A[:,:,3]; h0=[over(mid,jo,wo,k) for k in range(len(Ms))]
        def carry(f,r):
            F=np.repeat(f,sg)[r,None]; J,w=top(o[r]*(1-F)+g[r]*F); w=w/w.sum(1,keepdims=True); N=np.einsum('nk,nkij->nij',w,M[J]); assert np.linalg.det(N[:,:,:3]).min()>.2; return J,w,N,np.linalg.solve(N[:,:,:3],(stand[r]-N[:,:,3])[...,None])[...,0]
        r=np.arange(n*sg); J,w,N,new=carry(f,r)
        for step in (.5,.5,0):      # a hair that would sink under his skin in any pose is carried half, a quarter, and in the end just as before. Only the hairs changed last are looked at again
            h_=r[::sg]//sg; low=np.zeros(n,bool)
            for k in range(len(Ms)): h=over(new[r],J[r],w[r],k); low[h_]|=((h<.03)&(h<h0[k][r]-.03)).reshape(len(h_),sg).mean(1)>sunk
            low&=f>.02; f[low]*=step; cnt[0 if step else 1]+=low.sum()
            if not low.any(): break
            r=(np.nonzero(low)[0][:,None]*sg+np.arange(sg)).reshape(-1); J[r],w[r],N[r],new[r]=carry(f,r)
        k=np.repeat(f>.02,sg); cnt[2]+=(f>.02).sum(); cnt[3]+=(f>.5).sum()
        if not k.any(): continue
        mv=max(mv,np.linalg.norm(new-mid,axis=1)[k].max())
        for c in (0,1):
            p=v[k,c]; y=np.einsum('nij,nj->ni',A[k][:,:,:3],V[p])+A[k][:,:,3]; V[p]=np.linalg.solve(N[k][:,:,:3],(y-N[k][:,:,3])[...,None])[...,0]; e=np.linalg.solve(N[k][:,:,:3],np.einsum('nij,nj->ni',A[k][:,:,:3],CN[p-CB])[...,None])[...,0]; CN[p-CB]=e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-9); z=np.zeros((k.sum(),nb),WW.dtype); np.put_along_axis(z,J[k],w[k].astype(WW.dtype),1); WW[p]=z
    print('long fur hung: %d of %d hairs carried anew, %d of them fully; eased %d times and %d put back'%(cnt[2],at,cnt[3],cnt[0],cnt[1])+' so that no hair sinks under his skin by more than %d%% of its length'%(100*sunk)+'; model points moved by at most %.2f cm so that he stands as before'%mv)
