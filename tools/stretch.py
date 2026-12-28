"""stretch.py: a long hair is tied to the skin at its root and to the skin its tip lies over. When he walks, sits or curls up those two move apart and the hair was pulled up to 6 cm longer.
relax() lets the whole hair follow its root just enough that none grows by more than LIMIT in any of these poses. Reads the poses from the player's own copy of Stray (orig/Anim)."""
import numpy as np, idlepose as IP, shorten
POSES=[('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',0),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',4),('CAT_Sit_Idle',0),('CAT_SitBalled_Idle',0),('CAT_Sleeping_Idle',0)]
LIMIT,SLACK,HEAD=1.2,.35,16.      # longest a hair may get, growth in cm nobody sees, and how far forward his head begins: its fur is left alone
def moves(S,name,key):
    G=lambda L:IP.glob(S['parents'],L); M=G(IP.locals_(S,name,False,keep=shorten.BONES,k=key))@np.linalg.inv(G([IP.mat(t[:4],t[4:7]) for t in S['local']])); f=np.diag([1,-1,1,1.]); return f@M@f
def put(p,W,M):      # points moved by the few bones that hold them
    k=np.argsort(-W,1)[:,:8]; w=np.take_along_axis(W,k,1).astype(float); o=np.zeros(p.shape)
    for j in range(8): m=M[k[:,j]]; o+=w[:,j,None]*(np.einsum('nij,nj->ni',m[:,:3,:3],p)+m[:,:3,3])
    return o
def relax(CV,CI,CWt,S,trim):
    """CWt holds one row of weights for each step of a hair, in blocks of whole hairs; it is changed in place"""
    MM=[moves(S,*p) for p in POSES]; b=0; changed=total=0; worst=[0,0]; ln=lambda c:np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)
    for c0,m,s in CI:
        done=0
        while done<m:
            B=CWt[b]; W=B[:]; n=len(W)//(s+1); assert n*(s+1)==len(W); a=c0+done*(2*s+2); c=CV[a:a+n*(2*s+2)].reshape(n,s+1,2,3).mean(2); g=np.nonzero((c[:,0,0]<HEAD)&(ln(c)>.6))[0]; done+=n; b+=1; total+=n
            if not len(g): continue
            c=c[g]; w=W.reshape(n,s+1,-1)[g]; r=np.repeat(w[:,:1],s+1,1); L0=ln(c); fl=lambda q:q.reshape(-1,q.shape[-1]); sh=c.shape
            A=[(put(fl(c),fl(w),M).reshape(sh),put(fl(c),fl(r),M).reshape(sh)) for M in MM]; lam=np.ones(len(g)); todo=np.ones(len(g),bool)      # blending two sets of weights blends the two places they lead to
            for l in np.linspace(0,1,11):
                L=np.max([ln(p*(1-l)+q*l) for p,q in A],axis=0); ok=todo&((L<=LIMIT*L0)|(L-L0<=SLACK)); lam[ok]=l; todo&=~ok
                if l==0: worst[0]=max(worst[0],(L-L0).max())
            worst[1]=max(worst[1],np.max([(ln(p*(1-lam[:,None,None])+q*lam[:,None,None])-L0).max() for p,q in A])); h=np.nonzero(lam>0)[0]; changed+=len(h)
            if len(h): W.reshape(n,s+1,-1)[g[h]]=trim(fl(w[h]*(1-lam[h,None,None])+r[h]*lam[h,None,None])).reshape(len(h),s+1,-1); B[:]=W
    assert b==len(CWt); print('hairs that follow their roots more',changed,'of',total,'| most a hair is pulled longer: before %.1f cm, now %.1f cm'%tuple(worst))
