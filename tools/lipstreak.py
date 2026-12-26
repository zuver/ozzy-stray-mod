"""The white strip under Ozzy's chin, on his own left (+x). Traced from a photo taken from below: a solid piece starts just under the corner of his lower lip and runs
down over the edge of the chin, a thin link follows, then a second piece further back under the jaw, about 3 cm in all. Seen from the front only its first part shows.
Works in the reshaped head's frame (cm)"""
import numpy as np
#      from                  to                    half width      strength
PATH=[((1.18,-24.50,21.96),(1.27,-24.23,21.70),.17,.27,.75),
      ((1.26,-24.25,21.72),(1.42,-23.60,21.20),.29,.25,1.),
      ((1.46,-23.50,21.15),(1.75,-22.95,21.05),.16,.15,.8),
      ((1.80,-22.85,21.02),(1.84,-22.10,20.85),.20,.23,1.)]
def snap(co):
    """put the path on the given skin points"""
    from scipy.spatial import cKDTree
    t=cKDTree(co); mv=[t.query(np.array(k[:2]))[0].max() for k in PATH]; PATH[:]=[(*(tuple(v) for v in co[t.query(np.array(k[:2]))[1]]),*k[2:]) for k in PATH]; return max(mv)
def _near(p):
    """for each point: how strongly it lies in the strip, and which piece is nearest"""
    p=np.asarray(p,float); o=[]
    for a,b,wa,wb,s in PATH:
        a,b=np.array(a),np.array(b); t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1); d=np.linalg.norm(p-a-t[:,None]*(b-a),axis=1); o.append(s*np.exp(-(d/(wa+(wb-wa)*t))**3))
    return np.array(o)
def streak(p): return _near(p).max(0)
def flow(p):
    """the way the hair lies: down the chin at the front, back along the jaw underneath"""
    return np.array([(-.35,.10,-.85),(-.10,.45,-.80),(.15,.90,-.25),(.0,.95,-.25)])[_near(p).argmax(0)]
def spot(p):      # the white under his nose: two lobes as high as each other, the brighter on his left, joined below, with a dark seam between (2975, 7943, 7997)
    x,y,z=p.T; e=lambda a,b,u,v,k:k*np.exp(-(((x-a)/u)**2+((z-b)/v)**2)**1.5); return np.maximum.reduce([e(.29,23.19,.21,.27,1.),e(-.14,23.20,.22,.27,.92),e(.07,22.99,.30,.24,.92)])*(1-.60*np.exp(-((x-.05)/.040)**2)*np.clip((z-23.06)/.20,0,1))*(y<-24.2)
def spottone(p,r):      # his left lobe is white; the middle and his right one are greyer, and all of it greys toward the edge
    x=p[:,0]; return ((.075+.095*np.clip((x-.02)/.20,0,1)+.06*spot(p))*np.exp(5*r)).clip(.018,.40)
