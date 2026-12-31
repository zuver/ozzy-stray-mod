"""The last touches on his head from the side, against photos 6536 and 6273 (cm: forward, left, up from the head's origin):
jaw: the fur under chin and jaw is short, a hollow lies between jaw and throat; ours hung 0.7 to 0.9 cm too low and filled it. bib: right below the chin his bib stands about 0.8 cm further forward; it moves
straight toward someone facing him, so its outline from the front stays. temple: between eye and ear the fur faces the sky and shone as one smooth grey plate in the sun; it is shaded as if it faced sideways"""
import numpy as np; from lipstreak import streak
_s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
LOW,OUT=21.17,.85      # LOW: how far down the fur of his jaw reaches; OUT: how much further forward the top of his bib stands
def singles(CU,CF,CI):
    """which hairs of each layer are drawn singly, as cards.py holds them"""
    o=[]
    for i,(c0,m,s) in enumerate(CI): h=(np.asarray(CF[i])[:,0]-c0)//(2*s+2); u=np.asarray(CU[i]).reshape(len(h),-1,2)[...,0].mean(1); o.append(np.bincount(h,u,m)/np.maximum(np.bincount(h,minlength=m),1)>=4)
    return o
def jaw(CV,CI,one,hs,seed=4201):
    r=np.random.default_rng(seed); n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2,keepdims=True); q=c[:,0,0]-hs; lo=c[...,2].min((1,2))-hs[2]; w=_s(21.2,21.9,q[:,0])*_s(3.4,2.6,np.abs(q[:,1]))*_s(20.75,21.0,q[:,2])
        end=np.where(one[i],LOW-.75*r.random(m)**1.5,LOW-.52*r.random(m)**2)-.08*_s(24.6,23.2,q[:,0])-.35*_s(.05,.25,np.maximum.reduce([streak(np.stack([q[:,1],-q[:,0]+d,q[:,2]-.3*d],1)) for d in (0,.2,.4,.6)])); k=np.nonzero((w>.02)&(q[:,2]<23.4)&(lo<end-.02)&(np.ptp(c[:,:,0,1],axis=1)<3))[0]
        if not len(k): continue
        room=np.maximum(q[k,2]-end[k],.16); f=np.clip(room/np.maximum(q[k,2]-lo[k],1e-6),.12,1); f=1-w[k]*(1-f); a=.5+.5*f      # what is too long gets shorter as a whole, and what is left lies a little flatter. In front of the white stripe the hairs stay longer: facing him nobody sees it
        d=c[k]-c[k][:,:1]; d*=np.stack([a,a,f],1)[:,None,None]; v[k]+=c[k][:,:1]+d-c[k]; CV[i]=v.reshape(-1,3); n+=int((f<.95).sum())
    print('hairs under his jaw shortened',n); return CV
def bib(CV,CI,one,hs):
    n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2)-hs; q=c[:,0]; k=np.nonzero((q[:,0]>12)&(q[:,0]<22.3)&(np.abs(q[:,1])<4.6)&(q[:,2]>9.5)&(q[:,2]<21.1))[0]
        if not len(k): continue
        d=c[k]; w=_s(4.6,2.4,np.abs(q[k,1]))[:,None]*_s(20.9,19.6,d[...,2])*_s(9.,12.5,d[...,2])*(.45+.55*_s(12.5,17.,d[...,2]))*_s(-.1,2.2,np.maximum.accumulate((q[k,2][:,None]-d[...,2]).clip(0),1))*np.where(one[i][k],.30,1.)[:,None]; v[k,...,0]+=(OUT*w)[...,None]; CV[i]=v.reshape(-1,3); n+=int((w.max(1)>.2).sum())
    r=np.random.default_rng(4202); h=0      # in the corner between jaw and throat nothing pokes out in front of the throat, seen from the side as hairs that stick out of his neck
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2)-hs; q=c[:,0]; k=np.nonzero((q[:,0]>18.5)&(q[:,0]<22.9)&(np.abs(q[:,1])<3.6)&(q[:,2]>19.3)&(q[:,2]<21.6))[0]
        if not len(k): continue
        d=c[k]; far=np.interp(d[...,2],[18.,19.,20.,20.6,21.2],[22.6,22.2,21.8,21.6,22.3])-.5*r.random(len(k))[:,None]; f=np.clip((far-q[k,:1]).clip(.05)/np.maximum(d[...,0]-q[k,:1],1e-6),0,1); f=np.where(d[...,2]<21.0,f,1).min(1); low=f<.98
        if not low.any(): continue
        j,g,f=k[low],d[low]-d[low][:,:1],f[low]; a=np.stack([f,.5+.5*f,.45+.55*f],1)[:,None]; v[j]+=(g*(a-1))[:,:,None]; CV[i]=v.reshape(-1,3); h+=len(j)
    print('hairs of his bib moved forward',n,'kept back in the corner of his jaw',h); return CV
def overpatch(CV,CI,hs,strip):
    """over the white strip on the left of his chin the fur is short and thin (1171): hairs that start beside it end before they hang across it"""
    from scipy.spatial import cKDTree
    at=lambda i:np.asarray(CV[i],float).reshape(CI[i][1],CI[i][2]+1,2,3).mean(2)-hs; w=np.concatenate([at(i)[:,:3].reshape(-1,3) for i in strip]); lo,hi=w.min(0)-.15,w.max(0)+.15; w=cKDTree(w); n=0; r=np.random.default_rng(4408)
    for i,(c0,m,s) in enumerate(CI):
        if i in strip: continue
        v=np.asarray(CV[i],float).reshape(m,s+1,2,3); c=v.mean(2)-hs; k=np.nonzero(((c>lo)&(c<hi)).all(2).any(1)&(c[:,0,2]>lo[2]-.3)&(c[:,0,2]<23.6))[0]
        if not len(k): continue
        t=np.linspace(0,1,4*s+1); d=np.stack([np.stack([np.interp(t,np.linspace(0,1,s+1),c[j,:,a]) for a in range(3)],1) for j in k]); on=w.query(d,distance_upper_bound=.13,workers=-1)[0]<.13; on[:,0]&=on[:,1]; h=np.nonzero(on.any(1)&(r.random(len(on))<.86))[0]      # a few still fall over its edge, or it looks painted on
        if not len(h): continue
        f=np.maximum(t[on[h].argmax(1)]*r.uniform(.85,1.25,len(h)),.22).clip(None,1); j=k[h]; g=c[j]-c[j][:,:1]; v[j]+=(g*(f[:,None,None]-1))[:,:,None]; CV[i]=v.reshape(-1,3); n+=len(j)
    print('hairs kept off the white strip on his chin',n); return CV
def facing(CV,CN,CI,layers,hs,front,back):
    """the hairs of these layers face one way in front and another further back, give or take, for the light and for the mark they carry (ue_mats.py)"""
    r=np.random.default_rng(4407)
    for i in layers: m,s=CI[i][1:]; w=_s(23.2,22.2,(np.asarray(CV[i]).reshape(m,-1,3)[:,:2].mean(1)-hs)[:,0])[:,None,None]; v=front*(1-w)+back*w+r.normal(0,.10,(m,1,3)); v=v/np.linalg.norm(v,axis=2,keepdims=True); CN[i]=np.repeat(v,2*(s+1),1).reshape(-1,3)
    return CN
def temple(CV,CN,CI,one,hs):
    n=0
    for i,(c0,m,s) in enumerate(CI):
        v=np.asarray(CV[i]).reshape(m,s+1,2,3)-hs; q=v[:,0].mean(1); a=np.abs(q[:,1]); w=_s(2.3,3.1,a)*_s(17.6,18.8,q[:,0])*_s(23.4,22.2,q[:,0])*_s(25.4,26.3,q[:,2])*_s(29.4,28.5,q[:,2])*~one[i]; k=np.nonzero(w>.03)[0]
        if not len(k): continue
        N=np.asarray(CN[i],float).reshape(m,s+1,2,3); g=N[k]; t=(.72*w[k])[:,None,None,None]*_s(.05,.45,g[...,2:]); aim=np.stack([np.full(len(k),.30),.95*np.sign(q[k,1]),np.full(len(k),-.05)],1)[:,None,None]; g=g*(1-t)+aim*t; N[k]=g/np.maximum(np.linalg.norm(g,axis=3,keepdims=True),1e-6); CN[i]=N.reshape(-1,3); n+=len(k)
    print('hairs on his temples turned from the sky',n); return CN
def nape(CV,CN,CI,hs,tufts):
    """behind his ears light tufts lie over a deep black ground (6536, 6273); lit alike the two ran together into one even brown. tufts: the layers that stay in the light"""
    n=0
    for i,(c0,m,s) in enumerate(CI):
        if i in tufts: continue
        v=np.asarray(CV[i]).reshape(m,s+1,2,3)-hs; q=v[:,0].mean(1); a=np.abs(q[:,1]); ear=_s(16.8,17.8,q[:,0])*_s(2.2,2.8,a)*_s(27.5,28.5,q[:,2]); w=_s(9.5,12.5,q[:,0])*_s(19.6,17.8,q[:,0])*_s(6.4,5.2,a)*_s(24.,25.5,q[:,2])*(1-ear); k=np.nonzero(w>.03)[0]
        if not len(k): continue
        N=np.asarray(CN[i],float).reshape(m,s+1,2,3); g=N[k]; t=(.80*w[k])[:,None,None,None]*_s(.0,.45,g[...,2:]); sd=_s(.2,2.2,a[k])*np.sign(q[k,1]); aim=np.stack([-.45-.5*(1-np.abs(sd)),.85*sd,np.full(len(k),-.02)],1)[:,None,None]; g=g*(1-t)+aim*t; N[k]=g/np.maximum(np.linalg.norm(g,axis=3,keepdims=True),1e-6); CN[i]=N.reshape(-1,3); n+=len(k)
    print('hairs behind his ears turned from the sky',n); return CN
def mask(CV,CU,CF,CI,POS,hs,seed=4203):
    """light and dark on his face as in 2975, 8722, 7943 and 7997, in shares of his cheek beside the eye: his forehead on both sides of the white mark .7 to 3.3 (it came out .3, the darkest hair on his head), the fur below his eyes
    .3 to .5 (it was 1). The kinds of black are changed, hair by hair, so his forehead gets single lighter strands and not a grey tone, most of them middle blacks: with more of the darkest and lightest the strands stood out a third more than in the photos; it stays a little darker than in the photos. Kind 7 is left alone and not used: it is a few thin hairs with air between them, and drawn as a dense lock the long ones on his forehead stood up as black spikes"""
    r=np.random.default_rng(seed); INV=np.argsort(POS); cnt=[0,0]
    for i,(c0,m,s) in enumerate(CI):
        q=np.asarray(CV[i]).reshape(m,s+1,2,3)[:,(s+1)//2].mean(1)-hs; a=np.abs(q[:,1]); up=_s(3.1,2.3,a)*_s(27.3,28.3,q[:,2])*(.35*_s(18.5,20.,q[:,0])+.65*_s(20.8,22.4,q[:,0])); lo=_s(.95,1.3,a)*_s(3.6,2.7,a)*_s(25.4,25.0,q[:,2])*_s(22.7,23.3,q[:,2])*_s(21.,22.,q[:,0])
        if not (up+lo>.05).any(): continue
        h=(np.asarray(CF[i])[:,0]-c0)//(2*s+2); uv=np.asarray(CU[i]).reshape(len(h),-1,2); n=np.maximum(np.bincount(h,minlength=m),1); u=np.stack([np.bincount(h,uv.mean(1)[:,j],m)/n for j in (0,1)],1); c=INV[(np.floor(u[:,0]%1*8)+8*np.floor((1-u[:,1]%1)*2)).astype(int).clip(0,15)]
        x,y=r.random(m),r.random(m); bl=np.isin(c,(0,1,2,3,4,6,14))&(u[:,0]<1); U,L=bl&(x<up),bl&(x<.80*lo); d=c.copy(); d[U]=np.array([0,2,4,3,6])[np.searchsorted([.10,.58,.84,.98],y[U])]; e=np.asarray(CV[i],float).reshape(m,s+1,2,3); wd=U&(np.linalg.norm(e[:,:,0]-e[:,:,1],axis=2).max(1)>.075); d[wd]=np.array([14,2,4,3])[np.searchsorted([.05,.60,.95],y[wd])];      # a ribbon of many hairs gets a middle tone: with a tone of its own each looked like a short thick dash
        d[L]=np.array([0,1,14])[np.searchsorted([.40,.80],y[L])]; cnt[0]+=int(U.sum()); cnt[1]+=int(L.sum())
        sh=np.stack([(POS[d]%8-POS[c]%8)/8.,-(POS[d]//8-POS[c]//8)*.5],1)
        if np.abs(sh).any(): CU[i]=(uv+sh[h][:,None]).reshape(np.asarray(CU[i]).shape)
    print('hairs of his forehead lighter %d, below his eyes darker %d'%tuple(cnt)); return CU
def wisps(CV,CI,hs,w,seed=4204):
    """the thin wisps his belly ends in (layer w) reach up to 1.2 cm below the locks around them. Measured on the finished coat, for the fur behind his elbow is made longer late, and some wisps hung to the ground like strings"""
    e=np.concatenate([np.asarray(CV[i]).reshape(m,s+1,2,3)[:,[-1,0]].mean(2).reshape(-1,6) for i,(c0,m,s) in enumerate(CI) if m>300 and i!=w])-np.r_[hs,hs]; e=e[(np.abs(e[:,1])>3)&(e[:,2]>4.4)&(e[:,5]>10.5)]
    F=np.arange(-14,14,1.); lo=np.maximum([np.percentile(z,3) if len(z:=e[np.abs(e[:,0]-f)<1,2])>50 else 6. for f in F],4.8); c0,m,s=CI[w]; v=np.asarray(CV[w],float).reshape(m,s+1,2,3); r=v[:,:1].mean(2,keepdims=True); c=v.mean(2)-hs; L=np.linalg.norm(np.diff(c,axis=1),axis=2).sum(1)
    to=np.interp(c[:,-1,0],F,lo)-np.random.default_rng(seed).uniform(0,1.2,m); k=np.clip((c[:,0,2]-to)/np.maximum(c[:,0,2]-c[:,-1,2],.5),.25,np.maximum(1,np.minimum(1.7,9./L)))[:,None,None,None]; b=v.mean(2,keepdims=True); CV=list(CV); CV[w]=(r+(b-r)*k+(v-b)).reshape(-1,3); print('wisps under his belly',m,'lowest',round(float((CV[w][:,2]-hs[2]).min()),1)); return CV
