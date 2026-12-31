"""change a cooked 4.27 package: add object properties, or rewrite an export"""
import struct
from exports import parse
def addref(path,want={},data={}):
    """want: {export number: [(property, class package, class, asset path or path.Object)]},
    data: {export number: function(its bytes, name -> number) -> new bytes}. -> new header, new uexp"""
    b,N,imp,ex=parse(path+'.uasset'); u=open(path+'.uexp','rb').read(); N=list(N); n0,i0=len(N),len(imp)
    q=20; cc=struct.unpack_from('<i',b,q)[0]; q+=4+cc*20; Q=q; hdr=struct.unpack_from('<i',b,q)[0]; l=struct.unpack_from('<i',b,q+4)[0]; q+=8+l
    fl,nc,no,gc,go,ec,eo,ic,io,do,sc,so,sn=struct.unpack_from('<I12i',b,q); T=q+52; gen=struct.unpack_from('<i',b,T+20)[0]; assert gen==1 and hdr==len(b)
    r=T+24+8+2*0; ar=[k for k in range(T+30,T+140) if struct.unpack_from('<i',b,k)[0]==do+ec*4]; assert len(ar)==1; ar=ar[0]
    pc,po=struct.unpack_from('<2i',b,ar+20); bulk=struct.unpack_from('<q',b,ar+4)[0]; assert po+pc*4==hdr and bulk==hdr+len(u)-4,(pc,po,bulk)
    def nid(s):
        if s not in N: N.append(s)
        return N.index(s)
    ni=[]; add={}; idx={}
    for k,L in want.items():
        for prop,cp,cl,a in L:
            if a not in idx: ni.append(struct.pack('<7i',nid('/Script/CoreUObject'),0,nid('Package'),0,0,nid(a.split('.')[0]),0)); pk=-(i0+len(ni)); ni.append(struct.pack('<7i',nid(cp),0,nid(cl),0,pk,nid(a.replace('.','/').split('/')[-1]),0)); idx[a]=-(i0+len(ni))
            add.setdefault(k,[]).append((struct.pack('<6i',nid(prop),0,nid('ObjectProperty'),0,4,0)+b'\0'+struct.pack('<i',idx[a]),idx[a]))
    # exports must keep their order: properties go in front of the existing ones
    dep=list(struct.unpack_from('<%di'%pc,b,po)); E=bytearray(b[eo:eo+104*ec]); cuts=[]
    for k,L in add.items():
        o=104*(k-1); f,a,c,d,e=struct.unpack_from('<5i',E,o+84); lst=dep[f:f+a+c+d+e]
        for _,i in L: lst.insert(a,i)
        struct.pack_into('<5i',E,o+84,len(dep),a,c+len(L),d,e); dep+=lst; cuts.append((ex[k-1][4],0,b''.join(x for x,_ in L),k))
    for k,fn in data.items(): sz,off=ex[k-1][3:5]; assert k not in add; cuts.append((off,sz,fn(u[off:off+sz],nid),k))
    raw=[]; p=no
    for i in range(n0): l=struct.unpack_from('<i',b,p)[0]; e=p+4+(l if l>0 else -2*l)+4; raw.append(b[p:e]); p=e
    assert p==io; ent=lambda s:struct.pack('<i',len(s)+1)+s.encode()+b'\0'+b'\0'*4; nb=b''.join(raw[i] if i<n0 else ent(s) for i,s in enumerate(N)); ib=b''.join(ni); I=b''.join(struct.pack('<7i',*m) for m in imp)
    ne=b[io+28*ic:eo]; assert no<io<eo<do; s1=len(nb)-(io-no); H=s1+len(ib)+4*(len(dep)-pc)
    out=bytearray(b[:no]+nb+I+ib+ne+bytes(E)+b[eo+104*ec:po]+struct.pack('<%di'%len(dep),*dep)); s2=s1+len(ib); eo2=eo+s2
    for i in range(ec):
        sz,off=struct.unpack_from('<2q',out,eo2+104*i+28); rel=off-hdr; g=sum(len(x)-d for p,d,x,k in cuts if p<rel); own=sum(len(x)-d for p,d,x,k in cuts if k==i+1); struct.pack_into('<2q',out,eo2+104*i+28,sz+own,rel+g+hdr+H)
    v=bytearray(); last=0
    for p,d,x,k in sorted(cuts): v+=u[last:p]+x; last=p+d
    v+=u[last:]
    struct.pack_into('<i',out,Q,hdr+H); struct.pack_into('<12i',out,q+4,len(N),no,gc,go,ec,eo2,ic+len(ni),io+s1,do+s2,sc,so+s2 if so else 0,sn+s2 if sn else 0)
    struct.pack_into('<i',out,T+28,len(N)); struct.pack_into('<i',out,ar,do+ec*4+s2); struct.pack_into('<q',out,ar+4,hdr+H+len(v)-4); struct.pack_into('<2i',out,ar+20,len(dep),po+s2)
    assert len(out)==hdr+H; return bytes(out),bytes(v)
