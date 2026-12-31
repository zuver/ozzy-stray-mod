"""his eyeballs: each a ball of 1.05 cm, a little flatter in front, its iris painted from straight ahead"""
import numpy as np
def ball(c,q,rows=32,cols=64):
    """around c, on his left (q=1) or right (-1) -> points, triangles, normals, texture places"""
    th=np.linspace(0,np.pi,rows+1); ph=np.arange(cols)*2*np.pi/cols; r=1.05*np.sin(th); s=lambda x:(lambda t:t*t*(3-2*t))(np.clip((x-.70)/.25,0,1)); flat=.96-.314*r**2+.097*r**4-.262*r**6; x=np.where(th<np.pi/2,flat*(1-s(r))+(1.02*np.cos(th)+.01)*s(r),(1.02*np.cos(th)+.01))
    y=np.outer(r,np.cos(ph)); z=np.outer(r,np.sin(ph)); x=x[:,None]-q*.067*y*(th<np.pi/2)[:,None]*(1-s(r))[:,None]; p=np.stack([x,y,z],-1); i,j=np.meshgrid(np.arange(rows),np.arange(cols),indexing='ij'); k=(j+1)%cols; a,b,d,e=i*cols+j,i*cols+k,(i+1)*cols+j,(i+1)*cols+k
    f=np.concatenate([np.stack([a,d,e],-1).reshape(-1,3),np.stack([a,e,b],-1).reshape(-1,3)]); p=p.reshape(-1,3); m=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)>1e-7; f=f[m]; g=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    if (g*p[f[:,0]]).sum()<0: f=f[:,::-1]; g=-g
    n=np.zeros_like(p); [np.add.at(n,f[:,t],g) for t in range(3)]; n[:cols]=n[:cols].sum(0); n[-cols:]=n[-cols:].sum(0); n/=np.linalg.norm(n,axis=1,keepdims=True)
    return p+c,f,n,np.clip(np.stack([.565-q*.4775*p[:,1],.500-.484*p[:,2]],1),.002,.998)
def both(c):
    o=[ball(np.asarray(c)*[1,q,1],q) for q in (1,-1)]; k=len(o[0][0]); return np.concatenate([a[0] for a in o]),np.concatenate([o[0][1],o[1][1]+k]),np.concatenate([a[2] for a in o]),np.concatenate([a[3] for a in o]),np.r_[np.ones(k),-np.ones(k)]
