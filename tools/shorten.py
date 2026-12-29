"""shorten the trunk of Stray's cat: scales the offsets of the spine/chest bones and carries the mesh along. also puts the ear joints where Ozzy's ears are"""
import numpy as np
BONES=['Spine_2','Spine_3','Spine_4','Spine_5','Spine_6','Spine_7','Spine_8','chest_01','chest_02']
def rotm(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def glob(par,loc):
    G=[]
    for p,t in zip(par,loc): M=np.eye(4); M[:3,:3]=rotm(t[:4]); M[:3,3]=t[4:7]; G.append(G[p]@M if p>=0 else M)
    return np.array(G)
EARS=[f'{b}_{s}_JNT' for s in 'lr' for b in ('ear_01','earBase_a','earBase_b','earBase_c')]; FORWARD=(2.7,0,.65)      # his ears sit further forward on his head: turned about Stray's joints they would slide off sideways
SHIFT={}      # how far each of these joints moves, in its parent
SCALE={}      # and how much of its length each bone of his back keeps
def scaled(S,k,ears=True):
    l=np.array(S['local'],float).copy(); i=[S['names'].index(b) for b in BONES]; l[i,4:7]*=k
    if ears:
        SCALE.update({b:k for b in BONES})
        G=glob(S['parents'],l)
        for b in EARS: i=S['names'].index(b); SHIFT[b]=G[S['parents'][i]][:3,:3].T@np.array(FORWARD); l[i,4:7]+=SHIFT[b]
    return l
def shorten(S,want):
    a,b=S['names'].index('Left_Thigh'),S['names'].index('shoulder_l'); G0=glob(S['parents'],S['local']); d=lambda k:(lambda G:G[b][0,3]-G[a][0,3])(glob(S['parents'],scaled(S,k,False)))
    k=(want-d(0))/(d(1)-d(0)); l=scaled(S,k,False); G=glob(S['parents'],l); T=G@np.linalg.inv(G0); p=np.c_[S['pos'],np.ones(len(S['pos']))]; o=dict(S); W=S['W']/S['W'].sum(1,keepdims=True)
    o['pos']=np.einsum('vb,bij,vj->vi',W,T[:,:3],p,optimize=True); o['local']=scaled(S,k); h=S['names'].index('head'); return o,k,G[h][:3,3]-G0[h][:3,3]
