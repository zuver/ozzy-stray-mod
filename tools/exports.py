"""exports.py package regex : list exports of a cooked package whose data points at imports matching regex"""
import sys,os,struct,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ue import names
def parse(p):
    b=open(p,'rb').read(); N=names(p); q=20; cc=struct.unpack_from('<i',b,q)[0]; q+=4+cc*20; hdr=struct.unpack_from('<i',b,q)[0]; q+=4; l=struct.unpack_from('<i',b,q)[0]; q+=4+l
    fl,nc,no,gc,go,ec,eo,ic,io=struct.unpack_from('<I8i',b,q); imp=[struct.unpack_from('<7i',b,io+28*i) for i in range(ic)]; ex=[]
    for i in range(ec):
        c,su,te,ou,n1,n2=struct.unpack_from('<6i',b,eo+104*i); sz,off=struct.unpack_from('<2q',b,eo+104*i+28); ex.append((c,ou,N[n1]+(f'_{n2-1}' if n2 else ''),sz,off-hdr))
    return b,N,imp,ex
if __name__=='__main__':
    p,rx=sys.argv[1:3]; b,N,imp,ex=parse(p); nm=lambda i:N[imp[-i-1][5]] if i<0 else None; u=open(os.path.splitext(p)[0]+'.uexp','rb').read()
    ids={-i-1:N[x[5]] for i,x in enumerate(imp) if re.search(rx,N[x[5]],re.I) and not N[x[5]].startswith('/')}
    for k,(c,ou,n,sz,off) in enumerate(ex):
        d=u[off:off+sz]; h=sorted({v for i,v in ids.items() if struct.pack('<i',i) in d})
        if h or re.search(rx,nm(c) or '',re.I): print(' ',k+1,n,'|class',nm(c),'|in',ex[ou-1][2] if ou>0 else ou,'|',h)
