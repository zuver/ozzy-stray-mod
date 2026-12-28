"""after cooking: solid hair in the small mips, and hand the other cats their own look back. args: <Stray Content folder>. Writes build/patched"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys,os,struct,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from exports import parse
R=OZ; CK=R+'/Hk_project/Saved/Cooked/WindowsNoEditor/Hk_project/Content/'; X=sys.argv[1]; OUT=R+'/build/patched/'; w8=np.array([0,7,1,2,3,4,5,6])/7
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
put(T,ua,bytes(u))
# ---- Stray's own cat under a second name. Every other cat keeps it, and none of Stray's textures or materials are replaced
from addref import addref
def rename(b,prs):
    for a,c in prs:
        assert len(a)==len(c); n=b.count(a); b=b.replace(a,c); assert n,a
    return b
C='Character/Cat/'; G='/Game/'+C; rd=lambda p,e:open(X+'/'+p+e,'rb').read(); sh=lambda p:p.split('/')[-1]
for o,n in (('SKM_Cat','SKM_Ca0'),('Cat_Furmesh','Cat_Furmes0')): put(C+'Mesh/'+n,rename(rd(C+'Mesh/'+o,'.uasset'),[(o.encode()+b'\0',n.encode()+b'\0')]),rd(C+'Mesh/'+o,'.uexp'))
def edit(q,to=None,ren={},ext='.uasset',**k):
    """ren: {asset path: new path}, for every name the package has for that asset"""
    have=set(parse(X+'/'+q+ext)[1]); names={o:n for a,c in ren.items() for o,n in ((a,c),(a+'.'+sh(a),c+'.'+sh(c)),(sh(a),sh(c)),(sh(a)+'_C',sh(c)+'_C'),(f'Default__{sh(a)}_C',f'Default__{sh(c)}_C')) if o in have}
    assert all(a in names for a in ren),q; h,v=addref(X+'/'+q,names=names,ext=ext,**k); put(to or q,h,v,ext)
HIS={G+'Mesh/SKM_Cat':(G+'Mesh/SKM_Ca0','SkeletalMesh'),G+'Mesh/Cat_Furmesh':(G+'Mesh/Cat_Furmes0','SkeletalMesh')}; W='Map/_MainGame/01_InsideTheWall/'; CC=C+'BP/Bp_Cat_Cinematic'; C0=C+'BP/Bp_Cat_Cinemati0'
def changed(b,nid):
    """the game only copies the settings a cooked list names from this template: name the fur mesh too"""
    T=lambda n,t:struct.pack('<4i',nid(n),0,nid(t),0); e0=b.index(T('PropertyName','NameProperty')+struct.pack('<2ibi',8,0,0,nid('LayerCount'))); e1=b.index(T('PropertyName','NameProperty'),e0+1); new=bytearray(b[e0:e1]); struct.pack_into('<i',new,25,nid('SkeletalGrowMesh')); b=bytearray(b)
    for n in ('Records','CookedComponentInstancingData','ChangedPropertyList'):
        q=0 if n=='Records' else b.rindex(T(n,'StructProperty' if n[0:2]=='Co' else 'ArrayProperty'),0,e0); s=[q+16]
        if n!='CookedComponentInstancingData': assert b[q:q+16]==T(n,'ArrayProperty')==b[q+37:q+45]+T(n,'ArrayProperty')[8:]; s.append(q+53)
        for o in s: struct.pack_into('<i',b,o,struct.unpack_from('<i',b,o)[0]+len(new))
    struct.pack_into('<i',b,q+33,struct.unpack_from('<i',b,q+33)[0]+1); return bytes(b[:e0]+new+b[e0:])
q='Sequences/InsideTheWall/Cat_Follow/BP_CatFollow'; h,v=addref(X+'/'+q,{51:[('SkeletalMesh','/Script/Engine','SkeletalMesh',G+'Mesh/SKM_Ca0')],38:[('SkeletalGrowMesh','/Script/Engine','SkeletalMesh',G+'Mesh/Cat_Furmes0')]},data={39:changed}); put(q,h,v)      # the three companions
for f in ('black','cow'): edit(W+'CatCine/Bp_Cat_Cinematic_'+f,swap=HIS)
edit(CC,C0,ren={'/Game/'+CC:'/Game/'+C0},swap=HIS)      # in the cutscenes all cats share one blueprint: this second one is for the others
OZ_={G+'Texture/export/MI_CAT_Body':G+'Material/MI_OzzyBody',G+'Texture/export/M_Cat_Head':G+'Material/MI_OzzyHead'}
edit(W+'SEQ_Intro',ren=OZ_,clone={'/Game/'+CC:'/Game/'+C0},use=(4,5)); edit('Map/_Cinamtics/InsideTheWall_Falling/Sequence/shots/shot150/shot150',clone={'/Game/'+CC:'/Game/'+C0},use=(1,2,3))
# ---- Ozzy's own fur and eyes wherever Stray names the player's by hand
for f in ('Off','ON','ON_HDScreenshots'): edit(C+'Fur/M_Fur_2sidedshading_backpack'+f,ren={G+'Texture/export/Cat_furmesh_CO':G+'Ozzy/T_OzzyFur',G+'Texture/export/Cat_furmesh_FurGrowth':G+'Ozzy/T_OzzyFurGrowth'})
EYE={G+'Material/MI_eye_cinematic':G+'Material/MI_OzzyEye'}; edit(CC,ren=EYE); edit('GUI/GameMenus/Gamemenu_anim',ren=EYE); edit('Map/_MainGame/HK_Project_MainStart',ren={G+'Material/MI_eye':G+'Material/MI_OzzyEye'},ext='.umap')
# ---- the shared skeleton: let the trunk bones follow each mesh's own proportions, and keep the ear joints where each mesh has them (nothing changes for Stray's own cats)
import shorten; q='Character/Cat/Mesh/SKL_Cat'; MODE='EBoneTranslationRetargetingMode'; h,v=addref(X+'/'+q,{},more=[MODE+'::AnimationScaled',MODE+'::AnimationRelative']); _,N,_,_=parse(X+'/'+q+'.uasset'); N=list(N); v=bytearray(v)
r_=v.find(struct.pack('<2ii',N.index('root'),0,-1)); nb=struct.unpack_from('<i',v,r_-4)[0]; bn=[(lambda a,z:N[a]+(f'_{z-1}' if z else ''))(*struct.unpack_from('<2i',v,r_+12*i)) for i in range(nb)]
tag=struct.pack('<2i2i2i2i',N.index('TranslationRetargetingMode'),0,N.index('ByteProperty'),0,8,0,N.index(MODE),0)+b'\0'; at=[]; p=v.find(tag)
while p>=0: at.append(p+len(tag)); p=v.find(tag,p+1)
assert len(at)==nb==250 and all(struct.unpack_from('<2i',v,a)==(N.index(MODE+'::Animation'),0) for a in at)
for k_,l_ in enumerate((shorten.BONES,shorten.EARS)):
    for b_ in l_: struct.pack_into('<2i',v,at[bn.index(b_)],len(N)+k_,0)
put(q,h,bytes(v)); print('skeleton: scaled bones',shorten.BONES,'moved joints',shorten.EARS)
# ---- without the lists only tessellation would read, his model is a good deal smaller on disk and on the graphics card. And his hairs (materials 3 and 4) cast no shadow, his skin does that for them (hull.py): the import script cannot set this
import cookedlods; from lod import parse as skel; q=CK+'Character/Cat/Mesh/SKM_Cat'; at=skel(q+'.uasset')[3]; ex=parse(q+'.uasset')[3]; k=max(range(len(ex)),key=lambda i:ex[i][3])+1; saved=[]
def light(d,nid):
    r,c=cookedlods.no_neighbours(d,at-ex[k-1][4]); b=bytearray(r); S=[x for x in cookedlods.walk(r,at-ex[k-1][4])[0][0] if x[0] in (3,4)]; assert len(S)==2
    for x in S: assert struct.unpack_from('<i',b,x[3])[0]==1; struct.pack_into('<i',b,x[3],0)
    saved.append(c); return bytes(b)
h,v=addref(q,data={k:light}); open(q+'.uasset','wb').write(h); open(q+'.uexp','wb').write(v); print('lighter model: neighbour lists out, %.0f MB of %.0f, his hairs cast no shadow'%(saved[0]/1e6,(len(v)+saved[0])/1e6))
