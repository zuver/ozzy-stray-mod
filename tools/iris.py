"""Ozzy's iris, drawn from scratch after his photos (2975, 7943, 7997): mottled gold with small dark freckles, orange-gold along the lower edge,
greener and dark under the upper lid, small sharp freckles, thin dark edge. What his eyes mirror is added in the game (ue_mats.py). The picture holds both eyes side by side, his right one first, because his freckles differ: two dark ones low toward the outside in the right eye (2975, 8722), one reddish one low toward the nose in the left (2975, IMG_6192). runs after fit_ozzy.py"""
import os; R=os.environ['OZZY_HOME']
import sys; sys.path.insert(0,R+'/tools')
import numpy as np, eyeshape as ES; from PIL import Image; from scipy.interpolate import LinearNDInterpolator; from scipy.ndimage import gaussian_filter as gf,map_coordinates
N=1024; LIT=([-.42,-.20,.02,.20,.36],[1.16,1.12,1.02,.92,.80]); FRECKLES=42; FSIZE=.0095; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))      # the gold runs up to the lid: in 8722, 2975, IMG_6856 and IMG_6192 the upper part is at least .8 as light as the lower one
OWN=([(.44,-.27,.025,2.0,.8,(.040,.018,.010)),(.24,-.14,.022,1.2,.3,(.055,.028,.014)),(.27,-.31,.018,1.2,1.1,(.07,.035,.016)),(.05,-.40,.014,1.5,.2,(.09,.045,.02))],[(-.37,-.42,.027,1.4,2.5,(.120,.036,.014)),(-.20,-.47,.016,1.4,.3,(.12,.045,.02)),(.30,-.36,.014,1.3,.9,(.09,.045,.02))])      # his own: outward, up, size in cm, how long, how turned, colour
Z=np.load(R+'/build/eyes.npz'); v,u=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij')
o,h=(np.nan_to_num(LinearNDInterpolator(Z['uv'],Z[k])(u,v),nan=9.) for k in ('out','up')); cm=1/(N*float(Z['uvcm']))      # cm from the eye centre, toward the outer corner and up
def eye(seed,own):
    r=np.random.default_rng(seed)
    q=np.hypot(o-Z['pupil'][0],h-Z['pupil'][1]); th=np.arctan2(h-Z['pupil'][1],o-Z['pupil'][0])
    blur=lambda s:(lambda a:a/a.std())(gf(r.normal(size=(N,N)),s/cm))
    seen=np.interp(np.mod(np.arctan2(h,o),2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]]); rim=np.maximum(seen-np.hypot(o,h),0)      # cm inside the lids
    c=lambda *a:np.array(a)[None,None]; mix=lambda a,b,w:a+(b-a)*w[...,None]
    g=mix(c(.48,.338,.125),c(.55,.366,.112),ss(.22,.55,q)); g=mix(g,c(.47,.358,.135),.70*ss(.05,.42,h)); g=mix(g,c(.63,.388,.120),.88*ss(.30,.07,rim)*ss(.05,-.30,h))      # olive round the pupil, gold, greener above, orange-gold along the lower lid
    pol=gf(r.normal(size=(200,1600)),(14,1.6),mode=('nearest','wrap')); pol/=pol.std(); wob=blur(.012); ray=map_coordinates(pol,[np.clip(q/1.2,0,1)*199,(th/(2*np.pi)%1)*1600],order=1,mode='grid-wrap')
    m=.075*blur(.045)+.105*blur(.022)+.07*blur(.009)+.06*ray; g=g*np.exp(m)[...,None]*(1+.05*blur(.12)[...,None]*c(.3,.6,1.6))
    f=blur(.007)+.45*blur(.028); g=g*(1-ss(1.55,2.7,f)[...,None]*c(.42,.48,.52)*.6)      # faint freckles all over
    lit=np.interp(h,LIT[0],LIT[1]); g=g*lit[...,None]      # the lid shades the upper part, the light falls on the lower one (lower half 1.4 to 1.7 times as bright in 2975 and 7997)
    fk=np.zeros((N,N)); n_=0      # and small sharp ones, nearly black, more of them low in the eye and along its lower edge (2975, 7943, 7997)
    while n_<FRECKLES:
        a=r.uniform(0,2*np.pi); d=.72*np.sqrt(r.uniform()); x,y=d*np.cos(a),d*np.sin(a)
        if d>np.interp(a,np.radians(np.arange(0,361,5)),np.r_[ES.WIDE,ES.WIDE[0]])-.03 or r.uniform()>np.interp(y,[-.45,-.1,.25],[1,.6,.25]): continue
        n_+=1; s_=np.exp(r.normal(np.log(FSIZE),.33)); t=r.uniform(0,np.pi); e_=r.uniform(1,1.7); X,Y=(o-x)*np.cos(t)+(h-y)*np.sin(t),-(o-x)*np.sin(t)+(h-y)*np.cos(t); fk=np.maximum(fk,r.uniform(.30,.75)*ss(1.35,.75,np.hypot(X/(s_*e_),Y/s_)+.22*wob))
    g=mix(g,c(.075,.040,.020),fk)
    for x,y,s_,e_,t,k_ in own: X,Y=(o-x)*np.cos(t)+(h-y)*np.sin(t),-(o-x)*np.sin(t)+(h-y)*np.cos(t); g=mix(g,c(*k_),.92*ss(1.5,.7,np.hypot(X/(s_*e_),Y/s_)+.20*wob))
    g=g*c(.785,.764,.84)      # as bright and as yellow beside his white fur as in 2975, 7943 and 7997
    rim_=.20*ss(.034,.006,rim)*ss(-.05,-.01,seen-np.hypot(o,h))*(1-ss(-.05,.25,h)); g=mix(g,c(.67,.358,.085),.52*np.exp(-((rim-.10)/.07)**2)*ss(.0,-.25,h)); g=g*(1+.20*np.exp(-((rim-.085)/.04)**2)*ss(.02,-.22,h))[...,None]; top=ss(-.25,.35,np.sin(np.arctan2(h,o))); g=g*(1-(.45*top+.12*(1-top))*np.exp(-rim/(.045+.020*top)))[...,None]*(1-.80*rim_)[...,None]      # shade of the upper lid, narrow: a tenth of the way down his iris is already .9 as light as in the middle (3984, 2975, 5623), fine dark edge below. Under the lower lid the gold goes on: Stray lets him look up a little, and a dark edge painted there came out as a brown crescent under each eye, which no photo shows
    g=mix(g,c(.012,.010,.009),ss(.90,1.02,np.hypot(o,h)));
    return g
g=np.concatenate([eye(17,OWN[0]),eye(18,OWN[1])],1); e=np.where(g<=.0031308,g*12.92,1.055*np.maximum(g,1e-6)**(1/2.4)-.055); OUT=os.environ.get('IRIS_OUT') or R+'/build/tex/T_OzzyIris.png'; Image.fromarray((np.clip(e,0,1)*255+.5).astype('u1')).save(OUT); print('iris drawn')
