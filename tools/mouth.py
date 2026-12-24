"""His mouth line and chin. Measured from front photos (mouth line 22.3 cm up, chin fur ends at 21.2) and from side outlines
(blunt muzzle, chin nearly upright and only a little behind the upper lip, long underside). The source head had the lip 0.5 cm too low, hanging
over a chin that sloped straight back. Works in the reshaped head's frame (cm): pairs of points on the skin, from -> to, as (y,z) at each distance x from the middle"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import numpy as np
from scipy.interpolate import RBFInterpolator
PAIRS={0.:[((-25.72,22.9),(-25.76,23.0)),((-25.6,22.4),(-25.72,22.72)),((-25.35,21.85),(-25.50,22.35)),((-25.1,21.75),(-25.28,22.25)),((-24.85,21.35),(-25.27,21.80)),((-24.45,20.9),(-25.05,21.35)),((-23.9,20.5),(-24.50,21.03)),((-23.2,20.6),(-23.5,20.85)),((-22.,20.85),(-22.1,20.8))],
.5:[((-25.65,22.9),(-25.69,23.0)),((-25.55,22.4),(-25.70,22.68)),((-25.25,21.7),(-25.43,22.22)),((-24.9,21.72),(-25.18,22.16)),((-24.75,21.3),(-25.18,21.72)),((-24.4,20.95),(-24.98,21.30)),((-23.8,20.7),(-24.40,21.02)),((-22.9,20.72),(-23.2,20.85))],
1.:[((-25.6,23.0),(-25.65,23.08)),((-25.5,22.4),(-25.60,22.72)),((-25.1,21.5),(-25.22,22.08)),((-24.7,21.7),(-24.95,22.05)),((-24.5,21.2),(-24.95,21.62)),((-24.05,21.05),(-24.72,21.26)),((-23.3,20.8),(-23.9,21.02)),((-22.3,20.85),(-22.6,20.87))],
1.5:[((-25.4,23.0),(-25.4,23.08)),((-25.3,22.2),(-25.32,22.55)),((-24.85,21.45),(-24.88,22.02)),((-24.4,21.75),(-24.52,22.02)),((-24.1,21.5),(-24.52,21.62)),((-23.85,21.7),(-24.28,21.32)),((-23.3,21.2),(-23.72,21.08)),((-22.8,20.9),(-22.95,20.95))],
2.:[((-25.0,22.7),(-25.0,22.8)),((-24.4,22.17),(-24.4,22.38)),((-23.6,22.28),(-23.72,22.10)),((-23.2,21.6),(-23.48,21.50)),((-22.75,21.0),(-22.85,21.0))]}
_a,_d=[],[]
for x,P in PAIRS.items():
    for (y,z),(y2,z2) in P:
        for s in ((1,-1) if x else (1,)): _a.append((s*x,y,z)); _d.append((0,y2-y,z2-z))
for x in np.arange(-3.6,3.7,.6):      # nothing moves outside the mouth and chin
    for y in np.arange(-26.6,-18.9,.7):
        for z in np.arange(17.6,26.1,.7):
            if z>23.55 or y>-21.3 or abs(x)>2.75 or z<19.6 : _a.append((x,y,z)); _d.append((0,0,0))
_a,_d=np.array(_a,float),np.array(_d,float)
# the smooth field is worked out once on a fine grid and kept in build/, because every hair asks for it several times
import os,hashlib; from scipy.ndimage import map_coordinates
_G0,_ST=np.array([-3.2,-27.,18.8]),.08; _N=(81,82,68); _k=hashlib.md5(_a.tobytes()+_d.tobytes()).hexdigest()[:10]; _p=OZ+'/build/mouth_%s.npy'%_k
if os.path.exists(_p): _F=np.load(_p)
else:
    _g=np.stack(np.meshgrid(*[_G0[i]+_ST*np.arange(_N[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3); _f=RBFInterpolator(_a,_d,kernel='linear',smoothing=.004,neighbors=90); _F=np.concatenate([_f(v) for v in np.array_split(_g,20)]).reshape(*_N,3); _F=(_F+_F[::-1]*[-1,1,1])/2; np.save(_p,_F)
def _at(e): u=((e-_G0)/_ST).T; return np.stack([map_coordinates(_F[...,i],u,order=1,mode='nearest') for i in range(3)],1)
def mouth(q):
    s=np.shape(q); q=np.array(q,float).reshape(-1,3); i=np.nonzero((q[:,1]<-20.6)&(q[:,1]>-27)&(np.abs(q[:,0])<3.1)&(q[:,2]<24.1)&(q[:,2]>18.9))[0]
    if len(i):
        e=q[i]; c=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); w=c(-20.6,-21.4,e[:,1])*c(3.1,2.6,np.abs(e[:,0]))*c(24.1,23.6,e[:,2])*c(18.9,19.6,e[:,2]); q[i]=e+_at(e)*w[:,None]
    return q.reshape(s)
