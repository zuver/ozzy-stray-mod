import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import bpy,sys,os,numpy as np
R=OZ; sys.path[:0]=[R+'/tools']; C=sys.argv[-1]
from cookedmesh import load
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src=open(R+'/tools/dxt.py').read().split('ims=[]')[0].replace("C,OUT=sys.argv[sys.argv.index('--')+1:]",''); exec(src)
def save(n,a,srgb=False):
    a=np.clip(a,0,1); h,w=a.shape[:2]; im=bpy.data.images.new(n,w,h); im.colorspace_settings.name='Non-Color'; im.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1))],2)[::-1].astype('f4').ravel()); im.filepath_raw=f'{R}/build/tex/{n}.png'; im.file_format='PNG'; im.save(); print('wrote',n,a.shape)
im=bpy.data.images.load(R+'/ozzy_src/T_Ozzy_Skin_BC.png'); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3].copy()
print('patch areas empty:',a[30:170,1130:1270].max(),a[30:170,1280:1420].max()); a[30:170,1130:1270]=(.86,.82,.72); a[30:170,1280:1420]=(.70,.38,.38)
save('T_OzzyBody',a); save('T_OzzyFlat',np.broadcast_to(np.array([.5,.5,1.]),(256,256,3)))
# ---- fur growth map
o=bpy.data.objects['SKM_Cat']; D=np.load(R+'/ozzy_src/surf.npz'); nb=len(D['co']); P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)[:nb]; tri,uv,cn=D['tri'],D['uv'],D['canon']; inner=D['inner'].astype(float)
N=1024; tex=np.full((N,N),-1,int); bc=np.zeros((N,N,3)); T=uv.copy(); T[...,1]=1-T[...,1]; T=T*N-.5
for t in range(len(tri)):
    p,q,r=T[t]; x0,y0=np.maximum(np.floor(T[t].min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(T[t].max(0)).astype(int)+1,N-1); d=(q[1]-r[1])*(p[0]-r[0])+(r[0]-q[0])*(p[1]-r[1])
    if abs(d)<1e-9 or x1<x0 or y1<y0: continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); u=((q[1]-r[1])*(X-r[0])+(r[0]-q[0])*(Y-r[1]))/d; v=((r[1]-p[1])*(X-r[0])+(p[0]-r[0])*(Y-r[1]))/d; k=(u>-.05)&(v>-.05)&(1-u-v>-.05); tex[Y[k],X[k]]=t; bc[Y[k],X[k]]=np.stack([u,v,1-u-v],-1)[k]
m=tex>=0; tt=tri[tex[m]]; b=bc[m][...,None]; at=lambda q:(q[tt]*b).sum(1); pp,pc=at(P),at(cn); ino=at(inner[:,None])[:,0]
S=load(R+'/orig/Mesh/Cat_Furmesh.uasset'); SP=S['pos']*[1,-1,1]; st=S['tri']; bv=BVHTree.FromPolygons([Vector(v) for v in SP],[tuple(map(int,t)) for t in st]); G=dec(C+'/Texture/export/Cat_furmesh_FurGrowth',1024); su=S['uv'][:,0]
def bary(h,f): A,B_,C_=SP[st[f]]; v0,v1,v2=B_-A,C_-A,np.array(h)-A; M=np.array([[v0@v0,v0@v1],[v0@v1,v1@v1]]); s=np.linalg.lstsq(M,np.array([v2@v0,v2@v1]),rcond=None)[0]; return np.array([1-s.sum(),*s])
import os; smp=np.zeros((len(pp),3)); cp_=R+'/build/smp_cache.npz'; step=np.arange(len(pp))
if os.path.exists(cp_):      # look up again only the texels whose skin moved since last time
    c_z=np.load(cp_)
    if c_z['pp'].shape==pp.shape and np.array_equal(c_z['G'],G[::16,::16]): same=np.abs(c_z['pp']-pp).max(1)<1e-5; smp[same]=c_z['smp'][same]; step=np.nonzero(~same)[0]
print('fur mask texels looked up',len(step),'of',len(pp))
for i in step:
    h,_,f,_=bv.find_nearest(Vector(pp[i])); z=bary(h,f)@su[st[f]]; smp[i]=G[int(np.clip(z[1],0,.999)*1024),int(np.clip(z[0],0,.999)*1024)]
np.savez(cp_,pp=pp,smp=smp,G=G[::16,::16])
ok=1-np.clip(ino*2,0,1)
import ozzy_fields as F
ax=np.abs(pc[:,0]); q=np.stack([ax,pc[:,1],pc[:,2]],1); ok*=1-(F.nose(pc)>.4); ok*=F.ss(.02,.22,F.lid_gap(q)); no=at(D['no']); ok*=1-((pc[:,2]<.6)&(no[:,2]<-.5))
harness=np.where(smp[:,1]>.5,np.clip(smp[:,2]/np.maximum(smp[:,1],.01),0,1),1); harness=(harness>.5).astype(float); hd=pc[:,1]<-15; harness[hd]=1
out=np.zeros((N,N,3)); out[m]=np.stack([smp[:,0],ok,ok*harness],1); M=m.astype(float); print('harness share of coat',round(1-harness.mean(),3))
for _ in range(8):
    s=sum(np.roll(out*M[...,None],d,(0,1)) for d in ((0,1),(0,-1),(1,0),(-1,0))); c=sum(np.roll(M,d,(0,1)) for d in ((0,1),(0,-1),(1,0),(-1,0))); e=(M<.5)&(c>0); out[e]=s[e]/c[e][:,None]; M[e]=1
save('T_OzzyFurGrowth',out)
# white wisp between the eyes and the spot under his nose, broken up into hairs
bz=np.zeros((N,N)); bz[m]=F.blaze(pc)*(pc[:,2]>22.15)*(1-((pc[:,2]<23.9)&(np.abs(pc[:,0]-.08)>.55))); fur=a.copy(); bz=np.kron(bz,np.ones((2,2))); g_=np.random.default_rng(5).random((2048,2048)); g_=(g_+np.roll(g_,1,0)+np.roll(g_,2,0)+np.roll(g_,3,0))/4; k_=np.clip((np.where(bz>.10,bz,0)*.95-(g_-.28)*1.5)*4,0,1)[...,None]*(bz>.10)[...,None]; hi_=np.zeros((N,N)); hi_[m]=pc[:,2]>24.6; hi_=np.kron(hi_,np.ones((2,2)))[...,None]; fur=fur+(np.array([.80,.78,.75])*(1-hi_)+np.array([.40,.365,.33])*hi_-fur)*k_*(1-.35*hi_); dk=(fur.max(2)<.30)[...,None]; fur=np.where(dk,fur*.72,fur); up2=lambda v,b=0:(lambda o:(gf(o,b) if b else o)[...,None])(np.kron(v,np.ones((2,2)))); fld=lambda v:(lambda o:(o.__setitem__(m,v),o)[1])(np.zeros((N,N))); from scipy.ndimage import gaussian_filter as gf
import nosepad; from scipy.spatial import cKDTree as KT; kt_=KT(pc[:,[0,2]][pc[:,1]<-24]); fl=fur[::2,::2][m][pc[:,1]<-24]
def base_(x,z): _,k=kt_.query(np.stack([x.ravel(),z.ravel()],1),k=12); return fl[k].mean(1).reshape(*x.shape,3)
print('wisp texels',int((k_>.5).sum()))
import headwarp as HW_; w3=at(HW_.warp(D['co'])); ff_=pc[:,1]<-23; kf_=KT(pc[ff_][:,[0,2]]); wf_=w3[ff_]
def final_(x,z): d,k=kf_.query(np.stack([x.ravel(),z.ravel()],1),k=6); w=1/(d+1e-3); return ((wf_[k]*w[...,None]).sum(1)/w.sum(1)[:,None]).reshape(*x.shape,3)
fur=nosepad.paint(fur,base_,final_); py_,px_,pn_=int(nosepad.V0*fur.shape[0]),int(nosepad.U0*fur.shape[0]),int(nosepad.SZ*fur.shape[0]); pad_=fur[py_:py_+pn_,px_:px_+pn_].copy()
# inside of the ears: thin brownish-pink skin, red enough that the skin material does not take it for black fur (SkinHue), .04 to .09 of the white of his bib and one and a half to twice as red as green (8722, 2975, 7943, 7997). Painted lighter and redder than that: the material shows it at a third (DarkTint) and adds blue, and blue light swallows the red (less red than this, it came out plain grey in a room with daylight; a third more, and it was brick red in the sun). Red must stay twice blue here: with less, parts of it pass for fur and show as a pale tan patch
import headwarp as HWe; wq_=HWe.warp(D['co']); eo_=at(np.maximum(HWe.earopen(wq_,tri),HWe.earhollow(wq_,tri)*(D['co'][:,2]>28.6))[:,None])[:,0]; em_=up2(fld(np.clip(np.maximum(ino*F.ss(28.4,29.2,pc[:,2]),eo_),0,1)*at((HWe.earwithin(wq_,tri)*(1-HWe.earrim(wq_)))[:,None])[:,0]),3); lr=fur.mean(2,keepdims=True); lr=np.clip(lr/max(np.median(lr[em_>.6]) if (em_>.6).any() else 1,.02),.75,1.25); print('inner ear texels',int((em_>.6).sum())); fur=fur+(np.array([.389,.310,.267])*lr**.5-fur)*em_
eb_=np.nan_to_num(HWe.earh(wq_)[0],nan=0.); eb_=np.maximum(HWe.earrim(wq_),(1-HWe.earwithin(wq_,tri))*np.clip((eb_-.15)/.15,0,1)); fur=fur+(np.array([.178,.158,.147])-fur)*up2(fld(np.clip(at(eb_[:,None])[:,0],0,1)),3)*(fur.max(2,keepdims=True)>.178)      # tip, outer rim and the inner edge are black; the picture it starts from has brown patches there, on his right ear most of all
# bare skin at the corners of his eyes, measured in photos: grey-pink tear corner, darker outer sliver
import eyeshape as ES_; eu,ev=np.abs(w3[:,0])-ES_.EYE[0],w3[:,2]-ES_.EYE[2]; ef=(w3[:,1]<-22.3)
# skin of his throat and chest: white only where the white hair grows
cw_=up2(fld(F.throat(w3)*1.),2)[...,0]; bw_=up2(fld(F.bib(w3+np.array([0,0,.6]))),3); lu_=fur.mean(2); in_=cw_>.9; wh_=np.median(fur[in_&(lu_>.45)],0); bk_=np.median(fur[in_&(lu_<.15)],0); tg_=bk_+(wh_-bk_)*bw_; kk_=np.clip(np.abs(tg_.mean(2)-lu_)/.12-.5,0,1)*cw_; print('chest skin recoloured',int((kk_>.5).sum()),'white',wh_.round(2),'black',bk_.round(2)); fur=fur+(tg_-fur)*kk_[...,None]
# skin of his legs: white exactly as high as each sock goes
lz_=up2(fld(((w3[:,2]>1.3)&(w3[:,2]<np.where(w3[:,0]>.7,6.,11.))&(w3[:,1]>-14)&(w3[:,1]<19)).astype(float)),1); sw_=up2(fld(F.socks(w3)),1); tg_=bk_+(wh_-bk_)*sw_; kk_=np.clip(np.abs(tg_.mean(2)-fur.mean(2))/.12-.5,0,1)*lz_[...,0]; print('leg skin recoloured',int((kk_>.5).sum())); fur=fur+(tg_-fur)*kk_[...,None]
# skin of his belly, sides and thighs, above his socks: black like the fur on it (6273). Left as it was, a pale strip along the middle showed between the hairs in a long step
tz_=up2(fld(((w3[:,1]>-5.5)&(w3[:,1]<20)&(w3[:,2]>np.where(w3[:,0]>.7,6.4,11.3))&(F.socks(w3)<.2)).astype(float)),1)[...,0]
def black(c): d_=np.median(c[(tz_>.9)&(c.max(2)<.30)],0); k_=np.clip((c.max(2)-d_.max())/.08-.5,0,1)*tz_; print('belly skin blackened, texels',int((k_>.5).sum()),'to',d_.round(3)); return c+(d_-c)*k_[...,None]
uw_=up2(fld(F.under(w3)),2)[...,0]; pink_=np.array([.74,.62,.58])      # where the hair underneath him is white his skin is pink (8444, 8930)
def belly(c): return c+(pink_-c)*uw_[...,None]
import paws; fur=paws.paint(belly(black(fur))); save('T_OzzyBody',paws.paint(belly(black(a))))      # his soles have a corner of their own
# the skin of his head is as black as the fur on it, not blacker: any darker and the gaps between hairs show as specks
hd_=up2(fld(((w3[:,1]<-16.5)&(w3[:,2]>20.3)).astype(float)),2); lo_=np.array([.090,.080,.076]); fur=np.where((fur.max(2,keepdims=True)<.30),fur+np.maximum(lo_-fur,0)*hd_,fur)
br_=up2(fld(((np.abs(w3[:,0])<1.2)&(w3[:,1]<-22)&(w3[:,2]>24.3)&(w3[:,2]<25.6)).astype(float)),1); fur=fur+(lo_-fur)*np.clip(br_*1.5,0,1)      # nothing pale on the bridge of his nose
lipm=up2(fld(((np.abs(w3[:,0])<1.7)&(w3[:,1]<-23.4)&(w3[:,2]>20.9)&(w3[:,2]<22.55)).astype(float)),1.0); print('dark lip and chin texels',int((lipm>.5).sum())); fur=fur+(np.array([.088,.070,.060])-fur)*np.clip(lipm*1.3,0,1)      # lips and chin skin are dark: nothing pale shows between the hairs
chm=up2(fld(((np.abs(w3[:,0])<1.4)&(w3[:,1]<-22.6)&(w3[:,2]>20.7)&(w3[:,2]<21.95)).astype(float)),2.0); fur=fur+(np.array([.168,.134,.118])-fur)*np.clip(chm*1.2,0,1)      # his chin is dark brown down to the skin
for poly_,c_ in ((ES_.TEAR,(.350,.300,.310)),(ES_.OUTER,(.285,.228,.195))):
    k3=up2(fld((ES_.inpoly(eu,ev,poly_,.0)&ef).astype(float)),4.0); print('eye corner texels',int((k3>.5).sum())); fur=fur+(np.array(c_)-fur)*np.clip(k3,0,1)*.92
# skin under black fur is as bright as the fur over it, or every tiny gap shows as a black fleck; his eye rims stay dark
rim_=up2(fld(((eu/.86)**2+(ev/.65)**2<1)&ef),1.5); lk_=np.clip((.16-fur.max(2,keepdims=True))/.05,0,1)*(1-rim_); fur=fur+(np.array([.178,.158,.147])-fur)*lk_; print('skin under black fur lifted, texels',int((lk_>.5).sum()))
# on the backs of his ears and in the corners beside his crown the fur is so short that the skin shows; twice as light as the fur next to it, it looked like smooth brown plastic in the sun. In photos (4951, 3894, 6592) his ears are as black from behind as the rest of him
tb_=up2(fld(np.clip(F.ss(26.2,27.6,pc[:,2]),0,1)),3)*np.clip((.215-fur.max(2,keepdims=True))/.03,0,1); print('darker skin on top of his head, texels',int((tb_>.5).sum())); fur=fur*(1-.30*tb_)      # after the line above, and no darker than the fur, or its gaps show as black flecks
mz_=22.30-.17*np.minimum(np.abs(w3[:,0]),1.6); mo_=up2(fld(((np.abs(w3[:,0])<1.8)&(w3[:,1]<-21.6)&(w3[:,2]>mz_-.30)&(w3[:,2]<mz_+.10)).astype(float)),1.0)*np.clip((.215-fur.max(2,keepdims=True))/.03,0,1); print('dark skin in the line of his mouth, texels',int((mo_>.5).sum())); fur=fur*(1-.70*mo_)      # his mouth is a dark line (chin.py, shade): lifted like the rest, the skin showed light through its gaps. no white is touched
import lipstreak as LS_; sp_=up2(fld(LS_.spot(w3)*(w3[:,2]<23.6)),2); fur=fur+(np.array([.44,.335,.318])-fur)*np.clip(sp_*1.6-.35,0,.85)      # pink skin shows through the thin white fur under his nose
fur[py_:py_+pn_,px_:px_+pn_]=pad_      # a scrap of chest skin shares this corner of the texture: the nose goes on top
save('T_OzzyFur',fur); save('T_OzzyHead',fur)
