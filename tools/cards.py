import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
# exec'd inside fit_ozzy.py: turns Ozzy's strands into skinned hair cards. Adds CV,CF,CU,CW,CN
from scipy.spatial import cKDTree
from PIL import Image
Z=np.load(R+'/ozzy_src/ozzy_groom.bin.npz'); rg=np.random.default_rng(11); G0=HW.strands(Z['G'].astype(float)); okh=Z['good']; cl=Z['col4']; kt=cKDTree(D['co'])
vuv=np.zeros((len(P),2)); vuv[tri.ravel()]=D['uv'].reshape(-1,2); gf_=R+'/build/tex/T_OzzyFurGrowth.png'; gm=np.asarray(Image.open(gf_).convert('RGB'),float)/255 if os.path.exists(gf_) else np.zeros((1024,1024,3)); gp=gm[np.clip(((1-vuv[:,1])*1024).astype(int),0,1023),np.clip((vuv[:,0]*1024).astype(int),0,1023)]; harn=(gp[:,1]>.5)&(gp[:,2]<.5)
AM=np.stack([A[n][0] for n in ON]); AT=np.stack([A[n][1] for n in ON])
nf=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); PN=np.zeros_like(P); [np.add.at(PN,tri[:,i],nf) for i in range(3)]; PN/=np.maximum(np.linalg.norm(PN,axis=1,keepdims=True),1e-9)
TRK=np.nonzero((ow['fl']+ow['fr']+ow['hl']+ow['hr']+ow['tail']<.35)&(D['co'][:,2]>9))[0]; TRT=cKDTree(P[TRK])      # trunk, neck and head skin only: never the moving legs
TRH=np.nonzero((ow['fl']+ow['fr']+ow['tail']<.35)&(D['co'][:,2]>11)&(D['co'][:,1]>4))[0]; TRHT=cKDTree(P[TRH])      # rump and thighs, for the fur that grows on them
TTK=np.nonzero(ow['tail']>.5)[0]; TTT=cKDTree(P[TTK])
def place(g):       # carry each hair along with the skin it grows from
    k=kt.query(g[:,0],workers=-1)[1]; M=np.einsum('nb,bij->nij',OW[k],AM); T=OW[k]@AT; h=np.einsum('nij,nsj->nsi',M,rot(g))+T[:,None]; return h,k
ln=np.linalg.norm(np.diff(G0,axis=1),axis=2).sum(1); q=G0[:,0]; qx,qy,qz=q.T; head=(qy<-17)&(qz>20.5); face=qy<-20.8; tail=(qy>17)&(qz>22); leg=(qz<11)&~head; bibz=(qy<-9)&(qz<23)&~leg
from lipstreak import streak
stk=np.zeros(len(q),bool); dark_=streak(q)>.05; print('streak hairs',int(stk.sum()),'of',int((streak(q)>.3).sum()),'root y',q[stk][:,1].min().round(1) if stk.any() else None,q[stk][:,1].max().round(1) if stk.any() else None); cl=cl.copy(); thr=(qy<-20.3)&(qz<np.where((np.abs(qx)<.75)&(qy<-23.8),22.62,22.75))&(qz>20.5)&~stk&(cl.mean(1)>.2); print('white hairs under the chin turned black',int(thr.sum())); cl[thr]=(.012,.011,.010); cl[dark_&(qz<22.30)]=(.012,.011,.010); okh=okh&~((streak(q)>.40)&(qz<22.6))      # no black hair grows over the strip
bx=qx-(.08-.14*np.clip((qz-25.8)/1.6,0,1)); wide=(qy<-19)&(qz>24.6)&(qz<30)&(cl.mean(1)>.2)&(np.random.default_rng(33).random(len(q))>np.exp(-(bx/np.interp(qz,[25.2,26.0,26.9,27.7],[.20,.29,.23,.12]))**2)); print('streak edge hairs turned black',int(wide.sum())); cl[wide]=(.012,.011,.010)      # a thin upright wisp, not a patch
import sys; sys.path.insert(0,OZ+'/tools'); import ozzy_fields as OFb
chm=OFb.chest(q)&~leg; bw_=OFb.bib(q)>.25+.5*np.random.default_rng(35).random(len(q)); was=cl.mean(1)>.2; print('chest hairs turned white',int((chm&bw_&~was).sum()),'turned black',int((chm&~bw_&was).sum())); cl[chm&bw_&~was]=(.60,.57,.52); cl[chm&~bw_&was]=(.012,.011,.010)
in_=(qy<-6)&(qx>.7)&(qz>6)&(qz<12.6)&leg; aw_=OFb.arm(q)>.2+.6*np.random.default_rng(36).random(len(q)); was=cl.mean(1)>.2; print('inner foreleg hairs turned white',int((in_&aw_&~was).sum()),'black',int((in_&~aw_&was).sum())); cl[in_&aw_&~was]=(.60,.57,.52); cl[in_&~aw_&was]=(.012,.011,.010)
sk_=OFb.socks(q)>.25+.5*np.random.default_rng(37).random(len(q)); was=cl.mean(1)>.2; lg_s=leg&(qz<np.where(qx>.7,6.,12.)); print('sock hairs turned white',int((lg_s&sk_&~was).sum()),'black',int((lg_s&~sk_&was).sum())); cl[lg_s&sk_&~was]=(.60,.57,.52); cl[lg_s&~sk_&was]=(.012,.011,.010)
import nosepad; lea_=np.array(nosepad.LEA+[(-a_,b_) for a_,b_ in nosepad.LEA[::-1]]); fc_=np.nonzero(HW._co[:,1]<-24.6)[0]; lea3=np.stack([lea_[:,0],HW._co[fc_][cKDTree(HW._co[fc_][:,[0,2]]).query(lea_)[1]][:,1],lea_[:,1]],1); nosepad.OUT=HW.warp(lea3)[:,[0,2]]; print('nose leather',np.ptp(nosepad.OUT,axis=0).round(2)); okh=okh&~(nosepad.onleather(qx,qz,.02)&(qy<-24.9))
# cheeks: long fur that makes his head as wide as in his photos
eopen=HW.earopen(D['co'],tri); inop=eopen[kt.query(q)[1]]>.45; print('ear opening verts',int((eopen>.45).sum()),'hairs removed from it',int((inop&okh&head).sum())); okh=okh&~inop
ck_=np.where(head,1,.2)*ss(2.4,3.4,np.abs(qx))*ss(-21.8,-20.0,qy)*ss(-12.5,-15.5,qy)*ss(19.5,21.5,qz)*ss(28.0,25.8,qz)
side_=(qy<-22)&(qz>22.3)&(qz<23.9)&(np.abs(qx-.08)>.50)&(cl.mean(1)>.2); print('stray white hairs beside the nose spot turned black',int(side_.sum())); cl[side_]=(.012,.011,.010)
lum=cl.mean(1); white=lum>.2; blz=white&head; brown=~white&(cl[:,0]>cl[:,2]*2.1)&(lum>.0022)
tp=G0[:,-1]-q; tn=np.linalg.norm(tp,axis=1); ki=cKDTree(q).query(q,k=24,workers=-1)[1]; med=np.median(ln[ki],1); mt=np.median(tp[ki],1); mt/=np.maximum(np.linalg.norm(mt,axis=1,keepdims=True),1e-9); okh=okh&(((ln<med*1.30)&(((tp/np.maximum(tn,1e-9)[:,None])*mt).sum(1)>.80))|head)     # no lone spikes
rel=G0-G0[:,:1]; sm=np.zeros_like(rel); wt=np.zeros(len(q)); kk=cKDTree(q[okh]); idx=np.nonzero(okh)[0][kk.query(q,k=20,workers=-1)[1]]
for j in range(20):      # comb: each hair takes most of its direction from its same-coloured neighbours
    n_=idx[:,j]; w_=((lum[n_]>.2)==(lum>.2)).astype(float); sm+=rel[n_]*w_[:,None,None]; wt+=w_
sm/=np.maximum(wt,1)[:,None,None]; ln=np.where(head,np.maximum(ln,.46),ln); ls=np.linalg.norm(np.diff(sm,axis=1),axis=2).sum(1); sm*=np.clip(ln/np.maximum(ls,1e-6),.5,2.5)[:,None,None]; mixk=np.where(wt>2,.80,0)[:,None,None]; G0=G0[:,:1]+rel*(1-mixk)+sm*mixk
# the lip streak droops down off the lip
gs=G0[stk]; Ld=np.linalg.norm(np.diff(gs,axis=1),axis=2).sum(1)[:,None,None]; tt=np.linspace(0,1,G0.shape[1])[None,:,None]; dn=np.array([-.10,-.12,-1.0])+np.random.default_rng(32).normal(0,.16,(len(gs),1,3)); dn/=np.linalg.norm(dn,axis=2,keepdims=True); kd=.78*tt**.6; G0[stk]=gs*(1-kd)+(gs[:,:1]+dn*Ld*tt)*kd
chk_=head*ss(2.2,3.3,np.abs(qx))*ss(-22.6,-21.0,qy)*ss(-14.0,-17.0,qy)*ss(20.6,22.4,qz)*ss(28.2,26.2,qz)      # his cheeks flare out and run into the ruff without a step
t_c=np.linspace(0,1,G0.shape[1])[None]; L0_=np.linalg.norm(np.diff(G0,axis=1),axis=2).sum(1); mx_=np.where(head&(ck_>.3),2.7+1.5*ss(-19.4,-17.4,qy),np.where(head&(qz<22.3)&(qy<-20)&(np.abs(qx)<2.6),.46,99.)); sc_=np.minimum(1+.45*ck_,mx_/np.maximum(L0_,.1)); print('cheek and chin hairs shortened',int((sc_<1).sum())); G0=G0[:,:1]+(G0-G0[:,:1])*sc_[:,None,None]; Lc=np.linalg.norm(np.diff(G0,axis=1),axis=2).sum(1); G0[...,0]+=(np.sign(qx)*(ck_*np.minimum(Lc,2.6)*.58+.42*chk_*np.minimum(Lc,2.0)))[:,None]*np.sin(t_c*np.pi*.62)
sp=np.full(len(q),.37); sp[tail]=.40; sp[bibz]=.18; sp[leg]=.34; sp[leg&(qz<4.2)]=.26; sp[head]=.26; sp[face]=.165; sp[blz]=.065
pr=-ln*rg.uniform(.6,1,len(ln)); minl=np.where(face,.12,np.where(head,.3,.7)); cand=np.nonzero(okh&(ln>minl)&((qz<29.6)|~head))[0]; cand=cand[np.argsort(pr[cand])]
key=np.c_[np.floor(q[cand]/sp[cand][:,None]).astype(int),(sp[cand]*100).astype(int),white[cand]]; _,first=np.unique(key,axis=0,return_index=True); sel_=cand[np.sort(first)]
import sys; sys.path.insert(0,OZ+'/tools'); import ozzy_fields as OF0; LG0=OF0.lid_gap(HW._co)
# fill any bald patch on the head from the nearest hairs of the same colour
hv=D['co']; hn=(hv[:,1]<-17.5)&(hv[:,2]>21.2)&~inner; cn_=HW._co; earin=(np.abs(hv[:,0])>1.9)&(hv[:,2]>29.3); ey_=LG0<.06; ns_=(np.abs(hv[:,0])<.8)&(hv[:,1]<-25.4)&(hv[:,2]>23.0)&(hv[:,2]<24.6); cv_=np.nonzero(hn&~earin&~ey_&~ns_)[0]; add_=[]; have=list(q[sel_][head[sel_]]); th=cKDTree(np.array(have)); d0=th.query(hv[cv_])[0]; cv_=cv_[(d0>.24)]; rg.shuffle(cv_); taken=np.zeros((0,3)); keep_=[]
for v in cv_:
    p=hv[v]
    if len(taken)==0 or np.linalg.norm(taken-p,axis=1).min()>.21: taken=np.vstack([taken,p]); keep_.append(v)
hk=np.nonzero(okh&head)[0]; nn_=hk[cKDTree(q[hk]).query(hv[keep_],k=6,workers=-1)[1]]; sh_=(G0[nn_]-G0[nn_][:,:,:1]).mean(1); Ls=np.linalg.norm(np.diff(sh_,axis=1),axis=2).sum(1); sh_*=np.maximum(1,.5/np.maximum(Ls,.05))[:,None,None]; GF=hv[keep_][:,None]+sh_; near=q[hk]; GF=GF[eopen[keep_]<.45]; print('filled bald spots',len(GF))
kp0=cKDTree(P); kp=cKDTree(np.where((inner|((np.abs(hv[:,0])>1.9)&(hv[:,2]>29.6)&(hv[:,1]<-15)))[:,None],1e3,P)); CV,CF,CU,CWt,CN=[],[],[],[],[]; CI=[]; cnv=0; stats={}; DBG=[]
# the true eyelid outline, carried through the reshaped head: hairs may grow right up to it but never cross it
import sys; sys.path.insert(0,OZ+'/tools'); import ozzy_fields as OF, eyeshape as ES
assert len(HW._co)==len(D['co']); LG=OF.lid_gap(HW._co)
th_=np.radians(np.arange(0,360,4)); r_e=OF.aperture(th_-OF.TILT)+.05-.02*np.clip(-np.cos(th_-OF.TILT),0,1)**2+.04*np.clip(-np.sin(th_-OF.TILT),0,1); e_=np.stack([OF.EYE[0]+r_e*np.cos(th_),np.zeros(len(th_)),OF.EYE[2]+r_e*np.sin(th_)],1); fv_=np.nonzero((HW._co[:,1]<-22.4)&(HW._co[:,0]>.2)&(LG<1))[0]; e_[:,1]=HW._co[fv_][cKDTree(HW._co[fv_][:,[0,2]]).query(e_[:,[0,2]])[1]][:,1]
ts_=np.radians(np.arange(0,360,5)); rs_=ES.SEEN+.03; RG=np.stack([ES.EYE[0]+rs_*np.cos(ts_),0*ts_,ES.EYE[2]+rs_*np.sin(ts_)],1); RGc=np.array([RG[:,0].min()+RG[:,0].max(),RG[:,2].min()+RG[:,2].max()])/2; a_=np.arctan2(RG[:,2]-RGc[1],RG[:,0]-RGc[0]); o_=np.argsort(a_); RGa,RGr=a_[o_],np.hypot(RG[:,0]-RGc[0],RG[:,2]-RGc[1])[o_]; print('eye outline centre',RGc.round(2),'half width',round((RG[:,0].max()-RG[:,0].min())/2,2),'half height',round((RG[:,2].max()-RG[:,2].min())/2,2))
def ineye(c,g=0.):       # c in the finished cat's space; the opening plus the bare skin at both corners; g = extra room for the width of a hair
    a_=np.abs(c[...,1])-ES.EYE[0]; b_=c[...,2]-hs[2]-ES.EYE[2]; f_=c[...,0]-hs[0]>22.4; return (inopening(c,g)|((ES.inpoly(a_,b_,ES.TEAR,-.03)|ES.inpoly(a_,b_,ES.OUTER,-.03))&f_))
def inopening(c,g=0.):
    u=np.abs(c[...,1])-RGc[0]; v=c[...,2]-hs[2]-RGc[1]; return (np.hypot(u,v)<np.interp(np.arctan2(v,u),RGa,RGr,period=2*np.pi)+g*(1+.8*(u<-.3)))&(c[...,0]-hs[0]>22.9)
crg=np.random.default_rng(57)
USED=np.zeros(16,int)      # how many cards use each kind of lock
POS=np.argsort([0,1,2,3,4,6,7,14, 15,12,8,9,10,11,5,13])      # where atlas.py puts each kind of lock
CHK=([19.5,20.25,21,21.75,22.5,23.25,24,24.75,25.5,26.25,26.9,27.5,28.2,29.2],[.4,.3,.2,.1,.3,.60,.80,.80,1.15,1.75,1.90,.65,0,0],[6.8,6.7,6.5,6.35,6.25,6.25,6.3,6.35,6.35,6.25,6.05,5.55,5.15,5.05])      # height, how far the fur moves out, how far out it may reach (cm)
EH0=np.nan_to_num(HW.earh(D['co'])[0],nan=0.)
EAK=np.nonzero((P-HM)[:,2]>24.5)[0]; EAT=cKDTree(P[EAK])      # the skin of his crown and ears
# single hairs can ask for a tone: each then shows the narrow strip of its texture closest to it (slot 5 runs from cream to black, slot 15 from tan to black)
_ta=np.asarray(Image.open(R+'/build/tex/T_OzzyHair.png').convert('RGBA'),float)/255; _h,_w=_ta.shape[0]//2,_ta.shape[1]//8; TW_=int(.11*_w)
def strips(slot):
    """the strips of one slot that are well covered with hair: where each starts, and how bright it is"""
    a=_ta[POS[slot]//8*_h:(POS[slot]//8+1)*_h,POS[slot]%8*_w:(POS[slot]%8+1)*_w][int(.25*_h):int(.85*_h)]; c,o=a[...,:3],a[...,3]; l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722]); x=np.arange(int(.10*_w),int(.90*_w)-TW_)
    cv=np.array([(o[:,k:k+TW_]>.4).mean() for k in x]); tl=np.array([(l[:,k:k+TW_]*o[:,k:k+TW_]).sum()/max(o[:,k:k+TW_].sum(),1) for k in x]); g=cv>np.percentile(cv,35); print('hair tones in slot',slot,'from %.4f to %.3f'%(tl[g].min(),tl[g].max())); return x[g]/_w,tl[g]
STR={k:strips(k) for k in (4,5,6,14,15)}
def dark(cell,tone): return np.where(tone<.0062,14,np.where(tone<.0115,4,np.where(tone<.030,6,cell)))      # in the small copies of the texture used at game distance the dark end of slots 5 and 15 takes the colour of the light end, 5 to 27 times too bright: hairs that shall stay dark come from a slot that is dark all over
hrg=np.random.default_rng(1901); urg=np.random.default_rng(92)      # each face hair shows its own slice of the texture, so neighbours never repeat
_lg=np.nonzero((P-HM)[:,2]<13.5)[0]; LGP,LGN=P[_lg],PN[_lg]; LGT=cKDTree(LGP)      # the skin of his legs and feet
def cards(g,wid,cell,seg,roll,nmix=.75,cap=None,keepface=False,lay=1.,lift=0.,flow=None,skip_tail=False,tailm=None,tone=None,drape=True,ride=None,face=None,over=None,taper=None,v0=0.):
    global cnv; cards.kept=slice(None)      # which of the hairs it was given it really drew
    cell=np.array(cell); r0_=g[:,0]; ch_b=np.isin(cell,(14,7,1,0))&(np.abs(r0_[:,0])<1.8)&(r0_[:,1]<-22.4)&(r0_[:,2]>20.6)&(r0_[:,2]<22.30-.17*np.minimum(np.abs(r0_[:,0]),1.3)); rr_=hrg.random(len(cell)); bw_r=ss(-5,1,r0_[:,1]+.60*(22-r0_[:,2]).clip(0,14))*ss(29,24,r0_[:,2]); cell[(cell==4)&(rr_>.10+.90*bw_r)]=2; cell[(cell==2)&(rr_<.42*bw_r)]=4; cell[ch_b&(crg.random(len(cell))<.62)]=4      # head, neck and shoulders are a neutral black; his flanks, haunches, legs and tail have brown in them (6592, 3894, 6273), and his chin is a browner black
    h,k=place(g); m=len(h); t=np.linspace(0,9,seg+1); i0=np.minimum(t.astype(int),8); f=(t-i0)[None,:,None]; c=h[:,i0]*(1-f)+h[:,i0+1]*f
    if cap is not None:          # under the backpack: short and lying down
        lowb=ss(15.5,13,D['co'][k][:,2]); L_=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1); s=np.where(harn[k]&~cap,np.minimum(1,(3.8+1.6*lowb)/L_),1)[:,None,None]; c=c[:,:1]+(c-c[:,:1])*s; hgt=((c-c[:,:1])*PN[k][:,None]).sum(2,keepdims=True); c=c-np.where((harn[k]&~cap)[:,None,None],np.maximum(hgt-(.42+2.2*lowb)[:,None,None],0),0)*PN[k][:,None]
    if tone is not None: tone=np.asarray(tone)
    if keepface:          # leave the nose leather and the eyes clear
        fx_,fy_,fz_=c[...,0]-HM[0],np.abs(c[...,1]),c[...,2]-HM[2]; hit=nosepad.onleather(c[...,1],c[...,2]-hs[2],.0)&(c[...,0]-hs[0]>24.9); hw_=.42*np.broadcast_to(np.asarray(wid,float),(len(c),))[:,None]; ey_h=ineye(c,hw_); fst=np.where(ey_h.any(1),ey_h.argmax(1),99); sh_c=np.where(fst<99,np.clip((fst-.7)/(c.shape[1]-1),0,1),1); c=c[:,:1]+(c-c[:,:1])*sh_c[:,None,None]; go_=~hit.any(1)&~ineye(c,hw_).any(1)&(np.linalg.norm(c[:,-1]-c[:,0],axis=1)>.09); DBG.append(('eye trimmed',int((fst<99).sum()),'dropped',int((~go_).sum()))); cards.kept=go_; c,k,wid,cell=c[go_],k[go_],np.asarray(wid)[go_],np.asarray(cell)[go_]; m=len(c); tone=None if tone is None else tone[go_]
    if seg>9: from scipy.interpolate import CubicSpline; c=CubicSpline(np.arange(10),h,axis=1)(t)
    if lay<1: hgt=((c-c[:,:1])*PN[k][:,None]).sum(2,keepdims=True); c=c-(1-lay)*np.maximum(hgt,0)*PN[k][:,None]
    if keepface or lay<1:      # never let a hair sink into the skin
        hgt=((c-c[:,:1])*PN[k][:,None]).sum(2,keepdims=True); need=np.minimum(np.linalg.norm(c-c[:,:1],axis=2,keepdims=True)*.22,.16); hd_=(c[:,:1,0:1]-HM[0]>20)&(c[:,:1,2:3]-HM[2]>20); c=c+np.where(hd_,np.maximum(need-hgt,0),0)*PN[k][:,None]
    r_=c[:,0]-HM; top_=((r_[:,2]>26.9)&(np.abs(r_[:,1])<2.3))|((r_[:,2]>28.6)&(np.abs(r_[:,1])<3.4))|((r_[:,2]>27.6)&(r_[:,0]<22.3)); tmp_=(r_[:,0]>17)&(r_[:,0]<25.2)&(r_[:,2]>24.5)&~top_; dr=np.where(r_[:,0]>17,top_|tmp_,(r_[:,0]>11)&(r_[:,2]>25.5)) if seg<9 and roll<.45 else np.zeros(m,bool)
    if drape and dr.any():      # drape: follow the curve of the skull and nape instead of shooting past it
        z_=c[dr]; j=kp.query(z_.reshape(-1,3),workers=-1)[1].reshape(z_.shape[:2]); pn=PN[j]; pn=np.where((pn*PN[k][dr][:,None]).sum(2,keepdims=True)>-.2,pn,PN[k][dr][:,None]); hh=((z_-P[j])*pn).sum(2,keepdims=True); tt=np.linspace(0,1,seg+1)[None,:,None]; hm_=np.where(c[dr][:,:1,:1]-HM[0]>19,.20,.42); hm_=np.where(tmp_[dr][:,None,None],np.interp(c[dr][:,:1,2:3]-HM[2],[26.5,27.4],[1.15,.35]),hm_); tg_=np.minimum(.03+hm_*tt,np.maximum(hh,.03+.10*tt)); c[dr]=z_+(tg_-hh)*pn
    if over is not None:      # every point of a leg hair stays on top of the skin it passes over, rising by this much toward the tip
        for _ in range(3): j_=LGT.query(c.reshape(-1,3),workers=-1)[1].reshape(c.shape[:2]); hgt=((c-LGP[j_])*LGN[j_]).sum(2); c=c+np.maximum(.03+over*np.linspace(0,1,seg+1)[None]-hgt,0)[...,None]*LGN[j_]
    if seg<9 and roll<.45:      # around the ears: hairs that stand up or run through the ear are laid along its skin
        e_=c[:,-1]-c[:,0]; el=np.maximum(np.linalg.norm(e_,axis=1),1e-6); r_=c[:,0]-HM; nk=PN[k]; dn=(e_*nk).sum(1)/el; hi_=(r_[:,0]>20.8)&(r_[:,0]<25)&(r_[:,2]>27.8); st=hi_&((np.maximum(dn,e_[:,2]*.9/el)>.62)|((dn<-.12)&(r_[:,2]>28.4)&(np.abs(r_[:,1])>1.5))|((r_[:,2]>28.4)&((kp0.query(c.reshape(-1,3))[0].reshape(c.shape[:2]).max(1)>.30)|(np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)>1.18*el)|(np.abs(c[:,-1,1])-np.abs(c[:,0,1])>.5))))
        if st.any():
            ear_=np.abs(r_[st][:,1])>1.6; g_=np.where(ear_[:,None],np.array([-.35,0,1.]),np.array([-1.,0,-.1])); g_=g_-(g_*nk[st]).sum(1)[:,None]*nk[st]; g_/=np.maximum(np.linalg.norm(g_,axis=1),1e-6)[:,None]; g_=g_+.10*nk[st]+rg.normal(size=g_.shape)*.07; l_=np.minimum(el[st],np.where(ear_,.34,.8)); tt=np.linspace(0,1,seg+1)[None,:,None]; new_=c[st][:,:1]+.02*nk[st][:,None]+g_[:,None]*l_[:,None,None]*tt
            far_=kp0.query(new_[:,-1])[0]>.30; new_[far_]=new_[far_][:,:1]+(new_[far_]-new_[far_][:,:1])*.4; c[st]=new_; wid=np.asarray(wid).copy(); wid[st]=np.minimum(wid[st],np.where(ear_,.15,.26)); print('  laid along the ear',int(st.sum()))
    rk_=EH0[k]; rj_=np.nonzero((rk_>.04)&np.isin(cell,(0,1,2,3,4,7,14)))[0] if seg<9 else []      # the fur on his ears is short, fine and dense, so the rim is a clean edge
    if len(rj_):
        l_=np.linalg.norm(np.diff(c[rj_],axis=1),axis=2).sum(1); f_=np.minimum(np.interp(rk_[rj_],[.04,.30,.55,1.],[.75,.50,.28,.15])/np.maximum(l_,1e-6),1); c=c.copy(); c[rj_]=c[rj_][:,:1]+(c[rj_]-c[rj_][:,:1])*f_[:,None,None]; wid=np.broadcast_to(np.asarray(wid,float),(len(c),)).copy(); wid[rj_]=np.minimum(wid[rj_],np.interp(rk_[rj_],[.04,.30,.55,1.],[.09,.07,.055,.045]))
    if seg<9 and roll<.45:      # the outline of his cheeks: 6.1 cm to each side from the eyes down to the jaw, measured in front photos, then out into the ruff
        r_=c-HM; rt_=r_[:,0]; dw_=ss(2.3,3.5,np.abs(rt_[:,1]))*ss(12.5,14.5,rt_[:,0])*ss(22.6,21.0,rt_[:,0])*ss(19.6,21.0,rt_[:,2])*ss(27.4,26.2,rt_[:,2])*(PN[k][:,0]<.75); t_=np.linspace(0,1,seg+1)[None]; Lc_=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1); c=c.copy(); c[...,2]-=(.46*Lc_*dw_)[:,None]*t_**1.5; c[...,1]=c[:,:1,1]+(c[...,1]-c[:,:1,1])*(1-.35*dw_[:,None]*t_)      # his cheek fur flows down into the neck, it does not stand out sideways (7943, 7997)
        r_=c-HM; w_=ss(11.5,14.0,r_[...,0])*ss(23.4,21.2,r_[...,0])*ss(2.4,5.2,np.abs(r_[...,1]))*ss(9.5,12.5,r_[...,2]); c[...,1]+=np.sign(r_[...,1])*w_*np.interp(r_[...,2],CHK[0],CHK[1])
        l_=np.abs(c[...,1]-HM[1]); l0_=l_[:,:1]; m_=np.interp(r_[...,2],CHK[0],CHK[2])-.12+rg.normal(0,.20,len(c))[:,None]; on_=(l_>m_)&(r_[...,0]>13.5)&(r_[...,2]>19)&(r_[...,2]<29.2); s_=np.where(on_,(m_-l0_)/np.maximum(l_-l0_,1e-3),1).min(1).clip(.12,1); c[...,1]=c[:,:1,1]+(c[...,1]-c[:,:1,1])*s_[:,None]; wid=np.where(s_<.97,np.asarray(wid)*rg.uniform(.35,.6,len(c)),wid)      # a hair that would reach too far flares less, whole
    if seg<9: top_=((c[:,0]-HM)[:,2]>28.0)&(cell!=7); wid=np.broadcast_to(np.asarray(wid,float),(len(c),)).copy(); wid[top_]=np.minimum(wid[top_],.055)      # fine fur along the top of his head
    if seg<9 and face is None:      # a hair that grows behind his ear ends at the ear, it does not come out inside it
        k_=np.nonzero((c[:,0,0]-HM[0]>17)&(c[:,0,2]-HM[2]>26.4)&(np.abs(c[:,0,1])>1.4))[0]
        if len(k_):
            d_,j_=IET.query(c[k_].reshape(-1,3),workers=-1); s_=((c[k_].reshape(-1,3)-IEP[j_])*IEN[j_]).sum(1).reshape(len(k_),-1); d_=d_.reshape(len(k_),-1); hit=(s_>-.03)&(d_<.45); hit[:,0]=False; b_=(s_[:,0]<.02)&(d_[:,0]<1.6)&hit.any(1); k_,f_=k_[b_],((hit[b_].argmax(1)-1)/seg).clip(.08,1); c=c.copy(); c[k_]=c[k_][:,:1]+(c[k_]-c[k_][:,:1])*f_[:,None,None]
    if seg>3:      # no hair has a kink: wherever one turns sharply it is eased into a curve
        for _ in range(9 if seg>6 else 4): e_=np.diff(c,axis=1); e_=e_/np.maximum(np.linalg.norm(e_,axis=2,keepdims=True),1e-9); b_=ss(.05,.25,1-(e_[:,1:]*e_[:,:-1]).sum(2))[...,None]; c=c.copy(); c[:,1:-1]+=b_*((c[:,:-2]+c[:,2:])/2-c[:,1:-1])*.5
    n0=(PN[k] if face is None else np.stack([-face[:,1],face[:,0],face[:,2]],1))[:,None]; tg=np.gradient(c,axis=1);      # face: which way flat hairs look, for those that stand clear of the skin
    tg/=np.maximum(np.linalg.norm(tg,axis=2,keepdims=True),1e-9); sd=np.cross(tg,n0*np.ones_like(tg)); bad=np.linalg.norm(sd,axis=2,keepdims=True)<.12; ref=np.cross(tg[:,:1]*1.,np.array([[[.3,1.,.2]]])); sd=np.where(bad,ref,sd); sd/=np.maximum(np.linalg.norm(sd,axis=2,keepdims=True),1e-9); up=np.cross(sd,tg)
    a=(rg.normal(size=m)*roll)[:,None,None]; sd,up=sd*np.cos(a)+up*np.sin(a),up*np.cos(a)-sd*np.sin(a); w=np.asarray(wid)[:,None,None]*.5*np.interp(np.linspace(0,1,seg+1),[0,.25,1],[.75,1,.9])[None,:,None]
    if taper is not None: w=w*np.interp(np.linspace(0,1,seg+1),*taper)[None,:,None]
    if face is not None: w=w*np.interp(np.linspace(0,1,seg+1),[0,.55,1],[1,.95,.38])[None,:,None]      # single hairs that stand clear run to a point
    if seg<9:      # last, with every hair where it ends up: none may cross into his eyes. it is cut short where it would, or folded away if nothing is left
        i_=np.nonzero((c[:,0,0]-hs[0]>21.5)&(np.hypot(np.abs(c[:,0,1])-ES.EYE[0],c[:,0,2]-hs[2]-ES.EYE[2])<2.4))[0]
        if len(i_):
            t_=np.linspace(0,seg,13); a_=np.minimum(t_.astype(int),seg-1); f_=(t_-a_)[None,:,None]; p_=c[i_][:,a_]*(1-f_)+c[i_][:,a_+1]*f_; hit_=inopening(p_,.012+.42*np.broadcast_to(np.asarray(wid,float),(m,))[i_][:,None]); b_=hit_.any(1); s_=np.clip((hit_.argmax(1)-1.)/12,.02,1); i_,s_=i_[b_],s_[b_]; c=c.copy(); c[i_]=c[i_][:,:1]+(c[i_]-c[i_][:,:1])*s_[:,None,None]; wid=np.broadcast_to(np.asarray(wid,float),(m,)).copy(); wid[i_[s_<.25]]=.0005
    r0e_=c[:,0]-HM; c=c+lift*PN[k][:,None]; DBG.append(c); lft,rgt=c-sd*w,c+sd*w; v=np.stack([lft,rgt],2).reshape(-1,3); nn=PN[k][:,None]*nmix+up*(1-nmix); nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9); nn=np.repeat(nn,2,1).reshape(-1,3)
    b=(np.arange(m)*(2*seg+2))[:,None]+2*np.arange(seg)[None]; b=b.reshape(-1); f1=np.stack([b,b+1,b+3],1); f2=np.stack([b,b+3,b+2],1); F_=np.concatenate([f1,f2]); fn=np.cross(v[F_[:,1]]-v[F_[:,0]],v[F_[:,2]]-v[F_[:,0]]); fl=(fn*nn[F_[:,0]]).sum(1)<0; F_[fl]=F_[fl][:,::-1]
    if tone is not None: cell=dark(np.broadcast_to(cell,(m,)),tone)
    USED[:]+=np.bincount(np.asarray(cell).ravel(),minlength=16); ce=POS[np.asarray(cell)]; mir=rg.random(m)<.5; fs_=np.asarray(cell)==14; sw_=np.where(fs_,urg.uniform(.70,.96,m),.96); so_=.02+urg.random(m)*(.96-sw_); u0,u1=(ce%8+so_)/8,(ce%8+so_+sw_)/8
    if tone is not None:
        pk_,xt_=urg.integers(0,5,m),np.empty(m)
        for s_ in np.unique(cell): q_=np.nonzero(cell==s_)[0]; sx_,sl_=STR[s_]; xt_[q_]=sx_[np.argsort(np.abs(np.log(tone[q_])[:,None]-np.log(sl_)[None]),1)[np.arange(len(q_)),pk_[q_]]]
        u0,u1=(ce%8+xt_)/8,(ce%8+xt_+TW_/_w)/8
    u0,u1=np.where(mir,u1,u0),np.where(mir,u0,u1); v0_=np.broadcast_to(np.asarray(v0,float),(m,))[:,None]; vv=(ce//8)[:,None]*.5+.5*(.022+.956*(v0_+(1-v0_)*np.linspace(0,1,seg+1)[None]));      # v0: how much of the dark root is left out, for fur that lies flat
    uvv=np.stack([np.stack([np.repeat(u0[:,None],seg+1,1),1-vv],2),np.stack([np.repeat(u1[:,None],seg+1,1),1-vv],2)],2).reshape(-1,2)
    CV.append(v); CF.append(F_+cnv); CU.append(uvv[F_]); wc=W[ride(np.stack([c[...,1]-hs[1],hs[0]-c[...,0],c[...,2]-hs[2]],2))].copy() if callable(ride) else np.repeat((W[k] if ride is None else W[ride])[:,None],seg+1,1)
    fk=np.nonzero((r0e_[:,2]>25.5)&(np.abs(r0e_[:,1])>.8)&(r0e_[:,0]<24.5))[0] if seg<9 and flow is None and ride is None else []
    if len(fk):      # near his ears every hair moves with the skin it lies over, so none is left standing when he turns or folds them
        near_=W[EAK[EAT.query(c[fk],k=3,workers=-1)[1]]].mean(2); b_=ss(0,.6,np.linspace(0,1,seg+1))[None,:,None]; wc[fk]=trim((wc[fk]*(1-b_)+near_*b_).reshape(-1,NB)).reshape(len(fk),seg+1,NB)
    if over is not None: wc=trim(W[_lg[LGT.query(c.reshape(-1,3),k=3,workers=-1)[1]]].mean(1)).reshape(m,seg+1,NB)      # and bends with it, toe by toe
    if flow is not None:      # long fur moves with the body it lies on, so locks do not spike when he curls up
        fk=np.nonzero(flow)[0]; near_=np.zeros_like(wc[fk])
        for s_ in range(1,seg+1): kk_=TRK[TRT.query(c[fk,s_],k=6,workers=-1)[1]]; hk_=np.nonzero(np.asarray(flow).astype(int)[fk]==2)[0]; kk_[hk_]=TRH[TRHT.query(c[fk[hk_],s_],k=6,workers=-1)[1]] if len(hk_) else 0; near_[:,s_]=W[kk_].mean(1)
        b_=ss(0,.75,np.linspace(0,1,seg+1))[None,:,None]; wc[fk]=trim((wc[fk]*(1-b_)+near_*b_).reshape(-1,NB)).reshape(len(fk),seg+1,NB); print('  fur that follows the body',len(fk))
        fk=np.zeros(0,int) if skip_tail else np.nonzero(tail[i] if tailm is None else tailm)[0]
        if len(fk):      # the same along his tail, which wraps round him when he sleeps
            near_=np.zeros_like(wc[fk])
            for s_ in range(1,seg+1): kk_=TTK[TTT.query(c[fk,s_],k=6,workers=-1)[1]]; near_[:,s_]=W[kk_].mean(1)
            wc[fk]=trim((wc[fk]*(1-b_)+near_*b_).reshape(-1,NB)).reshape(len(fk),seg+1,NB); print('  tail fur that follows the tail',len(fk))
    CWt.extend(wc[a_:a_+5000].astype("f4").reshape(-1,NB) for a_ in range(0,m,5000)); CN.append(nn); CI.append((cnv,m,seg)); cnv+=len(v)
def lit(to,keep,on=None):      # shade the last hairs as if they faced this way more than their skin does: under his chin the skin looks straight down and white fur would come out black
    w=1. if on is None else on(CV[-1])[:,None]; CN[-1]=CN[-1]*(1-w*(1-keep))+np.array(to)*w; CN[-1]/=np.linalg.norm(CN[-1],axis=-1,keepdims=True)
def rounded(l,amt,steep=0.):      # light falls across a lock as across anything round: hairs on one side of it face that way. shaded like the skin beneath, locks of one colour cannot be told apart
    m=len(l); v=CV[-1].reshape(m,-1,2,3).mean(2); S=v.shape[1]; n_=int(l.max())+1; ct=np.maximum(np.bincount(l,minlength=n_),1); mid=np.stack([np.bincount(l,v[:,a,b],n_)/ct for a in range(S) for b in range(3)],1).reshape(n_,S,3); o=v-mid[l]; tg=np.gradient(v,axis=1); tg/=np.maximum(np.linalg.norm(tg,axis=2,keepdims=True),1e-9); nn=CN[-1].reshape(m,S,2,3)[:,:,0]
    o=o-(o*tg).sum(2,keepdims=True)*tg; o=o-(o*nn).sum(2,keepdims=True)*nn; rad=np.sqrt(np.bincount(l,(o**2).sum(2).mean(1),n_)/ct); o=o/np.maximum(1.5*rad[l],.05)[:,None,None]; o/=np.maximum(np.linalg.norm(o,axis=2,keepdims=True),1); o=o*np.linalg.norm(o,axis=2,keepdims=True)**steep; nn=nn+amt*o*(ct[l]>4)[:,None,None]*ss(0,.35,np.linspace(0,1,S))[None,:,None]; nn/=np.linalg.norm(nn,axis=2,keepdims=True); CN[-1]=np.repeat(nn,2,1).reshape(-1,3)
def bibside(): lit([.80,0,.33],.35,lambda p:ss(8.5,12.5,p[:,0]))      # his bib hangs over the curve of his chest and catches the light from above like the rest of his front; only the fur under his belly really faces down
def go(m,*a,**k): 
    i=sel_[m(sel_)]; stats[k.pop('tag')]=len(i); return i
def locks(g,wh,size,pull,seed):
    """gather hairs into tapering locks: every hair bends toward its lock's middle hair. returns hairs, lock number"""
    r_=np.random.default_rng(seed); root=g[:,0]; o_=r_.permutation(len(g)); own=np.zeros(len(g),int); n0=0
    for w_ in (False,True):
        m=np.nonzero(wh==w_)[0]
        if not len(m): continue
        c_=[]; occ={}
        for j in o_[(wh==w_)[o_]]:
            key_=tuple(np.floor(root[j]/size).astype(int)); near_=[occ.get((key_[0]+a,key_[1]+b,key_[2]+c)) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1)]
            if all(x is None or np.linalg.norm(root[x]-root[j])>size for x in near_): occ[key_]=j; c_.append(j)
        c_=np.array(c_); own[m]=n0+cKDTree(root[c_]).query(root[m])[1]; n0+=len(c_); mid=c_ if n0==len(c_) else np.r_[mid,c_]
    G_=g[mid][own]; L=np.linalg.norm(np.diff(g,axis=1),axis=2).sum(1); LG=L[mid][own]; f=(L/np.maximum(LG,.1)).clip(.7,1.3)[:,None,None]; tgt=G_[:,:1]+(G_-G_[:,:1])*f; t=np.linspace(0,1,g.shape[1])[None,:,None]
    k_=(np.broadcast_to(pull,len(g))*r_.uniform(.7,1.1,len(g)))[:,None,None]*t**1.15; return g+(tgt-g)*np.clip(k_,0,.92),own,n0
def full(g,wh):
    """his ruff, flanks and breeches are long and hang: lengthen and let gravity bend them"""
    x,y,z=g[:,0].T; ax=np.abs(x); ruff=ss(-7,-11,y)*ss(-21.5,-18.5,y)*ss(28.5,24.5,z)*ss(11,14,z); flank=ss(1.5,3.5,ax)*ss(-11,-7,y)*ss(17,12,y)*ss(23,18.5,z)*ss(10,12,z); breech=ss(6,10,y)*ss(17.5,15,y)*ss(22,18,z)*ss(9,12,z)
    bib=ss(-9,-11,y)*ss(3.6,2.4,ax)*ss(12,14,z)*ss(23.5,22,z); nape=ss(-4,-9,y)*ss(-21,-17.5,y)*ss(19,22,z); belly=ss(18.5,15.5,z)*ss(-10,-7,y)*ss(10,7,y)*ss(.2,1.2,ax); k=.40*ruff+.50*flank-.10*breech+.25*bib+.55*nape*(1-.8*ruff)+(.85+.30*OFb.noise(g[:,0],1.3))*belly; d=np.maximum.reduce([.12*ruff,.24*flank,.05*breech]); d=np.maximum(d*(1-.4*nape*ss(3,1.5,ax)),.70*belly); t=np.linspace(0,1,g.shape[1])[None,:,None]; g=g[:,:1]+(g-g[:,:1])*(1+k)[:,None,None]; L=np.linalg.norm(np.diff(g,axis=1),axis=2).sum(1); g=g.copy(); g[...,2]-=(d*L)[:,None]*t[...,0]**2
    out=np.stack([x,0*x,z-np.where(y<-9,20,17)],1); out/=np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-6); out[:,2]=np.maximum(out[:,2],0); out[:,0]*=np.where(wh,.15,1-.65*nape); g+=out[:,None]*(L*(.26*np.maximum(1.1*nape*ss(4.5,2,ax),ruff*(z>16)*(1-.5*nape))+.10*flank))[:,None,None]*np.sin(t*np.pi*.62)      # the ruff stands away from his neck before it falls
    fr_=ss(-8.5,-11,y)*ss(5.2,3.4,ax)*ss(10.5,13,z)*ss(23.5,21.5,z)*ss(-24.5,-22,y); side=np.sign(x)*ss(.3,2.2,ax); hump=np.sin(t*np.pi*.66); lat=np.where(wh,.20*side,0*x)
    g+=(L*fr_)[:,None,None]*hump*np.stack([lat,-np.where(wh,.55,.12),np.where(wh,.05,0)],1)[:,None]
    sh_b=(~wh)*ss(-17.5,-19.5,y)*ss(18.5,20,z)*ss(3.8,2.8,ax); g=g[:,:1]+(g-g[:,:1])*(1-.6*sh_b)[:,None,None]      # short fur under the chin, no black beard
    # locks end around elbow height, unevenly, so the legs stay clear
    lo=np.where(y>4,8.6,np.where((ax<3.2)&(y<-9),9.7,8.9))+np.random.default_rng(21).normal(0,1,len(g))*np.where(wh&(y<-9),1.5,.7); r0,tz=g[:,0,2],g[...,2].min(1); f=np.where(tz<lo,np.clip((r0-lo)/np.maximum(r0-tz,.1),.25,1),1); f=np.where(r0-lo<1,np.minimum(1,np.maximum(f,1.6/np.maximum(L,.1))),f); return g[:,:1]+(g-g[:,:1])*f[:,None,None]
# which way the fur of his side lies, in degrees below level toward his tail, measured in IMG_6273: steep behind the elbow, almost level over his back, and down again round his haunches
LAY=((-9,-3.5,2.2,7.8,13.5,17),(12.5,16.4,20.3,24.1),((88,90,82,50,68,78),(58,56,56,34,52,68),(40,40,46,2,16,50),(10,4,3,0,2,15)))
def lay(q,add=0):
    from scipy.interpolate import RegularGridInterpolator as R
    a=np.radians(R(LAY[1::-1],np.array(LAY[2],float))(np.stack([np.clip(q[:,2],12.5,24.1),np.clip(q[:,1],-9,17)],1))+add); return np.stack([0*a,np.cos(a),-np.sin(a)],1)
def laid(g,w):
    """comb his sides: turn every hair on the skin so the fur lies the way it does in IMG_6273"""
    r=g[:,0]; n=nS0[OUTV[OUTT.query(r,k=12,workers=-1)[1]]].mean(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); y,z=r[:,1],r[:,2]; r_=np.random.default_rng(616); to=lay(r); to-=(to*n).sum(1,keepdims=True)*n
    c=g[:,-1]-r; c-=(c*n).sum(1,keepdims=True)*n; c/=np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-9); c=c[cKDTree(r).query(r,k=16,workers=-1)[1]].mean(1); a=np.arctan2((np.cross(c,to)*n).sum(1),(c*to).sum(1))*w; print('sides combed, turned by',np.degrees(np.percentile(a[w>.5],[5,50,95])).round())
    v=g-r[:,None]; k=n[:,None]; v=v-k*(v*k).sum(2,keepdims=True)*(w*np.maximum(.5*ss(16.5,20,z),.6*ss(3.5,6.5,y)*ss(13,11,y)*ss(11.5,13.5,z)))[:,None,None]; v=v*(1+w*(np.exp(r_.normal(-.06,.24,len(g))).clip(.5,1.4)*(1-np.maximum(.40*ss(9,14,y)*ss(24,21,z),.50*ss(6,10,y)*ss(18,14.5,z)))-1))[:,None,None]      # sleek over his back and in front of his thighs, shorter on his haunches, no two hairs of one length so no lock ends blunt
    ca,sa=np.cos(a)[:,None,None],np.sin(a)[:,None,None]; return r[:,None]+v*ca+np.cross(np.broadcast_to(k,v.shape),v)*sa+k*(v*k).sum(2,keepdims=True)*(1-ca)
nS0=np.zeros_like(D['co']); nq_=np.cross(D['co'][tri[:,1]]-D['co'][tri[:,0]],D['co'][tri[:,2]]-D['co'][tri[:,0]]); [np.add.at(nS0,tri[:,a_],nq_) for a_ in range(3)]; nS0/=np.maximum(np.linalg.norm(nS0,axis=1,keepdims=True),1e-9); OUTV=np.nonzero(~inner)[0]; OUTT=cKDTree(D['co'][OUTV])
_ie=np.nonzero(eopen>.5)[0]; IEP=np.stack([hs[0]-D['co'][_ie][:,1],D['co'][_ie][:,0]+hs[1],D['co'][_ie][:,2]+hs[2]],1); IEN=np.stack([-nS0[_ie][:,1],nS0[_ie][:,0],nS0[_ie][:,2]],1); IET=cKDTree(IEP); print('skin points inside his ears',len(_ie))
def field(p,scale,k):      # a value from about -2 to 2 that changes slowly over the coat, so locks side by side bend the same way
    v=OFb.noise(p+np.array([37.*k,0,11.*k]),scale); return (v-v.mean())/max(v.std(),1e-6)
def hang(g,r,wh,own):
    """the fur of his throat and chest leaves the skin at a slant, turns down within a centimetre or two and hangs along the chest in soft locks"""
    x,y,z=r.T; w=ss(-8.0,-10.0,y)*ss(5.8,4.4,np.abs(x))*ss(9.5,11.5,z)*ss(23.0,21.6,z)*ss(-24.5,-22.0,y); j=np.nonzero(w>.02)[0]; h_=np.random.default_rng(77); nl_=own.max()+1; m=len(j); L=np.linalg.norm(np.diff(g[j],axis=1),axis=2).sum(1); print('chest hairs',m,'length pct',np.percentile(L,[5,50,95]).round(1))
    L=np.minimum(L,np.where(wh[j],5.6,5.0)+h_.normal(0,.4,m))*h_.uniform(.62,1.08,nl_)[own[j]]; hl=(.15+1.85*h_.random(nl_)**.9)[own[j]]*(1+h_.normal(0,.10,m)); hl=hl*ss(1.0,3.2,L); curl=(np.where(h_.random(nl_)<.35,h_.uniform(.25,.70,nl_),h_.uniform(-.15,.1,nl_)))[own[j]]; n=nS0[OUTV[OUTT.query(r[j])[1]]]; dn=np.array([0,0,-1.])-(-n[:,2:3])*n; dn/=np.maximum(np.linalg.norm(dn,axis=1,keepdims=True),.25); lean=.15*field(r[j],.45,1)+h_.normal(0,.13,nl_)[own[j]]+h_.normal(0,.04,m)+np.where(wh[j],np.where(x[j]<-.4,.46,.36),.10)*np.tanh((x[j]+.4)/2); up=(h_.uniform(.30,.75,nl_)[own[j]]+h_.normal(0,.07,m)).clip(.15,.9)
    d0=dn*.8+n*up[:,None]; d0[:,0]+=lean; d0/=np.linalg.norm(d0,axis=1,keepdims=True); gd=np.stack([lean*np.where(x[j]<-.4,.95,.72),np.full(m,.04),np.full(m,-1.)],1); gd/=np.linalg.norm(gd,axis=1,keepdims=True); N=g.shape[1]; t=np.linspace(0,1,N); c=np.repeat(r[j][:,None],N,1)
    for k in range(1,N): s=ss(0,.50,(t[k]+t[k-1])/2); d=d0*(1-s)+gd*s; d/=np.linalg.norm(d,axis=1,keepdims=True); c[:,k]=c[:,k-1]+d*(L/(N-1))[:,None]
    c[...,0]+=WV_[j]*.8; need=.07+hl[:,None]*np.interp(t,[0,.18,.42,.75,1],[0,.42,1,.95,.72])[None]+curl[:,None]*ss(.72,1.,t)[None]
    for _ in range(3):
        v=OUTV[OUTT.query(c.reshape(-1,3))[1]].reshape(m,N); hh=((c-D['co'][v])*nS0[v]).sum(2); push=np.maximum(need-hh,0)*(np.linalg.norm(c-D['co'][v],axis=2)<2.5); push[:,1:-1]=(push[:,:-2]+2*push[:,1:-1]+push[:,2:])/4; push[:,0]=0; c+=push[...,None]*nS0[v]
    g=g.copy(); b=w[j][:,None,None]; g0_=g[j].copy(); g[j]=g[j]*(1-b)+c*b
    for z0 in (20,19,18,17,16,15,14,13): sk=D['co'][OUTV]; sk=sk[(np.abs(sk[:,0])<1.5)&(np.abs(sk[:,2]-z0)<.4)&(sk[:,1]<-8)]; f_=lambda G:G.reshape(-1,3)[(np.abs(G.reshape(-1,3)[:,0])<1.8)&(np.abs(G.reshape(-1,3)[:,2]-z0)<.4)][:,1]; print('chest at height',z0,'skin front %.1f'%sk[:,1].min(),'fur front before',np.percentile(f_(g0_),[2,20]).round(1),'now',np.percentile(f_(g[j]),[2,20]).round(1))
    return g
# the short hairs of his face are never quite straight: each bends a little to one side, neighbours much alike
hb_=np.nonzero(head&~white&~stk)[0]; hd_=G0[hb_,-1]-G0[hb_,0]; hl_=np.linalg.norm(hd_,axis=1); sd_=np.cross(hd_,nS0[OUTV[OUTT.query(q[hb_])[1]]]); sd_/=np.maximum(np.linalg.norm(sd_,axis=1,keepdims=True),1e-6)
bd_=hl_*(.09*field(q[hb_],1.1,4)+np.random.default_rng(91).normal(0,.09,len(hb_))).clip(-.26,.26); G0[hb_]+=(bd_[:,None]*np.linspace(0,1,G0.shape[1])[None]**2)[...,None]*sd_[:,None]
lm_=np.where(head&~white&~stk,1+.65*np.maximum(ss(25.6,26.6,qz)*ss(29.3,27.8,qz)*ss(0,.8,np.interp(qz,[26.6,28],[3.2,2.0])-np.abs(qx)),ss(1.7,2.6,np.abs(qx))*ss(27.5,26.5,qz)*ss(22.3,23.2,qz)*(qy<-20))*ss(.30,.03,ck_)*ss(3.5,2.9,np.abs(qx)),1.); G0=G0[:,:1]+(G0-G0[:,:1])*lm_[:,None,None]
for nm_,mk_ in (('forehead',(qz>25.8)&(np.abs(qx)<2)),('cheek',(np.abs(qx)>2.2)&(qz<26)&(qz>22.5)),('muzzle',(qy<-23)&(qz<24.5))): mk_=mk_&head&~white; print('hair length on his',nm_,np.percentile(np.linalg.norm(np.diff(G0[mk_],axis=1),axis=2).sum(1),[10,50,90]).round(2))
i=go(lambda s:~head[s]&~leg[s],tag='body'); tx_=(P-HM)[kt.query(q[i])[1],0]; dt_=np.where(tail[i],tx_-tx_[tail[i]].min(),99.)      # how far each hair of his tail is from its tip, along the tail
gB=full(G0[i],white[i]); gB=laid(gB,ss(-10,-5,qy[i])*ss(19,17,qy[i])*~tail[i]*~(bibz[i]&white[i]))
gB,own,nl=locks(gB,white[i],1.05,np.where(tail[i],np.interp(dt_,[0,9],[.08,.26]),np.where(bibz[i]&white[i],.50,.72)),4)
wb=bibz[i]&(np.abs(q[i,0])<4); rw=np.random.default_rng(41); ph,fr,am=1.6*field(q[i],.40,2)+rw.normal(0,1.0,nl)[own],(7+1.3*field(q[i],.35,3)).clip(4.6,9.4)+rw.normal(0,.8,nl)[own],rw.uniform(.10,.44,nl)[own]; tw=np.linspace(0,1,gB.shape[1])[None]; amp=(am*wb)[:,None]*tw**.8; wv=np.sin(fr[:,None]*tw+ph[:,None])-np.sin(ph)[:,None]*(1-tw); gB=gB.copy(); gB[...,0]+=amp*wv; WV_=amp*wv      # his bib hangs in loose waves
# over his haunches it falls in wavy locks of uneven length that overlap, never in straight parallel strands (5696, 4951)
hw_=np.random.default_rng(612); hz_=(~tail[i]&~white[i])*ss(2.5,6,q[i,1])*ss(17.5,15,q[i,1])*ss(8.5,10.5,q[i,2])*ss(22.5,19,q[i,2]); hd_=gB[:,-1]-gB[:,0]; hs_=np.cross(hd_,nS0[OUTV[OUTT.query(q[i])[1]]]); hs_/=np.maximum(np.linalg.norm(hs_,axis=1,keepdims=True),1e-6)
gB=gB[:,:1]+(gB-gB[:,:1])*(1+hz_*(np.exp(hw_.normal(-.08,.20,nl)).clip(.6,1.12)[own]-1))[:,None,None]; hl_=np.linalg.norm(np.diff(gB,axis=1),axis=2).sum(1); hp_=1.7*field(q[i],.45,6)+hw_.normal(0,.6,nl)[own]; wl_=hw_.uniform(2.8,4.4,nl)[own]; hv_=np.sin(6.283*hl_[:,None]*tw/wl_[:,None]+hp_[:,None])-np.sin(hp_)[:,None]*(1-tw)
gw_=gB+((hz_*(hl_/3).clip(0,1))[:,None]*(hw_.uniform(.32,.80,nl)[own][:,None]*tw**.8*hv_+hw_.normal(0,.05,nl)[own][:,None]*hl_[:,None]*tw**1.5))[...,None]*hs_[:,None]
wj_=np.nonzero(hz_>.02)[0]      # a hair pushed sideways where his hip curves away would stand in the air: each keeps the height above his skin that it had
def above(c): v=OUTV[OUTT.query(c.reshape(-1,3),workers=-1)[1]]; return ((c.reshape(-1,3)-D['co'][v])*nS0[v]).sum(1).reshape(c.shape[:2]),nS0[v].reshape(c.shape)
def tame(g,on,n=12,k=.74):      # a lock that hangs down alone below the others is shortened until it has company
    for _ in range(3): c_=cKDTree(g[:,-5:].reshape(-1,3)).query_ball_point(g[:,-1],.55,return_length=True); g=g[:,:1]+(g-g[:,:1])*np.where(on&(c_<n),k,1.)[:,None,None]
    return g
h0_=above(gB[wj_])[0].clip(.05); h0_=np.where(h0_>1.3,1.3+(.30+.70*(1-hz_[wj_][:,None]))*(h0_-1.3),h0_)      # and none stands far off: his haunch fur lies close (5696)
for _ in range(4): h1_=above(gw_[wj_]); ex_=(h1_[0]-h0_).clip(0); ex_[:,1:-1]=(ex_[:,:-2]+2*ex_[:,1:-1]+ex_[:,2:])/4; ex_[:,0]=0; gw_[wj_]-=ex_[...,None]*h1_[1]
print('waved hairs laid back down, still too high by %.2f cm'%np.percentile(above(gw_[wj_])[0]-h0_,99.5)); gB=gw_; print('wavy haunch hairs',int((hz_>.5).sum()),'length',np.percentile(hl_[hz_>.5],[10,50,90]).round(1))
rl=np.random.default_rng(8); tone=.52*rl.random(nl)[own]+.22+rl.normal(0,.12,len(i)); brl=(rl.random(nl)<.08)[own]&(hz_<.5); tone+=.75*hz_*(.48-tone); ce=np.where(white[i],np.where(bibz[i],np.where(rl.random(len(i))<.90,np.array([8,9,10,11,9,10])[rl.integers(0,6,nl)[own]],rg.choice([8,9,10,11,9],len(i))),rg.choice([9,9,10,10,8],len(i))),np.where((brown[i]|brl)&(rg.random(len(i))<.55),np.minimum(rg.integers(4,6,len(i)),4),np.where(rg.random(len(i))>.95,7,np.digitize(tone,[.34,.66,.90])))); print('locks',nl); bz_=(np.abs(q[i,1])<7)&(q[i,2]<17); print('belly roots',int(bz_.sum()),'root z',q[i][bz_][:,2].min().round(1),'tips z pct',np.percentile(gB[bz_][:,-1,2],[5,25,50]).round(1))
gB=hang(gB,q[i],white[i],own)
def plume(g,dt,seed):
    """a soft round brush: hairs that reach far from the tail bend back along it, none past its own limit (4645, 8319)"""
    r=np.random.default_rng(seed); lim=(np.interp(dt,[0,4,14,24],[2.5,3.1,3.5,3.2])*np.exp(r.normal(0,.13,len(g))))[:,None]; c=g[:,1:].reshape(-1,3); v=D['co'][OUTV[OUTT.query(c)[1]]]; h=np.linalg.norm(c-v,axis=1).reshape(len(g),-1)
    k=.55*lim; h2=np.where(h>k,k+(lim-k)*(1-np.exp(-(h-k)/(lim-k))),h); g=g.copy(); g[:,1:]=(v+(c-v)*(h2/np.maximum(h,1e-6)).reshape(-1,1)).reshape(len(g),-1,3)
    for _ in range(2): g[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4
    return g
ll_=np.linalg.norm(np.diff(gB,axis=1),axis=2).sum(1); cp_=np.where(tail[i]|bibz[i],99.,7.6*np.exp(np.random.default_rng(1202).normal(0,.07,len(i)))); print('coat hairs over the length limit',int((ll_>cp_).sum()),'of',len(i),'longest %.1f'%ll_[~tail[i]&~bibz[i]].max()); gB=gB[:,:1]+(gB-gB[:,:1])*np.minimum(1,cp_/np.maximum(ll_,1e-6))[:,None,None]      # no single hair of his shoulders reaches past the rest of the coat
wB=np.where(bibz[i],.105,np.where(tail[i],np.interp(dt_,[0,9],[.20,.36]),.50))*rg.uniform(.7,1.3,len(i)); fB=np.where(tail[i],0,np.where(q[i,1]<9,1,2))      # what the coat moves with: 1 his trunk, 2 his rump and thighs; stiff locks there stuck out like spikes when he got up
# where his bib meets the black no two hairs end together: the black ones are fine and of every length (7943, 7997)
bk_=bibz[i]&~white[i]&(q[i,1]<-12)&(q[i,2]>12.5); wt_b=cKDTree(q[i][bibz[i]&white[i]]); db_=np.full(len(i),9.); db_[bk_]=wt_b.query(q[i][bk_])[0]; be_=db_<1.3; bs_=np.random.default_rng(101); ln_=lambda g:np.linalg.norm(np.diff(g,axis=1),axis=2).sum(1); sc_=np.where(be_,np.minimum(np.exp(bs_.normal(-.05,.42,len(i))).clip(.45,1.7),bs_.uniform(2.6,4.6,len(i))/ln_(gB)),1)[:,None,None]; gB=gB[:,:1]+(gB-gB[:,:1])*sc_; wB=np.where(be_,wB*bs_.uniform(.45,.95,len(i)),wB); ce=np.where(be_&(bs_.random(len(i))<.75),14,ce)
# the long coat of his body and tail: every wide lock becomes three thinner ones of uneven length, spread toward the hairs beside it, each with a slight wave of its own (1251, 6273)
bd_=np.random.default_rng(171); a_=np.nonzero(~bibz[i])[0]; nb_=np.zeros((len(a_),6),int)
for t_ in (False,True): k_=np.nonzero(tail[i][a_]==t_)[0]; nb_[k_]=a_[k_][cKDTree(q[i][a_[k_]]).query(q[i][a_[k_]],k=7,workers=-1)[1][:,1:]]
sl_=np.maximum(ss(-10,-5,q[i][:,1]),.75*ss(-17,-12,q[i][:,1]))*ss(14,17,q[i][:,2])*~tail[i]      # where his coat lies sleek: his shoulders, his back and the upper half of his sides
def strands(j,ln,am,sp=.20,top=1.6,wave=None):      # j: places in a_. copies of his own hairs, partly toward a neighbour, longer or shorter, gently waved
    n=len(j); u=bd_.uniform(0,.62,n)[:,None,None]; g=gB[a_[j]]*(1-u)+gB[nb_[j,bd_.integers(0,6,n)]]*u; g=g[:,:1]+(g-g[:,:1])*np.exp(bd_.normal(ln,sp,n)).clip(.5,top)[:,None,None]
    d=g[:,-1]-g[:,0]; L=np.linalg.norm(d,axis=1); sd=np.cross(d/np.maximum(L,1e-6)[:,None],nS0[OUTV[OUTT.query(g[:,0])[1]]]); t=np.linspace(0,1,g.shape[1])[None]; w=bd_.uniform(*am,n)[:,None]*np.minimum(L,4)[:,None]*t**1.3*np.sin(bd_.uniform(2.5,6.5,n)[:,None]*t+bd_.uniform(0,6.28,n)[:,None]); 
    if wave is not None: r0=g[:,0]; w=w+(wave*np.minimum(L,5)*(.65+.35*field(r0,.8,7)).clip(0,1.4))[:,None]*t**1.2*np.sin(4.6*t+(1.5*field(r0,.45,8)+np.random.default_rng(613).normal(0,.25,n))[:,None])      # neighbours bend together, so his long coat waves and does not frizz (4951, 6273)
    return g+w[...,None]*sd[:,None]
for t_,n_,sg_,wd_,wv_ in ((False,4,5,.35,(.004,.030)),(True,6,7,.36,(.010,.050))):      # his tail gets more and thinner ones than his body
    j_=np.repeat(np.nonzero(tail[i][a_]==t_)[0],n_); k_=a_[j_]; g_=strands(j_,-.04,wv_,top=1.18,wave=None if t_ else .075*ss(26.5,21,q[i][k_][:,2])*ss(-19,-15,q[i][k_][:,1])); g_=plume(g_,dt_[k_],73) if t_ else tame(g_,(g_[:,-1,2]<13)&(np.abs(g_[:,0,1]-3)<12)); cards(g_,wB[k_]*wd_,ce[k_] if t_ else ce[nb_[j_,np.random.default_rng(614).integers(0,6,len(j_))]],sg_,.20,nmix=.90,cap=np.full(len(j_),t_),lay=.88,flow=fB[k_],tailm=tail[i][k_],v0=.34*sl_[k_]); rounded(own[k_],.45 if t_ else (1-.45*sl_[k_])[:,None,None]); stats['tail' if t_ else 'long coat']=len(j_)
    if not t_:      # where a wavy lock bends toward the light it is lighter, where it bends away darker: bands across the locks instead of stripes along them (5696)
        v_=CV[-1].reshape(len(k_),-1,2,3); S_=v_.shape[1]; tg_=np.gradient(v_.mean(2),axis=1); tg_/=np.maximum(np.linalg.norm(tg_,axis=2,keepdims=True),1e-9); bn_=np.cos(6.283*hl_[k_][:,None]*np.linspace(0,1,S_)[None]/wl_[k_][:,None]+hp_[k_][:,None]); n__=CN[-1].reshape(len(k_),S_,2,3)+(.55*hz_[k_][:,None]*bn_)[...,None,None]*tg_[:,:,None]; CN[-1]=(n__/np.maximum(np.linalg.norm(n__,axis=3,keepdims=True),1e-9)).reshape(-1,3)
bd_=np.random.default_rng(172)
# his bib the same way, finer still and wavier, so it thins out over the black instead of ending in points (7943, 7997)
a_=np.nonzero(bibz[i])[0]; nb_=np.zeros((len(a_),6),int)
for t_ in (False,True): k_=np.nonzero(white[i][a_]==t_)[0]; nb_[k_]=a_[k_][cKDTree(q[i][a_[k_]]).query(q[i][a_[k_]],k=7,workers=-1)[1][:,1:]]
# it falls in locks about a centimetre wide: the hairs of one lock draw together toward its end, share one slow wave and one length, and dark fur shows between them lower down (7997)
lk_=np.random.default_rng(211); wa_=a_[white[i][a_]&(q[i][a_][:,1]<-11)]; lp_=q[i][wa_]; lc_=[lp_[np.argmax(lp_[:,2])]]; dd_=np.linalg.norm(lp_-lc_[0],axis=1)
while dd_.max()>1.20: c_=lp_[lk_.choice(np.nonzero(dd_>max(.95,dd_.max()*.55))[0])]; lc_.append(c_); dd_=np.minimum(dd_,np.linalg.norm(lp_-c_,axis=1))
lc_=np.array(lc_); LT=cKDTree(lc_); m_=len(lc_); lg_=gB[wa_[cKDTree(lp_).query(lc_)[1]]]; LW=lk_.uniform(.22,.55,m_)*np.interp(lc_[:,2],[13,18],[1.25,.70]),lk_.uniform(3.2,6.2,m_),lk_.uniform(0,6.28,m_); LL=lk_.uniform(.78,1.45,m_); LCELL=lk_.choice([8,9,9,10,11,11],m_); cm_=field(lc_,.45,12)+np.random.default_rng(1501).normal(0,.45,m_)>.05; LCELL=np.where(cm_,11,np.where(LCELL==11,9,LCELL)); print('locks in his bib',m_,'cream',int(cm_.sum()))      # patches of cream beside patches of white (7997, 7943)
def biblocks(g,k,pull):      # low on his chest the middle of a lock hangs longer than its edges, so the bib ends in points with dark fur between them (7997)
    d,l=LT.query(q[i][k]); n=len(g); t=np.linspace(0,1,g.shape[1])[None]; f=ss(2.2,.9,d)[:,None]*ss(21.6,19.6,q[i][k][:,2])[:,None]; lo_=ss(18.6,16.2,q[i][k][:,2])*ss(2.2,.9,d); g=g[:,:1]+(g-g[:,:1])*((1+(LL[l]-1)*f[:,0])*(1+(np.interp(d,[.10,.45,.95],[.14,-.06,-.42])*lo_ if pull>.7 else 0)))[:,None,None]; o=lg_[l][:,np.linspace(0,lg_.shape[1]-1,g.shape[1]).round().astype(int)]; o=q[i][k][:,None]+(o-o[:,:1])*(np.linalg.norm(g[:,-1]-g[:,0],axis=1)/np.maximum(np.linalg.norm(o[:,-1]-o[:,0],axis=1),1e-3))[:,None,None]+(lc_[l]-q[i][k])[:,None]*(.80*t**.8)[...,None]
    g=g+(o-g)*(pull*f*np.maximum(lk_.uniform(.45,1.,n),.93*lo_)[:,None]*t**1.2)[...,None]; w=LW[0][l][:,None]*f*t**1.2*(np.sin(LW[1][l][:,None]*t+LW[2][l][:,None])-np.sin(LW[2][l])[:,None]*(1-t)); D_=g[:,-1]-g[:,0]; sd=np.cross(D_/np.maximum(np.linalg.norm(D_,axis=1),1e-6)[:,None],nS0[OUTV[OUTT.query(g[:,0])[1]]]); return g+w[...,None]*sd[:,None]
def hang(g):      # low on his chest the locks hang down, they do not sweep across it or fan out (7997)
    r_=g[:,:1]; w_=.68*ss(-.2,.9,r_[...,0])*ss(18.2,15.8,r_[...,2]); g=g.copy(); g[...,0]=r_[...,0]+(g[...,0]-r_[...,0])*(1-w_-.50*ss(-.9,-1.9,r_[...,0])*ss(17.5,15,r_[...,2]))+.07*w_*(r_[...,2]-g[...,2]); return g
def close(g,lim=1.25,k=.35):      # seen from the side his bib rests against his chest and ends in a soft edge, it does not hang free in the air (6273, 6536)
    for _ in range(2): h_,n_=above(g); g=g-(np.maximum(h_-lim,0)*(1-k))[...,None]*n_
    return g
def points(g):      # white hair ends in the points traced from 7997, with black fur showing between them; a few stray past
    t=np.linspace(0,1,g.shape[1]); z=g[...,2]+lk_.normal(0,.24,len(g))[:,None]; o=(z<OFb.biblow(g[...,0]))&(g[...,1]<-9); o[:,0]=False; e=np.where(o.any(1),t[np.maximum(o.argmax(1)-1,0)]+.5*t[1],1).clip(.22,1); e=np.where(lk_.random(len(g))<.015,1,e); return g[:,:1]+(g-g[:,:1])*e[:,None,None]
BT=cKDTree(q[i][a_[~white[i][a_]]])      # where black fur grows beside the bib
def lockcell(k,c):      # the edges of a lock are darker than its middle, which is what sets it apart from the next one: from .60 in the middle to .33 at the edge; from the middle of his chest down the fur between the locks is black, and the white greys out toward his legs (7989, 8190, 8722)
    d,l=LT.query(q[i][k]); z=q[i][k][:,2]; n=len(k); d=d*np.interp(z,[17,20],[1.,.80])+lk_.normal(0,.018,n); o=np.where(d<.32,np.where(LCELL[l]==8,10,LCELL[l]),np.where(d<.43,np.where(LCELL[l]==11,11,10),8)); o=np.where((z<15.2)&(lk_.random(n)<np.interp(z,[11.5,14.],[.45,0])),np.where(o==8,12,8),o)
    e=BT.query(q[i][k])[0]; o=np.where(lk_.random(n)<.75*ss(1.1,.25,e),np.where(lk_.random(n)<.55,8,12),o)      # toward the black the single hairs are grey, not white (7997)
    return np.where((d>np.interp(z,[13.,16.,18.5],[.40,.52,.80]))&(z<18.5)&(lk_.random(n)<.10),lk_.choice([0,1,14],n),o)
for t_,n_,wd_,sg_ in ((False,2,.68,5),(True,4,.40,9)):
    j_=np.repeat(np.nonzero(white[i][a_]==t_)[0],n_); k_=a_[j_]; g_=hang(biblocks(strands(j_,-.10,(.012,.050),.26,1.12),k_,.92 if t_ else .30)); gp_=(q[i][k_][:,2]<OFb.biblow(q[i][k_][:,0])+np.random.default_rng(1502).normal(-.15,.25,len(k_)))&t_; gp_=gp_|(t_&(q[i][k_][:,0]<-.9)&(q[i][k_][:,2]<14.)&(np.random.default_rng(1801).random(len(k_))<.5)); g_=np.where(gp_[:,None,None],g_[:,:1]+(g_-g_[:,:1])*np.minimum(1,np.random.default_rng(1506).uniform(1.6,3.0,len(k_))/np.maximum(ln_(g_),.1))[:,None,None],points(g_)) if t_ else g_; w_=np.maximum(wB[k_]*wd_,.030); c_=np.where(gp_,np.random.default_rng(1503).choice([0,1,14,14],len(k_)),lockcell(k_,ce[k_])) if t_ else ce[k_]; print('black hairs between the points of his bib',int(gp_.sum()))
    cards(g_,w_,c_,sg_,.08 if t_ else .20,nmix=.97 if t_ else .90,cap=np.ones(len(j_),bool),lay=.88,flow=fB[k_],tailm=tail[i][k_])
    if t_: bibside(); rounded(LT.query(q[i][k_])[1],2.2,.8)      # flat in the middle, steep at the edges: soft grey valleys between the locks (7997)
    stats['white bib' if t_ else 'black bib']=len(j_)
# low on his chest long locks hang over all this in one piece, every hair of a lock with the same slow bend, down to the points (7997, 7943, 8722)
keep=[(x,x.bit_generator.state) for x in (rg,crg,urg)]; hg=np.random.default_rng(1701); l_=np.repeat(np.nonzero((lc_[:,2]<18.2)&(lc_[:,2]>12.2)&(lc_[:,0]>-4.2)&(lc_[:,0]<3.2))[0],2); l_=np.r_[l_,l_[::2][lc_[l_[::2]][:,0]<-.8]]; m_=len(l_); PER=24; o_=np.repeat(np.arange(m_),PER); n_=len(o_); t_=np.linspace(0,1,10)[None]
gd_=lg_[l_][:,np.linspace(0,lg_.shape[1]-1,10).round().astype(int)]; gd_=gd_-gd_[:,:1]; gd_[...,0]*=np.where(lc_[l_][:,0]>0,.25,.6)[:,None]; ct_=lc_[l_]+hg.normal(0,1,(m_,3))*np.array([.35,0,.35]); px_=ct_[:,0]+gd_[:,-1,0]; dz_=ct_[:,2]-(OFb.biblow(px_)+hg.uniform(-.7,.5,m_)+.8*ss(-2.2,-3.2,px_)); go_=dz_>2.; sc_=np.minimum(dz_/np.maximum(-gd_[:,-1,2],.5),7.5/np.maximum(np.linalg.norm(gd_[:,-1],axis=1),.5))
os_=hg.normal(0,[.30,.05,.22],(n_,3)); am_=hg.uniform(.10,.30,m_)[o_]; k_=hg.uniform(3.2,5.6,m_)[o_]; f_=hg.uniform(0,6.28,m_)[o_]+hg.normal(0,.18,n_); g_=ct_[o_][:,None]+gd_[o_]*(sc_[o_]*np.where(lc_[l_][o_][:,0]<-.8,hg.uniform(.70,1.04,n_),hg.uniform(.60,1.04,n_)))[:,None,None]+os_[:,None]*(1-hg.uniform(.50,.93,n_)[:,None]*t_**.8)[...,None]; g_[...,0]+=am_[:,None]*t_**1.2*(np.sin(k_[:,None]*t_+f_[:,None])-np.sin(f_)[:,None]*(1-t_)); g_[...,1]-=.10+.22*np.sin(np.pi*t_**.8)
w_=go_[o_]; g_,o_=g_[w_],o_[w_]; g_=close(g_); cc_=np.where(cm_[l_]&(lc_[l_][:,0]>-1.4),11,hg.choice([9,9,10],m_))[o_]; cards(g_,hg.uniform(.030,.055,len(g_)),cc_,9,.10,nmix=.97,cap=np.ones(len(g_),bool),flow=np.ones(len(g_),bool),skip_tail=True,taper=([0,.4,1],[.8,1,.35])); bibside(); rounded(o_[cards.kept],1.6); stats['hanging locks']=len(g_); print('hanging locks',int(go_.sum()))
for x_,st_ in keep: x_.bit_generator.state=st_
w_=white[i][a_]; db_=np.empty(len(a_))      # along its sides single hairs of every grey mix, most of them on his right, a centimetre or two deep (7943, 7997)
for t_ in (False,True): db_[w_==t_]=cKDTree(q[i][a_[w_!=t_]]).query(q[i][a_[w_==t_]])[0]
side_=np.where(q[i][a_][:,0]<-.4,1.,.45); e_=np.nonzero((db_<2.3*side_**.5)&(q[i][a_][:,2]>10.5)&(q[i][a_][:,1]<-12))[0]; j_=bd_.choice(e_,min(1100,len(e_)),replace=False,p=np.exp(-db_[e_]/.9)*side_[e_]/(np.exp(-db_[e_]/.9)*side_[e_]).sum()); k_=a_[j_]
cards(points(biblocks(strands(j_,-.05,(.015,.060),.26,1.12),k_,.45)),bd_.uniform(.028,.044,len(j_)),np.full(len(j_),5),7,.30,nmix=.9,flow=fB[k_],tailm=tail[i][k_],tone=np.exp(bd_.uniform(np.log(.035),np.log(.20),len(j_)))); bibside(); stats['grey hairs beside the bib']=len(j_)
a_=np.nonzero(~bibz[i])[0]; nb_=np.zeros((len(a_),6),int)
for t_ in (False,True): k_=np.nonzero(tail[i][a_]==t_)[0]; nb_[k_]=a_[k_][cKDTree(q[i][a_[k_]]).query(q[i][a_[k_]],k=7,workers=-1)[1][:,1:]]
# loose single hairs that stand a little clear of it and soften his outline, and the few white ones of an old cat
for n_,w_,tn_,c_,nm_ in ((2600,(.034,.046),(.0045,.014),15,'loose hairs'),(64,(.030,.038),(.08,.24),5,'white hairs'),(1100,(.026,.040),(.0045,.012),15,'back fuzz')):
    bf_=nm_=='back fuzz'; ok_=~tail[i][a_]&(q[i][a_][:,2]>(12 if c_==5 else 0)); ok_=ok_&(q[i][a_][:,1]>-.5)&(q[i][a_][:,1]<16.5)&(nS0[OUTV[OUTT.query(q[i][a_])[1]]][:,2]>.45) if bf_ else ok_      # along his back the outline is soft and uneven (5696)
    j_=bd_.choice(np.nonzero(ok_)[0],n_,replace=False); k_=a_[j_]; g_=strands(j_,.02 if c_==15 else -.22,(.02,.07),top=1.25); l_=np.linalg.norm(np.diff(g_,axis=1),axis=2).sum(1); g_=g_[:,:1]+(g_-g_[:,:1])*np.minimum(1,5.2/l_)[:,None,None]; N_=nS0[OUTV[OUTT.query(g_[:,0])[1]]]; g_=g_+N_[:,None]*(bd_.uniform(*((.35,1.0) if bf_ else (.05,.40)),n_)[:,None]*np.linspace(0,1,g_.shape[1])[None]**(1.8 if bf_ else 1.2))[...,None]; v_=OUTV[OUTT.query(g_[:,1:].reshape(-1,3))[1]]; hh_=((g_[:,1:].reshape(-1,3)-D['co'][v_])*nS0[v_]).sum(1).reshape(n_,-1); g_[:,1:]-=(np.maximum(hh_-np.where(nS0[v_][:,2]>.2,(1.75 if bf_ else 1.15)-.50*ss(-8.5,-7,g_[:,1:,1].reshape(-1))*ss(-1,-2.5,g_[:,1:,1].reshape(-1)),1.9).reshape(n_,-1),0)[...,None]*nS0[v_].reshape(n_,-1,3))      # none stands more than 2 cm off his skin, or 1.2 on his back, and less between his shoulder blades, where the coat under them is short
    cards(g_,bd_.uniform(*w_,n_),np.full(n_,c_),8,.35,nmix=.9,flow=fB[k_],tailm=tail[i][k_],tone=np.exp(bd_.uniform(*np.log(tn_),n_))); stats[nm_]=n_
# loose curls over the bib that stray onto the black, and pale streaks in the dark fur below it (8722, 8264)
lc=np.random.default_rng(83); lb_=np.nonzero(bibz[i]&white[i]&(q[i,2]>13)&(q[i,2]<20.6))[0]; ed_=np.abs(q[i][lb_][:,0]+.4)>1.1; lb_=lc.choice(lb_,150,replace=False,p=np.where(ed_,2.2,1.)/np.where(ed_,2.2,1.).sum()); ds_=np.nonzero(bibz[i]&~white[i]&(np.abs(q[i,0])<2.6)&(q[i,2]<15.2)&(q[i,2]>11.5))[0]; ds_=lc.choice(ds_,min(80,len(ds_)),replace=False)
def curls(j,ln,am,most=None):
    g=gB[j]; m=len(j); tw=np.linspace(0,1,g.shape[1])[None]; g=g[:,:1]+(g-g[:,:1])*np.minimum(lc.uniform(*ln,m),9 if most is None else lc.uniform(.6,1,m)*most/ln_(g))[:,None,None]; w_=(lc.uniform(*am,m)[:,None]*tw**1.3)*np.sin(lc.uniform(3.2,6.6,m)[:,None]*tw+lc.uniform(0,6.28,m)[:,None]); out=np.sign(q[i][j][:,0]+.4)*lc.uniform(-.45,.45,m); g=g.copy(); g[...,0]+=w_+out[:,None]*tw**1.6; g[...,1]-=(.10+lc.uniform(.05,.45,m)[:,None]*np.sin(np.pi*tw**.8))*tw**.4; g[...,2]+=.35*np.abs(w_)*tw; return g
cards(points(curls(lb_,(1.02,1.30),(.12,.42))),lc.uniform(.032,.060,len(lb_)),lc.choice([11,11,9,9,10],len(lb_)),8,.35,nmix=.9); bibside(); cards(curls(ds_,(1.0,1.3),(.1,.4)),lc.uniform(.040,.080,len(ds_)),lc.choice([12,11,12],len(ds_)),8,.35,nmix=.9); bibside(); stats['bib curls']=len(lb_)+len(ds_)
bw_=np.nonzero(be_)[0]; bw_=lc.choice(bw_,min(460,len(bw_)),replace=False); g_=curls(bw_,(1.15,1.9),(.06,.30),4.2); cards(g_,lc.uniform(.034,.060,len(bw_)),lc.choice([14,14,4,7],len(bw_)),8,.35,nmix=.9); stats['dark wisps over the bib']=len(bw_)
kt_b=cKDTree(q[i][bk_]); ws_=np.nonzero(bibz[i]&white[i]&(q[i,2]>12.5)&(np.abs(q[i,0]+.4)>.7))[0]; ws_=ws_[kt_b.query(q[i][ws_])[0]<1.0]; ws_=lc.choice(ws_,min(650,len(ws_)),replace=False); g_=curls(ws_,(.95,1.4),(.12,.38),5.2); g_[...,0]+=(np.where(q[i][ws_][:,0]<-.4,-1.,.30)*lc.uniform(.1,1.5,len(ws_)))[:,None]*np.sin(np.linspace(0,np.pi/2,g_.shape[1]))[None]**1.4; g_=hang(g_); cards(g_,lc.uniform(.026,.044,len(ws_)),np.full(len(ws_),5),9,.35,nmix=.9,tone=np.exp(lc.uniform(np.log(.045),np.log(.28),len(ws_)))); bibside(); stats['cream strays']=len(ws_)      # single hairs from taupe to cream that wander out over the black
def finer(i,n,pool=None,ln=(.62,1.18)):
    """n thin hairs in place of each wide lock, spread out between the lock and its neighbours: his cheeks and legs end in single hairs, not in clumps"""
    r=np.random.default_rng(151); p=np.nonzero(okh&head&~blz if pool is None else pool)[0]; nb=p[cKDTree(q[p]).query(q[i],k=7,workers=-1)[1]]; j=np.repeat(np.arange(len(i)),n); m=len(j); o=nb[j,r.integers(0,7,m)]; u=r.uniform(0,.75,m)[:,None,None]
    g=G0[i[j]]*(1-u)+G0[o]*u; finer.k=r.uniform(*ln,m); return g[:,:1]+(g-g[:,:1])*finer.k[:,None,None]
i=go(lambda s:leg[s]&(paws.zone(q[s])<.35),tag='legs')
for wh_ in (False,True):      # short smooth fur, fine enough that single hairs show; where a sock ends the hairs are shorter, so its edge is clean (5696, 6273, 7943, 8332)
    for lo_ in (False,True): j_=i[(white[i]==wh_)&((q[i,2]<4.2)==lo_)]; g_=finer(j_,2,okh&leg&(white==wh_)); ov_=(OFb.socks(g_[:,0])>.5)!=(OFb.socks(g_[:,-1])>.5); g_=g_[:,:1]+(g_-g_[:,:1])*np.where(ov_,np.random.default_rng(619).uniform(.28,.62,len(g_)),1)[:,None,None]; cards(g_,(.15 if lo_ else .20)*rg.uniform(.7,1.3,len(g_)),rg.choice([9,9,10,10,8] if wh_ else [0,1,1,14,4],len(g_)),3,.08 if lo_ else .18,lay=.42 if lo_ else .75,over=.12 if lo_ else .22); wh_ and lit([0,0,.45],1.)      # the white stays white when a step swings his leg back and its front looks down
def brow(r,seed=617):
    """the fur between his eyes and the top of his head falls in narrow upright locks with dark grooves between them (2975, 7997): lock number of every root, numbers of their own elsewhere"""
    R=np.random.default_rng(seed); x,y,z=r.T; v=(z-26)+.6*(y+24); on=(z>25.7)&(y<-16.5)&(np.abs(x)<2.5); lk=np.stack([(x-.05)/(1+.10*np.clip(v,0,6))/.36,v/1.7],1); c=np.stack([R.uniform(-7,7,150),R.uniform(-.5,4,150)],1); d,j=cKDTree(c).query(lk,k=2); return np.where(on,j[:,0],150+np.arange(len(r))),on&(d[:,1]-d[:,0]<.30)
def furrow(amt,steep):      # shade the last hairs lock by lock; cards() may have left some out, so their roots are read back from what it made
    v=CV[-1].reshape(CI[-1][1],-1,2,3)[:,0].mean(1); rounded(brow(np.stack([v[:,1]-hs[1],hs[0]-v[:,0],v[:,2]-hs[2]],1))[0],amt,steep)
# from his brow up the fur parts and fans out toward the ears, further on his left (7943, 2975)
fh_=np.nonzero(okh&head&~stk&(q[:,2]>26.8)&(q[:,1]<-15.5)&(np.abs(q[:,0])<3.4))[0]; fx_=q[fh_][:,0]-.05; an_=np.radians(np.where(fx_>0,35.,17.))*np.sign(fx_)*ss(.25,1.9,np.abs(fx_))*ss(26.8,28.0,q[fh_][:,2])+np.random.default_rng(311).normal(0,.09,len(fh_)); fn_=nS0[OUTV[OUTT.query(q[fh_])[1]]]; fd_=G0[fh_]-G0[fh_][:,:1]; am_=(an_[:,None]*np.linspace(.75,1.1,G0.shape[1])[None])[...,None]; K_=np.cross(fd_,np.broadcast_to(fn_[:,None],fd_.shape)); G0[fh_]=G0[fh_][:,:1]+fd_*np.cos(am_)+K_*np.sin(am_)+fn_[:,None]*(fd_*fn_[:,None]).sum(2,keepdims=True)*(1-np.cos(am_)); d_=G0[fh_][:,-1]-G0[fh_][:,0]; print('brow fan: lean to his left %.2f, to his right %.2f'%((d_[fx_>1.5][:,0]/np.linalg.norm(d_[fx_>1.5],axis=1)).mean(),(d_[fx_<-1.5][:,0]/np.linalg.norm(d_[fx_<-1.5],axis=1)).mean()))
# between eye and ear his fur is short and lies back flat, level with the edge of the ear; only from the eyes down does it widen into the cheeks (2975, 7943, 7997)
tp_=np.nonzero(okh&head&~stk&(q[:,2]>25.8)&(q[:,2]<29.8)&(np.abs(q[:,0])>2.4)&(q[:,1]>-23.4)&(q[:,1]<-15.8))[0]; r_=q[tp_]; a_=ss(26.8,27.6,r_[:,2])*ss(29.8,29.2,r_[:,2])*ss(2.4,3.2,np.abs(r_[:,0]))*ss(-23.4,-22.4,r_[:,1])*ss(-15.8,-17.0,r_[:,1]); d_=G0[tp_]-G0[tp_][:,:1]; d_[...,2]*=1-.75*a_[:,None]*(d_[...,2]>0); l_=np.linalg.norm(np.diff(d_,axis=1),axis=2).sum(1); f_=np.minimum(1,np.random.default_rng(1303).uniform(.9,1.6,len(tp_))/np.maximum(l_,1e-6)); G0[tp_]=G0[tp_][:,:1]+d_*(1+(f_-1)*a_)[:,None,None]; print('temples',len(tp_),'length %.2f to %.2f cm'%(l_[a_>.5].mean(),(l_*f_)[a_>.5].mean()))
# his cheeks, neck and nape: the hairs that grow around one spot draw together into a pointed tuft, with deep black between the tufts; combed evenly the side of his head is one smooth surface that turns grey in the light (3894, 6536)
tr2,tr3=np.random.default_rng(1302),np.random.default_rng(1304); tz_=q[okh&~white&~leg&~tail&(qy>-22.6)&(qy<-7)&(qz>14.5)&(qz<28.4)]; tz_=tz_[np.unique(np.round(tz_/.3).astype(int),axis=0,return_index=True)[1]]; fr_=tz_[:,1]<-16.5
def spots(z,n):
    c=z[tr2.choice(len(z),n,replace=False)]
    for _ in range(10): o_=cKDTree(c).query(z)[1]; n_=np.bincount(o_,minlength=len(c)); c=np.stack([np.bincount(o_,z[:,a],len(c))/np.maximum(n_,1) for a in range(3)],1)[n_>0]
    return c
TFC=np.concatenate([spots(tz_[fr_],int(560*fr_.mean()*2.2)),spots(tz_[~fr_],int(560*(~fr_).mean()))])      # smaller on his cheeks than on his neck
TFT=cKDTree(TFC); TFL=np.where(tr2.random(len(TFC))<.25,tr2.uniform(.10,.22,len(TFC)),tr2.uniform(-.12,.05,len(TFC)))*ss(-19,-15.5,TFC[:,1]); TFS=tr2.choice([0,0,1,1,14,14,2],len(TFC)); print('tufts on his cheeks and neck',len(TFC))
def tufted(g,amt=.90):
    """-> the hairs drawn together, the tuft each belongs to, how much it does. tufted.cell(c): a black for each, one shade to a tuft and the darkest along its edges; a shade to each hair would blend into an even grey"""
    r=g[:,0]; d,l=TFT.query(r); amt=amt*np.interp(r[:,1],[-18.5,-15.5],[.70,1.])*tr3.uniform(.65,1.1,len(r)); w=(1-.85*ss(26.4,27.3,r[:,2])*ss(-15.8,-17.0,r[:,1]))*ss(-23.2,-21.6,r[:,1])*ss(-6.5,-9,r[:,1])*ss(2.,3.,np.abs(r[:,0])+3*ss(-18.5,-16.5,r[:,1]))*ss(28.4,27.2,r[:,2])*(d<1.6); n=np.bincount(l,minlength=len(TFC)); t=np.linspace(0,1,g.shape[1]); w=w*(n[l]>3)
    M=np.stack([np.bincount(l,g[:,a,b],len(n))/np.maximum(n,1) for a in range(g.shape[1]) for b in range(3)],1).reshape(len(n),-1,3); tg=np.gradient(M,axis=1); tg/=np.maximum(np.linalg.norm(tg,axis=2,keepdims=True),1e-9); o=g-M[l]; o=o-(o*tg[l]).sum(2,keepdims=True)*tg[l]; e=np.linalg.norm(o[:,0],axis=1); e=e/np.maximum((np.bincount(l,e,len(n))/np.maximum(n,1))[l],1e-6); sh=TFS[l]; tufted.cell=lambda c:np.where(w>.5,np.where(e>1.35,0,sh),c)
    L=np.linalg.norm(g[:,-1]-r,axis=1); return g-o*((amt*w)[:,None]*ss(0,.95,t)[None])[...,None]+above(g)[1]*((TFL[l]*L*w)[:,None]*t[None]**2)[...,None],l,w
i=go(lambda s:head[s]&~face[s]&~blz[s]&(ck_[s]>.3),tag='cheeks'); g_,to_,tw_=tufted(finer(i,7)); cards(g_,.058*rg.uniform(.65,1.35,len(g_)),tufted.cell(rg.choice([14,14,14,14,7,1,4],len(g_))),5,.20,nmix=.88,keepface=True,lay=.85); rounded(to_[cards.kept],(.85*tw_)[cards.kept][:,None,None])
i=go(lambda s:head[s]&~face[s]&~blz[s]&(ck_[s]<=.3),tag='head'); sd_=np.abs(q[i,0])>2.2; g_,to_,tw_=tufted(finer(i[sd_],6)); cards(g_,.070*rg.uniform(.65,1.35,len(g_)),tufted.cell(rg.choice([14,14,14,14,7,1,4],len(g_))),5,.12,nmix=.88,keepface=True,lay=.58); rounded(to_[cards.kept],(.85*tw_)[cards.kept][:,None,None]); i=i[~sd_]; cards(G0[i],.30*rg.uniform(.7,1.3,len(i)),np.where(brow(q[i])[1],0,rg.choice([14,14,14,14,14,1,2,4,7],len(i))),5,.12,nmix=.88,keepface=True,lay=.58); furrow(.9,.6)
i=go(lambda s:face[s]&~blz[s],tag='face'); br_=(np.abs(q[i,0])<.62)&(q[i,1]<-24.9)&(q[i,2]>24.3)&(q[i,2]<25.5)&(rg.random(len(i))<.10); print('brow roots',int(((q[i,2]>26.2)&(q[i,2]<27.6)&(np.abs(q[i,0])<2)).sum())); o_=(np.abs(q[i,0])>2.3)&((q[i,2]<27.6)|(np.abs(q[i,0])>2.8)); g_,to_,tw_=tufted(finer(i[o_],4,okh&head&~blz,(.45,1.25)),.75); cards(g_,.060*rg.uniform(.65,1.35,len(g_))*np.interp(finer.k,[.6,1.25],[1.1,.42]),tufted.cell(rg.choice([14,14,14,14,7,4],len(g_))),4,.14,nmix=.92,keepface=True,lay=.66); rounded(to_[cards.kept],(.85*tw_)[cards.kept][:,None,None]); stats['outer face']=len(g_); i,br_=i[~o_],br_[~o_]; cards(G0[i],np.where(br_,.05,.21)*rg.uniform(.75,1.25,len(i)),np.where(br_,6,np.where(brow(q[i])[1],0,rg.choice([14]*9+[1],len(i)))),3,.06,nmix=.96,keepface=True,lay=.62); furrow(.9,.6)      # toward the outline his face ends in single hairs, not in clumps
# white face marks: soft tufts wide enough to survive at game distance (about 29 pixels per cm); narrower or gappier cards vanish there
fm_=np.random.default_rng(91)
def fine(g,n,jr,jd,k,w):
    """n fine single hairs around each guide hair: roots spread by jr cm, directions by jd"""
    h=np.repeat(g,n,0); t=np.linspace(0,1,h.shape[1])[None,:,None]; m=len(h); r=h[:,:1]+np.stack([fm_.normal(0,jr,m),np.zeros(m),fm_.normal(0,jr*1.3,m)],1)[:,None]; d=h-h[:,:1]; L=np.linalg.norm(np.diff(h,axis=1),axis=2).sum(1)[:,None,None]
    j=HW._co; r[:,0,1]=D['co'][fc3_][kt3_.query(r[:,0][:,[0,2]])[1]][:,1]; return r+d*fm_.uniform(*k,(m,1,1))+fm_.normal(0,jd,(m,1,3))*L*t, fm_.uniform(*w,m)
fc3_=np.nonzero((D['co'][:,1]<-20)&(D['co'][:,2]>21.5))[0]; kt3_=cKDTree(D['co'][fc3_][:,[0,2]])
i=go(lambda s:blz[s]&(q[s,2]>=23.9)&(rl.random(len(s))<np.interp(q[s,2],[25.55,25.95,26.5,27.0,27.8],[0,.90,.95,.34,.05])),tag='blaze'); bl_=np.random.default_rng(97)
cards(GF,.24*rg.uniform(.8,1.2,len(GF)),np.full(len(GF),14),3,.06,nmix=.96,keepface=True,lay=.62); stats['filled']=len(GF)
E_=HW.warp(Z['EG'].astype(float)); ear=E_[:,0,2]>26
ch_=E_[~ear][::2]; ch_=ch_[:,:1]+(ch_-ch_[:,:1])*.42; ch_=np.repeat(ch_,3,0)+np.random.default_rng(23).normal(0,.09,(3*len(ch_),1,3))*[1,.3,1]; cards(ch_,np.full(len(ch_),.042),np.full(len(ch_),14),5,.4)
import whiskers; wp,mw_,bw_=whiskers.make(D['co']); wt_=np.where(bw_,.027,.032)*mw_; print('whiskers',int(bw_.sum()),'over the eyes',int((~bw_).sum()),'on the muzzle'); cards(wp,wt_,np.full(len(wp),13),14,.0,nmix=.9,taper=([0,.12,.5,1],[.22,1,.85,.4])); stats['ear/chin']=len(E_); stats['whiskers']=len(wp)
# fine single hairs over the head, and velvet on the ears: they feather every outline
fr=np.random.default_rng(71); hv=D['co']; tr_=tri; nS=np.zeros_like(hv); nf_=np.cross(hv[tr_[:,1]]-hv[tr_[:,0]],hv[tr_[:,2]]-hv[tr_[:,0]]); [np.add.at(nS,tr_[:,a_],nf_) for a_ in range(3)]; nS/=np.maximum(np.linalg.norm(nS,axis=1,keepdims=True),1e-9)
eh_,_=HW.earh(hv)
def earhair(n,sd,seed,full):
    """hair inside one ear, in the ear's own frame: h runs from the inner corner to the tip, w to the outer corner, h+w=1 is the outer edge. Starts and directions traced from 2975 and 7997"""
    r=np.random.default_rng(seed+int(sd)); T_,a_,b_=HW.eT; nr=HW._nr(HW.eT)*1.; nr=nr*(1 if nr[1]<0 else -1); m_=[1,1,1] if sd>0 else [-1,1,1]; at_=lambda h,w:a_+(T_-a_)*h[:,None]+(b_-a_)*w[:,None]
    h=r.uniform(-.30,.60 if full else .74,n); w=r.uniform(.02,.42,n)*(1-.55*h.clip(0,1)) if full else r.uniform(.0,1.0,n)*(1.0-h); ok=h+w<(.66 if full else .93); ok&=full|~((h<.06)&(w>.42)); h,w=h[ok],w[ok]; n=len(h)
    sl=np.interp(h,[-.3,0,.3,.6],[.42,.45,.28,.06])+r.normal(0,.13,n); go=(r.uniform(.88,1.36,n) if full else np.minimum(h+w+r.uniform(.16,.40,n),1.04))-h-w; dh=go.clip(.12)/(1+sl); h1,w1=h+dh,w+dh*sl
    t=np.linspace(0,1,10)[None,:,None]; r0=at_(h,w)+nr*(ss(.12,-.10,h)*.16)[:,None]; p1=at_(h1,w1)+nr*r.uniform(.0,.24 if full else .10,n)[:,None]; q_=(r0+p1)/2+nr*r.uniform(.02,.26 if full else .10,n)[:,None]+(T_-b_)/np.linalg.norm(T_-b_)*(r.normal(.05,.10,n))[:,None]
    g_=((1-t)**2)*r0[:,None]+2*t*(1-t)*q_[:,None]+t*t*p1[:,None]
    # the fold along the inner edge stands up to 6 mm proud: ride above whatever skin each hair crosses
    e1=(T_-a_)/np.linalg.norm(T_-a_); e2_=np.cross(nr,e1); fl=lambda q:np.stack([(q-a_)@e1,(q-a_)@e2_],-1); w_=hv*m_; k_=(w_[:,0]>1.4)&(w_[:,2]>27.4)&(w_[:,1]<-17)&(nS[:]*m_@nr>.1); s2,sd2=fl(w_[k_]),(w_[k_]-a_)@nr
    dd,ix=cKDTree(s2).query(fl(g_).reshape(-1,2),k=6,distance_upper_bound=.30); top=np.where(np.isfinite(dd),np.r_[sd2,-9.][np.minimum(ix,len(sd2))],-9.).max(1).reshape(g_.shape[:2]); hf=(g_-a_)@nr; need=(top+(.07 if full else .03)-hf).clip(0,1.2)
    need=np.maximum(need,np.maximum(np.c_[need[:,1:],need[:,-1:]],np.c_[need[:,:1],need[:,:-1]])*.8); sink=np.where(top>-5,(hf-top-(.55 if full else .16)).clip(0),0)
    mv=need-sink; pd=np.pad(mv,((0,0),(2,2)),'edge'); mv=np.maximum((pd[:,:-4]+2*pd[:,1:-3]+3*pd[:,2:-2]+2*pd[:,3:-1]+pd[:,4:])/9,need*.9); return (g_+mv[...,None]*nr)*m_
def earride(p):
    """every point of an ear hair moves with the ear at its own height, so none stays behind on his head when the ear turns"""
    x=p.reshape(-1,3); h=np.nan_to_num(HW.earh(x)[0],nan=0.); o=np.zeros(len(x),int)
    for sd in (1,-1):
        g=x[:,0]*sd>0; v_=np.nonzero(~np.isnan(eh_)&(hv[:,0]*sd>0))[0]; w_=np.array([.35,.35,.35]); T3=cKDTree(np.c_[hv[v_]*w_,eh_[v_]*6]); o[g]=v_[T3.query(np.c_[x[g]*w_,h[g]*6])[1]]
    return o.reshape(p.shape[:2])
def earface(g): n_=HW._nr(HW.eT)*1.; n_=n_*(1 if n_[1]<0 else -1); return np.where(g[:,:1,0]>0,n_,n_*[-1,1,1])
for full,ne,wd_,tn in ((False,1250,(.019,.030),(.006,.018)),(True,135,(.018,.027),(.012,.060))): e2=np.concatenate([earhair(ne,sd,91+7*full,full) for sd in (1,-1)]); ua_=HW.eT[0]-(HW.eT[1]+HW.eT[2])/2; ua_=ua_/np.linalg.norm(ua_); ov_=((np.abs(e2)*[1,0,0]+e2*[0,1,1]-HW.eT[0])@ua_).max(1); e2=e2[ov_<.12]; cards(e2,rg.uniform(*wd_,len(e2)),np.full(len(e2),15),6,.50,drape=False,ride=earride,tone=np.exp(rg.uniform(*np.log(tn),len(e2))),face=earface(e2)); stats['ear strands' if full else 'ear fuzz']=len(e2)      # short brown fuzz on the skin, then single cream hairs that cross the whole opening
def earfringe(n,sd,seed):
    """the long thin hairs that reach out past the outer edge of his ears (7943)"""
    r=np.random.default_rng(seed+int(sd)); T_,a_,b_=HW.eT; nr=HW._nr(HW.eT)*1.; nr=nr*(1 if nr[1]<0 else -1); h=r.uniform(-.05,.62,n); w=(1-h)*r.uniform(.45,.93,n); p=a_+(T_-a_)*h[:,None]+(b_-a_)*w[:,None]; e=(b_-a_)/np.linalg.norm(b_-a_); up=(T_-a_)/np.linalg.norm(T_-a_)
    d=e+nr*r.uniform(.05,.45,n)[:,None]+up*r.normal(.50,.17,n)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True); L=r.uniform(.8,1.9,n)*(1-.45*h.clip(0,1)); t=np.linspace(0,1,10)[None,:,None]; g=(p+nr*.05)[:,None]+d[:,None]*t*L[:,None,None]; g[...,2]-=(.12*L)[:,None]*t[...,0]**2; return g*([1,1,1] if sd>0 else [-1,1,1])
ef_=np.concatenate([earfringe(62,sd,131) for sd in (1,-1)]); cards(ef_,fr.uniform(.019,.030,len(ef_)),np.full(len(ef_),15),6,.50,drape=False,ride=earride,tone=fr.uniform(.008,.035,len(ef_)),face=earface(ef_)); stats['ear fringe']=len(ef_)
onear=~np.isnan(eh_)&(eh_>.06)&(eh_<1.05); ar=np.linalg.norm(nf_,axis=1)/2; tc=hv[tr_].mean(1); tn=nS[tr_].mean(1); tn/=np.maximum(np.linalg.norm(tn,axis=1,keepdims=True),1e-9); tin=inner[tr_].any(1); tear=onear[tr_].all(1)
lstrip=[]
def scatter(m,n):
    t_=np.nonzero(m)[0]; t_=fr.choice(t_,n,p=ar[t_]/ar[t_].sum()); b_=fr.dirichlet((1,1,1),n); return (hv[tr_[t_]]*b_[...,None]).sum(1),tn[t_]
def evenly(m,n):
    """about n places on the skin, none too close to another: chance alone leaves gaps where bare skin shows"""
    p,nn=scatter(m,n*7); d=.76*np.sqrt(ar[m].sum()/n); near=cKDTree(p).query_ball_point(p,d); on=np.ones(len(p),bool)
    for k,w in enumerate(near):
        if on[k]: on[w]=False; on[k]=True
    return p[on],nn[on]
def tuft(p,n,flow,L,up,curve,jit=.22):
    d=flow-(flow*n).sum(1,keepdims=True)*n; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); d0=d+n*up[:,None]+fr.normal(0,jit,d.shape); d0/=np.linalg.norm(d0,axis=1,keepdims=True); t=np.linspace(0,1,10)[None,:,None]; return p[:,None]+(d0[:,None]*t+(d-n*.15)[:,None]*curve*t**2)*L[:,None,None]
hm=(tc[:,1]<-17)&(tc[:,2]>22.4)&~tin&~tear&~((np.abs(tc[:,0])<1.15)&(tc[:,1]<-24.6)&(tc[:,2]<24.9))&(LG[tr_].min(1)>.10)
fp,fn=scatter(hm,2600); hr_=np.nonzero(okh&head&~stk)[0]; nn_=hr_[cKDTree(q[hr_]).query(fp,k=4,workers=-1)[1]]; fl_=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); ln_=np.linalg.norm(fl_,axis=1); crn=ss(27.6,29.2,fp[:,2]); tpl_=ss(26.0,26.9,fp[:,2])*ss(2.4,3.2,np.abs(fp[:,0])); ft=tuft(fp,fn,fl_,np.clip(ln_*fr.uniform(.8,1.5,len(fp)),.28,1.5)*(1+.25*crn)*(1-.3*tpl_),(fr.uniform(.25,.75,len(fp))+.35*crn)*(1-.65*tpl_),.35)
ft=ft[~(np.nan_to_num(HW.earh(ft[:,0])[0],nan=0.)>.02)]; cards(ft,.13*fr.uniform(.7,1.3,len(ft)),np.full(len(ft),7),4,.8,nmix=.9,keepface=True); stats['fuzz']=len(ft)
# his toes: short fur that runs down along each one, dark in the gaps between them (5623, 8190)
tz_=paws.zone(tc)>.25; tz_&=~((tn[:,2]<-.75)&(tc[:,2]<.25)); tp_,tn_=evenly(tz_,9000); gv_=paws.groove(tp_); g_=tuft(tp_,tn_,paws.flow(tp_)+fr.normal(0,.06,tp_.shape),fr.uniform(.34,.62,len(tp_))*(1-.35*gv_)*np.interp(paws.local(tp_)[0][:,1],[.1,1.],[.50,1.]),fr.uniform(.10,.30,len(tp_))*np.interp(paws.local(tp_)[0][:,1],[.1,1.],[.3,1.]),.25,.08); dk_=gv_>.65; print('toe hairs',len(tp_),'in the gaps',int(dk_.sum()))
cards(g_[~dk_],fr.uniform(.06,.11,int((~dk_).sum())),np.where(gv_[~dk_]>.35,10,fr.choice([9,9,9,10],int((~dk_).sum()))),3,.15,nmix=.95,drape=False,over=.10); lit([0,0,.45],1.); cards(g_[dk_],fr.uniform(.04,.07,int(dk_.sum())),np.full(int(dk_.sum()),15),3,.15,nmix=.95,drape=False,over=.03,tone=fr.uniform(.03,.09,int(dk_.sum()))); stats['toes']=len(g_)
# a second layer over his wrists and ankles, where his own hairs are few (7943)
lr_=np.nonzero(okh&leg)[0]; wp_,wn_=evenly((tc[:,2]<5.4)&(tc[:,2]>.3)&~(tn[:,2]<-.75)&(paws.zone(tc)<.5),5200); nn_=lr_[cKDTree(q[lr_]).query(wp_,k=4,workers=-1)[1]]; fl_=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); fl_/=np.maximum(np.linalg.norm(fl_,axis=1,keepdims=True),1e-6)
wh_=white[nn_].mean(1)>.5; g_=tuft(wp_,wn_,fl_,fr.uniform(.50,.95,len(wp_)),fr.uniform(.08,.22,len(wp_)),.25,.10)
for w_,c_ in ((True,[9,9,10,8]),(False,[0,1,14,14,4])): k_=int((wh_==w_).sum()); cards(g_[wh_==w_],fr.uniform(.08,.14,k_),fr.choice(c_,k_),3,.12,nmix=.95,drape=False,over=.12); w_ and lit([0,0,.45],1.)
stats['wrists']=len(g_)
# the thick plush of his legs: short hairs that stand well off the skin, so a leg is almost as wide as its paw (7989, 7997, 8264)
lp_,ln_p=evenly((tc[:,2]<10.8)&(tc[:,2]>1.5)&(paws.zone(tc)<.6)&(np.abs(tc[:,1])<30),9500); nn_=lr_[cKDTree(q[lr_]).query(lp_,k=4,workers=-1)[1]]; fl_=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); fl_/=np.maximum(np.linalg.norm(fl_,axis=1,keepdims=True),1e-6); hz_=np.interp(lp_[:,2],[1.5,2.6,9.,10.8],[.75,1.,1.,.8]); wh_=white[nn_].mean(1)>.5
g_=tuft(lp_,ln_p,fl_,fr.uniform(.80,1.35,len(lp_))*hz_,fr.uniform(.85,1.50,len(lp_)),.42,.18)
for w_,c_ in ((True,[9,9,10,10,8]),(False,[0,1,14,14,4])): k_=int((wh_==w_).sum()); cards(g_[wh_==w_],fr.uniform(.07,.13,k_),fr.choice(c_,k_),4,.25,nmix=.93,drape=False,over=.10); w_ and lit([0,0,.45],1.)
stats['leg plush']=len(g_)
# at the edge of his cheeks the fur of his face ends in layered pointed tips that droop a little; without them the darker fur behind it draws a smooth round outline (7997, 2975)
def cheektips():
    keep=[(x,x.bit_generator.state) for x in (rg,crg,urg,fr)]; r=np.random.default_rng(1401); c,n=evenly((np.abs(tc[:,0])>3.2)&(tc[:,1]>-21.8)&(tc[:,1]<-16.2)&(tc[:,2]>23.0)&(tc[:,2]<27.5)&~tin&~tear,260); z=c[:,2]+np.interp(c[:,2],[24,26.3,27.3],[-.45,-.22,.05])+r.normal(0,.10,len(c))
    w=np.interp(z,[23.2,24.,24.8,25.5,26.3,26.7,27.,27.4,27.9],[5.60,5.70,5.74,5.72,5.64,5.52,5.40,5.12,4.95])+r.uniform(-.20,.40,len(c)); k=w>np.abs(c[:,0])+.35; c,n,z,w=c[k],n[k],z[k],w[k]      # how wide he is at each height in the front photos
    m=len(c); o=np.repeat(np.arange(m),28); h=len(o); j=r.normal(0,.20,(h,3)); j-=(j*n[o]).sum(1)[:,None]*n[o]; p=c[o]+j-.03*n[o]; e=np.stack([np.sign(c[:,0])*w,c[:,1]+r.uniform(.45,1.25,m),z],1)[o]+r.normal(0,.15,(h,3)); e=p+(e-p)*np.where(r.random(h)<.10,r.uniform(1.05,1.30,h),r.uniform(.55,1.05,h))[:,None]
    l=np.linalg.norm(e-p,axis=1)[:,None]; q_=p+(e-p)*.5+n[o]*.16*l+[0,0,.05]; t=np.linspace(0,1,10)[None,:,None]; g=(1-t)**2*p[:,None]+2*t*(1-t)*q_[:,None]+t**2*e[:,None]
    cards(g,r.uniform(.022,.038,h),r.choice([14,14,14,4,0,1],m)[o],5,.50,nmix=.88,drape=False,taper=([0,.4,1],[.9,1,.35])); rounded(o,.7); stats['cheek tips']=h; print('cheek tips',m); [setattr(x.bit_generator,'state',y) for x,y in keep]      # what is drawn after them stays as it was
cheektips()
# the outline of his crown fades out in soft fuzz
cz=hm&(tc[:,2]>27.3)&(np.abs(tc[:,0])<3.1)&(tn[:,2]>.25); cp,cn_=scatter(cz,1500); nn_=hr_[cKDTree(q[hr_]).query(cp,k=4,workers=-1)[1]]; fl_=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); fl_/=np.maximum(np.linalg.norm(fl_,axis=1,keepdims=True),1e-6)
cu=tuft(cp,cn_,fl_,fr.uniform(.30,1.0,len(cp)),fr.uniform(.35,1.15,len(cp)),.55,.32); cards(cu,fr.uniform(.030,.040,len(cp)),np.full(len(cp),15),6,.5,nmix=.9,drape=False,taper=([0,.5,1],[1,.8,.35]),tone=fr.uniform(.0032,.0055,len(cp)),face=np.tile([0.,-1.,.25],(len(cp),1))); stats['crown fuzz']=len(cp)
qp,qn=scatter((np.abs(tc[:,0])>2.8)&(tc[:,1]>-22.2)&(tc[:,1]<-15)&(tc[:,2]>21)&(tc[:,2]<27.2)&~tin,1200); nn_=hr_[cKDTree(q[hr_]).query(qp,k=4,workers=-1)[1]]; qf=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); qf=qf/np.maximum(np.linalg.norm(qf,axis=1,keepdims=True),1e-6)+[0,0,-.35]+fr.normal(0,.16,(len(qp),3)); cards(tuft(qp,qn,qf,fr.uniform(.9,2.3,len(qp)),fr.uniform(.20,.70,len(qp)),.35),fr.uniform(.036,.075,len(qp)),fr.choice([7,14,14],len(qp)),6,.8,nmix=.9,drape=False); stats['cheek wisps']=len(qp)      # loose fine hairs that soften his cheeks
# the long loose white tuft down the inside of his left foreleg
lg_=(tc[:,0]>.5)&(tc[:,0]<2.3)&(tc[:,1]<-7.4)&(tc[:,1]>-13.5)&(tc[:,2]>10.6)&(tc[:,2]<14.2)&(tn[:,0]<-.05)&(tn[:,2]<.4); print('foreleg tuft skin',int(lg_.sum()))
m_=190; gp,gn=scatter(lg_,m_); tw_=np.linspace(0,1,10)[None]; gl=fr.uniform(5.0,9.4,m_)*ss(9.8,13.,gp[:,2]).clip(.45,1); gt=gp[:,None]+np.stack([-(.18+fr.uniform(0,.55,m_))[:,None]*tw_**.6-fr.uniform(-.1,.35,m_)[:,None]*tw_**2+fr.uniform(.05,.30,m_)[:,None]*tw_**1.3*np.sin(fr.uniform(3,6,m_)[:,None]*tw_+fr.uniform(0,6.28,m_)[:,None]),-(.10+fr.uniform(0,.5,m_))[:,None]*tw_**.7+.12*np.sin(5*tw_+gp[:,:1]*3)*tw_,-gl[:,None]*tw_**1.08],2)
wt_=fr.uniform(.16,.30,m_); fr.choice(5,m_); r_=np.random.default_rng(615); j_=np.repeat(np.arange(m_),3); n_=len(j_)      # each wide lock as three fine hairs of mixed length and shade, so it ends softly and is no brighter than his bib (7997, 8190)
tl_=np.linspace(0,1,gt.shape[1])[None]; g_=gt[j_]; g_=g_[:,:1]+(g_-g_[:,:1])*(r_.beta(3.2,1.6,n_)*1.12)[:,None,None]; g_[...,0]+=r_.normal(0,.16,n_)[:,None]*tl_; g_[...,1]+=r_.normal(0,.22,n_)[:,None]*tl_; lt_f=cKDTree(gp[r_.choice(m_,16,replace=False)]).query(gp)[1][j_]
cards(g_,wt_[j_]*.42,r_.choice([8,8,9,10,12],n_),7,.20,nmix=.9,drape=False,ride=cKDTree(hv).query(gp)[1][j_]); lit([.80,0,.35],.35); rounded(lt_f,1.6,.8); stats['foreleg tuft']=n_
# a few pale hairs of an old cat down the front of his black foreleg (video 8364)
r_=np.random.default_rng(618); pl_=(tc[:,0]>1.5)&(tc[:,1]<-7)&(tc[:,2]>3.6)&(tc[:,2]<9.5)&(tn[:,1]<-.55); m_=np.nonzero(pl_)[0]; m_=r_.choice(m_,14,p=ar[m_]/ar[m_].sum()); gp,gn=tc[m_],tn[m_]; t_=np.linspace(0,1,10)[None]; L_=r_.uniform(.8,1.7,14)[:,None]; sd_=r_.normal(0,.45,14)[:,None]
g_=gp[:,None]+gn[:,None]*(.16*np.sin(t_*2.6)+.05)[...,None]+np.stack([sd_*L_*t_,0*t_*L_,-L_*t_**1.1],2); cards(g_,r_.uniform(.028,.042,14),r_.choice([8,12,8],14),7,.2,nmix=.9,drape=False,ride=cKDTree(hv).query(gp)[1]); stats['pale foreleg hairs']=14
# the fur under his belly hangs in uneven locks from the elbow back: the coat grows backward and leaves the skin behind his foreleg bare without them (6273)
fr_face=fr; fr=np.random.default_rng(612)      # numbers of its own, so changing his belly never changes the hairs of his face
bm_=(tc[:,1]>-7)&(tc[:,1]<4.5)&(tc[:,2]>12)&(tc[:,2]<19.5)&(np.abs(tc[:,0])>.3)&(tn[:,2]<.35); lc_,_=evenly(bm_,95); m_=3400; gp,gn=scatter(bm_,m_); ow_=cKDTree(lc_).query(gp)[1]; nl_=len(lc_); print('belly locks',nl_)
zt_=np.interp(lc_[:,1],[-6,-2,4],[7.2,7.7,8.6])+fr.normal(0,.6,nl_); gl=(gp[:,2]-zt_[ow_]).clip(2.,9.5)*fr.beta(4.,1.6,m_)*1.08; ln_l=np.stack([fr.normal(0,.35,nl_),fr.uniform(.2,1.3,nl_)],1)[ow_]; lb_=lay(gp); ln_l[:,1]=ln_l[:,1]*.5+gl*(lb_[:,1]/np.maximum(-lb_[:,2],.35)).clip(0,1.1)*.8; wv_l=fr.uniform(.12,.42,nl_)[ow_][:,None]*np.sin(fr.uniform(2.5,5.,nl_)[ow_][:,None]*tw_+fr.uniform(0,6.28,nl_)[ow_][:,None])*tw_**1.2
gt=gp[:,None]+np.stack([(gn[:,:1]*.9)*np.sin(tw_*2.)+((lc_[ow_]-gp)[:,:1]*.55+ln_l[:,:1])*tw_**1.3+fr.normal(0,.12,m_)[:,None]*tw_,(gn[:,1:2]*.5)*np.sin(tw_*2.)+((lc_[ow_]-gp)[:,1:2]*.55+ln_l[:,1:])*tw_**1.3+wv_l+fr.normal(0,.12,m_)[:,None]*tw_,-gl[:,None]*tw_**1.08],2)
gt=tame(gt,np.ones(m_,bool)); cards(gt,fr.uniform(.07,.15,m_),np.where(fr.random(m_)<.7,fr.choice([0,1,1,2,2,3],nl_)[ow_],fr.choice([1,2,4],m_)),6,.30,nmix=.9,drape=False,ride=cKDTree(hv).query(gp)[1],taper=([0,.4,1],[.8,1,.35])); rounded(ow_,.9); stats['belly']=m_
# the longest hair of his coat lies over his ribs in broad soft locks that follow the grain, then sweep back and down in one bend (4951, 6273)
fm_=(tc[:,1]>-8)&(tc[:,1]<8.5)&(tc[:,2]>np.interp(tc[:,1],[4,10],[15.5,14.5]))&(tc[:,2]<np.interp(tc[:,1],[-8,0,10],[23,19.5,17.5]))&(np.abs(tc[:,0])>2.4); fc_,fcn=evenly(fm_,120); m_=4200; gp,gn=scatter(fm_,m_); nl_=len(fc_); ow_=cKDTree(fc_).query(gp)[1]; print('flank locks',nl_)
flat_=lambda d:(d-(d*fcn).sum(1,keepdims=True)*fcn)/np.maximum(np.linalg.norm(d-(d*fcn).sum(1,keepdims=True)*fcn,axis=1,keepdims=True),1e-6); dl_=flat_(lay(fc_,-14)); dn_=lay(fc_,np.interp(fc_[:,1],[-4,6],[30,12]))
Ll=fr.uniform(4.6,7.4,nl_)*np.interp(fc_[:,2],[16,19,23],[1.,1.,.75])*np.interp(fc_[:,1],[2,8.5],[1.05,.55]); hl_=Ll[ow_]*fr.beta(4.5,1.6,m_)*1.1; T_=np.linspace(0,1,10); c=np.repeat(gp[:,None],10,1); sd_l=np.cross(dl_,fcn); am_l=fr.uniform(.09,.23,nl_)*fr.choice([-1,1],nl_); pf_l=fr.uniform(0,6.28,nl_); df_=fr.normal(0,.07,(m_,3))
for k in range(1,10):
    u=T_[k]; g_dn=u**1.2; d=dl_[ow_]*(1-g_dn)+dn_[ow_]*g_dn+gn*(.42*(1-u)*(1-.6*ss(3,6.5,gp[:,1]))-.10*u-.10*ss(3,6.5,gp[:,1]))[:,None]+sd_l[ow_]*(am_l[ow_]*4.2*np.cos(4.2*u+pf_l[ow_]))[:,None]*.6+df_; d/=np.linalg.norm(d,axis=1,keepdims=True); c[:,k]=c[:,k-1]+d*(hl_/9)[:,None]
c+=((fc_[ow_]-gp)-((fc_[ow_]-gp)*gn).sum(1,keepdims=True)*gn)[:,None]*(.62*T_**1.3)[None,:,None]
cards(c,fr.uniform(.07,.14,m_),np.where(fr.random(m_)<.7,fr.choice([0,1,1,2,2,3],nl_)[ow_],fr.choice([1,2,4],m_)),7,.25,nmix=.88,lay=.9,flow=np.ones(m_,bool),v0=.25); rounded(ow_,.8); stats['flank locks']=m_; fr=fr_face
# short dense fur right up to the lids, lying away from the eye
lm_=(LG[tr_].min(1)>np.where(np.abs(tc[:,0])<RGc[0]-.35,-.06,.0))&(LG[tr_].max(1)<.75)&(tc[:,1]<-22.3)
lp,ln2=scatter(lm_,2100); nn_=hr_[cKDTree(q[hr_]).query(lp,k=4,workers=-1)[1]]; fw2=(G0[nn_][:,:,-1]-G0[nn_][:,:,0]).mean(1); fw2/=np.maximum(np.linalg.norm(fw2,axis=1,keepdims=True),1e-6); rd=np.stack([(np.abs(lp[:,0])-RGc[0])*np.sign(lp[:,0]),0*lp[:,0],lp[:,2]-RGc[1]],1); rd/=np.maximum(np.linalg.norm(rd,axis=1,keepdims=True),1e-6)
lf=tuft(lp,ln2,.55*rd+.75*fw2,fr.uniform(.22,.42,len(lp)),fr.uniform(.05,.22,len(lp)),.15); cards(lf,.17*fr.uniform(.75,1.25,len(lf)),np.full(len(lf),14),3,.10,nmix=.94,keepface=True,lay=.7); stats['lid fur']=len(lf)
# a second, finer layer over the muzzle and nose bridge, and over the crown between the ears, so no skin shows between hairs
al_=np.nonzero(okh&head)[0]; at_=cKDTree(q[al_])
def under(m,n,L,w,up,wd,dark=14):
    p_,n_=scatter(m,n); j_=al_[at_.query(p_,k=3,workers=-1)[1]]; b_=~blz[j_].any(1)&~(streak(p_)>.40)&~(nosepad.onleather(p_[:,0],p_[:,2],.03)&(p_[:,1]<-24.9)); p_,n_,j_=p_[b_],n_[b_],j_[b_]; f_=(G0[j_][:,:,-1]-G0[j_][:,:,0]).mean(1); f_/=np.maximum(np.linalg.norm(f_,axis=1,keepdims=True),1e-6); g_=tuft(p_,n_,f_,fr.uniform(*L,len(p_)),fr.uniform(*up,len(p_)),.15); cards(g_,wd*fr.uniform(.75,1.25,len(g_)),np.where(brow(p_)[1],0,dark),3,.12,nmix=.94,keepface=True,lay=.7,drape=False); furrow(.9,.6); return len(g_)
fz_=(tc[:,1]<-21.8)&(tc[:,2]<27.2)&(tc[:,2]>20.8)&(np.abs(tc[:,0])<2.6)&(LG[tr_].min(1)>.1); mz_=(tc[:,2]<25.2)&(np.abs(tc[:,0])<1.75); a1_,a2_=ar[fz_&mz_].sum(),ar[fz_&~mz_].sum()      # short on the muzzle, long and sleek on his brow and cheeks
stats['muzzle']=under(fz_&mz_,int(7600*a1_/(a1_+a2_)),(.20,.42),.13,(.05,.25),.13); stats['brow and cheeks']=under(fz_&~mz_,int(6000*a2_/(a1_+a2_)),(.70,1.30),.13,(.04,.18),.13)
fkp,fkn=scatter((np.abs(tc[:,0])<.8)&(tc[:,1]<-24.4)&(tc[:,2]>24.12)&(tc[:,2]<25.3),1500); fkk=fr.random(1500)<np.exp(-((fkp[:,0]-.02)/(.29+.15*np.clip(24.5-fkp[:,2],0,.4)))**2-((fkp[:,2]-24.58)/.22)**2); fkp,fkn=fkp[fkk][:110],fkn[fkk][:110]; nk_=len(fkp); fk_=tuft(fkp,fkn,np.array([[0,0,1.]])+fr.normal(0,.18,(nk_,3)),fr.uniform(.06,.13,nk_),fr.uniform(.05,.3,nk_),.1); cards(fk_,fr.uniform(.008,.015,nk_),np.full(nk_,13),3,.2,nmix=.95,lift=.05,drape=False); stats['bridge flecks']=nk_
# the mark on his forehead: loose cream and grey hairs, short and crossing, that fan up from a dense spot between his eyes, with black showing through (2975, 7943, 7997)
def mark(n,sx,L,wd,tn_,sp,up):
    """the white on his forehead: a narrow, uneven patch of thin upright strands with black fur between them, trailing off toward the top (2975, 7943, 7997)"""
    zc,hw=[25.30,25.55,25.85,26.15,26.55,27.1,27.7],[.04,.13,.19,.19,.14,.11,.08]; m=(tc[:,1]<-19)&(np.abs(tc[:,0]-.05)<1.3)&(tc[:,2]>25.1)&(tc[:,2]<28.5); p,nn=scatter(m,9000); r_=np.random.default_rng(620+n); mid_=.05+.05*np.sin(2.6*(p[:,2]-25.4))+.13*ss(26.2,27.0,p[:,2]); h=np.interp(p[:,2],zc,hw)*sx; w=np.exp(-((p[:,0]-mid_)/h)**2)*np.interp(p[:,2],[25.2,25.6,25.9,26.3,26.8,27.7,28.5],[0,.50,1.,.95,.68,.26,.04] if sx<1.5 else [0,.42,.85,1.,.95,.60,.18])
    k_=np.floor((p[:,0]+3)/.085+.35*np.sin(3.1*p[:,2])).astype(int); sh_,ln_,of_=np.exp(r_.normal(-.12,.50,80)),r_.normal(0,.19,80),r_.uniform(-.03,.03,80); w=w*sh_[k_].clip(.25,1.6); j=bl_.choice(len(p),n,replace=False,p=w/w.sum()); p,nn,k_=p[j],nn[j],k_[j]; to_=(k_+.5)*.085-3-.0297*np.sin(3.1*p[:,2])+of_[k_]      # strands: the hairs of each lean together and share a shade
    g=tuft(p,nn,np.stack([(p[:,0]-.05)*.14+ln_[k_]+.9*(to_-p[:,0])+bl_.normal(0,sp,n)*.75,np.zeros(n),np.ones(n)],1),bl_.uniform(*L,n),bl_.uniform(.10,.34,n),.15,.05); cards(g,bl_.uniform(*wd,n),np.full(n,14 if tn_ is None else 5),4,.25,nmix=.95,keepface=True,lift=up,drape=False,**({} if tn_ is None else dict(tone=np.exp(bl_.uniform(*np.log(tn_),n))*sh_[k_].clip(.4,1.35)))); return n
stats['blaze']=mark(92,.95,(.24,.55),(.010,.015),(.030,.12),.24,.09)+mark(128,1.7,(.30,.70),(.009,.015),(.028,.11),.24,.09)+mark(170,3.3,(.40,.90),(.009,.014),(.045,.14),.26,.08); mark(64,1.1,(.24,.48),(.014,.024),None,.24,.11)      # it fades out over 3 cm, it does not stop at an edge, and single hairs stand apart on both sides
stats['crown']=under((tc[:,1]>-21.5)&(tc[:,1]<-16.3)&(tc[:,2]>28.0)&~tin&~tear,7000,(.40,.95),.055,(.10,.34),.07)
top_e=eopen[tr_].mean(1); stats['behind ears']=under((top_e<.4)&(tc[:,1]>-21.8)&(tc[:,1]<-14.0)&(tc[:,2]>23.0)&(np.abs(tc[:,0])>.8)&~tin&(np.isnan(eh_[tr_]).any(1)|(eh_[tr_].max(1)<.35)),5600,(.55,1.05),.18,(.12,.40),.22,dark=0)      # dark, so that the gaps between the tufts over it stay deep
print('head shifts',hs.round(2),HM.round(2)); print(DBG[-1]); import lipstreak as LS
print('strip path moved onto the skin by at most %.2f cm'%LS.snap(tc[~tin&(tc[:,1]<-20)])); jw_=W[:,six['jaw_JNT']][tr_].mean(1); sm_=(LS.streak(tc)>.30)&(tn[:,1]<.6)&~tin; print('lip strip skin on the lower jaw: %.0f%%, height %s; on the upper lip height %s'%(100*(ar*(jw_>.5))[sm_].sum()/ar[sm_].sum(),np.percentile(tc[sm_&(jw_>.5)][:,2],[5,95]).round(2),np.percentile(tc[sm_&(jw_<=.5)][:,2],[5,95]).round(2) if (sm_&(jw_<=.5)).any() else None)); # the white under his nose: two lobes, the larger on his left, joined below; short fine hairs that run outward and down from the nose
np_,nn2=scatter((LS.spot(tc)>.05)&~tin,2700); sp_=LS.spot(np_); k_=sp_>fr.uniform(.12,1.05,len(np_)); np_,nn2,sp_=np_[k_],nn2[k_],sp_[k_]; n_=len(np_)
nw_=np.stack([(np_[:,0]-.05)*1.05,np.full(n_,-.05),-(23.46-np_[:,2]).clip(.03)],1); nw_/=np.linalg.norm(nw_,axis=1,keepdims=True); br_=(np_[:,0]>.12)&(np_[:,0]<.46)&(sp_>.50)&(fr.random(n_)<.42); ng_=tuft(np_,nn2,nw_+fr.normal(0,.17,nw_.shape),fr.uniform(.16,.36,n_)*(1+.5*(sp_<.35)),fr.uniform(.05,.30,n_),.14)
cards(ng_[br_],fr.uniform(.009,.016,int(br_.sum())),np.full(int(br_.sum()),13),3,.25,nmix=.95,keepface=True,lift=.03,drape=False); cards(ng_[~br_],fr.uniform(.009,.016,int((~br_).sum())),np.full(int((~br_).sum()),5),3,.25,nmix=.95,keepface=True,lift=.03,drape=False,tone=LS.spottone(np_[~br_],fr.normal(0,.05,int((~br_).sum())))); stats['nose spot']=n_
# long fine grey hairs that fan out of the spot over his muzzle, down and to both sides
gp_,gn_=scatter((LS.spot(tc)<.45)&(np.abs(tc[:,0]-.05)<.95)&(tc[:,1]<-23.6)&(tc[:,2]>22.55)&(tc[:,2]<23.45)&~tin,900); k_=fr.random(900)<.24*np.exp(-(((gp_[:,0]-.05)/.62)**2+((gp_[:,2]-23.0)/.36)**2)); gp_,gn_=gp_[k_],gn_[k_]; n_=len(gp_); gw_=np.stack([(gp_[:,0]-.05)*1.3,np.full(n_,.05),-(23.42-gp_[:,2]).clip(.12)],1); gw_/=np.linalg.norm(gw_,axis=1,keepdims=True)
cards(tuft(gp_,gn_,gw_+fr.normal(0,.13,gw_.shape),fr.uniform(.40,.95,n_),fr.uniform(.12,.35,n_),.22),fr.uniform(.008,.013,n_),np.full(n_,5),5,.2,nmix=.95,keepface=True,lift=.04,drape=False,tone=np.exp(fr.uniform(np.log(.028),np.log(.13),n_))); stats['muzzle greys']=n_
# silver curls under his jaw, where the black of his chin meets the bib (7997, 7943)
cu_,cn2=scatter((np.abs(tc[:,0]+.3)<2.3)&(tc[:,1]>-23.2)&(tc[:,1]<-19.5)&(tc[:,2]>20.2)&(tc[:,2]<21.7)&(tn[:,2]<.1)&~tin,34); n_=len(cu_); cg_=tuft(cu_,cn2,np.stack([fr.normal(0,.5,n_),np.full(n_,-.55),np.full(n_,-.75)],1),fr.uniform(.9,2.1,n_),fr.uniform(.10,.45,n_),.25); t_=np.linspace(0,1,10)[None]; ph_=fr.uniform(0,6.28,n_)[:,None]; a_c=fr.uniform(.08,.26,n_)[:,None]; w_c=fr.uniform(4,8,n_)[:,None]
cg_[...,0]+=a_c*t_*np.sin(w_c*t_+ph_); cg_[...,2]+=.7*a_c*t_*np.cos(w_c*t_+ph_)-.25*t_**2; cards(cg_,fr.uniform(.011,.019,n_),np.full(n_,5),9,.2,nmix=.95,lift=.05,drape=False,tone=np.exp(fr.uniform(np.log(.026),np.log(.10),n_))*np.where(cu_[:,0]<-.3,.45,1.)); lit([.50,.10,.25],.6); stats['jaw curls']=n_
fr_main=fr; fr=np.random.default_rng(905)      # his chin and throat have numbers of their own
lp3,ln3=scatter(sm_|((LS.streak(tc)>.06)&(tn[:,1]<.6)&~tin),2600); lp3k=LS.streak(lp3)>fr.uniform(.07,.62,len(lp3)); lp3,ln3=lp3[lp3k],ln3[lp3k]; ls3=LS.streak(lp3)
ls_=tuft(lp3,ln3,LS.flow(lp3)+[.35,0,0]*(lp3[:,1:2]<-22.85)+fr.normal(0,.20,(len(lp3),3)),fr.uniform(.20,.50,len(lp3)),fr.uniform(.05,.20,len(lp3)),.12)
jv_=np.nonzero(W[:,six['jaw_JNT']]>.85)[0]; print('jaw vertices',len(jv_)); fj_=lp3[:,1]<-22.85      # its front piece rides on the lower jaw, so it stays whole when his mouth opens; the rest lies on the skin below
fw_=-ln3[:,1]; dn_=.20+.80*np.maximum(ss(.62,.30,fw_),~fj_); print('lip strip facing forward',np.percentile(fw_[fj_],[10,50,90]).round(2),'white at full strength %.0f%%'%(100*(dn_>.85).mean())); co_=ls3+fr.normal(0,.14,len(ls3))>.66      # white in the middle; toward its edge cream, then tan and brown (7943, 8722, 2975)
for k_ in (fj_,~fj_):
    rd3=jv_[cKDTree(D['co'][jv_]).query(lp3)[1]] if k_ is fj_ else None
    dk_=fr.random(len(co_))<.30*(1-ss(.45,.95,dn_))+.06      # dark hairs run through its front end, so from the front it is only a soft wisp; from the side and below it is white (1171)
    for c_,m_ in ((13,k_&co_&~dk_&(fr.random(len(co_))<.12*(dn_>.85))),(5,k_&co_&~dk_),(15,k_&~co_&~dk_),(4,k_&dk_)):
        n_=int(m_.sum())
        if not n_: continue
        tn3=None if c_ in (13,4) else np.exp(fr.uniform(np.log(.05),np.log(.27),n_))*dn_[m_] if c_==5 else (.15*dn_[m_]*(ls3[m_]/.62).clip(.05,1)**1.8*np.exp(fr.normal(0,.40,n_))).clip(.0085,.18); cards(ls_[m_],fr.uniform(.011,.021,n_),np.full(n_,c_),3,.15,nmix=.93,lay=.7,lift=.10,drape=False,ride=None if rd3 is None else rd3[m_],tone=tn3); CN[-1]=CN[-1]+fr.normal(0,.28,(n_,1,3)).repeat(CN[-1].reshape(n_,-1,3).shape[1],1).reshape(CN[-1].shape); lit([.38,.15,.09],.75)      # each hair catches the light its own way, or they merge into one flat white shape
stats['lip strip']=len(ls_);
# his chin: a warmer and slightly lighter black than his cheeks, about 1.4 times as bright from game distance: a soft fringe that hides its lower edge, and fine pale hairs that curl every way (7997, 7943)
def chinfur(n,L,up,amp,flow,loose):
    p,nm=scatter((tc[:,1]<-22.6)&(tc[:,2]<22.0)&(tc[:,2]>20.6)&(np.abs(tc[:,0])<1.9)&~tin&(tn[:,1]<.35),n); fl=np.stack([flow*p[:,0],np.full(n,-.12),np.full(n,-.95)],1)+fr.normal(0,loose,(n,3)); g=tuft(p,nm,fl,fr.uniform(*L,n),fr.uniform(*up,n),.30)
    t=np.linspace(0,1,10)[None]; sd=np.cross(fl,nm); sd/=np.maximum(np.linalg.norm(sd,axis=1,keepdims=True),1e-6); w=fr.uniform(*amp,n)[:,None]*t*np.sin(fr.uniform(3,7.5,n)[:,None]*t+fr.uniform(0,6.28,n)[:,None]); g=g+w[...,None]*sd[:,None]; g[...,2]-=.12*t**2
    ok=LS.streak(g.reshape(-1,3)).reshape(n,10).max(1)<.05; return g[ok],jv_[cKDTree(D['co'][jv_]).query(p[ok])[1]]      # none may cross the white strip
gh_,rd_=chinfur(2600,(.24,.66),(.16,.45),(.05,.17),.30,.32); s_=ss(.85,1.55,np.abs(gh_[:,0,0]))>fr.random(len(gh_)); w_=fr.random(len(gh_))
for c_,m_,t_ in ((6,~s_&(w_<.09),(.012,.022)),(4,~s_&(w_>=.09)&(w_<.55),None),(14,s_|(w_>=.55),None)): n_=int(m_.sum()); cards(gh_[m_],fr.uniform(.020,.036,n_),np.full(n_,c_),4,.5,nmix=.85,drape=False,ride=rd_[m_],tone=None if t_ is None else np.exp(fr.uniform(*np.log(t_),n_)))
stats['chin fringe']=len(gh_)
gh_,rd_=chinfur(420,(.50,1.35),(.25,.80),(0,.001),.45,.34); n_=len(gh_); t_=np.linspace(0,1,10)[None]; l_=np.linalg.norm(gh_[:,-1]-gh_[:,0],axis=1)[:,None]; sd_=np.where(fr.random(n_)<.72,np.sign(gh_[:,0,0]+fr.normal(0,.5,n_)),fr.choice([-1,1],n_))[:,None]; gh_[...,0]+=sd_*l_*fr.uniform(.22,.85,n_)[:,None]*t_**2; gh_[...,1]-=.10*l_*np.sin(np.pi*t_); gh_[...,2]+=l_*fr.uniform(.05,.45,n_)[:,None]*t_**2      # each one a single even bend, mostly outward
ok_=LS.streak(gh_.reshape(-1,3)).reshape(n_,10).max(1)<.05; gh_,rd_=gh_[ok_],rd_[ok_]; w_=fr.random(len(gh_))
for c_,m_,t_ in ((4,w_<.86,(.0070,.0110)),(5,w_>=.86,(.028,.075))): n_=int(m_.sum()); cards(gh_[m_],fr.uniform(.009,.0135,n_),np.full(n_,c_),9,.3,nmix=.9,drape=False,ride=rd_[m_],tone=np.exp(fr.uniform(*np.log(t_),n_)),taper=([0,.3,1],[.8,1,.45]))
stats['chin arcs']=len(gh_)
# from the lower edge of his chin hangs a tangle of fine silver hairs, each one a round curl that starts downward and turns to one side (7997)
p_,nm_=scatter((np.abs(tc[:,0]+.10)<1.8)&(tc[:,1]<-22.8)&(tc[:,2]>20.6)&(tc[:,2]<21.7)&(tn[:,2]<.35)&~tin,95); n_=len(p_); t_=np.linspace(0,1,10); L_=fr.uniform(.75,1.75,n_); th0_=fr.normal(0,.55,n_)+.18*p_[:,0]; k_=np.where(fr.random(n_)<.5,-1,1)*fr.uniform(.7,2.3,n_); tm_=(t_[1:]+t_[:-1])/2; a_=th0_[:,None]+k_[:,None]*tm_[None]; ds_=(L_/9)[:,None]
st_=np.stack([np.sin(a_)*ds_,-np.interp(tm_,[0,.5,1],[.75,.45,.10])[None]*ds_,-np.cos(a_)*ds_],2); g_=p_[:,None]+np.concatenate([np.zeros((n_,1,3)),np.cumsum(st_,1)],1); k2=LS.streak(g_.reshape(-1,3)).reshape(n_,10).max(1)<.05; g_,p_=g_[k2],p_[k2]; n_=len(g_)
w_,tn3=fr.uniform(.0095,.0145,n_),np.exp(fr.uniform(np.log(.035),np.log(.14),n_)); cards(g_[::2],w_[::2],np.full(len(g_[::2]),5),9,.25,nmix=.92,lift=.05,drape=False,ride=cKDTree(hv).query(p_[::2])[1],tone=tn3[::2],taper=([0,.3,1],[.8,1,.45])); lit([.50,.10,.25],.6); stats['silver curls']=len(g_[::2])
# most of the tangle is small groups of two to six hairs that share one curve: down from the edge of his chin, then into a hook; more of them on his right. a third of the groups are silver, thin, dim and close to his throat to vanish from a distance and from the side, where his chin is black (7997, 3894, 8722)
def tangle(n,xs,L,wd,tones,cells,seed,out=1.):
    keep=[(x,x.bit_generator.state) for x in (rg,crg,urg,fr)]; r=np.random.default_rng(seed); c,nc=evenly((np.abs(tc[:,0]-xs[0])<xs[1])&(tc[:,1]<-22.4)&(tc[:,2]>20.5)&(tc[:,2]<21.6)&(tn[:,2]<.35)&~tin,n); m=len(c); o=np.repeat(np.arange(m),r.integers(2,7,m)); h=len(o); t=np.linspace(0,1,10); tm=(t[1:]+t[:-1])/2
    sg=np.where(r.random(m)<.62,-1.,1.); a=(r.normal(0,.40,m)+.15*c[:,0]-.20*sg)[o][:,None]+r.normal(0,.10,h)[:,None]+(sg*r.uniform(.2,.9,m))[o][:,None]*tm[None]+((sg*r.uniform(.6,2.4,m))[o]*np.exp(r.normal(0,.22,h)))[:,None]*tm[None]**r.uniform(1.6,3.2,m)[o][:,None]
    l=(r.uniform(*L,m)[o]*r.uniform(.70,1.12,h)/9)[:,None]; f=(out*r.uniform(.55,.95,m)[o])[:,None]*np.interp(tm,[0,.45,1],[1,.45,.05])[None]; st=np.stack([np.sin(a)*l,-f*l,-np.cos(a)*l],2); p=c[o]+r.normal(0,.055,(h,3))*[1,.4,1]; g=p[:,None]+np.concatenate([np.zeros((h,1,3)),np.cumsum(st,1)],1)
    ok=LS.streak(g.reshape(-1,3)).reshape(h,10).max(1)<.05; g,o,p=g[ok],o[ok],p[ok]; h=len(g); tm_=np.exp(r.uniform(*np.log(tones),m))[o]*np.exp(r.normal(0,.25,h)); cards(g,r.uniform(*wd,h),r.choice(cells,m)[o],9,.25,nmix=.92,lift=.05,drape=False,ride=cKDTree(hv).query(p)[1],tone=tm_.clip(.012,.10) if cells==[5] else None,taper=([0,.3,1],[.8,1,.45])); lit([.50,.10,.25],.6); [setattr(x.bit_generator,'state',y) for x,y in keep]; return h
stats['chin tangle']=tangle(24,(-.55,1.75),(1.0,2.0),(.010,.015),(.018,.055),[5],1504,.45); stats['dark tangle']=tangle(46,(-.25,1.95),(1.0,2.2),(.012,.020),(.1,.2),[14,4,4],1505); print('chin tangle',stats['chin tangle'],stats['dark tangle'])
# under his chin: soft dark fluff that hides the skin and frays over the top of his bib; on his left the white comes right up to the chin (7997)
th_=(np.abs(tc[:,0])<3.0)&(tc[:,1]<-16.8)&(tc[:,2]>18.6)&(tc[:,2]<20.95)&~tin&(tn[:,1]<.35)&(W[tr_][:,:,six['jaw_JNT']].mean(1)<.85); print('throat skin',int(th_.sum()),'triangles',ar[th_].sum().round(1),'cm2')
tp_,tn_=evenly(th_,2600); x_=tp_[:,0]+fr.normal(0,.22,len(tp_)); z_=tp_[:,2]+fr.normal(0,.16,len(tp_)); n_=len(tp_); lt_=(OFb.bib(np.stack([x_,tp_[:,1],z_],1))>.5)&(z_<20.35+fr.normal(0,.16,n_)); hd_=[six[k] for k in ('head','face_Head_JNT','jaw_JNT')]; hw_=W[cKDTree(hv).query(tp_)[1]][:,hd_].sum(1); lt_&=hw_+fr.normal(0,.05,n_)<np.where((x_>-.35)&(x_<1.6),.93,.62); print('throat roots',n_,'white',int(lt_.sum()),'weight of his head there',np.percentile(hw_,[5,50,95]).round(2))
fl_=np.stack([.16*tp_[:,0],np.where(lt_,-.35,-.58),np.full(n_,-1.)],1)+fr.normal(0,1,(n_,3))*[.12,.20,.20]; tn2_=tn_*[.35,1,1]; tn2_/=np.maximum(np.linalg.norm(tn2_,axis=1,keepdims=True),1e-6); g_=tuft(tp_,tn2_,fl_,np.where(lt_,fr.uniform(.9,2.2,n_),np.exp(fr.normal(-.08,.40,n_)).clip(.4,1.9)),fr.uniform(.18,.60,n_),.32); t_=np.linspace(0,1,10)[None]; g_[...,0]+=(np.sign(tp_[:,0]-.1)*fr.uniform(-.25,.45,n_))[:,None]*t_**2+np.where(lt_,1,1.35)[:,None]*fr.uniform(.03,.15,n_)[:,None]*t_*np.sin(fr.uniform(4,8.5,n_)[:,None]*t_+fr.uniform(0,6.28,n_)[:,None]); g_[...,2]-=.45*t_**1.6; g_[...,1]+=np.where(lt_,0,fr.uniform(.05,.35,n_))[:,None]*t_**2; g_[...,0]=g_[:,:1,0]+(g_[...,0]-g_[:,:1,0]).clip(-.55,.55)
ok_=(LS.streak(g_.reshape(-1,3)).reshape(n_,10).max(1)<.05)&(g_[:,0,2]-g_[:,-1,2]>.9*np.abs(g_[:,-1,0]-g_[:,0,0])); rd_=cKDTree(hv).query(tp_)[1]      # and none lies sideways
def bibride(p): h_,j_=NKT.query(p.reshape(-1,3)); return NK[j_].reshape(p.shape[:2])      # the white fur follows his neck and chest, never his jaw, so it stays on his bib when he turns his head
NK=np.nonzero((W[:len(hv)][:,hd_].sum(1)<.62)&(hv[:,1]<-9)&(hv[:,2]>9))[0]; NKT=cKDTree(hv[NK])
for w_,c_,wd_ in ((False,[4,4,14,14,7],(.036,.070)),(True,[8,9,9,10,11],(.040,.080))): k_=np.nonzero(ok_&(lt_==w_))[0]; cards(g_[k_],fr.uniform(*wd_,len(k_)),fr.choice(c_,len(k_)),6,.35,nmix=.88,drape=False,ride=bibride if w_ else rd_[k_]); lit([.80,.08,.30],.35); stats['throat white' if w_ else 'throat dark']=len(k_)
k_=fr.choice(np.nonzero(ok_&((tp_[:,0]>.2)|(tp_[:,2]<19.6)))[0],190,replace=False); cards(g_[k_]+fr.normal(0,.06,(190,1,3)),fr.uniform(.018,.028,190),np.full(190,5),7,.35,nmix=.88,drape=False,ride=rd_[k_],tone=np.exp(fr.uniform(np.log(.026),np.log(.16),190))); lit([.80,.08,.30],.35); stats['throat mixed']=190
# long dark wisps from both sides of his throat fall over the top of his bib, so the white comes to a point under his chin (2975, 8722, 7943)
e_=np.nonzero(~lt_&(tp_[:,2]<20.6)&(cKDTree(tp_[lt_]).query(tp_)[0]<1.3))[0]; c_=fr.choice(e_,46,replace=False); j_=cKDTree(tp_[e_]).query(tp_[c_],k=8)[1]; k_=e_[j_.ravel()]; o_=np.repeat(np.arange(46),8); n_=len(k_); t_=np.linspace(0,1,10)[None]
s_=np.sign(tp_[c_,0]-.2)[o_]; L_=fr.uniform(1.5,3.3,46)[o_]*fr.uniform(.65,1.15,n_); g_=tuft(tp_[k_],tn2_[k_],np.stack([-.16*s_+fr.normal(0,.16,46)[o_],np.full(n_,-.45),np.full(n_,-1.)],1)+fr.normal(0,.05,(n_,3)),L_,fr.uniform(.40,.75,n_),.30,.08)
g_[...,0]+=(fr.uniform(.08,.26,46)[o_]*fr.uniform(.7,1.3,n_))[:,None]*t_*np.sin(fr.uniform(3.5,6.5,46)[o_][:,None]*t_+(fr.uniform(0,6.28,46)[o_]+fr.normal(0,.35,n_))[:,None]); g_[...,1]-=.35*t_; g_[...,2]-=.40*t_**1.6; k2=LS.streak(g_.reshape(-1,3)).reshape(n_,10).max(1)<.05; g_=g_[k2]; n_=len(g_)
cards(g_,fr.uniform(.022,.040,n_),fr.choice([14,14,4,4,7],n_),8,.35,nmix=.88,drape=False,ride=bibride,taper=([0,.3,1],[.8,1,.35])); lit([.80,.08,.30],.35); stats['throat wisps']=n_; print('throat wisps',n_)
# over his back, sides and haunches lie short tufts, 2 to 4 cm long, one over the other like shingles, each drawn to a point that lifts a little; along his back and rump some stand out of the outline. hq_: his haunches are the most tufted (5696, 4951)
fr=np.random.default_rng(1201); tb_=(tc[:,1]>-7.5)&(tc[:,1]<16.8)&(tc[:,2]>np.interp(tc[:,1],[-2,3,8,12],[13.5,15.5,14.5,12.5]))&(tc[:,2]<26.5)&~tin&(tn[:,2]>-.45)&~harn[tr_].any(1); c_,n0_=evenly(tb_,620); m_=len(c_); PER=13; o_=np.repeat(np.arange(m_),PER); n_=len(o_); t_=np.linspace(0,1,10)[None]
hq_=ss(2,5,c_[:,1])*ss(23,20,c_[:,2]); d_=lay(c_,fr.normal(0,13,m_)*(1+.5*hq_)); d_-=(d_*n0_).sum(1,keepdims=True)*n0_; d_/=np.maximum(np.linalg.norm(d_,axis=1,keepdims=True),1e-6); s_=np.cross(d_,n0_); os_=fr.normal(0,.30,n_); p_=c_[o_]+s_[o_]*os_[:,None]+d_[o_]*fr.normal(0,.45,n_)[:,None]
bh_=np.nonzero(~tail[i]&~bibz[i])[0]; bg_=gB[bh_][:,2:]; bz_h,bn_=above(bg_); ft_=(bg_-bz_h[...,None]*bn_).reshape(-1,3); top_h=np.percentile(bz_h.reshape(-1)[cKDTree(ft_).query(c_,k=60,workers=-1)[1]],70,axis=1).clip(.25,1.5)      # how deep his coat is there: a tuft starts at the skin and comes to lie on top
L_=np.exp(fr.normal(np.log(2.7),.22,m_)).clip(1.7,4.)[o_]*fr.uniform(.62,1.10,n_); up_=(n0_[:,2]>.35)|(c_[:,1]>12.5); fl_=np.where(up_&(fr.random(m_)<.22),fr.uniform(.30,.62,m_),fr.uniform(.02,.20,m_))+.10*hq_; wl_=fr.uniform(2.4,4.,m_)[o_]; wa_=fr.uniform(.05,.20,m_)[o_]; ph_=(fr.uniform(0,6.28,m_)[o_]+fr.normal(0,.3,n_))
sd_=-(fr.uniform(.45,.88,n_)+.12*hq_[o_])[:,None]*os_[:,None]*t_**.9+wa_[:,None]*(np.sin(6.283*L_[:,None]*t_/wl_[:,None]+ph_[:,None])-np.sin(ph_)[:,None])*t_**.7; hg_=(top_h[o_]*fr.uniform(.72,1.04,n_)*(1+.14*hq_[o_]))[:,None]*ss(0,.42,t_)+fl_[o_][:,None]*t_**2; g_=p_[:,None]+d_[o_][:,None]*(L_[:,None]*t_)[...,None]+s_[o_][:,None]*sd_[...,None]
for _ in range(3): hh_,nn_=above(g_); g_=g_+(hg_-hh_)[...,None]*nn_
cards(g_,fr.uniform(.050,.105,n_)*(1+.45*hq_[o_]),fr.choice([1,2,2,3,3],m_)[o_],6,.60,nmix=.82,flow=np.ones(n_,bool),skip_tail=True,taper=([0,.35,1],[.75,1,.40])); stats['tufts']=n_; print('tufts',m_,'depth of his coat',np.percentile(top_h,[10,50,90]).round(2)); fr=fr_main
# and along his spine, rump and haunches lie longer pointed tufts, a third of them lifted up to a centimetre, leaning this way and that (8319). they keep the direction they grow in, so when he sits and his back bends they come out of its outline instead of following it (5696, 4951)
keep=[(x,x.bit_generator.state) for x in (rg,crg,urg,fr)]; fr=np.random.default_rng(1601); tb_=(tc[:,1]>-3)&(tc[:,1]<16.8)&(tc[:,2]>15.5)&~tin&((tn[:,2]>.30)|(tc[:,1]>12.)|((tn[:,2]>-.1)&(tc[:,1]>6)))&~harn[tr_].any(1); c_,n0_=evenly(tb_,150); m_=len(c_); PER=20; o_=np.repeat(np.arange(m_),PER); n_=len(o_); t_=np.linspace(0,1,10)[None]
d_=lay(c_,fr.normal(0,30,m_)); d_-=(d_*n0_).sum(1,keepdims=True)*n0_; d_/=np.maximum(np.linalg.norm(d_,axis=1,keepdims=True),1e-6); s_=np.cross(d_,n0_); os_=fr.normal(0,.42,n_); p_=c_[o_]+s_[o_]*os_[:,None]+d_[o_]*fr.normal(0,.50,n_)[:,None]; top_h=np.percentile(bz_h.reshape(-1)[cKDTree(ft_).query(c_,k=60,workers=-1)[1]],70,axis=1).clip(.25,1.5)
L_=np.exp(fr.normal(np.log(3.3),.20,m_)).clip(2.3,4.6)[o_]*fr.uniform(.60,1.08,n_); fl_=(np.where(fr.random(m_)<.34,fr.uniform(.50,1.15,m_),fr.uniform(.08,.35,m_))*ss(-3.5,3,c_[:,1]))[o_]*fr.uniform(.85,1.08,n_); wl_=fr.uniform(3.,5.,m_)[o_]; wa_=fr.uniform(.05,.18,m_)[o_]; ph_=fr.uniform(0,6.28,m_)[o_]+fr.normal(0,.3,n_)
sd_=-fr.uniform(.82,1.02,n_)[:,None]*os_[:,None]*t_**.8+wa_[:,None]*(np.sin(6.283*L_[:,None]*t_/wl_[:,None]+ph_[:,None])-np.sin(ph_)[:,None])*t_**.7; hg_=(top_h[o_]*fr.uniform(.70,1.0,n_))[:,None]*ss(0,.42,t_)+fl_[:,None]*t_**1.7; g_=p_[:,None]+d_[o_][:,None]*(L_[:,None]*t_)[...,None]+s_[o_][:,None]*sd_[...,None]
for _ in range(3): hh_,nn_=above(g_); g_=g_+(hg_-hh_)[...,None]*nn_
cards(g_,fr.uniform(.035,.075,n_),fr.choice([1,2,2,4,14],m_)[o_],7,.55,nmix=.85,flow=np.zeros(n_,bool),skip_tail=True,taper=([0,.35,1],[.75,1,.30])); stats['standing tufts']=n_; print('standing tufts',m_); fr=fr_main
for x_,st_ in keep: x_.bit_generator.state=st_
print('lip strip roots',lp3.mean(0).round(2),lp3.min(0).round(2),lp3.max(0).round(2))
on_=HW._nr(HW.eT)*1.; on_=on_*(1 if on_[1]<0 else -1); fo=(tn*(on_[None]*np.stack([np.where(tc[:,0]>0,1,-1),np.ones(len(tc)),np.ones(len(tc))],1))).sum(1); # his ruff starts right behind the ears and stands well off the neck, then falls back over the shoulders
rm_=(tc[:,1]>-19.3)&(tc[:,1]<-8.5)&(tc[:,2]>19.5)&~tin&~tear&~((np.abs(tc[:,0])<2.8)&(tc[:,1]<-12)&(tc[:,2]<22.5))
rp,rn=scatter(rm_,4600); x_,y_,z_=rp.T; ax2=np.abs(x_); top=ss(1.0,3.5,z_-24+0*z_); bk=np.stack([.35*np.sign(x_)*ss(.3,2.5,ax2),np.full(len(rp),1.0),-.55*(1-.75*top)],1)
Lr=fr.uniform(1.6,3.6,len(rp))*ss(-20.2,-18.2,y_)*(1-.35*ss(-12,-8.5,y_)); Lr=np.maximum(Lr,.7)*(1-.12*top); rt=tuft(rp,rn,bk,Lr,fr.uniform(.45,.85,len(rp))*(1-.45*top),.30); rt[...,2]-=(.10+.10*(1-top))[:,None]*Lr[:,None]*np.linspace(0,1,10)[None]**2
rk=hr2_=np.nonzero(okh&~head&~leg&~tail)[0]; wh_r=white[rk[cKDTree(q[rk]).query(rp)[1]]]; rt,to_,tw_=tufted(rt[~wh_r]); cards(rt,.21*fr.uniform(.6,1.4,len(rt)),tufted.cell(fr.choice([0,0,1,1,2,3,4,4,7],len(rt))),5,.35,lay=.99,flow=np.ones(len(rt),bool),skip_tail=True); rounded(to_[cards.kept],(.85*tw_)[cards.kept][:,None,None]); stats['ruff']=len(rt)
# his cheeks, neck and nape hang in pointed tufts too, short behind the eyes and 3 to 4 cm long in the ruff, with deep black between them; without them the side of his head is one smooth grey surface when light falls on it (3894, 6536)
fr=np.random.default_rng(1301); tb_=(tc[:,1]>-21.6)&(tc[:,1]<-7.2)&(tc[:,2]>15)&(tc[:,2]<27.8)&(np.abs(tc[:,0])>np.interp(tc[:,1],[-21.6,-19,-16.5],[2.9,2.4,0]))&~((np.abs(tc[:,0])<4.2)&(tc[:,1]<-10.5)&(tc[:,2]<23))&(tn[:,1]>-.35)&~tin&~tear&~harn[tr_].any(1); c_,n0_=evenly(tb_,300); k_=~white[rk[cKDTree(q[rk]).query(c_)[1]]]&~((c_[:,1]<-14.5)&(c_[:,2]>24)&(np.abs(c_[:,0])>2)); c_,n0_=c_[k_],n0_[k_]; m_=len(c_); PER=15; o_=np.repeat(np.arange(m_),PER); n_=len(o_); t_=np.linspace(0,1,10)[None]
rf_=ss(-20.5,-15.5,c_[:,1]); sx_=np.sign(c_[:,0])*ss(.3,2.5,np.abs(c_[:,0])); an_=np.radians(np.interp(c_[:,2],[16,20,24,27.5],[72,62,42,14])*(.35+.65*np.abs(sx_))+fr.normal(0,14,m_)); d_=np.stack([.18*sx_+fr.normal(0,.16,m_),np.cos(an_),-np.sin(an_)],1); d_-=(d_*n0_).sum(1,keepdims=True)*n0_; d_/=np.maximum(np.linalg.norm(d_,axis=1,keepdims=True),1e-6); s_=np.cross(d_,n0_)
os_=fr.normal(0,.20+.14*rf_[o_],n_); p_=c_[o_]+s_[o_]*os_[:,None]+d_[o_]*(fr.normal(0,.22+.25*rf_[o_],n_))[:,None]; ck2_=np.nonzero(okh&head&~white&(q[:,1]>-22.5))[0]; bg_=np.concatenate([rt[:,2:],G0[ck2_][:,2:]]); bz_h,bn_=above(bg_); ft_=(bg_-bz_h[...,None]*bn_).reshape(-1,3); top_h=np.percentile(bz_h.reshape(-1)[cKDTree(ft_).query(c_,k=60,workers=-1)[1]],60,axis=1).clip(.20,1.9)
L_=((1.15+2.05*rf_)*np.exp(fr.normal(0,.20,m_)))[o_]*fr.uniform(.62,1.10,n_); fl_=np.where((c_[:,1]>-15)&(fr.random(m_)<.25),fr.uniform(.20,.42,m_),fr.uniform(-.05,.12,m_))*rf_; wl_=fr.uniform(2.2,3.8,m_)[o_]; wa_=(fr.uniform(.06,.22,m_)*(.4+.6*rf_))[o_]; ph_=fr.uniform(0,6.28,m_)[o_]+fr.normal(0,.3,n_)
sd_=-fr.uniform(.60,.95,n_)[:,None]*os_[:,None]*t_**.9+wa_[:,None]*(np.sin(6.283*L_[:,None]*t_/wl_[:,None]+ph_[:,None])-np.sin(ph_)[:,None])*t_**.7; hg_=(top_h[o_]*fr.uniform(.72,1.08,n_))[:,None]*ss(0,.42,t_)+fl_[o_][:,None]*t_**2; g_=p_[:,None]+d_[o_][:,None]*(L_[:,None]*t_)[...,None]+s_[o_][:,None]*sd_[...,None]
for _ in range(3): hh_,nn_=above(g_); g_=g_+(hg_-hh_)[...,None]*nn_
cards(g_,fr.uniform(.045,.095,n_)*(.75+.35*rf_[o_]),fr.choice([0,1,1,2,14],m_)[o_],6,.40,nmix=.82,lay=.99,flow=np.ones(n_,bool),skip_tail=True,drape=False,taper=([0,.35,1],[.75,1,.40])); rounded(o_,.8); stats['ruff tufts']=n_; print('ruff tufts',m_,'depth of his ruff',np.percentile(top_h,[10,50,90]).round(2)); fr=fr_main
ep,en=scatter(tear&~tin&(top_e<.35)&(fo<.25),9400); ax_=HW.eT[0]-(HW.eT[1]+HW.eT[2])/2; ax_=ax_/np.linalg.norm(ax_); sd_=np.where(ep[:,0]>0,1,-1); ea=np.stack([ax_[0]*sd_,np.full(len(ep),ax_[1]),np.full(len(ep),ax_[2])],1); eh2=HW.earh(ep)[0]; et=tuft(ep,en,ea+fr.normal(0,.15,ea.shape),fr.uniform(.16,.30,len(ep)),fr.uniform(.02,.14,len(ep)),.1)
cards(et,.046*fr.uniform(.7,1.3,len(et)),fr.choice([7,14,14],len(et)),3,.5,nmix=.95); stats['ear velvet']=len(et)
# short dark velvet on the skin inside his ears, thickest at the tip and along the outer edge (2975)
vi_=tear&~tin&(top_e>.4); tp_,tn_=scatter(vi_,5200); sd_=np.where(tp_[:,0]>0,1,-1); td_=np.stack([ax_[0]*sd_,np.full(len(tp_),ax_[1]),np.full(len(tp_),ax_[2])],1); g_=tuft(tp_,tn_,td_+fr.normal(0,.30,td_.shape),fr.uniform(.12,.30,len(tp_)),fr.uniform(.04,.22,len(tp_)),.12); cards(g_,fr.uniform(.020,.032,len(tp_)),np.full(len(tp_),15),3,.5,nmix=.95,drape=False,ride=earride,tone=np.exp(fr.uniform(np.log(.0045),np.log(.014),len(tp_))),face=earface(g_)); stats['velvet inside his ears']=len(tp_)
# fine hairs fan out from the skin of each ear tip (2975) and draw together to a point at the very top (7943)
tp_,tn_=scatter(tear&~tin&(eh_[tr_].min(1)>.80),230); n_=len(tp_); sd_=np.where(tp_[:,0]>0,1,-1); mr_=np.stack([sd_,0*sd_+1,0*sd_+1],1); m_=HW.eT[0]-.95*ax_; ou_=tp_*mr_-m_; ou_-=(ou_@earface(np.ones((1,1,3)))[0])[:,None]*earface(np.ones((1,1,3)))[0]; ou_/=np.linalg.norm(ou_,axis=1,keepdims=True)
to_=ou_+ax_*.55+fr.normal(0,.10,(n_,3)); to_/=np.linalg.norm(to_,axis=1,keepdims=True); L_=fr.uniform(.18,.52,n_)*np.interp((ou_@ax_),[.2,.95],[.55,1.15]); tw_=np.linspace(0,1,10)[None,:,None]
g_=((tp_-.03*tn_)*mr_)[:,None]+(to_*L_[:,None])[:,None]*tw_+(ax_*.10*L_[:,None])[:,None]*tw_**2; g_=g_*mr_[:,None]
cards(g_,fr.uniform(.012,.021,n_),np.full(n_,15),4,.5,nmix=.9,drape=False,ride=earride,tone=fr.uniform(.0045,.012,n_),face=earface(g_),taper=([0,.6,1],[1,.8,.3])); stats['ear tip hairs']=len(tp_); print('ear skin triangles outside',int((tear&~tin).sum()),'inside',int((tear&tin).sum()))
CV,CF,CU,CN=map(np.concatenate,(CV,CF,CU,CN)); print('cards',stats,'tris',len(CF))
import os
print('cards per kind of lock',dict(enumerate(USED.tolist())))
