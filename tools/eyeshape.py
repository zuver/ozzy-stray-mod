"""Ozzy's eye opening traced from his photos. cm from the eye centre, u toward the outer corner, v up"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys; sys.path.insert(0,OZ+'/tools')
import numpy as np, ozzy_fields as F
EYE=F.EYE; EC=np.array([2.0175,-22.6845,25.9095]); ER=1.183
EYE_R=np.array([0.592, 0.605, 0.610, 0.617, 0.619, 0.628, 0.636, 0.644, 0.691, 0.698, 0.689, 0.656, 0.599, 0.534, 0.476, 0.445, 0.411, 0.386, 0.382, 0.412, 0.466, 0.517, 0.532, 0.542, 0.522, 0.519, 0.532, 0.594, 0.690, 0.759, 0.811, 0.862, 0.891, 0.866, 0.815, 0.778, 0.773, 0.815, 0.864, 0.903, 0.828, 0.724, 0.686, 0.671, 0.654, 0.654, 0.664, 0.669, 0.675, 0.682, 0.663, 0.645, 0.641, 0.631, 0.610, 0.600, 0.599, 0.579, 0.584, 0.571, 0.576, 0.566, 0.563, 0.563, 0.574, 0.572, 0.572, 0.585, 0.610, 0.614, 0.588, 0.601])
EYE_RR=np.array([0.601, 0.620, 0.633, 0.621, 0.634, 0.625, 0.624, 0.613, 0.606, 0.573, 0.548, 0.515, 0.480, 0.453, 0.434, 0.421, 0.400, 0.394, 0.379, 0.369, 0.364, 0.375, 0.376, 0.371, 0.385, 0.406, 0.392, 0.399, 0.469, 0.487, 0.475, 0.516, 0.576, 0.640, 0.689, 0.752, 0.793, 0.851, 0.879, 0.894, 0.859, 0.794, 0.754, 0.737, 0.719, 0.716, 0.706, 0.702, 0.690, 0.679, 0.664, 0.644, 0.637, 0.627, 0.606, 0.609, 0.601, 0.590, 0.590, 0.572, 0.576, 0.572, 0.561, 0.559, 0.571, 0.570, 0.575, 0.591, 0.591, 0.600, 0.595, 0.606])      # the same for his right eye: the mesh is not mirrored exactly
SEEN=np.array([0.705, 0.708, 0.709, 0.706, 0.698, 0.684, 0.666, 0.643, 0.616, 0.583, 0.545, 0.508, 0.474, 0.445, 0.421, 0.402, 0.387, 0.376, 0.368, 0.363, 0.360, 0.361, 0.364, 0.370, 0.379, 0.391, 0.406, 0.426, 0.450, 0.479, 0.513, 0.551, 0.591, 0.631, 0.668, 0.701, 0.727, 0.742, 0.744, 0.740, 0.732, 0.724, 0.717, 0.714, 0.712, 0.711, 0.710, 0.705, 0.697, 0.686, 0.675, 0.664, 0.655, 0.648, 0.643, 0.639, 0.636, 0.634, 0.631, 0.628, 0.627, 0.626, 0.628, 0.631, 0.638, 0.646, 0.655, 0.665, 0.675, 0.684, 0.693, 0.700])      # the outline as it shows in the photos; the two tables above are what the lids need to be given to end up there
TEAR=np.array([(-.73,-.04),(-.86,-.20),(-.92,-.41),(-.94,-.64),(-.90,-.81),(-.78,-.88),(-.61,-.82),(-.42,-.62),(-.53,-.48),(-.64,-.35),(-.72,-.18)])      # bare grey tear corner running down toward the nose
OUTER=np.array([(.58,.36),(.72,.41),(.88,.37),(.88,.22),(.82,.04),(.70,-.14),(.715,.02),(.69,.17)])      # sliver of dark skin at the outer corner
def opening(th,s=1):
    f=lambda R: np.interp(np.mod(th,2*np.pi),np.radians(np.arange(0,361,5)),np.r_[R,R[0]])
    return np.where(np.asarray(s)<0,f(EYE_RR),f(EYE_R))
def inpoly(u,v,poly,grow=0.):
    c=poly.mean(0); d=poly-c; a=c+d*(1+grow/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6)); b=np.roll(a,-1,0); u,v=np.asarray(u)[...,None],np.asarray(v)[...,None]; dz=np.where(b[:,1]==a[:,1],1e-9,b[:,1]-a[:,1]); return (((a[:,1]>v)!=(b[:,1]>v))&(u<(b[:,0]-a[:,0])*(v-a[:,1])/dz+a[:,0])).sum(-1)%2==1
def reshape(q):
    """slide the lids over the eyeball from the old opening to the traced one; fades out 0.8 cm away"""
    q=q.copy(); i=np.nonzero((q[:,1]<EYE[1]+1.0)&(np.hypot(np.abs(q[:,0])-EYE[0],q[:,2]-EYE[2])<1.75))[0]
    if not len(i): return q
    p=q[i]; s=np.where(p[:,0]<0,-1,1); u,v=np.abs(p[:,0])-EYE[0],p[:,2]-EYE[2]; r=np.maximum(np.hypot(u,v),1e-6); th=np.arctan2(v,u); r1=F.aperture(th-F.TILT); d=opening(th,s)-r1; w=1-np.clip((r-r1)/.8,0,1); w=np.where(r<r1,1,w*w*(3-2*w)); n=np.maximum(r+d*w,.02)
    ball=lambda a:-np.sqrt(np.maximum(ER**2-np.minimum(a,1.05)**2,0)); un,vn=u/r*n,v/r*n; cu,cv=EC[0]-EYE[0],EC[2]-EYE[2]; dy=(ball(np.hypot(un-cu,vn-cv))-ball(np.hypot(u-cu,v-cv)))*w
    q[i]=np.stack([(EYE[0]+un)*s,p[:,1]+dy,EYE[2]+vn],1); c=np.exp(-(((un+.76)/.24)**2+((vn+.16)/.34)**2)); q[i,1]-=.06*c; return q      # the lid rim at the inner corner stays in front of the eyeball
