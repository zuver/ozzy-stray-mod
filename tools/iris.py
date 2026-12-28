"""Ozzy's iris, drawn from scratch after his photos (2975, 7943, 7997): mottled gold with small dark freckles, orange-gold along the lower edge,
greener and dark under the upper lid, small sharp freckles, thin dark edge. What his eyes mirror is added in the game (ue_mats.py). one texture serves both eyes, because their layouts mirror each other. runs after fit_ozzy.py"""
import os; R=os.environ['OZZY_HOME']
import sys; sys.path.insert(0,R+'/tools')
import numpy as np, eyeshape as ES; from PIL import Image; from scipy.interpolate import LinearNDInterpolator; from scipy.ndimage import gaussian_filter as gf,map_coordinates
N=1024; LIT=([-.42,-.20,.02,.20,.36],[1.36,1.26,.80,.42,.28]); FRECKLES=105; FSIZE=.0085; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); r=np.random.default_rng(17)
Z=np.load(R+'/build/eyes.npz'); v,u=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij')
o,h=(np.nan_to_num(LinearNDInterpolator(Z['uv'],Z[k])(u,v),nan=9.) for k in ('out','up')); cm=1/(N*float(Z['uvcm']))      # cm from the eye centre, toward the outer corner and up
q=np.hypot(o-Z['pupil'][0],h-Z['pupil'][1]); th=np.arctan2(h-Z['pupil'][1],o-Z['pupil'][0])
blur=lambda s:(lambda a:a/a.std())(gf(r.normal(size=(N,N)),s/cm))
seen=np.interp(np.mod(np.arctan2(h,o),2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]]); rim=np.maximum(seen-np.hypot(o,h),0)      # cm inside the lids
c=lambda *a:np.array(a)[None,None]; mix=lambda a,b,w:a+(b-a)*w[...,None]
g=mix(c(.42,.310,.135),c(.52,.350,.120),ss(.22,.55,q)); g=mix(g,c(.36,.300,.150),.80*ss(.05,.42,h)); g=mix(g,c(.64,.396,.118),.90*ss(.24,.05,rim)*ss(.05,-.30,h))      # olive round the pupil, gold, greener above, orange-gold along the lower lid
pol=gf(r.normal(size=(200,1600)),(14,1.6),mode=('nearest','wrap')); pol/=pol.std(); wob=blur(.012); ray=map_coordinates(pol,[np.clip(q/1.2,0,1)*199,(th/(2*np.pi)%1)*1600],order=1,mode='grid-wrap')
m=.075*blur(.045)+.085*blur(.020)+.07*blur(.009)+.055*ray; g=g*np.exp(m)[...,None]*(1+.05*blur(.12)[...,None]*c(.3,.6,1.6))
f=blur(.007)+.45*blur(.028); g=g*(1-ss(1.55,2.7,f)[...,None]*c(.42,.48,.52)*.6)      # faint freckles all over
lit=np.interp(h,LIT[0],LIT[1]); g=g*lit[...,None]      # the lid shades the upper part, the light falls on the lower one (lower half 1.4 to 1.7 times as bright in 2975 and 7997)
fk=np.zeros((N,N)); n_=0      # and small sharp ones, nearly black, more of them low in the eye and along its lower edge (2975, 7943, 7997)
while n_<FRECKLES:
    a=r.uniform(0,2*np.pi); d=.72*np.sqrt(r.uniform()); x,y=d*np.cos(a),d*np.sin(a)
    if d>np.interp(a,np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]])-.03 or r.uniform()>np.interp(y,[-.45,-.1,.25],[1,.6,.25]): continue
    n_+=1; s_=np.exp(r.normal(np.log(FSIZE),.33)); t=r.uniform(0,np.pi); e_=r.uniform(1,1.7); X,Y=(o-x)*np.cos(t)+(h-y)*np.sin(t),-(o-x)*np.sin(t)+(h-y)*np.cos(t); fk=np.maximum(fk,r.uniform(.45,.95)*ss(1.35,.75,np.hypot(X/(s_*e_),Y/s_)+.22*wob))
g=mix(g,c(.075,.040,.020),fk)
g=g*c(.75,.755,.98)      # as bright and as yellow beside his white fur as in 2975, 7943 and 7997
rim_=ss(.034,.006,rim)*(1-ss(-.05,.25,h)); g=mix(g,c(.66,.375,.085),.45*np.exp(-((rim-.09)/.06)**2)*ss(.0,-.25,h)); g=g*(1+.20*np.exp(-((rim-.085)/.04)**2)*ss(.02,-.22,h))[...,None]; top=ss(-.25,.35,np.sin(np.arctan2(h,o))); g=g*(1-(.80*top+.12*(1-top))*np.exp(-rim/(.045+.150*top)))[...,None]*(1-.80*rim_)[...,None]      # shade of the upper lid, fine dark edge below
g=mix(g,c(.012,.010,.009),ss(.90,1.02,np.hypot(o,h))); e=np.where(g<=.0031308,g*12.92,1.055*np.maximum(g,1e-6)**(1/2.4)-.055); OUT=os.environ.get('IRIS_OUT') or R+'/build/tex/T_OzzyIris.png'; Image.fromarray((np.clip(e,0,1)*255+.5).astype('u1')).save(OUT); print('iris drawn')
