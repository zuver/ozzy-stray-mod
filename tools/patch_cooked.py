"""after cooking: solid hair in the small mips (-> build/patched) and a lighter model (in the cooked folder)"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys,os,struct,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from exports import parse
R=OZ; CK=R+'/Hk_project/Saved/Cooked/WindowsNoEditor/Hk_project/Content/'; OUT=R+'/build/patched/'; w8=np.array([0,7,1,2,3,4,5,6])/7
shutil.rmtree(OUT,ignore_errors=True)
def put(rel,ua,ue,ext='.uasset'):
    os.makedirs(os.path.dirname(OUT+rel),exist_ok=True); open(OUT+rel+ext,'wb').write(ua); open(OUT+rel+'.uexp','wb').write(ue); print('wrote',rel,len(ua),len(ue))
def mips(u,n):
    p=u.find(b'PF_DXT5')+8
    while n>=4:
        sz=(n//4)**2*16; e=u.find(struct.pack('<3i',n,n,1),p+sz)
        if e<0: return
        yield n,e-sz,sz; p=e+12; n//=2
def dec(b):
    a0,a1=b[:,0].astype(float),b[:,1].astype(float); bits=np.zeros(len(b),np.uint64)
    for k in range(6): bits|=b[:,2+k].astype(np.uint64)<<np.uint64(8*k)
    ix=np.stack([(bits>>np.uint64(3*k))&np.uint64(7) for k in range(16)],1).astype(int); A8=a0[:,None]+(a1-a0)[:,None]*w8[ix]; A6=a0[:,None]+(a1-a0)[:,None]*(np.array([0,5,1,2,3,4,0,0])/5)[ix]
    return np.where((a0>a1)[:,None],A8,np.where(ix==6,0,np.where(ix==7,255,A6)))/255
def enc(b,A):
    v=np.clip(np.round(A*255),0,255); hi,lo=v.max(1),v.min(1); fl=hi==lo; hi=np.where(fl&(hi<255),hi+1,hi); lo=np.where(fl&(hi>=255)&(lo>=255),254,lo)
    t=(hi[:,None]-v)/(hi-lo)[:,None]; s=np.round(t*7).astype(int); ix=np.array([0,2,3,4,5,6,7,1])[s].astype(np.uint64); bits=np.zeros(len(b),np.uint64)
    for k in range(16): bits|=ix[:,k]<<np.uint64(3*k)
    b[:,0],b[:,1]=hi,lo
    for k in range(6): b[:,2+k]=((bits>>np.uint64(8*k))&np.uint64(255)).astype(np.uint8)
    return b
T='Character/Cat/Ozzy/T_OzzyHair'; ua=open(CK+T+'.uasset','rb').read(); u=bytearray(open(CK+T+'.uexp','rb').read())
for n,o,sz in mips(bytes(u),2048):
    b=np.frombuffer(bytes(u[o:o+sz]),np.uint8).reshape(-1,16).copy(); A=dec(b); lo,hi={2048:(0,1),1024:(.08,.85)}.get(n,(.08,.70)); B=np.clip((A-lo)/(hi-lo),0,1); c=enc(b.copy(),B); q=dec(c); q=q[q>.05]; print(f'  mip {n}: median {np.median(A[A>.05]):.2f} -> {np.median(q):.2f}, cover {(A>.33).mean():.2f} -> {(dec(c)>.33).mean():.2f}'); u[o:o+sz]=c.tobytes()
# the short hairs on his nose are a tenth of a centimetre long: from a few steps away they used the very smallest copies, where black and white fur are mixed into one light grey, and his nose turned white. So the copies end at 32 pixels
from addref import addref
def ends(d,nid,least=32):
    p=d.find(b'PF_DXT5'); n,=struct.unpack_from('<i',d,p+12); q=p+16; keep=0
    for i in range(n):
        size,=struct.unpack_from('<i',d,q+12); w,=struct.unpack_from('<i',d,q+24+size)
        if w>=least: keep=i+1; cut=q+36+size
        q+=36+size
    b=bytearray(d[:cut]+d[q:]); struct.pack_into('<i',b,p+12,keep); struct.pack_into('<q',b,p-24,struct.unpack_from('<q',d,p-24)[0]-(q-cut)); print('hair texture: %d of %d copies kept'%(keep,n)); return bytes(b)
put(T,ua,bytes(u)); put(T,*addref(OUT+T,data={1:ends}))
# ---- without the lists only tessellation would read, his model is a good deal smaller on disk and on the graphics card. And his hairs (materials 3 and 4) cast no shadow, his skin does that for them (hull.py): the import script cannot set this
import cookedlods; from lod import parse as skel; q=CK+'Character/Cat/Mesh/SKM_Cat'; at=skel(q+'.uasset')[3]; ex=parse(q+'.uasset')[3]; k=max(range(len(ex)),key=lambda i:ex[i][3])+1; saved=[]
def light(d,nid):
    r,c=cookedlods.no_neighbours(d,at-ex[k-1][4]); b=bytearray(r); S=[x for x in cookedlods.walk(r,at-ex[k-1][4])[0][0] if x[0] in (3,4)]; assert len(S)==2
    for x in S: assert struct.unpack_from('<i',b,x[3])[0]==1; struct.pack_into('<i',b,x[3],0)
    saved.append(c); return bytes(b)
h,v=addref(q,data={k:light}); open(q+'.uasset','wb').write(h); open(q+'.uexp','wb').write(v); print('lighter model: neighbour lists out, %.0f MB of %.0f, his hairs cast no shadow'%(saved[0]/1e6,(len(v)+saved[0])/1e6))
