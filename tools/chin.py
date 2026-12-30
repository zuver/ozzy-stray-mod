"""His lower jaw from the side. Five side views (two photos, three moments of a video), each with its camera solved on brow, nose and eye, agree: from the lip his outline runs
back to the throat in one smooth line, the chin is small and its edge higher than mouth.py leaves it. Seen from the front (8722, 2975, 7997, 7943) it is a round, upright dome 1.2 to 1.6 cm tall below his lip,
so it stays as far forward as mouth.py has it, about 0.8 cm behind the lip (6536): 0.3 cm further back it leaned away, lay in the shadow of the lip and looked thin, with a strong overbite.
Works on the finished head with the mouth shut (cm: forward, left, up from the head's origin), on skin, teeth and hairs alike, so everything stays together"""
import numpy as np; from scipy.spatial import cKDTree; from lipstreak import streak
UP,BACK=.42,.0; LIFT=.21      # LIFT: how much higher his mouth sits than mouth.py puts it, in the middle; measured in 8722, 2975, 7997 and 7943 (.28, .12, .32, .14), the edge of his chin was right in all four
_s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def shift(o):
    f,l,u=o.T; w=_s(2.6,1.4,np.abs(l))*_s(20.9,22.6,f)*_s(18.3,19.7,u); d=np.zeros_like(o); d[:,2]=UP*w*_s(22.55,21.15,u); d[:,0]=-BACK*w*_s(22.45,21.75,u)*_s(23.4,24.6,f); return d
def move(v,hs):
    o=np.asarray(v,float)-hs; k=np.nonzero((o[:,0]>20.9)&(np.abs(o[:,1])<2.6)&(o[:,2]<22.55)&(o[:,2]>18.3))[0]; v=np.array(v,float); v[k]+=shift(o[k]); return v
def hairs(CV,CI,P,hs,seed=4101):
    """hairs move by what their own points move, less so when they hang down from the lip or the cheek; then none on the chin stands off further than short fur does. P: the skin, already moved"""
    r=np.random.default_rng(seed); o=P-hs; T=cKDTree(P[(o[:,0]>19)&(o[:,2]>17.5)&(o[:,2]<24.5)]); n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); q=v[:,0].mean(1)-hs; k=np.nonzero((q[:,0]>20.6)&(np.abs(q[:,1])<2.9)&(q[:,2]<23.2)&(q[:,2]>18.)&(v[...,2].min((1,2))-hs[2]<22.55))[0]
        L=np.linalg.norm(np.diff(v[k].mean(2),axis=1),axis=2).sum(1); k=k[~((L>2.6)&(q[k,2]>22.25))]      # whiskers stay as they are
        if not len(k): continue
        g=v[k]; own=_s(22.95,22.35,q[k,2])[:,None,None,None]; g=g+shift((g-hs).reshape(-1,3)).reshape(g.shape)*own
        a=g[:,0].mean(1)-hs; e=_s(22.0,22.8,a[:,0])*_s(2.5,1.7,np.abs(a[:,1]))*_s(22.42,22.15,a[:,2])      # how much this root belongs to the chin
        far=np.where(r.random(len(k))<np.interp(q[k,2],[21.3,22.2],[.60,.30]),r.uniform(.35,1.05,len(k)),r.uniform(.15,.40,len(k)))      # nearly half stay long, most of them at the lower edge: they fan out over it, so his chin ends round and soft, not in a straight line (8722, 7997)
        far=far+.55*_s(23.6,22.4,a[:,0])+.42*np.clip(streak(np.stack([q[k,1],-q[k,0],q[k,2]],1)),0,1); c0_=g[:,:1].mean(2,keepdims=True)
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
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2)-hs; q=c[:,0]; a=np.abs(q[:,1]); z=np.interp(a,[0,.5,1.,1.5,2.],[22.30,22.20,22.07,22.02,22.10])+LIFT*_s(2.3,.7,a); L=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1); low=c[...,2].min(1)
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
