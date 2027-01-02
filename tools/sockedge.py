"""The edges of his white socks. In photos and video every leg goes from solid white to solid black in one clean line, no hairs of the other colour mixed in (3412, 7989, 6273, video 6993 at 11.6 s).
Done on the finished coat: with other colours earlier on cards.py would deal all his fur anew"""
import numpy as np, ozzy_fields as F
from scipy.spatial import cKDTree
WHITE=(8,9,10,11); DARK=(0,1,2,3,4,6,7,14)
def zone(p):
    "hairs that grow on his legs"
    x,y,z=p.T; a=np.abs(x); return ((y>6.6)&(y<20)&(z<np.where(x<0,12.2,6.5))&(a>np.interp(z,[9.,12.],[.8,2.2])))|((y<-3.5)&(y>-14)&(z<np.where(x<0,10.5,5.))&(a>.8))
def clean(CV,CN,CU,CF,CI,POS,hs,P,C,light=1.05):
    """every hair on his legs is white or black by the place it grows (ozzy_fields.sockline), and those that reach over the edge end just behind it.
    The long white hairs of his belly end above his hind legs: over the black inside of them they looked like salt and pepper"""
    # P is his skin as it is now, C the same points on the body his markings are described on (his legs have been moved and shortened since)
    Q=np.asarray(P,float)-hs; Q=np.stack([Q[:,1],-Q[:,0],Q[:,2]],1); k=np.nonzero(Q[:,2]<17)[0]; T=cKDTree(Q[k]); D=(np.asarray(C,float)-Q)[k]
    def back(x): d,j=T.query(x.reshape(-1,3),k=4,workers=-1); w=1/(d+.05); w/=w.sum(1,keepdims=True); return x+(D[j]*w[...,None]).sum(1).reshape(x.shape)
    INV=np.argsort(POS); r=np.random.default_rng(4101); CV,CN,CU=list(CV),list(CN),list(CU); n=dict(white=0,black=0,cut=0,belly=0)
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i]).reshape(m,s+1,2,3); c=v.mean(2)-hs; q=np.stack([c[...,1],-c[...,0],c[...,2]],2); p=q[:,0].copy(); low=np.nonzero((p[:,2]<15)&(p[:,1]>-15))[0]
        if not len(low): continue
        p[low]=back(p[low]); on=np.zeros(m,bool); on[low]=zone(p[low])
        by=(p[:,2]>=9.5)&(p[:,2]<14)&(np.abs(p[:,0])>1.)&(p[:,1]>-1)&(p[:,1]<12)&~on&(q[...,2].min(1)<10.2)
        if not (on|by).any(): continue
        h=(np.asarray(CF[i])[:,0]-c0)//(2*s+2); u=np.asarray(CU[i]); uv=u.reshape(len(h),-1,2).mean(1); k=np.maximum(np.bincount(h,minlength=m),1); t=np.stack([np.bincount(h,uv[:,j],m)/k for j in (0,1)],1)
        ce=INV[(np.floor(t[:,0]%1*8)+8*np.floor((1-t[:,1]%1)*2)).astype(int).clip(0,15)]; one=t[:,0]>=4; w=np.isin(ce,WHITE); d=np.isin(ce,DARK); new=ce.copy(); on&=~one&(w|d); by&=w&~one
        o=np.nonzero(on)[0]; f=np.ones(m)
        if len(o):
            go=F.sockline(p[o]); tw=o[go&d[o]]; tb=o[~go&w[o]]; new[tw]=r.choice([9,9,9,10],len(tw)); new[tb]=r.choice([0,1,1,14],len(tb)); n['white']+=len(tw); n['black']+=len(tb)
            N=np.asarray(CN[i]).reshape(m,-1,3).copy(); N[tw]+=[0,0,light]
            if len(tb): b=o[~go&d[o]]; N[tb]=N[b[cKDTree(p[b]).query(p[tb])[1]]] if len(b) else N[tb]-[0,0,.5]
            N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6); CN[i]=N.reshape(np.asarray(CN[i]).shape)
            a=np.linspace(0,1,25); j=np.minimum((a*s).astype(int),s-1); e=(a*s-j)[None,:,None]; g=back(q[o][:,j]*(1-e)+q[o][:,j+1]*e); x=F.sockline(g.reshape(-1,3)).reshape(len(o),-1)!=go[:,None]; x&=zone(g.reshape(-1,3)).reshape(x.shape)
            L=np.maximum(np.linalg.norm(np.diff(c[o],axis=1),axis=2).sum(1),1e-6); z=x.any(1); f[o]=np.where(z,np.clip(a[x.argmax(1)]+r.uniform(.05,.28,len(o))/L,.15,1),1); n['cut']+=int((f[o]<1).sum())
        b=np.nonzero(by)[0]
        if len(b): zb=q[b][...,2]; top=zb[:,0]; f[b]=np.clip((top-np.minimum(r.uniform(10.0,11.0,len(b)),top-.5))/np.maximum(top-zb.min(1),.01),.12,1); n['belly']+=int((f[b]<1).sum())
        if (f<1).any(): v=v.copy(); root=v[:,:1].mean(2,keepdims=True); k=np.nonzero(f<1)[0]; mid=v[k].mean(2,keepdims=True); v[k]=root[k]+(mid-root[k])*f[k][:,None,None,None]+(v[k]-mid); CV[i]=v.reshape(np.asarray(CV[i]).shape)
        if (new!=ce).any(): A,B=POS[new],POS[ce]; sh=np.stack([(A%8-B%8)/8.,-(A//8-B//8)*.5],1); CU[i]=(u.reshape(len(h),-1,2)+sh[h][:,None]).reshape(u.shape)
    print('edges of his socks: hairs made white %(white)d, black %(black)d, ending at the edge %(cut)d, belly hairs above his legs %(belly)d'%n); return CV,CN,CU
