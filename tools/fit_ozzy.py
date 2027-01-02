"""Fit Ozzy onto Stray's cat skeleton. blender -b -P fit_ozzy.py
UE frame: +X forward, left is -Y. Blender frame used here = UE with Y negated."""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import bpy,sys,os,numpy as np
R=OZ; sys.path.insert(0,R+'/tools')
from cookedmesh import load
import slim
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
S=load(R+'/orig/Mesh/SKM_Cat.uasset'); FX=np.array([1,-1,1.]); SN=S['names']; six={n:i for i,n in enumerate(SN)}; NB=len(SN)
import headwarp as HW; D=dict(np.load(R+'/ozzy_src/surf.npz')); D['raw']=D['co']; D['co']=HW.warp(D['co']); import paws; D=paws.make(D); HW._co=D['raw']; ON=[str(n) for n in D['names']]; oix={n:i for i,n in enumerate(ON)}; OW=D['W']; inner=D['inner'].astype(bool)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rot=lambda p:np.stack([-p[...,1],p[...,0],p[...,2]],-1)            # Ozzy faces -Y; Stray's cat faces +X
co=rot(D['co']); OB=D['bones']; OH,OT=rot(OB[:,:3]),rot(OB[:,3:])
PT=np.load(R+'/ozzy_src/parts.npz')            # his eyeballs, teeth and tongue
EY={s:rot(PT['eye'+s].astype(float)) for s in 'LR'}; EC={s:(v.min(0)+v.max(0))/2 for s,v in EY.items()}; ER=(EY['L'].max(0)-EY['L'].min(0))[2]/2
# ---- Stray joints in this frame, with the trunk bones shortened to Ozzy's length
import shorten; HX=lambda n:D['bones'][ON.index(n)][1]; S,KS,HM=shorten.shorten(S,HX('thigh_l')-HX('upperarm_l')); HM=HM*FX; print('trunk bones x',round(KS,4),'head moved',HM.round(2)); np.savez(R+'/build/shorten.npz',k=KS,hm=HM)
G=[]
for i,(p,t) in enumerate(zip(S['parents'],S['local'])):
    M=Matrix.LocRotScale(Vector(t[4:7]),Quaternion((t[3],t[0],t[1],t[2])),None); G.append(G[p]@M if p>=0 else M)
J={n:np.array(G[i].translation)*FX for n,i in six.items()}
ec=(S['pos'][S['secs'][2]['bv']:][:S['secs'][2]['nv']])*FX; ecL=ec[ec[:,1]>0]; ecL=(ecL.min(0)+ecL.max(0))/2
hs=np.array([ecL[0]-EC['L'][0],0,ecL[2]-EC['L'][2]]); print('Ozzy eye',EC['L'].round(2),'r',ER.round(2),'Stray eye',ecL.round(2),'head shift',hs.round(2))
# ---- one affine per Ozzy bone
A={}
def seg(n,h1,t1):
    h0,t0=OH[oix[n]],OT[oix[n]]; h1,t1=np.array(h1,float),np.array(t1,float); d0,d1=t0-h0,t1-h1; l0,l1=np.linalg.norm(d0),np.linalg.norm(d1)
    q=np.array(Vector(d0).rotation_difference(Vector(d1)).to_matrix()); u=d0/l0; K=np.eye(3)+(l1/l0-1)*np.outer(u,u); M=q@K; A[n]=(M,h1-M@h0)
hx=OH[oix['thigh_l']][0]; fx=OH[oix['upperarm_l']][0]; X=lambda x:J['Left_Thigh'][0]+(x-hx)*(J['shoulder_l'][0]-J['Left_Thigh'][0])/(fx-hx); KX=(X(1)-X(0)); print('trunk stretch',round(KX,3))
def trunk(n): M=np.diag([KX,1,1]); A[n]=(M,np.array([X(0),0,0]))
for n in ('root','pelvis','spine_01','spine_02','spine_03'): trunk(n)
H1=OH[oix['head']]+hs; N0=np.array([X(OH[oix['neck_01']][0]),0,OH[oix['neck_01']][2]]); N1=N0*.5+H1*.5; N1[2]=OH[oix['neck_02']][2]+.4*hs[2]
def lin(n,a,b): h0,t0=OH[oix[n]],OT[oix[n]]; k=(b[0]-a[0])/(t0[0]-h0[0]); M=np.diag([k,1,1.]); M[2,0]=((b[2]-a[2])-(t0[2]-h0[2]))/(t0[0]-h0[0]); A[n]=(M,np.array(a)-M@h0)
lin('neck_01',N0,N1); lin('neck_02',N1,H1)
for n in ('head','jaw','eye_l','eye_r','ear_l','ear_r'): A[n]=(np.eye(3),hs)
for s,q in (('l',1),('r',-1)):
    Y=lambda v:np.array(v)*[1,q,1]; L=lambda a,b:J[a if q>0 else b]
    sh,el,wr=J['shoulder_'+s],J['elbow_'+s],J['wrist_'+s]; sc=OH[oix['scapula_'+s]]
    seg('scapula_'+s,[X(sc[0]),sc[1],sc[2]],sh); seg('upperarm_'+s,sh,el); seg('forearm_'+s,el,wr); w2=[wr[0]+1.75,wr[1],1.35]; seg('hand_'+s,wr,w2); seg('fingers_'+s,w2,[w2[0]+2.6,wr[1],.75])
    th,kn,an,tb=[L('Left_'+a,'Right_'+a) for a in ('Thigh','Knee','Ankle','ToeBase')]
    seg('thigh_'+s,th,kn); seg('shin_'+s,kn,an); t2=[tb[0],tb[1],1.6]; seg('hock_'+s,an,t2); seg('toes_'+s,t2,[t2[0]+3.3,tb[1],.8])
tb=[oix[f'tail_0{i}'] for i in range(1,9)]; P0=np.array([OH[i] for i in tb]+[OT[tb[-1]]]); al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; x0=X(P0[0][0]); tl=x0+44.6
for k,i in enumerate(tb): seg(ON[i],[x0-tl*al[k]/al[-1],0,25.05],[x0-tl*al[k+1]/al[-1],0,25.05])
print('tail',round(al[-1],1),'->',round(tl,1))
def warp(p,W): o=np.zeros_like(p); [o.__iadd__(W[:,[i]]*(p@A[n][0].T+A[n][1])) for i,n in enumerate(ON)]; return o
P=warp(co,OW); g=P[:,2].min(); print('lowest',g.round(2)); print('fitted bbox',P.min(0).round(1),P.max(0).round(1),'Stray',(S['pos'].min(0)).round(1),S['pos'].max(0).round(1))
# ---- weights from Stray's own skin, matched region by region
SP=S['pos']*FX; nt=S['secs'][0]['tris']+S['secs'][1]['tris']; ST=S['tri'][:nt]; SW=S['W']
def kids(r): 
    o=[six[r]]; [o.append(i) for i in range(NB) if S['parents'][i] in o and i not in o]; return o
RG={'fl':kids('shoulder_l'),'fr':kids('shoulder_r'),'hl':kids('Left_Thigh'),'hr':kids('Right_Thigh'),'tail':kids('Tail_2'),'head':kids('head')}
rw={k:SW[:,v].sum(1) for k,v in RG.items()}; legs=rw['fl']+rw['fr']+rw['hl']+rw['hr']; T=lambda a:a[ST].mean(1)
sel={k:T(rw[k])>.25 for k in ('fl','fr','hl','hr','tail')}; sel['head']=np.arange(nt)>=S['secs'][0]['tris']; sel['trunk']=(T(legs)<.8)&(T(rw['tail'])<.8)&(T(rw['head'])<.8)
os_=lambda *n:OW[:,[oix[i] for i in n]].sum(1)
ow={a+b:os_(*[f'{n}_{b}' for n in ((('upperarm','forearm','hand','fingers') if a=='f' else ('thigh','shin','hock','toes')))]) for a in 'fh' for b in 'lr'}
ow['tail']=os_(*[f'tail_0{i}' for i in range(2,9)]); ow['head']=os_('head','jaw','ear_l','ear_r'); keys=list(ow); Q=np.stack([ow[k] for k in keys],1); reg=np.where(Q.max(1)>.5,Q.argmax(1),len(keys)); keys.append('trunk')
W=np.zeros((len(P),NB)); dist=np.zeros(len(P))
for k,key in enumerate(keys):
    tr=ST[sel[key]]; bv=BVHTree.FromPolygons([Vector(v) for v in SP],[tuple(map(int,t)) for t in tr])
    for i in np.nonzero(reg==k)[0]:
        h,n,f,d=bv.find_nearest(Vector(P[i])); a,b,c=SP[tr[f]]; v0,v1,v2=b-a,c-a,np.array(h)-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; q=max(d00*d11-d01*d01,1e-12); v=(d11*d20-d01*d21)/q; w=(d00*d21-d01*d20)/q
        b3=np.clip([1-v-w,v,w],0,1); W[i]=b3/b3.sum()@SW[tr[f]]; dist[i]=d
    m=reg==k; print(f'{key:6} verts {m.sum():6} distance to Stray skin: median {np.median(dist[m]):.2f} max {dist[m].max():.2f}')
tri=D['tri']; ed=np.unique(np.sort(np.r_[tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]],1),axis=0); dg=np.bincount(ed.ravel(),minlength=len(P))[:,None]; hd=ow['head'][:,None]
from scipy.sparse import csr_matrix; NB_=csr_matrix((np.ones(2*len(ed)),(np.r_[ed[:,0],ed[:,1]],np.r_[ed[:,1],ed[:,0]])),shape=(len(P),len(P)))
def nbr(W): return (NB_@W)/dg
for it in range(24): k=np.where(it<3,.5,.5*(1-ss(.3,.9,hd))); W=(1-k)*W+k*nbr(W)
fh,jw=six['face_Head_JNT'],six['jaw_JNT']; j=OW[:,oix['jaw']]; h=hd[:,0]>.5
W[inner]=0; W[inner,fh]=1
q=W.copy(); q[:,jw]=0; s=q.sum(1); q[s<.05]=0; q[s<.05,fh]=1; q/=q.sum(1,keepdims=True); q*=(1-j)[:,None]; q[:,jw]+=j; W[h]=q[h]
def trim(W):      # the eight strongest bones of each point; so many points at a time, for the sake of memory
    if len(W)>20000: return np.concatenate([trim(W[a:a+20000]) for a in range(0,len(W),20000)])
    k=np.argsort(-slim.rank(W),1)[:,8:]; W=W.copy(); np.put_along_axis(W,k,0,1); W[W<.004]=0; return W/W.sum(1,keepdims=True)
# ears bend as one sheet: weights depend only on height up the ear, so no edge lags behind and folds. the three small bones around its base lead over from his head to the ear
eh,es=HW.earh(D['co']); ek=np.nonzero(~np.isnan(eh))[0]; JP=shorten.glob(S['parents'],S['local'])[:,:3,3]*FX
for sd,c in ((1,'l'),(-1,'r')):
    k=ek[es[ek]==sd]; t=np.clip(eh[k],0,1); tw=np.zeros((len(k),NB)); tw[:,six[f'ear_01_{c}_JNT']]=np.interp(t,[0,.25,.5,.7],[1,.8,.2,0]); tw[:,six[f'ear_05_{c}_JNT']]=np.interp(t,[.5,.7,.85,1],[0,.35,.8,.95]); tw[:,six[f'ear_03_{c}_JNT']]=1-tw.sum(1)
    b=ss(.05,.70,t)[:,None]; a=np.maximum(ss(.05,.40,t)[:,None],b); j_=[six[f'earBase_{x}_{c}_JNT'] for x in 'abc']; d=1/np.maximum(((P[k][:,None]-JP[j_][None])**2).sum(2),.3); W[k]=W[k]*(1-a)+tw*b; W[np.ix_(k,j_)]+=d/d.sum(1,keepdims=True)*(a-b); print('ear',c,len(k),'side check: ear_01 own weight',W[k][:,six[f'ear_01_{c}_JNT']].mean().round(2),'mean y',P[k][:,1].mean().round(1),'bone y',G[six[f'ear_01_{c}_JNT']].translation[1] if hasattr(G[0],'translation') else '')
import eyerim, eyeclear, plant; W=trim(eyerim.lidweights(eyeclear.lower(P,hs),plant.apply(P,trim(W),S),six,hs))
# ---- assemble one mesh with Stray's five material slots
V,F,U,MI,WW=[],[],[],[],[]; nv=0
def add(v,f,uv,mi,w):
    global nv; V.append(v); F.append(np.asarray(f)+nv); U.append(uv); MI.append(np.broadcast_to(mi,len(f))); WW.append(w); nv+=len(v)
import nosepad; nU=D['uv'].reshape(-1,3,2).copy(); nk=nosepad.pick(D['canon'],tri)&(ow['head'][tri].mean(1)>.5); nU[nk]=nosepad.uv(D['canon'][tri[nk]]); print('nose triangles',int(nk.sum())); pk_=paws.under(D['co'],tri); nU[pk_]=paws.sole_uv(D['co'][tri[pk_]].reshape(-1,3)).reshape(-1,3,2); print('sole triangles',int(pk_.sum()))
import eyeball as EB; BV,BF,BN,BU,BS=EB.both(ecL)
def eyeball():      # his eyeballs, set into his face
    v=BV.copy()
    for q,e in ((1,'L'),(-1,'R')): m=v[:,1]*q>0; c=ecL*[1,q,1]; v[m]=(v[m]-c)*(ER/1.06*.93)+EC[e]*[0,1,0]+c*[1,0,1]+[.0,0,0]; a_=np.radians(12)*q; pv=EC[e]*[0,1,0]+c*[1,0,1]; w_=v[m]-pv; v[m]=pv+np.stack([w_[:,0]*np.cos(a_)+w_[:,1]*np.sin(a_),-w_[:,0]*np.sin(a_)+w_[:,1]*np.cos(a_),w_[:,2]],1)
    return v
ball_=eyeball()
PL,TL,UL,ML,WL=eyerim.refine(P,tri,nU,np.where(ow['head'][tri].mean(1)>.5,1,0),W,hs); PL=eyeclear.lower(PL,hs)
for q in (1,-1): PL,k_=eyerim.clear(PL,TL,ball_[ball_[:,1]*q>0],hs,q); TL,UL,ML=TL[k_],UL[k_],ML[k_]
PL=eyeclear.dip(PL,hs); k_=eyeclear.web(PL,TL,hs); TL,UL,ML=TL[k_],UL[k_],ML[k_]
WL=trim(eyerim.lidweights(PL,WL,six,hs))
add(PL,TL,UL,ML,WL)
def one(n,b): w=np.zeros((n,NB)); w[:,six[b]]=1; return w
# Stray leaves his mouth 3 mm open when he curls up: his fangs sit high while it is shut and come down with his jaw, so they only show when he opens it
for n,b,uv in (('teethU','upTeeth_JNT',(1200/2048,1-100/2048)),('teethL','jaw_JNT',(1200/2048,1-100/2048)),('tongue','tongue_FK_02_JNT',(1350/2048,1-100/2048))):
    f=PT[n+'_f']; v=rot(PT[n].astype(float))+hs+{'teethU':(.4,0,.95),'teethL':(-.1,0,-.35)}.get(n,(0,0,0)); c=v.mean(0); r=np.ptp(v,axis=0).max(); u=np.array(uv)+(v[:,[0,1]]-c[[0,1]])/r*.02
    w=one(len(v),b) if n!='teethU' else .72*one(len(v),b)+.28*one(len(v),'jaw_JNT')      # at .6 they hung in the middle of his mouth when he hissed (Clementine's flat): .28 brings them down by the .95 cm they are raised when he opens it wide, as in IMG_6856 at 9 s
    if n=='tongue':
        tj=[six[f'tongue_FK_0{i}_JNT'] for i in (1,2,3,4)]; xs=np.linspace(v[:,0].min(),v[:,0].max(),4); w=np.zeros((len(v),NB)); [w.__setitem__((slice(None),tj[i]),np.interp(v[:,0],xs,np.eye(4)[i])) for i in range(4)]
    add(v,f,u[f],1,w)
ns_=dict(globals())      # his fur is made among names of its own: what it needed on the way (about 1.5 GB) is let go before the model is put together
exec(open(R+'/tools/cards.py').read(),ns_)
CV,CF,CU,CN,CI,CWt,SOFT,P,chin=(ns_[k] for k in ('CV','CF','CU','CN','CI','CWt','SOFT','P','chin')); ns_=None; import gc,os,slim; gc.collect()
V[:]=[plant.lower(chin.face(chin.move(v,hs),hs)) for v in V]; CV=plant.lower(CV)      # skin, teeth and tongue go with the fur of his chin
for k in (2,):      # his eyeballs
    v,f,uv=ball_,BF,BU.copy(); bw_=np.zeros((len(v),NB)); bw_[BS>0,six['eyeBall_l_JNT']]=1; bw_[BS<0,six['eyeBall_r_JNT']]=1
    if k==2:      # the rim of his lids, and where each point of the eyeball sits in his face, for iris.py
        import eyeshape as ES_; dk_=nU.reshape(-1,2)[np.argmin(np.linalg.norm(P[tri.reshape(-1)]-(np.array([hs[0]+23,ES_.EYE[0],hs[2]+ES_.EYE[2]+.40])),axis=1))]
        for q in (1,-1): m=v[:,1]*q>0; rv,rf,rw=eyerim.make(PL,TL,WL,v[m],hs,q); rw=trim(eyerim.lidweights(rv,rw,six,hs)); add(rv,rf,np.broadcast_to(dk_,(len(rf),3,2)),1,rw)
        m=(v[:,1]>0)&(v[:,0]>v[v[:,1]>0][:,0].max()-.75); out,up_=v[m][:,1]-ES_.EYE[0],v[m][:,2]-hs[2]-ES_.EYE[2]; c_=np.linalg.lstsq(np.c_[out,up_,np.ones(m.sum())],uv[m],rcond=None)[0]; pu=np.linalg.solve(c_[:2].T,np.array([.5,.46])-c_[2]); np.savez(R+'/build/eyes.npz',uv=uv[m],out=out,up=up_,uvcm=np.abs(np.linalg.det(c_[:2]))**.5,pupil=pu); print('pupil sits',pu.round(3),'cm from the eye centre')
    uv[:,1]=1-uv[:,1]; uv[BS>0,0]+=1; add(v,f,uv[f],k,bw_)      # his left eye has the other half of the iris picture: its freckles are its own
import stretch; stretch.relax(CV,CI,CWt,S,trim)
MC=np.full(len(CF),4)      # Stray's slot for the see-through parts of the eye takes the hairs that are blended in; his whiskers come last, over the others
for i_ in SOFT: MC[(CF[:,0]>=CI[i_][0])&(CF[:,0]<CI[i_][0]+CI[i_][1]*(CI[i_][2]+1)*2)]=3
q_=np.argsort(np.where(MC==4,0,np.where(CU[:,0,0]<1,1,2)),kind='stable'); CF,CU,MC=CF[q_],CU[q_],MC[q_]; print('triangles blended in',int((MC==3).sum()))
CB=nv; add(CV,CF,CU,MC,None); WW.pop(); skins_=len(WW); WW+=CWt; CWt=None
np.savez(R+'/build/headshift.npz',hs=hs)
V=np.concatenate(V);F=np.concatenate(F);U=np.concatenate(U);MI=np.concatenate(MI); w_=WW; WW=slim.Slim(sum(map(len,w_[:skins_]))+2*sum(map(len,w_[skins_:])),NB); at_=0      # the weights of all points; once for the two edges of a hair
while w_:
    k_=w_.pop(0); skins_-=1
    for a_ in range(0,len(k_),50000): x_=k_[a_:a_+50000]; x_=x_ if skins_>=0 else np.repeat(x_,2,0); WW[at_:at_+len(x_)]=x_; at_+=len(x_)
k_=x_=None
# ---- turn him back by the reverse of the game's idle face, so that the game shows him exactly as modelled here
import idlepose as IP; IM=IP.moves(S); VM=V; V,CN_=IP.unpose(V,WW,IM,np.r_[np.zeros((CB,3)),CN]); CN=CN_[CB:]; P=IP.unpose(P,W,IM); print('idle pose taken out: moved at most %.2f cm, back again to within %.5f cm'%(np.linalg.norm(V-VM,axis=1).max(),np.abs(IP.pose(V,WW,IM)-VM).max()))
import flank; flank.widen(S,V,WW.i.astype(int),WW.w,CB,CI,tri[~inner[tri].any(1)],more=(P,))
import drape; drape.apply(S,V,CN,WW,CB,CI,tri[~inner[tri].any(1)])
import pale,ozzy_fields; q_=np.argsort(-W,1)[:,:8]; pale.settle(V,CN,WW,CB,CI,set(SOFT),hs,lambda a,k:drape.moves(S,a,k),drape.put,(np.asarray(P,float),q_,np.take_along_axis(np.asarray(W,float),q_,1)),ozzy_fields.bib(D['co'])<.15)      # the white hairs on his sides, last of all, on the coat as he stands
if os.environ.get('OZZY_THIN')!='0': import thin; V,F,U,MI,CN,WW,CI,SOFT=thin.coat(V,F,U,MI,CN,WW,CB,CI,SOFT,HM)
import hull; hull.bake(V,CB,CI,SOFT)
# ---- write scene
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.01
arm=bpy.data.armatures.new('Armature'); rig=bpy.data.objects.new('Armature',arm); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
FM=Matrix.Diagonal((1,-1,1,1))
for i,n in enumerate(SN):
    e=arm.edit_bones.new(n); e.head=(0,0,0); e.tail=(0,1,0); e.matrix=FM@G[i]@FM
    if S['parents'][i]>=0: e.parent=arm.edit_bones[SN[S['parents'][i]]]
bpy.ops.object.mode_set(mode='OBJECT')
def mk(name,V,F,U,MI,W,mats):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,'f4').reshape(-1)); F=np.asarray(F,'i4'); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.reshape(-1)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i4')); me.update(calc_edges=True); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.asarray(U,'f4').reshape(-1)); 
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index',np.asarray(MI,'i4')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); me.update(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for i,n in enumerate(SN):
        g=o.vertex_groups.new(name=n); q,w=W.bone(i) if isinstance(W,slim.Slim) else (lambda q:(q,W[q,i]))(np.nonzero(W[:,i])[0]); z=np.argsort(w,kind='stable'); q=q[z]; w,at=np.unique(w[z],return_index=True)
        for v,x in zip(np.split(q,at[1:]),w): g.add(v.tolist(),float(x),'REPLACE')      # points of one weight together, much faster than one by one
    o.parent=rig; o.modifiers.new('Armature','ARMATURE').object=rig; return o
cat=mk('SKM_Cat',V,F,U,MI,WW,['CAT_Body','CAT_Head','EYE','EYE_Trans','CAT_Mustache']); vn=np.empty((len(V),3),'f4'); cat.data.vertex_normals.foreach_get('vector',vn.reshape(-1)); vn[CB:CB+len(CN)]=CN; cat.data.normals_split_custom_set_from_vertices(vn.tolist())
fm=~inner[tri].any(1); fur=mk('Cat_Furmesh',P,tri[fm],D['uv'][fm],np.zeros(fm.sum()),W,['FurMat'])
bpy.context.view_layer.objects.active=fur; d=fur.modifiers.new('d','DECIMATE'); d.ratio=16500/fm.sum(); bpy.ops.object.modifier_move_to_index(modifier='d',index=0); bpy.ops.object.modifier_apply(modifier='d')
import bmesh; bm=bmesh.new(); bm.from_mesh(fur.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bm.to_mesh(fur.data); bm.free(); print('cat tris',len(F),'fur tris',len(fur.data.polygons))
WW=VM=CN_=CN=V=F=U=MI=CV=CF=CU=MC=q_=vn=None; gc.collect()      # the model holds its own copy now; the export needs the room
for o in (cat,fur):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True)
    bpy.ops.export_scene.fbx(filepath=f'{R}/build/{o.name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_tspace=True,use_armature_deform_only=False,armature_nodetype='NULL')
bpy.ops.wm.save_as_mainfile(filepath=R+'/build/fitted.blend')
print('DONE')
