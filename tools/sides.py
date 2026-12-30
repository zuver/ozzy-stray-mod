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
