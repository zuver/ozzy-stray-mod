import struct,sys,re,os,glob
def names(p):
    d=open(p,'rb').read(); s=[]; i=d.find(b'\x05\x00\x00\x00None\x00')
    alts=[m.start() for m in re.finditer(rb'[\x02-\xff]\x00\x00\x00[\x20-\x7e]{1,254}\x00',d[:3000])]
    cnt,off=None,None
    q=28+0
    fl,=struct.unpack_from('<i',d,28); q=32+max(fl,0) # folder name
    q+=4; cnt,off=struct.unpack_from('<2i',d,q)
    i=off
    for _ in range(cnt):
        n,=struct.unpack_from('<i',d,i); i+=4
        if n<0: t=d[i:i-2*n].decode('utf-16le'); i+=-2*n
        else: t=d[i:i+n].decode('latin1'); i+=n
        i+=4; s.append(t.rstrip('\0'))
    return s
def bones(p):
    N=names(p); u=open(p[:-6]+'uexp','rb').read(); best=[]
    for m in re.finditer(rb'\x00\x00\x00\x00\xff\xff\xff\xff',u):
        a=m.start()-4
        if a<4: continue
        c,=struct.unpack_from('<i',u,a-4)
        if not 5<c<600 or a+12*c>len(u): continue
        r=[struct.unpack_from('<3i',u,a+12*k) for k in range(c)]
        if all(0<=x[0]<len(N) and x[2]<k and (k==0 or x[2]>=0) for k,x in enumerate(r)) and c>len(best):
            q=a+12*c; tc,=struct.unpack_from('<i',u,q); tr=[struct.unpack_from('<10f',u,q+4+40*k) for k in range(tc)] if tc==c else []
            best=[(N[x[0]]+(f'_{x[1]-1}' if x[1] else ''),x[2],tr[k] if tr else None) for k,x in enumerate(r)]
    return best
if __name__=='__main__':
    for p in sys.argv[1:]:
        try: print('=====',os.path.basename(p)); print(' | '.join(names(p)))
        except Exception as e: print('ERR',e)
