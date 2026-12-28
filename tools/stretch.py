"""stretch.py: a long hair is tied to the skin at its root and to the skin its tip lies over. When he walks, sits or curls up those two move apart and the hair was pulled up to 6 cm longer.
relax() lets the whole hair follow its root just enough that none grows by more than LIMIT in any of these poses. Reads the poses from the player's own copy of Stray (orig/Anim)."""
import numpy as np, numba as nb, idlepose as IP, shorten
POSES=[('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',0),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',4),('CAT_Sit_Idle',0),('CAT_SitBalled_Idle',0),('CAT_Sleeping_Idle',0)]
LIMIT,SLACK,HEAD=1.2,.35,16.      # longest a hair may get, growth in cm nobody sees, and how far forward his head begins: its fur is left alone
def moves(S,name,key):
    G=lambda L:IP.glob(S['parents'],L); M=G(IP.locals_(S,name,False,keep=shorten.BONES,k=key))@np.linalg.inv(G([IP.mat(t[:4],t[4:7]) for t in S['local']])); f=np.diag([1,-1,1,1.]); return f@M@f
def eight(o):      # the eight strongest bones of each point
    if o.i.shape[1]<=8: return o.i.astype('i4'),o.w.astype('f8')
    k=np.argsort(-o.w,1,kind='stable')[:,:8]; return np.take_along_axis(o.i,k,1).astype('i4'),np.take_along_axis(o.w,k,1).astype('f8')
@nb.njit(parallel=True,cache=True)
def follow(c,g,I,W,M,limit,slack):
    """c: hairs, steps, 3; I,W: bones of every step; M: poses, bones, 3, 4 -> for each hair of g how far it must follow its root (0 to 1), and how much longer it got before and after"""
    s=c.shape[1]; out=np.zeros((len(g),3))
    for h in nb.prange(len(g)):
        i=g[h]; L0=0.
        for j in range(1,s): L0+=np.sqrt((c[i,j,0]-c[i,j-1,0])**2+(c[i,j,1]-c[i,j-1,1])**2+(c[i,j,2]-c[i,j-1,2])**2)
        p=np.zeros((len(M),s,3)); q=np.zeros((len(M),s,3)); r=i*s
        for a in range(len(M)):
            for j in range(s):
                for k in range(I.shape[1]):
                    for x in range(3):
                        m=M[a,I[r+j,k],x]; p[a,j,x]+=W[r+j,k]*(m[0]*c[i,j,0]+m[1]*c[i,j,1]+m[2]*c[i,j,2]+m[3]); m=M[a,I[r,k],x]; q[a,j,x]+=W[r,k]*(m[0]*c[i,j,0]+m[1]*c[i,j,1]+m[2]*c[i,j,2]+m[3])
        out[h,0]=1.
        for t in range(11):      # blending two sets of weights blends the two places they lead to
            l=t/10.; L=0.
            for a in range(len(M)):
                e=0.
                for j in range(1,s):
                    d=0.
                    for x in range(3): d+=((p[a,j,x]-p[a,j-1,x])*(1-l)+(q[a,j,x]-q[a,j-1,x])*l)**2
                    e+=np.sqrt(d)
                L=max(L,e)
            if t==0: out[h,1]=L-L0
            if L<=limit*L0 or L-L0<=slack or t==10: out[h,0]=l; out[h,2]=L-L0; break
    return out
def relax(CV,CI,CWt,S,trim):
    """CWt holds one row of weights for each step of a hair, in blocks of whole hairs; it is changed in place"""
    MM=np.stack([moves(S,*p) for p in POSES])[:,:,:3].copy(); b=0; changed=total=0; worst=[0,0]
    for c0,m,s in CI:
        done=0
        while done<m:
            B=CWt[b]; n=len(B)//(s+1); assert n*(s+1)==len(B); a=c0+done*(2*s+2); c=CV[a:a+n*(2*s+2)].reshape(n,s+1,2,3).mean(2).astype('f8'); g=np.nonzero((c[:,0,0]<HEAD)&(np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)>.6))[0]; done+=n; b+=1; total+=n
            if not len(g): continue
            o=follow(c,g,*eight(B),MM,LIMIT,SLACK); lam=o[:,0]; worst=[max(worst[0],o[:,1].max()),max(worst[1],o[:,2].max())]; h=np.nonzero(lam>0)[0]; changed+=len(h)
            if len(h): r=(g[h][:,None]*(s+1)+np.arange(s+1)).reshape(-1); l=np.repeat(lam[h],s+1)[:,None]; B[r]=trim(B[r]*(1-l)+B[np.repeat(g[h]*(s+1),s+1)]*l)
    assert b==len(CWt); print('hairs that follow their roots more',changed,'of',total,'| most a hair is pulled longer: before %.1f cm, now %.1f cm'%tuple(worst))
