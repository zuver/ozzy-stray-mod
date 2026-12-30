"""reshape Ozzy's head to the measured photos. warp(p) works on any points in Ozzy's source frame"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import numpy as np
from scipy.interpolate import RBFInterpolator
R=OZ; _Z=np.load(R+'/ozzy_src/solve.npz'); _n=list(_Z['names']); _S,_I=_Z['S'],_Z['I']; _co=np.load(R+'/ozzy_src/surf.npz')['co']; A,D=[],[]
def add(p,d,sym=True):
    p,d=np.array(p,float),np.array(d,float); A.append(p); D.append(d)
    if sym and abs(p[0])>1e-6: A.append(p*[-1,1,1]); D.append(d*[-1,1,1])
_l=_co[(_co[:,0]>.3)&(_co[:,1]<-15)]; snap=lambda p:_l[np.argmin(np.linalg.norm(_l-p,axis=1))]
_h=_l[(_l[:,0]>1.5)&(_l[:,0]<1.75)&(_l[:,1]<-17)]; jn=_h[_h[:,2].argmax()]; print('ear/crown junction',jn.round(2))
eS=np.array([_l[_l[:,2].argmax()],jn,snap(_I[_n.index('ob')])]); eT=np.array([_S[_n.index(n)] for n in ('tip','ib','ob')]); eT[1,2]-=.25; eT[0,0]+=.2; eT[2,0]+=.12; eT[2]+=np.array([.12,1.3,-.4])      # the outer corner sits further back than the front photos can tell: from the side the opening of his ear is as wide as in 6273 and 6536
_nr=lambda Q:(lambda v:v/np.linalg.norm(v))(np.cross(Q[1]-Q[0],Q[2]-Q[0])); _B=lambda Q:np.stack([Q[1]-Q[0],Q[2]-Q[0],_nr(Q)],1); _M=_B(eT)@np.linalg.inv(_B(eS)); earmap=lambda p:(p-eS[0])@_M.T+eT[0]
for p,q in zip(eS,eT): add(p,q-p)
_e=_l[(_l[:,2]>30.6)&(_l[:,0]>2.3)&(_l[:,1]>-21.6)]; _r=np.random.default_rng(1)
for p in _e[_r.choice(len(_e),26,replace=False)]: add(p,earmap(p)-p)
# whole ear rides with its three corners
em=np.array([-.05,-1.15,0]); print('ear moves',(eT-eS).round(2).tolist())
for n in ('inn','out','bot'): add(_I[_n.index(n)],[0,0,0])                      # lids stay on the eyeballs
for p in ((1.95,-23.95,26.35),(2.0,-22.4,25.8),(1.3,-22.6,25.0),(2.6,-22.6,25.0)): add(p,[0,0,0])
for n,k in (('ns',.6),('nb',.5),('mo',.5),('chin',.7)): d=(_S[_n.index(n)]-_I[_n.index(n)])*k; add(_I[_n.index(n)],d)
# midline, photo contour averaged over 6536, 6273 and 0619, minus the depth of his fur
PC=np.array([(-26.28,24.0),(-26.0,24.6),(-25.5,25.2),(-25.32,25.7),(-25.28,26.28),(-25.26,26.8),(-25.12,27.3),(-24.56,28.16),(-23.9,28.77),(-23.14,29.36),(-22.28,29.86)]); fur=np.array([.03,.05,.08,.12,.2,.26,.3,.36,.38,.4,.42]); t=np.gradient(PC,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nr=np.stack([-t[:,1],t[:,0]],1); SK=PC-nr*fur[:,None]
def arc(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
m=_co[(np.abs(_co[:,0])<.10)&(_co[:,1]<-19.6)&(_co[:,2]>23.8)]; hs=np.arange(24.0,29.9,.12); ours=[]
for h in hs:
    j=np.abs(m[:,2]-h)<.1
    if j.any(): ours.append((m[j][:,1].min(),h))
ours=np.array(ours); a,b=arc(ours),arc(SK); ib=np.argmin(abs(ours[:,1]-26.33)); jb=4.35; bb=np.interp(jb,np.arange(len(b)),b); at=lambda P,l,s:np.array([np.interp(s,l,P[:,0]),np.interp(s,l,P[:,1])])
for f in np.linspace(.12,1,6): p,q=at(ours,a,a[ib]*f),at(SK,b,bb*f); add([0,*p],[0,*(q-p)])
for f in np.linspace(.18,1,6):
    p,q=at(ours,a,a[ib]+(a[-1]-a[ib])*f),at(SK,b,bb+(b[-1]-bb)*f); d=q-p; add([0,*p],[0,*d])
    for x,k in ((1.0,.95),(1.9,.72 if f<.4 else .85)):
        j=np.argmin(np.linalg.norm(_co-np.array([x,p[0]+.12*x*x,p[1]-.05*x*x]),axis=1)); add([x,*_co[j][1:]],[0,*(d*k)])
print('forehead moves (y,z):',[tuple(np.round(d[1:],2)) for p,d in zip(A,D) if p[0]==0][-6:])
for y in (-14.5,-16.5):
    for w in np.linspace(0,2*np.pi,10,endpoint=False): add([5*np.sin(w),y,24+6*np.cos(w)],[0,0,0],False)

for p,d in (((3.4,-20.5,23.6),(.75,-.25,0)),((3.5,-18.6,24.6),(.8,-.3,0)),((3.1,-22.3,24.0),(.38,-.15,0)),((2.7,-21.3,21.9),(.5,-.25,-.1)),((3.4,-20.8,26.0),(.35,-.3,0))): add(p,d)
for p,d in (((0,-25.75,22.9),(0,-.05,0)),((0,-25.58,22.3),(0,-.06,0)),((0,-25.2,21.7),(0,-.10,0)),((0,-24.7,21.1),(0,-.10,0)),((.7,-25.3,22.2),(.02,-.06,0)),((.7,-24.8,21.6),(.05,-.09,0))): add(p,d)
add((2.6,-22.8,22.6),[.1,-.2,0]); add((3.6,-18.5,26.5),em*.5); add((0,-20.3,29.65),[0,-1.3,-.6]); add((1.0,-20.3,29.7),[0,-1.3,-.55]); add((0,-18.4,29.7),[0,-.6,-.75]); add((1.6,-18.6,29.6),[0,-.6,-.6]); add((0,-16.6,29.2),[0,-.2,-.5])
A=np.array(A); D=np.array(D); _,u=np.unique(A.round(2),axis=0,return_index=True); A,D=A[u],D[u]; _f=RBFInterpolator(A,D,kernel='linear',smoothing=.02)
def chest(q):
    """fill the hollow under the chin: the front of the chest and throat come forward up to 2.9 cm"""
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); q=q.copy(); x,y,z=q.T; q[:,1]-=2.9*s_(7.0,12.5,z)*s_(22.0,18.6,z)*s_(1,0,(np.abs(x)-1.2)/np.interp(z,[9.5,13.5],[1.7,4.2]))*s_(-6.5,-10.5,y)*s_(-24.0,-21.5,y); return q
import eyeshape as ES, mouth as MO
def nose(q):
    """his nose, measured from photos, is 1.6 cm across the wings and 0.55 cm from crest to lip, smaller than the source head's"""
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); q=q.copy(); i=np.nonzero((q[:,1]<-24.2)&(np.abs(q[:,0])<1.9)&(q[:,2]>22.3)&(q[:,2]<25.6))[0]
    if len(i): x,y,z=q[i].T; w=s_(1.85,1.05,np.abs(x))*s_(-24.2,-24.9,y); q[i,0]=x*(1-.17*w*s_(22.9,23.6,z)*s_(25.5,24.5,z)); q[i,2]=z+w*np.interp(z,[22.45,23.24,24.10,24.95],[0,.25,-.07,0])
    return q
def warp(p):
    s=np.shape(p); q=chest(nose(ES.reshape(np.asarray(p,float).reshape(-1,3)))); i=np.nonzero(q[:,1]<-14)[0]; e=q[i]; c=e.copy(); c[:,1]=np.minimum(c[:,1],-14); far=np.maximum(np.linalg.norm(c-[0,-22,26],axis=1)/8.5,1)[:,None]; c=(c-[0,-22,26])/far+[0,-22,26]; t=np.clip((-14-e[:,1])/3.5,0,1); q[i]=e+_f(c)*(t*t*(3-2*t))[:,None]; 
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    ax=eT[0]-(eT[1]+eT[2])/2; H=np.linalg.norm(ax); ax=ax/H; ac=eT[2]-eT[1]; ac=ac-ac@ax*ax; ac/=np.linalg.norm(ac)      # blunt, rounded ear tips
    for sg in (1,-1):
        o=q*[sg,1,1]-(eT[1]+eT[2])/2; h=o@ax/H; k=(h>.35)&(h<1.2)&(q[:,0]*sg>1.5)&(q[:,1]<-15); hh=h[k]; mid=np.interp(hh,[.35,1.],[0,0]); d=o[k]@ac-mid; g=.17*np.exp(-((hh-.88)/.13)**2); q[k]+=(d*g)[:,None]*ac*[sg,1,1]
        # outline traced from front photos: the outer edge bows out at mid height, the inner edge runs in sooner, and the tip is round instead of a corner
        o=q*[sg,1,1]-(eT[1]+eT[2])/2; h=o@ax/H; k=np.nonzero((h>.33)&(h<1.25)&(q[:,0]*sg>1.5)&(q[:,1]<-15))[0]; v=[.33,.45,.55,.65,.75,.85,.95,1.02]; hh=h[k]; u=o[k]@ac
        lo,hi=np.interp(hh,v,[-1.2,-1.07,-.97,-.88,-.72,-.55,-.29,-.15]),np.interp(hh,v,[1.4,1.25,1.10,.90,.79,.70,.53,.48]); t=np.clip((u-lo)/(hi-lo),0,1)
        q[k]+=((np.interp(hh,v,[0,.04,.11,.19,.18,.11,-.04,-.08])*(1-t)+np.interp(hh,v,[0,.07,.17,.25,.23,.17,.17,.14])*t)[:,None]*ac-(.55*H*np.maximum(hh-.94,0)+.12*s_(.86,1.,hh)*(2*t-1)**2)[:,None]*ax)*[sg,1,1]
    return MO.mouth(q).reshape(s)
def earh(q):
    """height up the ear, 0 at the base and 1 at the tip (nan elsewhere), and the side"""
    a=eT[0]-(eT[1]+eT[2])/2; H=np.linalg.norm(a); sg=np.where(q[:,0]>0,1,-1); o=q*np.stack([sg,np.ones(len(q)),np.ones(len(q))],1)-(eT[1]+eT[2])/2; h=o@a/H/H; return np.where((np.abs(q[:,0])>1.5)&(q[:,1]<-15)&(h>.05),h,np.nan),sg
def earopen(Wc,tri):
    """0..1 per vertex: the hollow front of each ear, thin bare skin in the photos. Wc is the reshaped surface"""
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); f=np.cross(Wc[tri[:,1]]-Wc[tri[:,0]],Wc[tri[:,2]]-Wc[tri[:,0]]); n=np.zeros_like(Wc); [np.add.at(n,tri[:,i],f) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    o=_nr(eT)*1.; o=o*(1 if o[1]<0 else -1); sg=np.where(Wc[:,0]>0,1,-1); fo=n[:,0]*sg*o[0]+n[:,1]*o[1]+n[:,2]*o[2]; h=np.nan_to_num(earh(Wc)[0],nan=0.); return s_(.25,.50,fo)*s_(.08,.20,h)*s_(.97,.84,h)
def earhollow(Wc,tri):
    """0..1 per vertex: the lowest part of each ear, deep behind its opening, where earopen() has already ended. Brown skin as well (2975)"""
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); f=np.cross(Wc[tri[:,1]]-Wc[tri[:,0]],Wc[tri[:,2]]-Wc[tri[:,0]]); n=np.zeros_like(Wc); [np.add.at(n,tri[:,i],f) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    o=_nr(eT)*1.; o=o*(1 if o[1]<0 else -1); fo=(n*np.stack([np.where(Wc[:,0]>0,1,-1),np.ones(len(Wc)),np.ones(len(Wc))],1))@o; q=Wc*np.stack([np.where(Wc[:,0]>0,1,-1),np.ones(len(Wc)),np.ones(len(Wc))],1); m=(eT[1]+eT[2])/2; a=eT[0]-m; h=(q-m)@a/(a@a); d=(q-eT[0])@o
    return s_(-.35,-.75,d)*s_(-2.4,-1.9,d)*s_(-.06,.05,h)*s_(.45,.30,h)*s_(.15,.40,fo)*(q[:,0]>1.9)*(q[:,1]<-15)      # only what faces forward: the back of his ears is black fur
def earacross(q):
    """how far each point lies from the inner edge of its ear (0) towards the outer corner (1)"""
    p=q*np.stack([np.where(q[:,0]>0,1,-1),np.ones(len(q)),np.ones(len(q))],1); return np.linalg.solve(np.stack([eT[0]-eT[1],eT[2]-eT[1],_nr(eT)],1),(p-eT[1]).T)[1]
def earwithin(Wc,tri):
    """0..1 per vertex: where the brown skin begins. The fold along the inner edge is brown as well where it faces forward; only the part that turns toward his crown is black, a fifth of the ear as seen from the front (2975, 7943, 7997)"""
    s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); a=earacross(Wc); f=np.cross(Wc[tri[:,1]]-Wc[tri[:,0]],Wc[tri[:,2]]-Wc[tri[:,0]]); n=np.zeros_like(Wc); [np.add.at(n,tri[:,i],f) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    return np.maximum(s_(.05,.20,a),.85*s_(.35,.80,earfacing(Wc,n))*s_(-.14,-.06,a))
def earfacing(p,n):
    """how much a point with normal n faces the open side of its ear: 1 straight at it, 0 across, less behind"""
    o=_nr(eT)*1.; o=o*(1 if o[1]<0 else -1); return (n*np.stack([np.where(p[:,0]>0,1,-1),np.ones(len(p)),np.ones(len(p))],1))@o
def earrim(q):
    """1 on the thin black rim along the outer edge of each ear and all over its tip, 0 where the brown skin shows (2975, 7997)"""
    h=np.nan_to_num(earh(q)[0],nan=0.); o=np.interp(h,[.15,.45,.55,.65,.75,.85,.95],[.86,.64,.57,.51,.43,.335,.24])-earacross(q); s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); return np.maximum(s_(.12,.03,o)*s_(.10,.25,h),s_(.76,.92,h))
def strands(G):          # move each hair with its root, following only part of the bend so hairs keep their shape
    r=warp(G[:,0]); o=G+(r-G[:,0])[:,None]; k=np.nonzero(G[:,0,1]<-15)[0]; g=G[k]; e=.12; J=np.stack([(warp(g[:,0]+np.eye(3)[a]*e)-warp(g[:,0]-np.eye(3)[a]*e))/(2*e) for a in range(3)],2)
    u,_,v=np.linalg.svd(J); Q=u@v; bad=np.linalg.det(Q)<0; Q[bad]=np.eye(3); o[k]=r[k][:,None]+np.einsum('nij,npj->npi',Q,g-g[:,:1]); return o      # turn each hair with the skin under it

