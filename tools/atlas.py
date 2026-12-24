"""hair lock atlas (16 cells, 8x2; root at the top of a cell) and Ozzy's gold iris"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys; sys.path.insert(0,OZ+'/tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter
from dds import tex
R=OZ+'/build/tex/'; r=np.random.default_rng(3); CW,CH=256,1024; Q=3
enc=lambda c:np.where(np.asarray(c)<=.0031308,np.asarray(c)*12.92,1.055*np.clip(c,1e-6,None)**(1/2.4)-.055)
def cell(n,cols,spread,conv,curl=0,w=(1.0,2.0),minlen=.74,tipcol=None,var=.35,ramp=None,bun=0,rootfade=.13,bw=(6,15),band=None,near=False,bytone=False):
    W,H=CW*Q,CH*Q; im=Image.new('RGB',(W,H)); al=Image.new('L',(W,H)); d,da=ImageDraw.Draw(im),ImageDraw.Draw(al); t=np.linspace(0,1,26)
    base=np.mean(cols,0)
    for k in range(n+bun):
        big=k<bun
        x0=.5+(r.random()-.5)*spread; tip=.5+(x0-.5)*(1-conv)+r.normal()*.025; L=r.uniform(minlen,.985); st=r.uniform(0,rootfade)*(1+.6*abs(x0-.5)); s=st+t*(L-st); x=x0+(tip-x0)*s**1.3+.012*r.normal()*np.sin(s*r.uniform(3,7)+r.uniform(0,6))*s
        if curl: x=x+curl*np.sin(s*r.uniform(6,14)+r.uniform(0,6.28))*s
        x=np.clip(x,.03,.97); c=np.array(cols[int(np.clip((x0-.08)/.84*len(cols),0,len(cols)-1)) if bytone else r.integers(len(cols))])*np.exp(r.normal(0,var))*(1 if band is None else np.interp(x0,np.linspace(.07,.93,len(band)),np.array(band)/np.mean(band))); wd=(r.uniform(*bw) if big else r.uniform(*w))*Q
        for i in range(25):
            u=t[i]; cc=c if tipcol is None else c+(np.array(tipcol)-c)*u**1.6*.8; cc=cc if ramp is None else cc*np.interp(u,[0,.22,.5,.8,1],ramp); f=tuple(int(v) for v in np.clip(enc(np.clip(cc,0,1))*255,0,255)); ww=max(1,int(round(wd*(1-.80*u**1.8)*min(1,.35+u*6)))); p=[(x[i]*W,s[i]*H),(x[i+1]*W,s[i+1]*H)]; d.line(p,fill=f,width=ww); da.line(p,fill=255,width=ww)
    a=np.asarray(al.resize((CW,CH),Image.BOX),float)/255; c=np.asarray(im,float); m=np.asarray(al,float)[...,None]/255; num=np.asarray(Image.fromarray((c*m).astype('u1')).resize((CW,CH),Image.BOX),float); fill=enc(base)*255
    if near: fill=gaussian_filter(num,(45,5,0))/np.maximum(gaussian_filter(a,(45,5)),1e-4)[...,None]; k_=np.clip(gaussian_filter(a,(45,5))/.03,0,1)[...,None]; fill=fill*k_+enc(base)*255*(1-k_)      # gaps take the colour of the hairs beside them: a flat fill washes the strands out of the small copies used at game distance
    rgb=np.where(a[...,None]>.02,num/np.maximum(a[...,None],.02),fill); rgb=np.clip(rgb,0,255)
    return np.dstack([rgb,np.clip(a*1.25,0,1)*255]).astype('u1')
K=[(.0055,.0047,.0043),(.008,.0066,.0058),(.011,.0085,.007)]; N=[(.0099,.0077,.0064),(.0081,.0064,.0054),(.0122,.0093,.0075)]; WH=[(.76,.71,.63),(.68,.62,.53),(.82,.78,.71)]
# a lock is near-black at the root and catches light on its outer half; four tones so neighbouring locks separate
RP=(.30,.55,1.0,1.18,1.05); BD=[(.6,1.5,.5,1.1,1.9,.6,1.2,.5,1.5),(1.4,.5,1.1,.55,1.8,.6,.5,1.6,.8),(.5,1.2,.6,2.0,.5,1.3,.6,1.6,.5),(1.2,.6,1.7,.5,.9,.55,1.8,.6,1.1)]; BW=[(.75,1.15,.8,1.2,.7,1.1,.85,1.2,.75),(1.1,.75,1.2,.8,1.15,.7,1.1,.8,1.15),(.8,1.2,.7,1.05,.8,1.2,.75,1.15,.8),(1.15,.8,1.1,.7,1.2,.8,1.1,.75,1.1)]; T=lambda f,g=(1,1,1):[tuple(np.array(c)*f*np.array(g)) for c in K]
C=[cell(46,T(.42),bun=17,spread=.86,conv=.45,var=.45,ramp=RP,near=True,band=BD[0]),cell(46,T(.80),bun=16,spread=.86,conv=.6,var=.55,ramp=RP,near=True,band=BD[1]),cell(46,T(1.25),bun=15,spread=.86,conv=.72,var=.6,ramp=RP,near=True,band=BD[2]),cell(46,T(1.70),bun=15,spread=.86,conv=.6,var=.6,ramp=RP,near=True,band=BD[3])]+[cell(46,N,.86,.5,bun=16,tipcol=(.0137,.0108,.0089),var=.4,ramp=RP,near=True,band=BD[1]),None]+[cell(12,[(.108,.072,.058),(.064,.042,.034),(.160,.110,.090)],.84,.12,bun=5,var=.3,curl=.03,minlen=.8),cell(9,T(1.1),.84,.12,curl=.025,w=(4,7),minlen=.45,var=.3,ramp=(.7,.9,1,1.1,1.05),rootfade=.2)]
C+=[cell(50,[tuple(np.array(w_)*k_) for w_ in WH],.86,c,bun=17,tipcol=(.76*k_,.69*k_,.56*k_),var=.34,ramp=(.30,.56,.90,1.06,1.05),near=True,band=BW[j_]) for j_,(c,k_) in enumerate(((.4,.58),(.65,1.0),(.8,.80)))]+[cell(46,WH,.86,.7,bun=15,curl=.03,tipcol=(.72,.60,.45),var=.34,ramp=(.36,.62,.92,1.05,1.0),near=True,band=BW[3]),cell(46,[(.46,.43,.385),(.36,.335,.30),(.24,.225,.205),(.05,.046,.042),(.02,.018,.017)],.86,.45,bun=15,var=.4,ramp=(.45,.75,1,1.05,1.0))]
z=np.zeros((CH,CW,4),'u1'); y=np.arange(CH)/CH; xx=np.abs(np.arange(CW)/CW-.5)[None]; hw=(.30*(1-y**2.2*.55))[:,None]; z[...,:3]=np.array([236,232,224]); z[...,3]=np.clip((hw-xx)*40+.5,0,1)*255; C+=[z,cell(60,T(.9),.92,.15,w=(1.2,2.2),minlen=.5,bun=16,var=.30,ramp=(.75,.9,1,1.08,1.05),rootfade=.36,near=True,band=(.45,1.9,.55,2.9,.5,.9))      # light and dark streaks about 1 mm wide: single hairs are too thin to show at game distance
   ,cell(21,[(.62,.58,.52),(.46,.43,.38),(.30,.28,.255),(.72,.68,.61)],.80,.15,curl=.02,w=(2.4,4.6),minlen=.45,var=.25,ramp=(.6,.85,1,1.05,1.0),rootfade=.3)]
TAN=[(.040,.0235,.0185),(.027,.016,.0125),(.018,.0108,.0085),(.058,.0355,.028)]; C[15]=cell(34,TAN,.84,.22,curl=.012,bun=4,bw=(4,7),w=(1.6,3.0),minlen=.55,var=.30,ramp=(.45,.75,1,1.10,1.10))      # the brown fuzz inside his ears
C[5]=cell(60,[(.46,.43,.385),(.30,.277,.25),(.20,.185,.167),(.10,.092,.082),(.045,.041,.037),(.025,.022,.020)],.84,.0,bun=24,bw=(5,11),var=.10,ramp=(.35,.75,1,1,.75),near=True,bytone=True)      # the mark on his forehead: every grey from cream on one side to black on the other, as in 7997 and 8722; cards.py picks a tone by picking a strip
ORD=[0,1,2,3,4,15,7,14, 6,12,8,9,10,11,5,13]      # black locks on the top row, white on the bottom, so white never bleeds into black in the small copies used at a distance (cards.py POS)
assert sorted(ORD)==list(range(16)); C=[C[j] for j in ORD]; at=np.vstack([np.hstack(C[:8]),np.hstack(C[8:])]); Image.fromarray(at,'RGBA').save(R+'Moustache_D.png'); print('atlas',at.shape,'cover',[(c[...,3]>100).mean().round(2) for c in C])
t=tex(OZ+'/orig/Tex/Cat_Eye_iris'); n=t.shape[0]; yy,xx=np.mgrid[0:n,0:n]; IR=.93; rr=np.hypot(xx-n/2,yy-n/2)/(n/2)/IR; lin=np.where(t<.04045,t/12.92,((t+.055)/1.055)**2.4); lum=lin.mean(-1,keepdims=True); ref=np.median(lum[rr<.8]); f=(np.clip(lum/ref,.2,2)**1.35)
mix=lambda a,b,w:np.array(a)+(np.array(b)-np.array(a))*w[...,None]; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
g=mix((.46,.350,.118),(.54,.340,.082),ss(.25,.75,rr)); up_=ss(.15,-.75,(yy-n/2)/(n/2)/IR)[...,None]; g=g+(np.array([.45,.360,.145])-g)*.6*up_; g=g+(np.array([.40,.22,.055])-g)*ss(.80,.98,rr)[...,None]; fl=np.random.default_rng(4).normal(size=(n//8,n//8)); from scipy.ndimage import zoom,gaussian_filter as gf; fl=gf(fl,1.2); fl=zoom(fl/fl.std(),n/(n//8),order=1)[:n,:n]; rust=ss(1.1,2.3,fl)*ss(.35,.6,rr); iris=g*f*np.array([1.0,.83,.92]); iris=iris*(1+.10*fl[...,None]); iris=iris*(1-.45*rust[...,None]*np.array([.6,1,1])); iris=iris*(1-.62*ss(.80,1.0,rr)[...,None]); scl=lin*np.array([.10,.075,.06]); o=iris+(scl-iris)*ss(.97,1.03,rr)[...,None]; Image.fromarray((np.clip(enc(o),0,1)*255).astype('u1')).save(R+'Cat_Eye_iris.png')
