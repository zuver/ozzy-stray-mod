"""The white strip under Ozzy's chin, on his own left (+x). Traced from a photo taken from below: it starts right under the corner of his lower lip and runs in one piece
down the side of the chin, about 1 cm behind its front, then back and inward toward the middle of his throat, where it tapers off; white curls go on into the top of his bib (IMG_6993, seen from below, camera fitted by fitcam.py; 1171 from his left). Seen from the front, also with his head raised, only a pale fringe shows at the left edge of his chin and no line runs across it (6344, 8722): the strip lies on the side of the chin.
Works in the reshaped head's frame (cm)"""
import numpy as np
#      from                  to                    half width      strength
PATH=[((1.74,-23.86,22.02),(1.62,-23.58,21.56),.28,.42,1.),
      ((1.62,-23.58,21.56),(1.34,-23.12,21.13),.42,.40,1.),
      ((1.34,-23.12,21.13),(1.06,-22.48,20.98),.40,.32,.95),
      ((1.06,-22.48,20.98),(.80,-21.75,20.87),.32,.23,.85),
      ((.80,-21.75,20.87),(.54,-20.95,20.55),.23,.12,.70)]
WAS=[((1.24,-24.05,21.66),(1.30,-23.90,21.55),.10,.18,.12),((1.32,-23.90,21.50),(1.32,-23.20,21.12),.26,.32,1.),((1.28,-23.10,21.08),(1.08,-22.55,20.98),.24,.16,.55),((.92,-22.30,20.94),(.45,-21.20,20.70),.18,.28,.55)]      # where the strip lay up to v195: the silver hairs on his chin are still placed around this one, or each change of the strip would rearrange them all
def snap(co):
    """put the path on the given skin points"""
    from scipy.spatial import cKDTree
    t=cKDTree(co); mv=[t.query(np.array(k[:2]))[0].max() for k in PATH]; 
    for P in (PATH,WAS): P[:]=[(*(tuple(v) for v in co[t.query(np.array(k[:2]))[1]]),*k[2:]) for k in P]
    return max(mv)
def _near(p,path=None):
    """for each point: how strongly it lies in the strip, and which piece is nearest"""
    p=np.asarray(p,float); o=[]
    for a,b,wa,wb,s in PATH if path is None else path:
        a,b=np.array(a),np.array(b); t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.linalg.norm(p-a-t[:,None]*(b-a),axis=1); o.append(s*np.exp(-(d/(wa+(wb-wa)*t))**3))
    return np.array(o)
def streak(p): return _near(p).max(0)
def was(p): return _near(p,WAS).max(0)
def flow(p):
    """the way the hair lies: along the strip, from his lip down over the edge of his chin and back to his throat (1171)"""
    d=np.array([np.subtract(b,a)/np.linalg.norm(np.subtract(b,a)) for a,b,*_ in PATH]); w=_near(p)**2+1e-6; w/=w.sum(0); return w.T@d
# the white under his nose, laid flat from six photos (2975, 7943, 7997, 8722, 3984, 6538) and averaged: share of full white, a column every 2 mm from his right to his left, a row every 1.5 mm from the top
SX,SZ=np.arange(-.9,.91,.2),np.arange(23.6,22.39,-.15)
SPOT=np.array([[0,0,0,.01,.03,.03,.08,.04,0,0],[0,0,.03,.08,.03,.08,.45,.15,.05,0],[0,.02,.10,.32,.14,.40,.86,.30,.08,0],[0,.03,.16,.46,.33,.74,1.,.32,.05,0],[0,.05,.21,.50,.47,.80,.96,.28,.04,0],
[0,.05,.17,.41,.47,.74,.88,.33,.05,0],[0,.04,.09,.24,.34,.57,.66,.25,.04,0],[0,.02,.04,.08,.13,.24,.25,.08,.02,0],[0,0,.01,.02,.06,.08,.04,.02,0,0]])
def white(p):
    """share of full white; the map is in the photos' place, so it is read where the hair ends up once chin.py has set his nose and lip right"""
    from scipy.ndimage import map_coordinates; import chin; p=np.asarray(p,float); x,y,z=p.T; z=chin.face(np.stack([-y,x,z],-1),np.zeros(3))[:,2]
    return map_coordinates(SPOT,[(SZ[0]-z)/.15,(x-SX[0])/.2],order=1,mode='constant')*(y<-23.9)*(1-.60*np.exp(-((x+.02)/.05)**2)*np.clip((z-23.0)/.2,0,1))
def spot(p):      # where white hair grows: nearly everywhere the photos show more than a third of full white, thinning out toward the edge
    return np.clip(white(p)*1.9,0,1)
def spottone(p,r):      # his left lobe is white; the middle and his right one are greyer, and all of it greys toward the edge
    return ((.014+.19*white(p)**1.7)*np.exp(6*r)).clip(.014,.40)
_ft=np.random.default_rng(6002); _FA=np.cumsum(_ft.uniform(.6,1.4,25)); _FA=(_FA-_FA[0])/(_FA[-1]-_FA[0])*2.7-1.35; _FV=np.arange(25)%2*1.
def fan(p):
    """where a hair lies in the fan of white under his nose: its angle from straight down, and how far from the point where they all start, cm"""
    x,y,z=np.asarray(p,float).T; dx,dz=x-.05,(23.46-z).clip(.02); return np.arctan2(dx,dz),np.hypot(dx,dz)
def gaps(a,d,p):
    """1 in a tuft, 0 in the black between two: twelve tufts of uneven width, closed near his nose, open toward the edge, and more open on his right, where the white is thin (2975, 7943)"""
    r=np.asarray(p)[:,0]<-.05; v=np.clip((np.interp(a,_FA,_FV)-np.where(r,.34,.22))/.22,0,1); o=np.clip((d-.12)/.26,0,1)*np.where(r,1.,.85); return 1-o*(1-v)
