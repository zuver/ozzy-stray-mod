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
    def take(s,r): o=Slim(0,s.b); o.i,o.w=s.i[r],s.w[r]; return o
def of(x): o=Slim(len(x),x.shape[1]); o[:]=x; return o
def join(L):
    k=max(x.i.shape[1] for x in L); f=lambda x:np.pad(x,((0,0),(0,k-x.shape[1]))); o=Slim(0,L[0].b); o.i=np.concatenate([f(x.i) for x in L]); o.w=np.concatenate([f(x.w) for x in L]); return o
