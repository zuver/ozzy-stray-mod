"""idlepose.py: Stray's cat is modelled with its mouth hanging 2 cm open and every animation closes it (22 degrees standing, sitting and walking; 17.6 curled up and crouching).
Ozzy is modelled as the photos show him, mouth shut. unpose() turns his finished mesh back by the reverse of the idle pose, so that in the game he ends up exactly as modelled.
Without it the game closed his mouth twice: the chin went up into his nose and he had no chin. Reads the pose from the player's own copy of Stray (orig/Anim)."""
import os,numpy as np; import animread as A, shorten
import numba as nb, slim
OZ=os.environ['OZZY_HOME']; F3=np.diag([1,-1,1.]); CLOSE=21.0      # his mouth is shut at this angle: a hair closed at 22, a hair open at 17.6
def mat(q,v):
    x,y,z,w=np.array(q,float)/np.linalg.norm(q); M=np.eye(4); M[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; M[:3,3]=v; return M
def read(name,k=0):
    """bone -> (rotation, position) in its parent, for one key of an animation"""
    u,base,T=A.tracks(f'{OZ}/orig/Anim/{name}.uasset'); o={}
    for b,(t,r) in T.items():
        q=A.keys(u,base+r if r>=0 else -1,True); v=A.keys(u,base+t if t>=0 else -1,False); o[b]=(q[min(k,len(q)-1)],v[min(k,len(v)-1)])
    return o
def glob(par,L):
    G=[]
    for p,m in zip(par,L): G.append(G[p]@m if p>=0 else m)
    return np.array(G)
def face(S):
    n=S['names']; o=[n.index('face_Head_JNT')]
    for i,p in enumerate(S['parents']):
        if p in o and i not in o: o.append(i)
    return o[1:]
def slerp(a,b,t):
    a,b=np.array(a,float),np.array(b,float); b=b if a@b>=0 else -b; w=np.arccos(np.clip(a@b,-1,1)); return a if w<1e-6 else (np.sin((1-t)*w)*a+np.sin(t*w)*b)/np.sin(w)
def locals_(S,name,only_face=True,close=None,keep=(),k=0):
    """each bone's matrix in its parent: the model pose, with the animation's pose for the face (or for the whole cat). keep: bones that are shorter than Stray's by a fixed share, in every pose, as the game does it (AnimationScaled, see patch_cooked.py)"""
    P=read(name,k); L=[mat(t[:4],t[4:7]) for t in S['local']]; fc=set(face(S))
    for i,b in enumerate(S['names']):
        if b not in P or (only_face and i not in fc): continue
        q,v=P[b]; r=np.array(S['local'][i][:4],float)
        if close and b=='jaw_JNT': d=np.degrees(2*np.arccos(min(1,abs(np.dot(q,r))))); print(f'jaw closes {d:.1f} degrees in {name}, modelled shut at {close}'); q=slerp(r,q,close/d)
        L[i]=mat(q,v*shorten.SCALE.get(b,1.) if b in keep else v+shorten.SHIFT.get(b,0))
    return L
def moves(S,name='CAT_Stand_Idle',close=CLOSE):
    G0=glob(S['parents'],[mat(t[:4],t[4:7]) for t in S['local']]); G1=glob(S['parents'],locals_(S,name,close=close)); M=G1@np.linalg.inv(G0); f=np.diag([1,-1,1,1.]); return f@M@f      # in Blender's frame (left is +y)
PART=100000      # points moved at a time: with 250 weights each, all two million at once would take 5 GB
def parts(n): return [slice(a,a+PART) for a in range(0,n,PART)]
def held(W,M):      # the movement of each point, mixed from those of its bones
    if isinstance(W,slim.Slim): return _held(W.i,W.w.astype('f8'),M.astype('f8'))
    return np.einsum('vb,bij->vij',W,M,optimize=True)
@nb.njit(parallel=True,cache=True)
def _held(I,W,M):
    T=np.zeros((len(I),4,4))
    for v in nb.prange(len(I)):
        for k in range(I.shape[1]):
            if W[v,k]!=0:
                for a in range(4):
                    for b in range(4): T[v,a,b]+=W[v,k]*M[I[v,k],a,b]
    return T
def unpose(V,W,M,N=None):
    if len(V)>PART:
        r=[unpose(V[s],W.take(s) if isinstance(W,slim.Slim) else W[s],M,None if N is None else N[s]) for s in parts(len(V))]; return np.concatenate(r) if N is None else tuple(np.concatenate(x) for x in zip(*r))
    T=held(W,M); R=T[:,:3,:3]; d=np.linalg.det(R); assert d.min()>.5,('the pose folds the mesh',d.min())
    o=np.linalg.solve(R,(V-T[:,:3,3])[...,None])[...,0]
    if N is None: return o
    n=np.einsum('vji,vj->vi',R,N); return o,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def pose(V,W,M):
    if len(V)>PART: return np.concatenate([pose(V[s],W.take(s) if isinstance(W,slim.Slim) else W[s],M) for s in parts(len(V))])
    T=held(W,M); return np.einsum('vij,vj->vi',T[:,:3,:3],V)+T[:,:3,3]
