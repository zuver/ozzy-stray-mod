"""eyeclear.py: no hair hangs over his eyes, also not for a camera that looks up at him. Stray's camera sits lower than a person who takes a photo, and the velvet beside his nose then cut a ragged notch into the inner corner of his left eye (2975, 8722 and the videos show a clean edge there).
Each hair near an eye is looked at from the front and from two places below; where it would cross the opening, or the bare skin in the inner corner, it ends before that. A hair whose root is already in the way, because his nose is, stays"""
import numpy as np, eyeshape as ES
VIEWS=((0,0),(0,-10),(0,-20)); FRONT=23.05      # degrees round him and up; how far forward his eyeball lies
def over(c,side,az,el):
    a,e=np.radians(az),np.radians(el); d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]); t=(c[...,0]-FRONT)/d[0]; u=(c[...,1]-t*d[1])*side-ES.EYE[0]; v=c[...,2]-t*d[2]-ES.EYE[2]
    lim=np.interp(np.mod(np.arctan2(v,u),2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]]); return ((np.hypot(u,v)<lim-.01)|((ES.inpoly(u,v,ES.TEAR,-.06)|ES.inpoly(u,v,ES.SLIVER,-.02)) if el>-15 else False))&(c[...,0]>FRONT-.15)
FLAT=.40      # how much of its height the fur on the side of his nose keeps where it faces an eye
def flat(CV,CN,CI,hs):
    "the velvet on the side of his nose lies close, so that from the other side of his face the far eye has a clean edge (IMG_6192, IMG_6856)"
    n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); v=dip(v,hs,v[:,0].mean(1)) if s<9 else v; CV[i]=v.reshape(-1,3); q=v[:,0].mean(1)-hs; a=np.abs(q[:,1]); d=np.hypot(a-ES.EYE[0],q[:,2]-ES.EYE[2]); k=np.nonzero((q[:,0]>22.3)&(a>.45)&(a<1.75)&(d<1.7))[0]
        if not len(k) or s>=9: continue
        N=np.asarray(CN[i],float).reshape(m,s+1,2,3)[k,0].mean(1); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); w=np.clip((1.7-d[k])/.3,0,1)*np.clip((a[k]-.45)/.25,0,1)*np.clip((1.75-a[k])/.25,0,1)
        h=((v[k]-v[k][:,:1].mean(2,keepdims=True))*N[:,None,None]).sum(-1); v[k]-=((1-FLAT)*w[:,None,None]*np.maximum(h,0))[...,None]*N[:,None,None]; n+=len(k); CV[i]=v.reshape(-1,3)
    print('hairs laid flat beside his nose',n); return CV
def trim(CV,CI,hs):
    n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); q=v[:,0].mean(1)-hs; k=np.nonzero((q[:,0]>21.5)&(np.hypot(np.abs(q[:,1])-ES.EYE[0],q[:,2]-ES.EYE[2])<1.70))[0]
        if not len(k) or s>=9: continue      # whiskers and brows, which really hang there, have nine parts or more
        t=np.linspace(0,s,4*s+1); a=np.minimum(t.astype(int),s-1); f=(t-a)[None,:,None,None]; p=v[k][:,a]*(1-f)+v[k][:,a+1]*f-hs; keep=np.ones(len(k))
        for side in (1,-1):
            j=np.nonzero(q[k,1]*side>0)[0]
            for az,el in VIEWS:
                h=over(p[j],side,az*side,el).any(2); b=h.any(1)&~h[:,0]; keep[j[b]]=np.minimum(keep[j[b]],np.clip((h[b].argmax(1)-1.)/(4*s),.05,1))
            z=q[k[j]]; U,V=np.abs(z[:,1])-ES.EYE[0],z[:,2]-ES.EYE[2]; bare=(ES.inpoly(U,V,ES.TEAR,.0)|ES.inpoly(U,V,ES.SLIVER,.0))&((ES.inpoly(U,V,ES.TEAR,-.10)&(V>-.60))|(np.random.default_rng(5700+i*2+side).random(len(j))<.55)); keep[j[bare]]=.05      # the skin in the corners is bare, with a few short hairs along its edges and at its lower end (3984, 2975)
        b=keep<1
        if not b.any(): continue
        r=v[k[b]][:,:1].mean(2,keepdims=True); c=v[k[b]].mean(2,keepdims=True); w=v[k[b]]-c; v[k[b]]=r+(c-r)*keep[b][:,None,None,None]+w*np.where(keep[b]<.25,.05,np.maximum(keep[b],.4))[:,None,None,None]; n+=int(b.sum()); CV[i]=v.reshape(-1,3)
    print('hairs that no longer hang over his eyes',n); return CV
def ball(u,v,C=[]):
    "how far forward his eyeball lies, from the eye centre outward and up"
    if not C:
        import os,eyeball as EB; from scipy.interpolate import LinearNDInterpolator
        e=np.load(os.environ['OZZY_HOME']+'/ozzy_src/parts.npz')['eyeL'].astype(float); e=np.stack([-e[:,1],e[:,0],e[:,2]],1); c=(e.min(0)+e.max(0))/2; b=EB.ball(np.zeros(3),1)[0]*(np.ptp(e[:,2])/2/1.06*.93); a=np.radians(12); b=np.stack([b[:,0]*np.cos(a)+b[:,1]*np.sin(a),-b[:,0]*np.sin(a)+b[:,1]*np.cos(a),b[:,2]],1)+c; b=b[b[:,0]>c[0]-.05]; C.append(LinearNDInterpolator(np.c_[b[:,1]-ES.EYE[0],b[:,2]-ES.EYE[2]],b[:,0]))
    return np.nan_to_num(C[0](u,v),nan=22.75)
def lower(p,hs):
    "slides the finished upper lids, skin and fur alike, from the wide open eye he is modelled with down to the line they have most of the time (eyeshape.SEEN); fades out .8 cm above them"
    o=np.asarray(p,float).copy(); q=o.reshape(-1,3)-hs; i=np.nonzero((q[:,0]>21.)&(np.hypot(np.abs(q[:,1])-ES.EYE[0],q[:,2]-ES.EYE[2])<1.7))[0]; u=np.abs(q[i,1])-ES.EYE[0]; v=q[i,2]-ES.EYE[2]; r=np.maximum(np.hypot(u,v),1e-6); th=np.mod(np.arctan2(v,u),2*np.pi); f=lambda R:np.interp(th,np.radians(np.arange(0,361,5)),np.r_[R,R[0]]); a,b=f(ES.WIDE),f(ES.SEEN)
    w=1-np.clip((r-a)/.8,0,1); w=w*w*(3-2*w); n=np.where(r<a,r*b/a,r-(a-b)*w); U,V=u*n/r,v*n/r; e=o.reshape(-1,3); e[i,0]+=(ball(U,V)-ball(u,v))*w; e[i,1]=np.sign(q[i,1])*(ES.EYE[0]+U); e[i,2]=hs[2]+ES.EYE[2]+V; return e.reshape(o.shape)
def dip(p,hs,root=None):
    """the hollow of the tear corner: beside the inner corner his skin stood up to 2 mm too far forward and cut a step into the far eye when he was seen from the other side. Moves skin points back into it (root=None), or hairs as far as their roots go"""
    o=np.asarray(p,float).copy(); q=(o if root is None else np.asarray(root,float))-hs; u=np.abs(q[...,1])-ES.EYE[0]; v=q[...,2]-ES.EYE[2]; c=lambda a,b,x:np.clip((x-a)/(b-a),0,1)
    r=np.hypot(u,v)-np.interp(np.mod(np.arctan2(v,u),2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]]); far=np.maximum(q[...,0]-(23.72+1.5*np.maximum(r,0)),0)*(q[...,0]<25)
    d=far*c(-.02,.02,r)*c(.42,.15,r)*c(-.30,-.48,u)*c(-.62,-.48,v)*c(.16,.0,v); i=np.nonzero((q[...,0]>21.8)&(r>-.05)&(r<.45)&(v>-.05)&(q[...,0]<25))      # the upper lid, not the slope of his nose beside it, grows thin toward its edge: it stood 3 to 4 mm in front of the eyeball there, and on his right a lump of it hung into the opening for anyone looking from above
    d[i]=np.maximum(d[i],np.maximum(q[i][...,0]-ball(u[i],v[i])-.04-1.3*np.maximum(r[i],0),0)*c(.45,.30,r[i])*c(-.05,.08,v[i])*c(-.62,-.38,u[i])); o[...,0]-=d if root is None else d.reshape(d.shape+(1,)*(o.ndim-1-d.ndim)); return o
def web(P,T,hs):
    """which skin triangles to keep: big ones left over from the eye socket, stretched across the opening behind the eyeball, came out in front of it in the inner corner of his right eye and made that eye 7 % smaller than the left one"""
    q=P[T]-hs; u=np.abs(q[...,1])-ES.EYE[0]; v=q[...,2]-ES.EYE[2]; r=np.hypot(u,v)-np.interp(np.mod(np.arctan2(v,u),2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]])
    a=.5*np.abs((u[:,1]-u[:,0])*(v[:,2]-v[:,0])-(u[:,2]-u[:,0])*(v[:,1]-v[:,0])); off=(q[...,0].min(1)>22.2)&(((r.mean(1)<-.05)&(r.min(1)<-.15)&(a>.0008))|(r.min(1)<-.30)); print('socket pieces taken out of the opening',int(off.sum())); return ~off
