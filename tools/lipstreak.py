"""The white strip under Ozzy's chin, on his own left (+x). Traced from a photo taken from below: a solid piece starts just under the corner of his lower lip and runs
down over the edge of the chin, then inward toward the middle of his throat, greyer and narrower; after a short dark gap white curls go on into the top of his bib (IMG_6993, seen from below, 1171). Seen from the front only its first part shows.
Works in the reshaped head's frame (cm)"""
import numpy as np
#      from                  to                    half width      strength
PATH=[((1.18,-24.50,21.96),(1.27,-24.23,21.70),.17,.27,.75),
      ((1.26,-24.25,21.72),(1.18,-23.55,21.20),.42,.40,1.),
      ((1.12,-23.45,21.15),(.78,-22.65,21.00),.36,.22,.80),
      ((.66,-22.38,20.94),(.34,-21.20,20.70),.24,.40,1.)]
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
    return np.array([(-.35,.10,-.85),(-.20,.50,-.75),(-.40,.85,-.25),(-.25,.95,-.25)])[_near(p).argmax(0)]
def spot(p):      # the white under his nose: two lobes as high as each other, the brighter on his left, joined below, with a dark seam between (2975, 7943, 7997)
    x,y,z=p.T; e=lambda a,b,u,v,k:k*np.exp(-(((x-a)/u)**2+((z-b)/v)**2)**1.5); return np.maximum.reduce([e(.31,23.18,.25,.27,1.),e(-.18,23.19,.25,.27,.90),e(.08,22.96,.35,.27,.92)])*(1-.38*np.exp(-((x-.05)/.030)**2)*np.clip((z-23.10)/.16,0,1))*(y<-24.2)
def spottone(p,r):      # his left lobe is white; the middle and his right one are greyer, and all of it greys toward the edge
    x=p[:,0]; return ((.075+.095*np.clip((x-.02)/.20,0,1)+.06*spot(p))*np.exp(5*r)).clip(.018,.40)
