"""Ozzy's eye opening traced from his photos. cm from the eye centre, u toward the outer corner, v up"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys; sys.path.insert(0,OZ+'/tools')
import numpy as np, ozzy_fields as F
EYE=F.EYE; EC=np.array([2.0175,-22.6845,25.9095]); ER=1.183
EYE_R=np.array([0.675, 0.696, 0.73, 0.763, 0.778, 0.761, 0.723, 0.673, 0.611, 0.561, 0.517, 0.477, 0.445, 0.422, 0.4, 0.38, 0.365, 0.354, 0.35, 0.35, 0.351, 0.352, 0.354, 0.357, 0.359, 0.362, 0.367, 0.378, 0.395, 0.417, 0.441, 0.468, 0.501, 0.543, 0.592, 0.649, 0.736, 0.812, 0.825, 0.805, 0.781, 0.761, 0.742, 0.726, 0.716, 0.708, 0.701, 0.696, 0.689, 0.683, 0.677, 0.672, 0.666, 0.661, 0.656, 0.651, 0.647, 0.642, 0.637, 0.633, 0.63, 0.627, 0.625, 0.623, 0.623, 0.623, 0.624, 0.625, 0.627, 0.634, 0.645, 0.659])
TEAR=np.array([(-.77,-.02),(-.86,-.20),(-.92,-.41),(-.94,-.64),(-.90,-.81),(-.78,-.88),(-.61,-.82),(-.47,-.68),(-.56,-.54),(-.67,-.39),(-.74,-.22)])      # bare grey tear corner running down toward the nose
OUTER=np.array([(.56,.40),(.72,.41),(.88,.37),(.86,.22),(.77,.04),(.68,-.12),(.66,.05),(.66,.22)])      # sliver of dark skin at the outer corner
def opening(th): return np.interp(np.mod(th,2*np.pi),np.radians(np.arange(0,361,5)),np.r_[EYE_R,EYE_R[0]])
def inpoly(u,v,poly,grow=0.):
    c=poly.mean(0); d=poly-c; a=c+d*(1+grow/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)); b=np.roll(a,-1,0); u,v=np.asarray(u)[...,None],np.asarray(v)[...,None]; dz=np.where(b[:,1]==a[:,1],1e-9,b[:,1]-a[:,1]); return (((a[:,1]>v)!=(b[:,1]>v))&(u<(b[:,0]-a[:,0])*(v-a[:,1])/dz+a[:,0])).sum(-1)%2==1
def reshape(q):
    """slide the lids over the eyeball from the old opening to the traced one; fades out 0.8 cm away"""
    q=q.copy(); i=np.nonzero((q[:,1]<EYE[1]+1.0)&(np.hypot(np.abs(q[:,0])-EYE[0],q[:,2]-EYE[2])<1.75))[0]
    if not len(i): return q
    p=q[i]; s=np.where(p[:,0]<0,-1,1); u,v=np.abs(p[:,0])-EYE[0],p[:,2]-EYE[2]; r=np.maximum(np.hypot(u,v),1e-6); th=np.arctan2(v,u); r1=F.aperture(th-F.TILT); d=opening(th)-r1; w=1-np.clip((r-r1)/.8,0,1); w=np.where(r<r1,1,w*w*(3-2*w)); n=np.maximum(r+d*w,.02)
    ball=lambda a:-np.sqrt(np.maximum(ER**2-np.minimum(a,1.05)**2,0)); un,vn=u/r*n,v/r*n; cu,cv=EC[0]-EYE[0],EC[2]-EYE[2]; dy=(ball(np.hypot(un-cu,vn-cv))-ball(np.hypot(u-cu,v-cv)))*w
    q[i]=np.stack([(EYE[0]+un)*s,p[:,1]+dy,EYE[2]+vn],1); c=np.exp(-(((un+.76)/.24)**2+((vn+.16)/.34)**2)); q[i,1]-=.06*c; return q      # the lid rim at the inner corner stays in front of the eyeball
