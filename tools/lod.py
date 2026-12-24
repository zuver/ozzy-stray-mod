"""parse cooked 4.27 skeletal mesh LOD0: sections, indices, positions, normals, uvs, weights"""
import sys,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ue import names,bones
def parse(p):
    N=names(p); u=open(p[:-6]+'uexp','rb').read(); B=bones(p); nb=len(B)
    # find end of ref skeleton
    import re
    for m in re.finditer(struct.pack('<i',nb),u):
        a=m.start()+4
        if a+12*nb<len(u) and struct.unpack_from('<i',u,a+8)[0]==-1 and struct.unpack_from('<i',u,a+12*nb)[0]==nb: break
    q=a+12*nb+4+40*nb; nm,=struct.unpack_from('<i',u,q); q+=4+12*nm
    return N,u,B,q
if __name__=='__main__':
    for p in sys.argv[1:]:
        N,u,B,q=parse(p); print(os.path.basename(p),'size',len(u),'after refskel',q); print(struct.unpack_from('<60i',u,q)); print(u[q:q+160].hex())
        i=u.find(b'\x0c\x00\x00\x00'); 
