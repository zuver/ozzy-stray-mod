"""after cooking: solid hair in the small mips, and hand the other cats their own look back. args: <Stray Content folder>. Writes build/patched"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys,os,struct,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from exports import parse
R=OZ; CK=R+'/Hk_project/Saved/Cooked/WindowsNoEditor/Hk_project/Content/'; X=sys.argv[1]; OUT=R+'/build/patched/'; w8=np.array([0,7,1,2,3,4,5,6])/7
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
T='Character/Cat/Texture/Moustache_D'; ua=open(CK+T+'.uasset','rb').read(); u=bytearray(open(CK+T+'.uexp','rb').read())
for n,o,sz in mips(bytes(u),2048):
    b=np.frombuffer(bytes(u[o:o+sz]),np.uint8).reshape(-1,16).copy(); A=dec(b); lo,hi={2048:(0,1),1024:(.08,.85)}.get(n,(.08,.70)); B=np.clip((A-lo)/(hi-lo),0,1); c=enc(b.copy(),B); q=dec(c); q=q[q>.05]; print(f'  mip {n}: median {np.median(A[A>.05]):.2f} -> {np.median(q):.2f}, cover {(A>.33).mean():.2f} -> {(dec(c)>.33).mean():.2f}'); u[o:o+sz]=c.tobytes()
put(T,ua,bytes(u))
def rename(b,prs):
    for a,c in prs:
        assert len(a)==len(c); n=b.count(a); b=b.replace(a,c); assert n,a
    return b
C='Character/Cat/'; M=X+'/'+C
rd=lambda p,e:open(p+e,'rb').read()
ren=[(b'SKM_Cat\0',b'SKM_Ca0\0'),(b'M_Moustache_Inst\0',b'M_Moustache_Ins0\0')]
put(C+'Mesh/SKM_Ca0',rename(rd(M+'Mesh/SKM_Cat','.uasset'),ren),rd(M+'Mesh/SKM_Cat','.uexp'))
put(C+'Mesh/Cat_Furmes0',rename(rd(M+'Mesh/Cat_Furmesh','.uasset'),[(b'Cat_Furmesh\0',b'Cat_Furmes0\0')]),rd(M+'Mesh/Cat_Furmesh','.uexp'))
put(C+'Material/M_Moustache_Ins0',rename(rd(M+'Material/M_Moustache_Inst','.uasset'),[(b'M_Moustache_Inst\0',b'M_Moustache_Ins0\0'),(b'M_Moustache\0',b'M_Moustach0\0'),(b'Moustache_D\0',b'Moustache_0\0')]),rd(M+'Material/M_Moustache_Inst','.uexp'))
put(C+'Texture/Moustache_0',rename(rd(M+'Texture/Moustache_D','.uasset'),[(b'Moustache_D\0',b'Moustache_0\0')]),rd(M+'Texture/Moustache_D','.uexp'))
for e in ('ubulk','uptnl'):
    if os.path.exists(M+'Texture/Moustache_D.'+e): shutil.copyfile(M+'Texture/Moustache_D.'+e,OUT+C+'Texture/Moustache_0.'+e); print('copied',e)
put(C+'Material/MI_Moustache_BlackCat',rename(rd(M+'Material/MI_Moustache_BlackCat','.uasset'),[(b'M_Moustache\0',b'M_Moustach0\0'),(b'Moustache_D\0',b'Moustache_0\0')]),rd(M+'Material/MI_Moustache_BlackCat','.uexp'))
for k_ in ('0',):      # the hair texture is wired into the parent, so each group of cats needs its own parent
    put(C+'Material/M_Moustach'+k_,rename(rd(M+'Material/M_Moustache','.uasset'),[(b'M_Moustache\0',b'M_Moustach'+k_.encode()+b'\0'),(b'Moustache_D\0',b'Moustache_'+k_.encode()+b'\0')]),rd(M+'Material/M_Moustache','.uexp'))
for f in ('black','cow'):
    q='Map/_MainGame/01_InsideTheWall/CatCine/Bp_Cat_Cinematic_'+f; put(q,rename(rd(X+'/'+q,'.uasset'),[(b'SKM_Cat\0',b'SKM_Ca0\0'),(b'Cat_Furmesh\0',b'Cat_Furmes0\0')]),rd(X+'/'+q,'.uexp'))
# ---- the three companion cats: their shared blueprint template gets Stray's own cat mesh and fur mesh back
from addref import addref
q='Sequences/InsideTheWall/Cat_Follow/BP_CatFollow'; G='/Game/Character/Cat/Mesh/'; h,v=addref(X+'/'+q,{51:[('SkeletalMesh','/Script/Engine','SkeletalMesh',G+'SKM_Ca0')],38:[('SkeletalGrowMesh','/Script/Engine','SkeletalMesh',G+'Cat_Furmes0')]}); put(q,h,v)
# ---- the shared skeleton: let the trunk bones follow each mesh's own proportions (exactly 1x for Stray's own cats)
import shorten; q='Character/Cat/Mesh/SKL_Cat'; MODE='EBoneTranslationRetargetingMode'; h,v=addref(X+'/'+q,{},more=[MODE+'::AnimationScaled']); _,N,_,_=parse(X+'/'+q+'.uasset'); N=list(N); v=bytearray(v)
r_=v.find(struct.pack('<2ii',N.index('root'),0,-1)); nb=struct.unpack_from('<i',v,r_-4)[0]; bn=[(lambda a,z:N[a]+(f'_{z-1}' if z else ''))(*struct.unpack_from('<2i',v,r_+12*i)) for i in range(nb)]
tag=struct.pack('<2i2i2i2i',N.index('TranslationRetargetingMode'),0,N.index('ByteProperty'),0,8,0,N.index(MODE),0)+b'\0'; at=[]; p=v.find(tag)
while p>=0: at.append(p+len(tag)); p=v.find(tag,p+1)
assert len(at)==nb==250 and all(struct.unpack_from('<2i',v,a)==(N.index(MODE+'::Animation'),0) for a in at)
for b_ in shorten.BONES: struct.pack_into('<2i',v,at[bn.index(b_)],len(N),0)
put(q,h,bytes(v)); print('skeleton: scaled bones',shorten.BONES)
