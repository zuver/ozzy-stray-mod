"""read-only: pakx.py list pak outdir regex"""
import re,struct,sys,os,ctypes,zlib
L,K,OUT,RX=sys.argv[1:5]
oo=ctypes.CDLL(os.environ['OZZY_OODLE']).OodleLZ_Decompress
oo.restype=ctypes.c_ssize_t; P=ctypes.c_void_p; Z=ctypes.c_ssize_t; I=ctypes.c_int
oo.argtypes=[ctypes.c_char_p,Z,P,Z,I,I,I,P,Z,P,P,P,Z,I]
f=open(K,'rb'); n=bad=0
for l in open(L,encoding='utf-8',errors='replace'):
    m=re.search(r'Display: "([^"]+)" offset: (\d+)',l)
    if not m or not re.search(RX,m[1],re.I): continue
    o=int(m[2]); f.seek(o); _,cs,us,me=struct.unpack('<QQQI',f.read(28)); f.read(20)
    if me==0: f.read(5); d=f.read(us)
    else:
        nb,=struct.unpack('<I',f.read(4)); bl=[struct.unpack('<2Q',f.read(16)) for _ in range(nb)]; _,bs=struct.unpack('<BI',f.read(5)); d=b''
        for a,b in bl:
            f.seek(o+a); c=f.read(b-a); w=min(bs,us-len(d))
            if me==1: d+=zlib.decompress(c)
            else:
                r=ctypes.create_string_buffer(w); g=oo(c,len(c),r,w,1,0,0,None,0,None,None,None,0,3)
                if g!=w: bad+=1; print('BAD',m[1],g,w); break
                d+=r.raw
    if len(d)!=us: continue
    p=os.path.join(OUT,m[1]); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(d); n+=1
print('extracted',n,'bad',bad)
