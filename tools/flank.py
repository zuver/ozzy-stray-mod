"""flank.py: sitting, his sides run in one line from his shoulders to his seat (4645, 5696). Stray's slim cat folds in there between ribs and haunches, and no bone moves its waist sideways: a point is as far out when he sits as when he stands.
So his body and coat are made a little wider together, smoothly, just where they come to lie in that dip. No hair is added and no bone weight changes: he moves as before."""
import numpy as np, drape, plant
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
ss=drape.ss; LINE=([0,4,9,13,17,20],[7.2,8.15,7.85,7.65,7.2,5.5])      # height over the underside of his seat, seen from behind and a little from above, and how wide each side should be there, cm
MOST=1.3; FADE=(20.,24.);      # his flanks only: higher up, on the edge of his back, it made a hump
UP=np.array([np.sin(.35),0,np.cos(.35)])
def seat(S,V,q,w): y=drape.put(V,q,w,drape.moves(S,'CAT_Sit_Idle',0)); return y,(y-[0,0,y[:,2].min()])@UP
def widen(S,V,q,w,CB,CI,BF,more=(),rounds=3):
    """V: all points of the finished cat, q and w: the bones of each, the first CB his skin; more: other sets of points in the same place. Changes them in place"""
    step(V,CB,CI,BF); nm=S['names']; bad=np.array([any(x in n for x in ('ail_','head','JNT','neck','elbow','wrist','hand','finger','arm','index','middle','ring','pinkie','thumb','Ankle','Toe','_Set')) for n in nm]); at=np.concatenate([CB+c+2*np.arange(m*(s+1)) for c,m,s in CI if s<10]); at=at[(w[at]*bad[q[at]]).sum(1)<.3]; skin=drape.put(V[:CB],q[:CB],w[:CB],drape.moves(S,'CAT_Sit_Idle',0)); fore=plant.legs(S); low=skin[(w[:CB]*np.isin(q[:CB],fore)).sum(1)<.05][:,2].min()      # not from his forepaws: how deep they stand changes with plant.py
    X,Z=np.arange(-20,13,.5),np.arange(4,32,.5); H=np.arange(0,22,.5); D=np.zeros((2,len(X),len(Z))); y,_=seat(S,V[at],q[at],w[at]); h=(y-[0,0,low])@UP; r=V[at]; ix=((r[:,0]-X[0])/.5).round().astype(int).clip(0,len(X)-1),((r[:,2]-Z[0])/.5).round().astype(int).clip(0,len(Z)-1)
    far=lambda o,s:np.array([np.percentile((o[k]*s)[o[k]*s>0],96) for t in H for k in [abs(h-t)<.6]]); side=y[:,1]>0; add=np.zeros(len(at)); B=[far(y[:,1],s) for s in (1,-1)]
    for _ in range(rounds):
        o=y[:,1]+np.where(side,1,-1)*add
        for a,s in enumerate((1,-1)):
            gap=(np.interp(H,*LINE)-far(o,s)).clip(0); g=np.interp(h,H,gap,left=0,right=0); k=(o*s>4.5); n=np.zeros(D[a].shape); t=n.copy(); np.add.at(n,(ix[0][k],ix[1][k]),1); np.add.at(t,(ix[0][k],ix[1][k]),g[k]); f=lambda u:gaussian_filter(u,(2.4,2.4)); D[a]=(D[a]+f(t)/np.maximum(f(n),1e-3)*(f(n)>.05)).clip(0,MOST)
        D=np.stack([gaussian_filter(x,(1.5,1.5)) for x in D]); add=field(r,D,X,Z)
    print('his sides filled out: '+' | '.join('%d: %.1f %.1f -> %.1f %.1f'%(H[i],B[0][i],B[1][i],*(far(y[:,1]+np.where(side,1,-1)*add,s)[i] for s in (1,-1))) for i in range(2,len(H),4))+' | most %.2f cm'%D.max())
    B=V[:CB].copy(); t=cKDTree(B); N=drape.normals(B,BF)
    for p in (V,*more):
        f=field(p,D,X,Z); k=np.nonzero(f*strap(p)>.01)[0]; j=t.query(p[k],workers=-1)[1]; h=((p[k]-B[j])*N[j]).sum(1) if p is V else np.zeros(len(k)); f[k]*=1-strap(p[k])*(1-ss(.35,1.7,h)); p[:,1]+=np.sign(p[:,1])*f
    return D
def strap(p): return ss(-8.5,-5.5,p[:,0])*(1-ss(6,9,p[:,0]))*ss(10,12,p[:,2])      # Stray's backpack is buckled around him here: his body stays as slim as it is and only the long fur over it comes out
def step(V,CB,CI,BF,x0=-9.,x1=-3.5):
    """across his back, just behind where the backpack ends, a strip of very short fur made a notch in the line of his back when he sits. There his coat gets as deep as it is in front of the strip and behind it"""
    B=V[:CB].copy(); N=drape.normals(B,BF); g=np.nonzero((np.linalg.norm(N,axis=1)>.5)&(B[:,2]>19)&(B[:,0]>x0-3)&(B[:,0]<x1+3))[0]; t=cKDTree(B[g]); at=np.concatenate([CB+c+np.arange(m*(s+1)*2) for c,m,s in CI if s<10]); at=at[(V[at,0]>x0-1.5)&(V[at,0]<x1+1.5)&(V[at,2]>21)]; j=g[t.query(V[at],workers=-1)[1]]; h=((V[at]-B[j])*N[j]).sum(1)
    X,A=np.arange(x0-1,x1+1.01,.5),np.radians(np.arange(-90,91,7.5)); i=((V[at,0]-X[0])/.5).round().astype(int); an=np.arctan2(V[at,1],V[at,2]-20.5); a=((an-A[0])/(A[1]-A[0])).round().astype(int).clip(0,len(A)-1); d=np.full((len(X),len(A)),np.nan)
    for u in range(len(X)):
        for v in range(len(A)):
            k=(i==u)&(a==v)
            if k.sum()>25: d[u,v]=np.percentile(h[k],93)
    for v in range(len(A)): k=~np.isnan(d[:,v]); d[:,v]=np.interp(X,X[k],d[k,v]) if k.sum()>2 else 0
    d=gaussian_filter(d,(.7,1.)); lo,hi=np.searchsorted(X,x0),np.searchsorted(X,x1); w=((X-x0)/(x1-x0)).clip(0,1)[:,None]; want=d[lo-1:lo+2].mean(0)*(1-w)+d[hi-1:hi+2].mean(0)*w; add=gaussian_filter((np.minimum(want,1.25)-d).clip(0,.9)*ss(x0-.5,x0+.5,X)[:,None]*(1-ss(x1-.5,x1+.5,X))[:,None],(.8,1.))
    from scipy.ndimage import map_coordinates as mc
    f=mc(add,np.stack([(V[at,0]-X[0])/.5,(an-A[0])/(A[1]-A[0])]),order=1,mode='constant')*ss(0,.25,h); V[at]+=N[j]*f[:,None]; m=len(A)//2; print('notch in his back filled: depth of his coat there, 30 degrees to his left, '+' '.join('%.1f'%x for x in d[:,m+4])+' -> '+' '.join('%.1f'%x for x in (d+add)[:,m+4])+' | most %.2f cm'%add.max())
def field(p,D,X,Z):
    from scipy.ndimage import map_coordinates as mc
    c=np.stack([(p[:,0]-X[0])/.5,(p[:,2]-Z[0])/.5]); o=np.where(p[:,1]>0,mc(D[0],c,order=1,mode='constant'),mc(D[1],c,order=1,mode='constant')); return o*ss(1.5,4.5,np.abs(p[:,1]))*(1-ss(FADE[0],FADE[1],p[:,2]))
