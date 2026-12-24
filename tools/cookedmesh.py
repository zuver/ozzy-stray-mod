"""Decode LOD0 of a cooked UE 4.27 skeletal mesh into numpy arrays."""
import sys,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lod import parse
class R:
    def __init__(s,u,q): s.u=u; s.q=q
    def g(s,f): v=struct.unpack_from('<'+f,s.u,s.q); s.q+=struct.calcsize('<'+f); return v[0] if len(v)==1 else v
    def bulk(s): e,n=s.g('2i'); d=s.u[s.q:s.q+e*n]; s.q+=e*n; return e,n,d
def load(p,log=False):
    N,u,B,q=parse(p); r=R(u,q); P=print if log else (lambda *a:None)
    assert r.g('i')==1; nl=r.g('i'); P('lods',nl); r.g('2B'); P('cookedout,inlined',r.g('2i')); n=r.g('i'); r.q+=2*n
    secs=[]
    for k in range(r.g('i')):
        r.g('2B'); mi=r.g('H'); bi,nt=r.g('2I'); rt=r.g('i'); ch=r.g('B'); cs=r.g('i'); bv=r.g('I'); nc=r.g('i'); assert nc==0,('cloth',nc)
        nb=r.g('i'); bm=np.frombuffer(u,'<u2',nb,r.q).copy(); r.q+=2*nb; nv,mx=r.g('Ii'); r.g('h'); r.q+=20; dn=r.g('i'); r.q+=4*dn; dn=r.g('i'); r.q+=8*dn; dis=r.g('i')
        secs.append(dict(mat=mi,base=bi,tris=nt,bv=bv,nv=nv,mx=mx,bonemap=bm)); P('sec',k,'mat',mi,'base',bi,'tris',nt,'bv',bv,'nv',nv,'maxinf',mx,'bones',nb,'cast',cs,'recomp',rt,ch,'dis',dis)
    n=r.g('i'); r.q+=2*n; P('active',n,'bufsize',r.g('I'))
    r.g('2B'); sz=r.g('B'); e,n,d=r.bulk(); idx=np.frombuffer(d,'<u2' if e==2 else '<u4').astype(int); P('idx',sz,e,n)
    st,nv=r.g('2i'); e,n,d=r.bulk(); pos=np.frombuffer(d,'<f4').reshape(-1,3).copy(); P('pos',st,nv,e,n)
    r.g('2B'); tc,nv2,full,hi=r.g('4i'); P('smvb',tc,nv2,full,hi); e,n,d=r.bulk(); P('tan',e,n); tn=np.frombuffer(d,'i1').reshape(nv,2,4); nor=tn[:,1,:3]/127. if not hi else None
    e,n,d=r.bulk(); P('uv',e,n); uv=np.frombuffer(d,'<f4' if full else '<f2').reshape(nv,tc,2).astype('f4')
    P('next',r.g('2B')); h=struct.unpack_from('<12i',u,r.q); P('skin hdr',h)
    # skin weights: variable flag, max influences, num bones, num verts, 16bit
    var,mi,nbw,nvw,b16=r.g('5i') if h[3]==nv else (*r.g('4i'),0); P(var,mi,nbw,nvw,b16)
    e,n,d=r.bulk(); P('w',e,n); w=np.frombuffer(d,'u1').reshape(nv,-1); k=mi
    if b16: ids=np.frombuffer(w[:,:2*k].tobytes(),'<u2').reshape(nv,k).astype(int); wt=w[:,2*k:3*k]/255.
    else: ids=w[:,:k].astype(int); wt=w[:,k:2*k]/255.
    WW=np.zeros((nv,len(B)),'f4')
    for s in secs:
        a,b=s['bv'],s['bv']+s['nv']; g=s['bonemap'][np.minimum(ids[a:b],len(s['bonemap'])-1)]
        for j in range(k): np.add.at(WW,(np.arange(a,b),g[:,j]),wt[a:b,j])
    P('weight sums',WW.sum(1).min(),WW.sum(1).max())
    return dict(names=[b[0] for b in B],parents=[b[1] for b in B],local=np.array([b[2] for b in B]),secs=secs,tri=idx.reshape(-1,3),pos=pos,nor=nor,uv=uv,W=WW)
if __name__=='__main__':
    for p in sys.argv[1:]:
        m=load(p,True); print(os.path.basename(p),'bbox',m['pos'].min(0).round(1),m['pos'].max(0).round(1))
