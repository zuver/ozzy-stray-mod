"""Ozzy's toes. The skin his fur grows from ends in four smooth mittens: this splits it into small triangles there and shapes four toes on each foot, as in 5623, 7989 and 8190.
Points are cm in his own frame: his left +x, forward -y, up z"""
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
TOES=((-1.38,.55),(-.50,.05),(.50,.05),(1.38,.55))      # how far each toe lies to the side, and how far it stays behind the longest
FEET=[]
def find(co):
    """the middle line and the foremost point of each foot"""
    low=co[co[:,2]<1.2]; FEET[:]=[((p[:,0].min()+p[:,0].max())/2,p[:,1].min()) for sx in (1,-1) for sy in (-1,1) for p in [low[(low[:,0]*sx>0)&(low[:,1]*sy>0)]]]; print('feet, middle and tip',np.round(FEET,2).tolist())
def local(p):
    """points measured from the middle and the tip of the foot they belong to: side, back from the tip, up"""
    F=np.array(FEET); k=2*(p[:,0]<0)+(p[:,1]>0); return np.stack([p[:,0]-F[k,0],p[:,1]-F[k,1],p[:,2]],1),k
def zone(p): l,_=local(p); return ss(2.75,1.75,l[:,1])*ss(2.7,2.1,l[:,2])*(l[:,1]>-1.5)      # 1 on the toes, 0 on the rest of the leg
def _toe(l,s): return np.array([(l*.72,2.9,1.28),(l*.93,1.15+s,1.20),(l,.54+s,.55)]),np.array([.56,.58,.54])
def toes(l):
    """distance from each of the four toes"""
    out=[]
    for a in TOES:
        c,r=_toe(*a); d=np.full(l.shape[:-1],9.)
        for i in (0,1): v=c[i+1]-c[i]; t=(((l-c[i])@v)/(v@v)).clip(0,1); d=np.minimum(d,np.linalg.norm(l-c[i]-t[...,None]*v,axis=-1)-(r[i]+(r[i+1]-r[i])*t))
        out.append(d)
    return np.stack(out,-1)
def groove(p): l,_=local(p); d=np.sort(toes(l),-1); return ss(.20,.03,d[:,1]-d[:,0])*ss(1.55,.95,l[:,1])*ss(1.55,1.15,l[:,2])*ss(.0,.25,l[:,2])      # 1 deep between two toes, only at the front of the paw: the top is one smooth dome (7997, 8264)
def flow(p): l,_=local(p); a=np.array(TOES); k=toes(l).argmin(-1); return np.stack([a[k,0]*.16,-1+.75*ss(1.0,.2,l[:,1]),-.25-.55*ss(1.4,.3,l[:,1])-.7*ss(.9,.1,l[:,1])],1)      # the fur runs down along each toe and rounds its end
def _solid(l): core=(np.linalg.norm((l-[0,2.35,.80])/[1.70,2.0,1.08],axis=-1)-1)*.95; d=np.concatenate([toes(l),core[...,None]],-1); k=.07; return -k*np.log(np.exp(-(d-d.min(-1,keepdims=True))/k).sum(-1))+d.min(-1)
# his soles from below: one large pad with three lobes behind, four toe pads in front of it, white skin and hair between them. Mauve-brown, the toe pads lighter than the large one, half covered by the hair (IMG_9170, 3412)
MAIN=((0,2.02,.36),(0,2.45,.50),(-.50,2.58,.36),(.50,2.58,.36),(0,2.72,.34))      # side, back from the tip, radius
TOEPAD=((-1.24,1.44,.30,.44),(-.46,.92,.33,.47),(.46,.92,.33,.47),(1.24,1.44,.30,.44))      # side, back, half width, half length
def pad(l):
    """distance in cm from the edge of the nearest pad, negative on a pad"""
    return np.minimum(main_(l),toe_(l))
def main_(l): m=np.stack([np.hypot(l[...,0]-x,l[...,1]-y)-r for x,y,r in MAIN],-1); return -.09*np.log(np.exp(-m/.09).sum(-1))
def toe_(l): return np.stack([(np.hypot((l[...,0]-x)/a,(l[...,1]-y)/b)-1)*min(a,b) for x,y,a,b in TOEPAD],-1).min(-1)
SU,SV,SW_,SH=.012,.745,.164,.196      # the corner and size of the piece of the texture that all four soles share (v from the top): 336 x 400 of its 2048 pixels
def under(P,T): c=P[T].mean(1); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return (n[:,2]<-.45)&(c[:,2]<1.0)&(np.abs(c[:,1])<14)&(local(c)[0][:,1]<5.3)
def sole_uv(p): l,_=local(p); return np.stack([SU+SW_*(l[:,0]+2.3)/4.6,1-(SV+SH*(l[:,1]+.15)/5.476)],1)
def paint(im):
    """draws the soles into a skin texture (rows from the top, sRGB 0 to 1): mauve-brown pads with a darker rim, pale skin between them. Brighter here than he looks: the skin material shows dark skin at a third to two thirds.
    Judge them in Stray while he runs (large pad a tenth, toe pads a sixth as bright as the white fur); in the lab no light comes from below and they are black"""
    N=len(im); y0,x0,h,w=[int(round(v*N)) for v in (SV,SU,SH,SW_)]; Y,X=np.mgrid[0:h,0:w]; l=np.stack([(X+.5)/w*4.6-2.3,(Y+.5)/h*5.476-.15],-1); d=pad(l); g=np.random.default_rng(77).random((h+8,w+8)); g=sum(g[i:i+h,j:j+w] for i in range(5) for j in range(5))/25-.5
    p=np.where((toe_(l)<main_(l))[...,None],[.508,.409,.392],[.434,.355,.332])*(1+.9*g[...,None])*(1-.22*ss(-.10,.0,d))[...,None]; s=np.array([.66,.61,.57])*(1+.25*g[...,None])*(1-.18*ss(.16,.02,d))[...,None]; out=im.copy(); out[y0:y0+h,x0:x0+w]=p+(s-p)*ss(-.02,.05,d)[...,None]; return out
def refine(D,size=.19):
    """D: the arrays of his skin; every array with one row per point gets rows for the new points"""
    n0=len(D['co']); per=[k for k in D if D[k].ndim and len(D[k])==n0]; T,U=D['tri'],D['uv']
    for _ in range(4):
        P=D['co']; e=np.stack([T,np.roll(T,-1,1)],2); l_=local(P)[0][:,1]; near=(P[:,2]<3.)&(l_<3.1)|(P[:,2]<.8)&(l_<3.6); cut=near[e].all(2)&(np.linalg.norm(P[e[...,0]]-P[e[...,1]],axis=2)>size)
        if not cut.any(): break
        k=np.sort(e,2); key=k[...,0].astype(np.int64)*len(P)+k[...,1]; uq,first=np.unique(key[cut],return_index=True); a,b=k[cut][first].T; hit=np.searchsorted(uq,key).clip(0,len(uq)-1); ix=np.where(uq[hit]==key,len(P)+hit,-1)
        for n in per: D[n]=np.concatenate([D[n],D[n][a]&D[n][b] if D[n].dtype==bool else (D[n][a]+D[n][b])/2])
        c=(ix>=0).sum(1); q=np.nonzero(c==0)[0]; nT,nU=[T[q]],[U[q]]
        for t in np.nonzero(c)[0]:
            pol=[]
            for j in range(3):
                pol.append((T[t,j],U[t,j]))
                if ix[t,j]>=0: pol.append((ix[t,j],(U[t,j]+U[t,(j+1)%3])/2))
            m=len(pol); s=0 if c[t]==3 else [j for j in range(m) if pol[j][0]>=len(P)][0]; tr=[(0,1,5),(1,2,3),(3,4,5),(1,3,5)] if c[t]==3 else [(s,(s+i)%m,(s+i+1)%m) for i in range(1,m-1)]
            nT.append(np.array([[pol[j][0] for j in w] for w in tr])); nU.append(np.array([[pol[j][1] for j in w] for w in tr]))
        T,U=np.concatenate(nT),np.concatenate(nU)
    D['tri'],D['uv']=T,U; print('paw skin split:',len(D['co'])-n0,'new points'); return D
def shape(co):
    """move the skin of the front of each foot onto the toes, outward or inward from the inside of the foot"""
    l,_=local(co); i=np.nonzero(zone(co)>.001)[0]; O=np.array([0,2.9,.70]); d=l[i]-O; r0=np.linalg.norm(d,axis=1); d/=r0[:,None]; t=np.linspace(.3,4.6,130); f=_solid(O+d[:,None]*t[None,:,None]); j=(f<0)[:,::-1].argmax(1); j=(len(t)-1-j).clip(0,len(t)-2); a,b=f[np.arange(len(i)),j],f[np.arange(len(i)),j+1]; r=t[j]+(t[1]-t[0])*(a/(a-b)).clip(0,1)
    w=zone(co[i])*(1-ss(.35,.75,-d[:,2])); out=co.copy(); m=(d*(r-r0)[:,None])*w[:,None]; out[i]+=m; out[i,2]=np.maximum(out[i,2],np.minimum(co[i,2],.02)); print('toes shaped: skin moved out at most %.2f cm, in %.2f'%(((r-r0)*w).max(),-((r-r0)*w).min())); return out
def relief(co,tri):
    """the skin between his pads lies a little higher than they do"""
    on=np.zeros(len(co),bool); on[tri[under(co,tri)].ravel()]=True; l,k=local(co); out=co.copy(); h=.15*ss(-.04,.15,pad(l))*ss(4.6,3.4,l[:,1])*ss(.75,.35,co[:,2])*on; out[:,2]+=h; print('between his pads the skin is up to %.2f cm higher, %d points'%(h.max(),(h>.01).sum())); return out
def make(D): find(D['co']); D=refine(D); D['co']=shape(D['co']); D['co']=relief(D['co'],D['tri']); return D
