"""His lower jaw from the side. Five side views (two photos, three moments of a video), each with its camera solved on brow, nose and eye, agree: from the lip his outline runs
back to the throat in one smooth line, the chin is small and its edge higher than mouth.py leaves it. Seen from the front (8722, 2975, 7997, 7943) it is a round, upright dome 1.2 to 1.6 cm tall below his lip,
so it stays as far forward as mouth.py has it, about 0.8 cm behind the lip (6536): 0.3 cm further back it leaned away, lay in the shadow of the lip and looked thin, with a strong overbite.
Works on the finished head with the mouth shut (cm: forward, left, up from the head's origin), on skin, teeth and hairs alike, so everything stays together"""
import numpy as np; from scipy.spatial import cKDTree; from lipstreak import streak
UP,BACK=.48,.0; SLIM=.34; CORNER=.34; MOUTH=.42      # CORNER: how far the hair of his lip hangs over the corners of his mouth, so that no crease shows there, cm; SLIM: how much narrower his chin is on either side than mouth.py leaves it, cm; MOUTH: how dark the line of his mouth is. Measured on one centimetre grid in 2975, 7943, 7997, 8722 and 3984: the line is .4 to .6 cm long on either side of the middle and fades, and his chin is a round knob about 1 cm to each side; both were twice as wide, so he seemed to frown
LIFT=.21; KEEP=.88      # KEEP: how much of his chin is warm brown black; it is 1.5 to 1.9 times as red against blue as his cheeks in all four photos (2975, 8722, 7943, 7997); LIFT: how much higher his mouth sits than mouth.py puts it, in the middle; measured in 8722, 2975, 7997 and 7943 (.28, .12, .32, .14), the edge of his chin was right in all four
_s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def shift(o):
    f,l,u=o.T; w=_s(2.6,1.4,np.abs(l))*_s(20.9,22.6,f)*_s(18.3,19.7,u); d=np.zeros_like(o); d[:,2]=UP*w*_s(22.55,21.15,u); d[:,0]=-BACK*w*_s(22.45,21.75,u)*_s(23.4,24.6,f); a=np.abs(l); d[:,1]=-SLIM*np.sign(l)*_s(.15,1.25,a)*_s(2.6,1.55,a)*_s(20.9,22.4,f)*_s(18.6,20.2,u)*_s(22.5,22.0,u); return d
def move(v,hs):
    o=np.asarray(v,float)-hs; k=np.nonzero((o[:,0]>20.9)&(np.abs(o[:,1])<2.6)&(o[:,2]<22.55)&(o[:,2]>18.3))[0]; v=np.array(v,float); v[k]+=shift(o[k]); return v
def hairs(CV,CI,P,hs,cover=-1,seed=4101):
    """hairs move by what their own points move, less so when they hang down from the lip or the cheek; then none on the chin stands off further than short fur does, except the dark ones that hang in front of the white strip (cover). P: the skin, already moved"""
    r=np.random.default_rng(seed); o=P-hs; T=cKDTree(P[(o[:,0]>19)&(o[:,2]>17.5)&(o[:,2]<24.5)]); n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); q=v[:,0].mean(1)-hs; k=np.nonzero((q[:,0]>20.6)&(np.abs(q[:,1])<2.9)&(q[:,2]<23.2)&(q[:,2]>18.)&(v[...,2].min((1,2))-hs[2]<22.55))[0]
        L=np.linalg.norm(np.diff(v[k].mean(2),axis=1),axis=2).sum(1); k=k[~((L>2.6)&(q[k,2]>22.25))]      # whiskers stay as they are
        if not len(k): continue
        g=v[k]; own=_s(22.95,22.35,q[k,2])[:,None,None,None]; g=g+shift((g-hs).reshape(-1,3)).reshape(g.shape)*own
        a=g[:,0].mean(1)-hs; e=_s(22.0,22.8,a[:,0])*_s(2.5,1.7,np.abs(a[:,1]))*_s(22.42,22.15,a[:,2])      # how much this root belongs to the chin
        far=np.where(r.random(len(k))<np.interp(q[k,2],[21.3,22.2],[.60,.30]),r.uniform(.35,1.05,len(k)),r.uniform(.15,.40,len(k)))      # nearly half stay long, most of them at the lower edge: they fan out over it, so his chin ends round and soft, not in a straight line (8722, 7997)
        far=far+.55*_s(23.6,22.4,a[:,0])+.42*np.clip(streak(np.stack([q[k,1],-q[k,0],q[k,2]],1)),0,1)+.7*(i==cover); c0_=g[:,:1].mean(2,keepdims=True)
        for _ in range(3):
            d=T.query(g.mean(2).reshape(-1,3))[0].reshape(len(k),s+1).max(1); f=1-e*(1-np.minimum(1,far/np.maximum(d,1e-6))); w=(g[:,:,:1]-g[:,:,1:])/2; c=g.mean(2,keepdims=True); c=c0_+(c-c0_)*f[:,None,None,None]; g=np.concatenate([c+w,c-w],2)
        n+=int((f*e<.999*e).sum()); v[k]=g; CV[i]=v.reshape(-1,3)
    print('chin fur kept short',n); return CV
def snout(v,hs):
    """the middle of his nose sits lower than headwarp.py leaves it: its tip .22 cm, its front edge .13, its wings not at all (8722 .20, 2975 .27, 7997 .20, 7943 .21 at the tip)"""
    v=np.array(v,float); f,l,u=(v-hs).T; v[:,2]-=(.22*_s(22.45,23.5,u)-.09*_s(23.5,24.15,u)-.13*_s(24.15,25.05,u))*_s(.95,.35,np.abs(l))*_s(24.0,24.8,f); return v
def lift(v,hs):
    """raises his mouth line: the lip above it gets shorter, the chin below it taller; nose, edge of the chin and corners of the mouth stay"""
    v=np.array(v,float); f,l,u=(v-hs).T; v[:,2]+=LIFT*_s(2.3,.7,np.abs(l))*_s(23.25,22.45,u)*_s(21.45,22.2,u)*_s(20.9,22.6,f); return v
def face(v,hs): return lift(snout(v,hs),hs)
def facehairs(CV,CI,hs):
    """the hair goes with it; whiskers and the hair of his upper lip move as a whole, with their roots: the lip is shorter, its hair is not, and lip() ends it at his mouth, so the white reaches down to it (8722, 2975, 7997)"""
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); q=v[:,0].mean(1)-hs; k=np.nonzero((q[:,0]>20.5)&(np.abs(q[:,1])<2.6)&(q[:,2]>19.5)&(q[:,2]<25.3))[0]
        if not len(k): continue
        g=v[k]; L=np.linalg.norm(np.diff(g.mean(2),axis=1),axis=2).sum(1); root=g[:,:1].mean(2,keepdims=True); r=face(root.reshape(-1,3),hs).reshape(root.shape)-root; own=face(g.reshape(-1,3),hs).reshape(g.shape)-g; w=np.maximum(_s(1.6,2.6,L),_s(22.35,22.6,q[k,2]))[:,None,None,None]; v[k]=g+own*(1-w)+r*w; CV[i]=v.reshape(-1,3)
    return CV
def lip(CV,CI,P,hs,seed=4102):
    """the hair of his upper lip ends at his mouth, it does not hang down over his chin: the mouth starts 0.85 cm below his nose (8722, 2975, 7997). MOUTH: height of the mouth line at each distance from the middle, from mouth.py. A few reach a little past it, so the mouth is no drawn line"""
    r=np.random.default_rng(seed); n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2)-hs; q=c[:,0]; a=np.abs(q[:,1]); z=np.interp(a,[0,.5,1.,1.5,2.],[22.30,22.20,22.07,22.02,22.10])+LIFT*_s(2.3,.7,a)-CORNER*_s(.45,1.0,a); L=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1); low=c[...,2].min(1)
        k=np.nonzero((a<1.9)&(q[:,0]>np.interp(a,[0,1.,1.9],[25.3,25.0,24.3]))&(q[:,2]>z+.03)&(q[:,2]<23.6)&(L<2.4)&(low<z-.04))[0]
        if not len(k): continue
        f=np.clip((q[k,2]-z[k]+np.where(r.random(len(k))<.3,r.uniform(.07,.22,len(k)),r.uniform(-.03,.07,len(k))))/np.maximum(q[k,2]-low[k],1e-6),.25,1)[:,None,None,None]; b=v[k][:,:1].mean(2,keepdims=True); w=v[k]-v[k].mean(2,keepdims=True); v[k]=b+(v[k].mean(2,keepdims=True)-b)*f+w; CV[i]=v.reshape(-1,3); n+=len(k)
    print('lip hairs that end at his mouth now',n); return CV
def fall(CV,CI,P,hs,k=.55,a=.12):
    """the hair of his throat hangs. Lifting the chin lifts the tips of what grows behind it, and some of it ran level under his jaw, seen from the side as hairs that stick out of his neck (6273, 6536 show none): here nothing goes forward faster than it falls, what is too much goes down instead"""
    o=P-hs; T=cKDTree(P[(o[:,0]>14)&(o[:,2]>14)&(o[:,2]<24.5)]); n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); q=v[:,0].mean(1)-hs; j=np.nonzero((q[:,0]>16)&(q[:,0]<22.4)&(np.abs(q[:,1])<3.4)&(q[:,2]>16)&(q[:,2]<21.7))[0]
        if not len(j): continue
        c=v[j].mean(2); drop=lambda c:np.maximum.accumulate((c[:,:1,2]-c[...,2]).clip(0),1); ex=c[...,0]-c[:,:1,0]-a-k*drop(c); off=T.query(c.reshape(-1,3))[0].reshape(len(j),-1); h=((ex>.05)&(off>.45)).any(1)
        if not h.any(): continue
        j,c=j[h],c[h]; e=np.maximum(ex[h],0); e=np.maximum.accumulate(e,1); d=np.zeros(c.shape); d[...,0]=-e; d[...,2]=-.85*e; v[j]+=d[:,:,None]; n+=len(j); CV[i]=v.reshape(-1,3)
    print('throat hairs that hang now',n); return CV
def shade(CV,CN,CI,cells,one,hs,seed=4103):
    """how dark his chin is, and the shadow under it. In photos 8722, 7997 and 7943 the fur of his chin is as black as his cheeks or a little blacker, the fur right below it at most half as light; it came out 2.6 times lighter, and the
    pale hairs on it made a grey patch. The long silver hairs, which are drawn singly, stay as light as they are: they stand out from the black in every photo. His mouth is a dark line in all four photos, .2 to .4 of his cheeks, with the lighter chin below it (.4 to .8); it came out .8 to 1, the same black from lip to throat, so his mouth could not be seen. cells: the kind of each hair, layer by layer; one: which are drawn singly. -> the new kinds, and the way hairs look: under the chin black fur faces down, away from the light"""
    r=np.random.default_rng(seed); nc=[]; warm=[]; cnt=np.zeros(3,int); gap=0
    for i,(c0,m,s) in enumerate(CI):
        c=np.array(cells[i]); o=one[i]; nc.append(c); warm.append(np.zeros(0,int)); v=np.asarray(CV[i],float).reshape(m,s+1,2,3).mean(2)-hs; q=v[:,(s+1)//2]; w=_s(2.7,2.0,np.abs(q[:,1])); mo=22.30-.17*np.minimum(np.abs(q[:,1]),1.6)+LIFT*_s(2.3,.7,np.abs(q[:,1]))
        ch=w*_s(21.6,22.5,q[:,0])*_s(mo+.05,mo-.12,q[:,2])*_s(20.7,21.0,q[:,2]); un=w*_s(17.3,18.8,q[:,0])*_s(25.,24.4,q[:,0])*_s(21.15,20.9,q[:,2])*_s(18.9,19.7,q[:,2]); bd=MOUTH*_s(1.05,.30,np.abs(q[:,1]))*_s(21.3,22.2,q[:,0])*_s(-.30,-.12,q[:,2]-mo)*_s(.17,.03,q[:,2]-mo); k=np.nonzero((ch+un+bd>.02)&(streak(np.stack([v[:,0,1],-v[:,0,0],v[:,0,2]],1))<.05))[0]
        if not len(k): continue
        u,a,b=r.random(len(k)),r.random(len(k)),r.random(len(k)); ck=c[k]; C,U=u<ch[k],u<un[k]; bl=np.isin(ck,(1,2,3,4,6,7,14)); pa=np.isin(ck,(5,15))&~o[k]; n=ck.copy()
        kp=KEEP*_s(1.35,.60,np.abs(q[k,1]-.05))*_s(20.95,21.25,q[k,2]); n=np.where(bl&C,np.where(b<kp,4,np.where(a<.72-.35*kp,14,0)),n); n=np.where(bl&U,np.where(a<.75,0,14),n); n=np.where(pa&C&(b<.50),np.where(a<.5,6,4),n); n=np.where(pa&U&(b<.75),np.where(a<.4,4,14),n); c[k]=n
        M=(np.random.default_rng(seed+i).random(len(k))<bd[k])&~o[k]&np.isin(n,(1,2,3,4,5,6,14,15)); n=np.where(M,np.where(a<.35,14,0),n); c[k]=n; gap+=int(M.sum()); warm[i]=k[(n==4)&(np.random.default_rng(seed+500+i).random(len(k))<ch[k])]      # his mouth: a dark line below his upper lip, out and down to both sides; a third of its hairs are a little lighter, for all of them black made a line darker than in any photo
        cnt+=[int((bl&C).sum()),int((bl&U).sum()),int((pa&(C|U)&(n!=ck)).sum())]; dn=np.maximum(un,1.25*bd); d=k[(bl|M)&(dn[k]>.05)]
        if len(d): N=np.array(CN[i],float).reshape(m,s+1,2,3); t=.6*dn[d][:,None,None,None]; g=N[d]*(1-t)+np.array([.25,0,-.97])*t; N[d]=g/np.maximum(np.linalg.norm(g,axis=3,keepdims=True),1e-6); CN[i]=N.reshape(-1,3)
    print('darker on his chin %d, under it %d, pale hairs turned dark %d, in the line of his mouth %d'%(*cnt,gap)); return nc,CN,warm
def recolour(CV,CN,CU,CF,CI,POS,hs):
    """shade() for the layers as cards.py holds them, where a hair's kind is the part of the texture it shows"""
    INV=np.argsort(POS); H,ce,on=[],[],[]
    for i,(c0,m,s) in enumerate(CI):
        h=(np.asarray(CF[i])[:,0]-c0)//(2*s+2); uv=np.asarray(CU[i]).reshape(len(h),-1,2).mean(1); n=np.maximum(np.bincount(h,minlength=m),1); u=np.stack([np.bincount(h,uv[:,j],m)/n for j in (0,1)],1); H.append(h); on.append(u[:,0]>=4)
        ce.append(INV[(np.floor(u[:,0]%1*8)+8*np.floor((1-u[:,1]%1)*2)).astype(int).clip(0,15)])
    nc,CN,warm=shade(CV,CN,CI,ce,on,hs); print('reddish brown hairs on his chin',sum(map(len,warm)))      # his chin is 1.2 to 1.4 times as red against green as his cheeks (2975, 8722, 7943, 7997). The brown of his flanks is less red, so these few are shifted by a whole tile, and the hair material (ue_mats.py) tints them
    for i,h in enumerate(H):
        d,e=POS[nc[i]],POS[ce[i]]; sh=np.stack([(d%8-e%8)/8.,-(d//8-e//8)*.5],1); sh[warm[i],1]+=1
        if np.abs(sh).any(): u=np.asarray(CU[i]); CU[i]=(u.reshape(len(h),-1,2)+sh[h][:,None]).reshape(u.shape)
    return CN,CU

