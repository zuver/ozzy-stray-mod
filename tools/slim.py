"""slim.py: bone weights of many points in little memory. A point has at most eight of the 250 bones, so only those are kept; asked for some rows it answers with the full table for them.
The whole table for his coat would take 3.5 GB, this takes 0.2"""
import numpy as np
class Slim:
    dtype=np.dtype('f4')
    def __init__(s,n,bones,k=8): s.b=bones; s.i=np.zeros((n,k),'i2'); s.w=np.zeros((n,k),'f4')
    def __len__(s): return len(s.i)
    @property
    def shape(s): return len(s.i),s.b
    def __getitem__(s,r):
        i,w=s.i[r],s.w[r]; o=np.zeros((len(i),s.b),'f4'); a,c=np.nonzero(w); o[a,i[a,c]]=w[a,c]; return o
    def __setitem__(s,r,x):
        x=np.asarray(x,'f4'); a,c=np.nonzero(x); n=np.bincount(a,minlength=len(x)); m=int(n.max()) if len(x) else 0
        if m>s.i.shape[1]: e=m-s.i.shape[1]; s.i=np.pad(s.i,((0,0),(0,e))); s.w=np.pad(s.w,((0,0),(0,e)))      # room for a point with more bones than any before
        k=s.i.shape[1]; at=np.arange(len(a))-np.repeat(np.cumsum(n)-n,n); i=np.zeros((len(x),k),'i2'); w=np.zeros((len(x),k),'f4'); i[a,at]=c; w[a,at]=x[a,c]; s.i[r]=i; s.w[r]=w
    def bone(s,b):
        """the points this bone moves, in order, and how much"""
        a,c=np.nonzero((s.i==b)&(s.w!=0)); return a,s.w[a,c]
    def give(s,r,o): k=max(s.i.shape[1],o.i.shape[1]); e=k-s.i.shape[1]; s.i,s.w=[np.pad(x,((0,0),(0,e))) if e else x for x in (s.i,s.w)]; f=lambda x:np.pad(x,((0,0),(0,k-x.shape[1]))); s.i[r],s.w[r]=f(o.i),f(o.w)      # the weights of these rows are now those
    def take(s,r): o=Slim(0,s.b); o.i,o.w=s.i[r],s.w[r]; return o
def of(x): o=Slim(len(x),x.shape[1]); o[:]=x; return o
def join(L):
    k=max(x.i.shape[1] for x in L); f=lambda x:np.pad(x,((0,0),(0,k-x.shape[1]))); o=Slim(0,L[0].b); o.i=np.concatenate([f(x.i) for x in L]); o.w=np.concatenate([f(x.w) for x in L]); return o

FIRST=[np.zeros(0,'i8'),np.zeros(0,'i8')]      # bones that keep their place among the eight, and the bones on whose points they do (set by plant.py)
def rank(W):      # how strongly each bone holds each point when the eight are picked
    if not len(FIRST[0]): return W
    W=W.copy(); o=np.nonzero(W[:,FIRST[1]].sum(1)>.3)[0]
    for b in FIRST[0]: W[o,b]+=W[o,b]>=.004
    return W
import numba as nb
@nb.njit(parallel=True,cache=True)
def _blend(PI,PW,share,K,VI,VW,bones,least,first,on):
    n=len(PI); OI=np.zeros((n,8),np.int16); OW=np.zeros((n,8),np.float32); c=K.shape[1]
    for i in nb.prange(n):
        s=np.zeros(bones); a=share[i]
        for k in range(PI.shape[1]): s[PI[i,k]]+=PW[i,k]*(1-a)
        for j in range(c):
            for k in range(VI.shape[1]): s[VI[K[i,j],k]]+=VW[K[i,j],k]*a/c
        t=np.zeros(8,np.int64); m=0; e=0.
        for b in on: e+=s[b]
        if e>.3:
            for b in first:
                if s[b]>=least: t[m]=b; m+=1; OW[i,m-1]=s[b]; s[b]=0.
        for _ in range(8-m):      # the eight strongest, as trim() in fit_ozzy.py picks them
            b=-1; x=0.
            for k in range(bones):
                if s[k]>x:
                    x=s[k]; b=k
            if b<0 or x<least: break
            t[m]=b; m+=1; OW[i,m-1]=x; s[b]=0.
        o=np.argsort(t[:m]); w=OW[i,:m].copy(); e=0.
        for k in range(m): e+=w[k]
        for k in range(m): OI[i,k]=t[o[k]]; OW[i,k]=w[o[k]]/e
    return OI,OW
def blend(o,share,K,v,least=.004):
    """o: weights of some points; each takes this share from the mean of the skin points K instead. v: weights of the skin -> new weights, at most eight bones each"""
    r=Slim(0,o.b); r.i,r.w=_blend(o.i,o.w.astype('f8'),np.asarray(share,'f8'),np.asarray(K,'i8'),v.i,v.w.astype('f8'),o.b,least,*FIRST); return r
