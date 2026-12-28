"""cookedlods.py: the versions (levels of detail) inside a cooked UE 4.27 skeletal mesh: where their sections stand, and taking out the neighbour lists that only tessellation uses. No material here does, and they are 222 of his 555 MB"""
import os,sys,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cookedmesh import R as Rd
def lod_at(u,q):      # one version: its sections: material, triangles and where that count stands, where the shadow flag stands, points, bones per point and where that stands. None if there is none at q
    r=Rd(u,q); S=[]
    if r.g('2B')[0]>1: return
    if r.g('2i')!=(0,1): return
    n=r.g('i')
    if not 0<n<400: return
    r.q+=2*n; k=r.g('i')
    if not 0<k<9: return
    for _ in range(k):
        r.g('2B'); mi=r.g('H'); r.g('I'); at=r.q; nt=r.g('I'); r.g('i'); r.g('B'); cs=r.q; r.g('i'); r.g('I'); assert r.g('i')==0; nb=r.g('i'); r.q+=2*nb; nv,mx=r.g('Ii'); bp=r.q-4; r.g('h'); r.q+=20; dn=r.g('i'); r.q+=4*dn; dn=r.g('i'); r.q+=8*dn; r.g('i'); S.append((mi,nt,at,cs,nv,mx,bp))
    n=r.g('i'); r.q+=2*n; r.g('I'); fl=r.q; bare=r.g('2B')[1]&1; r.g('B'); r.bulk(); r.g('2i'); r.bulk(); r.g('2B'); r.g('4i'); r.bulk(); r.bulk(); r.g('2B'); r.g('5i'); r.bulk(); r.g('2B'); r.bulk(); r.g('i'); t0=r.q
    if not bare: r.g('B'); r.bulk()      # a list of neighbours, four times as long as the triangles themselves, that only tessellation needs
    return S,r.q,fl,t0
def walk(u,q):
    r=Rd(u,q); assert r.g('i')==1; nl=r.g('i'); q=r.q; out=[]
    for L in range(nl):
        for d in range(0,400):
            try: x=lod_at(u,q+d)
            except (struct.error,AssertionError): x=None
            if x: break
        else: raise SystemExit(f'version {L} not found')
        out.append(x); q=x[1]
    return out
def no_neighbours(u,start):
    """the file without those lists, marked the way Unreal itself marks a file that never had them. start: where the versions begin (lod.parse)"""
    W=walk(u,start); b=bytearray(u); cut=0
    for S,end,fl,t0 in reversed(W):
        if end>t0: b[fl+1]|=1; del b[t0:end]; cut+=end-t0
    assert [x[0][-1][:2] for x in walk(bytes(b),start)]==[x[0][-1][:2] for x in W]; return bytes(b),cut
