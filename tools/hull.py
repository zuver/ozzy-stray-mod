"""hull.py (run from fit_ozzy.py): how thick his coat is, seen from the side -> build/T_OzzyHull.png. In Stray his hairs cast no shadow themselves, that would cost as much as drawing them once more; his skin does it for them, puffed out by this much (ue_mats.py, M_OzzySkinB). Unreal draws it only into the shadow"""
import os,numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as gf; from PIL import Image
R=os.environ['OZZY_HOME']; X=(-60.,40.); Z=(-4.,46.); DEEP=6.; W,H=200,100      # the part of the side view it covers and the largest thickness, in cm: ue_mats.py uses the same numbers
def bake(V,CB,CI,SOFT):
    B=V[:CB]; assert X[0]<B[:,0].min() and B[:,0].max()<X[1] and Z[0]<B[:,2].min() and B[:,2].max()<Z[1],(B.min(0),B.max(0)); T=cKDTree(B); d_=[]; j_=[]
    for g,(a,m,s) in enumerate(CI):
        if g in SOFT or s>9: continue      # single hairs and whiskers
        p=V[CB+np.arange(a,a+m*(s+1)*2)].reshape(m,s+1,2,3).mean(2); d,j=T.query(p.reshape(-1,3),workers=6); d=d.reshape(m,s+1); k=d.argmax(1); d_.append(d[np.arange(m),k]); j_.append(j.reshape(m,s+1)[np.arange(m),k])
    d,j=np.concatenate(d_),np.concatenate(j_); c=B[j]; q=np.arange(CB); near=cKDTree(c).query(B,k=40,workers=6)[1]; t=np.median(d[near],1); n=cKDTree(c).query(B,workers=6)[0]; t[n>1.5]=0      # half of the hairs around reach further out than this
    w=np.histogram2d(B[:,2],B[:,0],bins=(H,W),range=(Z,X))[0]; g=np.histogram2d(B[:,2],B[:,0],bins=(H,W),range=(Z,X),weights=t)[0]; o=np.zeros((H,W)); full=np.zeros((H,W))
    for r in (1.2,3.,8.,30.): a,b=gf(g,r),gf(w,r); u=(full<.05)&(b>1e-4); o[u]=(a/np.maximum(b,1e-9))[u]; full=np.maximum(full,b)
    Image.fromarray(np.uint8(np.clip(o/DEEP,0,1)*255+.5)).convert('RGB').save(R+'/build/T_OzzyHull.png'); print('coat as his shadow sees it, cm: middle',np.median(t).round(2),'thickest',np.percentile(t,99).round(2)); return t
