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
# outline and nostrils read off three photos projected onto this very square (2975, 7943, 7997): a wide flat top, wings that run out into two light points at .86, round nostrils close to the middle whose dark runs out toward the wings
LEA=[(0,24.37),(.24,24.36),(.44,24.31),(.61,24.24),(.76,24.13),(.86,24.00),(.84,23.90),(.73,23.81),(.60,23.70),(.46,23.60),(.32,23.54),(.23,23.46),(.13,23.34),(0,23.25)]
NOS=[(.205,23.90),(.235,23.985),(.30,24.03),(.40,24.03),(.51,24.0),(.60,23.945),(.61,23.89),(.555,23.82),(.46,23.735),(.35,23.67),(.265,23.655),(.215,23.71),(.20,23.80)]
ALA=[(.20,23.90),(.24,24.0),(.33,24.04),(.46,24.0),(.58,23.92),(.665,23.86),(.64,23.79),(.54,23.70),(.42,23.62),(.29,23.575),(.215,23.62)]      # the shaded hollow around and outside of each nostril
def paint(img,base,final):
    """img: linear 0..1 texture (H,W,3), base(x,z)->colour of the fur around, final(x,z)->where that spot ends up on the finished head"""
    from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter as gf
    H=img.shape[0]; n=int(SZ*H); Q=4; k=n*Q/(X1-X0); P=lambda pts,sx:[((sx*x-X0)*k,(Z1-z)*k) for x,z in pts]; r=np.random.default_rng(9)
    def mask(polys,b): i=Image.new('L',(n*Q,n*Q)); d=ImageDraw.Draw(i); [d.polygon(p,fill=255) for p in polys]; return gf(np.asarray(i.resize((n,n),Image.BOX),float)/255,b*n/(X1-X0))[...,None]
    zz,xx=np.mgrid[0:n,0:n]; x=X0+(xx+.5)/n*(X1-X0); z=Z1-(zz+.5)/n*(Z1-Z0); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
    lin=lambda t,h=np.array([1.02,.995,.985]): (.0266*np.asarray(t,float)[...,None]*h)**(1/2.2)      # t: brightness in shares of the black fur beside his nose, as measured in the photos and set right for how the game lights each part
    lea=mask([P(LEA,1),P(LEA,-1)],.022); wide=mask([P(LEA,1),P(LEA,-1)],.055); nos=mask([P(NOS,1),P(NOS,-1)],.022); ala=mask([P(ALA,1),P(ALA,-1)],.034); c=base(x,z)
    sk=np.array([.178,.158,.147]); c=np.where((z>24.3)[...,None],sk,np.maximum(c,sk))      # as black as the fur over it, not blacker, and nothing pale on the bridge but the flecks below
    import eyeshape as ES; w=final(x,z); tr=gf(ES.inpoly(np.abs(w[...,0])-ES.EYE[0],w[...,2]-ES.EYE[2],ES.TEAR,.06).astype(float),.03*n/(X1-X0))[...,None]; print('tear corner texels on the nose patch',int((tr>.5).sum())); c=c+(np.array([.185,.160,.155])-c)*tr      # the tear corners reach onto this patch
    ax=np.abs(x); zc=np.interp(ax,[0,.30,.48,.62,.76,.86],[24.105,24.10,24.085,24.06,24.02,23.95]); dz=z-zc; edge=np.exp(-np.where(dz>0,dz/.34,dz/.045)**2)*ss(.96,.84,ax)      # the lit front edge of his nose, nearly straight from wing to wing: sharp below, where the nostrils begin right under it, and above it a light band .35 cm wide that fades into the bridge (8722, 2975, 7997, 7943)
    pt=np.exp(-((ax-.80)/.065)**2-((z-24.03)/.055)**2)      # each wing ends in a small light point
    strip=ss(.27,.17,ax)*ss(24.12,23.98,z); rib=np.exp(-((ax-.115)/.055)**2)*ss(24.05,23.85,z); wing=ss(.50,.62,ax)*ss(.86,.70,ax)*ss(24.10,24.0,z)
    t=.62+1.50*edge; t=t*(1-strip)+(.66+.20*rib)*strip; t=t*(1+.60*wing)+1.7*pt; peb=gf(r.normal(size=(n,n)),1.6); t=t*(1+.10*peb/peb.std()*(1-.4*strip))
    groove=np.exp(-(x/(.016+.014*ss(23.62,23.40,z)))**2)*ss(23.76,23.58,z)*ss(23.24,23.30,z); t=t*(1-.55*groove)
    up=ss(.12,-.06,ax-np.interp(z,[24.1,24.5,24.8,25.2],[.80,.62,.48,.34]))*ss(25.2,24.7,z)*ss(24.06,24.30,z); c=c+(lin(1.5+0*x)-c)*(.8*up)[...,None]      # the skin of the bridge is grey too, so that no gap between its short hairs shows black
    c=c*(1-.35*np.clip(wide*1.3,0,1)*(1-lea)*(z<24.0)[...,None]); fade=ss(24.40,24.24,z)[...,None]; c=c+(lin(t)-c)*lea*(.25+.75*fade); c=c*(1-.42*ala[...,0]*(1-strip))[...,None]; c=c*(1-.90*nos)
    i=Image.new('L',(n*Q,n*Q)); d=ImageDraw.Draw(i)                                      # white flecks on the bridge
    for _ in range(120):
        fz=24.28+abs(r.normal(.12,.20)); fx=r.normal(-.05,.27 if fz<24.55 else .15); l=r.uniform(.03,.08); q_=r.normal(0,.6); q=P([(fx,fz),(fx+l*np.sin(q_),fz+l*np.cos(q_))],1); d.line(q,fill=int(r.uniform(50,190)),width=max(1,int(r.uniform(.006,.011)*k)))
    f=np.asarray(i.resize((n,n),Image.BOX),float)[...,None]/255; c=c+(np.array([.50,.47,.43])-c)*.85*f
    y0,x0=int(V0*H),int(U0*H); img[y0:y0+n,x0:x0+n]=np.clip(c,0,1); return img
