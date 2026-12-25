"""Ozzy's nose leather, drawn at high resolution in an unused corner of the head texture.
Shape measured on photos against his eye spacing: about 1.8 cm across the wings, 0.9 cm from crest to lip."""
import numpy as np
X0,X1,Z0,Z1=-1.2,1.2,22.95,25.35; U0,V0,SZ=.08,.16,.28           # source cm -> texture square (v measured from the top)
def uv(p): return np.stack([U0+(p[...,0]-X0)/(X1-X0)*SZ, 1-(V0+(Z1-p[...,2])/(Z1-Z0)*SZ)],-1)
def pick(co,tri):      # front-facing triangles around the nose
    c=co[tri]; n=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); s=np.sign(np.median(n[(c[:,:,1].max(1)<-25.6)][:,1])); n=n*(-s if s else 1)
    return (np.abs(c[...,0]).max(1)<1.17)&(c[...,2].min(1)>22.98)&(c[...,2].max(1)<25.32)&(c[...,1].max(1)<-24.3)&(n[:,1]<-.12)
HZ=[23.24,23.34,23.50,23.62,23.72,23.86,23.97,24.16,24.30,24.50,24.60]; HW_=[0,.14,.26,.48,.68,.88,.90,.62,.45,.25,0]
def inside(q,grow=0): return (np.abs(q[:,0])<np.interp(q[:,2],HZ,HW_,left=-1,right=-1)+grow)&(q[:,1]<-24.9)
def onleather(x,z,grow=0.):
    """is (x,z) on the leather outline itself, seen from the front"""
    a=np.array(LEA+[(-p,q) for p,q in LEA[::-1]]) if OUT is None else OUT; c=a.mean(0); d=a-c; a=c+d*(1+grow/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)); b=np.roll(a,-1,0); x,z=np.asarray(x)[...,None],np.asarray(z)[...,None]; dz=np.where(b[:,1]==a[:,1],1e-9,b[:,1]-a[:,1]); return (((a[:,1]>z)!=(b[:,1]>z))&(x<(b[:,0]-a[:,0])*(z-a[:,1])/dz+a[:,0])).sum(-1)%2==1
OUT=None      # cards.py sets this to the outline carried through the reshaped head
LEA=[(0,24.44),(.26,24.39),(.46,24.28),(.62,24.17),(.80,24.07),(.90,23.97),(.88,23.87),(.76,23.78),(.66,23.69),(.46,23.62),(.30,23.60),(.25,23.48),(.13,23.33),(0,23.24)]
NOS=[(.235,23.90),(.34,23.965),(.50,23.985),(.66,23.955),(.775,23.89),(.74,23.80),(.62,23.725),(.46,23.685),(.33,23.695),(.255,23.77)]
def paint(img,base,final):
    """img: linear 0..1 texture (H,W,3), base(x,z)->colour of the fur around, final(x,z)->where that spot ends up on the finished head"""
    from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf
    H=img.shape[0]; n=int(SZ*H); Q=4; k=n*Q/(X1-X0); P=lambda pts,sx:[((sx*x-X0)*k,(Z1-z)*k) for x,z in pts]; r=np.random.default_rng(9)
    def mask(polys,b): i=Image.new('L',(n*Q,n*Q)); d=ImageDraw.Draw(i); [d.polygon(p,fill=255) for p in polys]; return gf(np.asarray(i.resize((n,n),Image.BOX),float)/255,b*n/(X1-X0))[...,None]
    zz,xx=np.mgrid[0:n,0:n]; x=X0+(xx+.5)/n*(X1-X0); z=Z1-(zz+.5)/n*(Z1-Z0); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    lea=mask([P(LEA,1),P(LEA,-1)],.014); wide=mask([P(LEA,1),P(LEA,-1)],.055); nos=mask([P(NOS,1),P(NOS,-1)],.016); c=base(x,z)
    sk=np.array([.178,.158,.147]); c=np.where((z>24.3)[...,None],sk,np.maximum(c,sk))      # as black as the fur over it, not blacker, and nothing pale on the bridge but the flecks below
    import eyeshape as ES; w=final(x,z); tr=gf(ES.inpoly(np.abs(w[...,0])-ES.EYE[0],w[...,2]-ES.EYE[2],ES.TEAR,.06).astype(float),.03*n/(X1-X0))[...,None]; print('tear corner texels on the nose patch',int((tr>.5).sum())); c=c+(np.array([.185,.160,.155])-c)*tr      # the tear corners reach onto this patch
    c=c*(1-.7*np.clip(wide*1.3,0,1)*(1-lea)*(z<24.25)[...,None])                       # shadow where leather meets fur
    up=ss(23.55,24.12,z)[...,None]; crest=np.exp(-((z-np.interp(np.abs(x),[0,.3,.6,.85],[24.12,24.10,24.05,23.95]))/.06)**2)[...,None]; peb=gf(r.normal(size=(n,n)),1.6); peb=(peb/peb.std())[...,None]
    col=np.array([.372,.360,.366])*(1-up)+np.array([.306,.296,.302])*up+crest*np.array([.024,.023,.023])      # neutral charcoal; the strip between the nostrils faces down, so it is painted lighter to come out dark grey instead of black (3984, 7943, 7997)
    col=col*(1+.035*peb)
    fade=ss(24.46,24.20,z)[...,None]; c=c+(col-c)*lea*(.35+.65*fade)
    c=c*(1-.95*nos); groove=(np.exp(-(x/.018)**2)*ss(23.96,23.80,z)*ss(23.22,23.30,z))[...,None]; c=c*(1-.55*groove*lea)
    i=Image.new('L',(n*Q,n*Q)); d=ImageDraw.Draw(i)                                      # white flecks on the bridge
    for _ in range(110):
        a=abs(r.normal(0,.36)); fz=24.26+min(a,.85); fx=r.normal(0,.17+.10*(1-min(a/.8,1))); l=r.uniform(.05,.13); t=r.normal(0,.35); q=P([(fx,fz),(fx+l*np.sin(t),fz+l*np.cos(t))],1); d.line(q,fill=int(r.uniform(80,220)),width=max(1,int(r.uniform(.007,.013)*k)))
    f=np.asarray(i.resize((n,n),Image.BOX),float)[...,None]/255; c=c+(np.array([.50,.47,.43])-c)*.85*f
    y0,x0=int(V0*H),int(U0*H); img[y0:y0+n,x0:x0+n]=np.clip(c,0,1); return img
