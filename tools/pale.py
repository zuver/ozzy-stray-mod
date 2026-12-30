"""The long, nearly white hairs that lie singly on his sides (6273: about a dozen to be seen between shoulder and hip, 1 to 2.6 cm of each; 6536: fewer). In cm forward, left, up.
cards.py only sets their number, thickness and colour (start). Where they lie is settled in fit_ozzy.py on the finished cat as he stands in the game: laid on the coat before that, half of them sank into it, for the locks under them shift by some millimetres when he stands up.
Each follows the hairs that lie on top there, bends a little of its own, rides just over them and is carried by the same bones as the locks beneath it. Of many tries only those stay that can be seen standing and walking, and as well as may be sitting, spread out so that none crosses another"""
import numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import maximum_filter1d,gaussian_filter1d,map_coordinates; from scipy.interpolate import CubicSpline
_s=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); _u=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
N,Q=13,.05      # hairs on each side; cm of a cell of the pictures of his coat
POSES=(('CAT_Stand_Idle',0,.86),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',4,.70),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',14,.70),('CAT_Sit_Idle',0,.12))      # and how much of each hair has to be seen there
AREAS=((7.2,12.,3),(2.8,7.2,4),(-1.8,2.8,3),(-11.,-1.8,3))      # from, to (forward) and how many of them: shoulder, ribs, flank, hip, as they are spread in 6273. left to chance they gathered where his coat is smooth, on his hip and shoulder
def start(skin,out):
    """places for them on his skin (left, backward, up; as cards.py has it): short straight hairs, n on his left, then n on his right"""
    r=np.random.default_rng(4400); g=[]
    for sg in (1,-1): k=np.nonzero((out[:,0]*sg>.7)&(skin[:,1]>-8)&(skin[:,1]<7)&(skin[:,2]>11)&(skin[:,2]<17))[0]; k=r.choice(k,N,replace=False); g.append(skin[k][:,None]+np.linspace(0,1,10)[None,:,None]*(out[k]*.2+[0,.4,-.4])[:,None])
    return np.concatenate(g),np.concatenate([r.permutation(np.resize([4,5,6,5,6,3,5,6,6,4],N)) for _ in (1,-1)])      # how many steps thinner than the thickest whisker each is drawn: about as much light as in 6273 and 6536 (tools/dev/strandlight.py), a step and a half thicker was 1.6 times that
def coat(V,CB,CI,loose,skip,hs):
    """the hairs of his sides in groups of like length: points of their two edges, and whether they stand loose"""
    o={}
    for i,(a,m,s) in enumerate(CI):
        if m<200 or i==skip: continue
        j=CB+a+np.arange(m*(s+1)*2).reshape(m,s+1,2); r=V[j[:,0,0]]-hs; k=(r[:,0]>-19)&(r[:,0]<17)&(r[:,2]>4)&(r[:,2]<25)&(np.abs(r[:,1])>.8); j=j[k]; L=np.linalg.norm(np.diff(V[j[:,:,0]],axis=1),axis=2).sum(1)
        for q,n in enumerate((9,17,33,49)):      # a point every .15 cm or closer
            w=j[np.searchsorted([1.2,2.4,4.8],L)==q]
            if len(w): o.setdefault((s,n,i in loose),[]).append(w)
    return {k:np.concatenate(v) for k,v in o.items()}
class Side:
    """his coat seen from one side: how far out it reaches in every cell (all, and top: without the loose hairs), and which way the hairs on top run"""
    def __init__(o,v,C,sg,c):
        o.f0,o.u0=c[0]-19.,c[2]-14.; W,H=int(38/Q),int(28/Q); A,T=np.full(W*H,-9.,'f4'),np.full(W*H,-9.,'f4'); K=[]
        for (s,n,lo),j in C.items():
            p=v[j]; p=p[p[:,0,0,1]*sg>-1].astype('f4'); g=np.linspace(0,1,n)*s; a=np.minimum(g.astype(int),s-1); f=(g-a)[None,:,None,None].astype('f4'); p=p[:,a]*(1-f)+p[:,a+1]*f; x=((p[...,0]-o.f0)/Q).astype(int); y=((p[...,2]-o.u0)/Q).astype(int); h=p[...,1]*sg; ok=(x>=0)&(x<W)&(y>=0)&(y<H)&(h>0); i=y*W+x; np.maximum.at(A,i[ok],h[ok])
            if not lo: np.maximum.at(T,i[ok],h[ok]); K.append((i[ok],h[ok],np.repeat(_u(np.gradient(p.mean(2),axis=1))[:,:,None],2,2)[ok]))
        o.all,o.top=A.reshape(H,W),T.reshape(H,W); t=maximum_filter1d(maximum_filter1d(o.top,5,axis=0),5,axis=1).ravel(); F=np.zeros((2,W*H))
        for i,h,d in K: w=np.exp(-np.maximum(t[i]-h,0)/.15); F+=np.stack([np.bincount(i,w*d[:,a],W*H) for a in (0,2)])
        o.flow=[gaussian_filter1d(gaussian_filter1d(a.reshape(H,W),7,axis=0),7,axis=1) for a in F]
    def at(o,a,f,u,order=1): return map_coordinates(a,[(u-o.u0)/Q-.5,(f-o.f0)/Q-.5],order=order,mode='nearest')
    def reach(o,a,f,u,r=1): return np.max([o.at(a,f+i*Q,u+j*Q,0) for i in range(-r,r+1) for j in range(-r,r+1)],0)      # the furthest out within r cells
    def seen(o,z,sg): z=along(z,40); return ((z[...,1]*sg-o.reach(o.all,z[...,0],z[...,2],0))>-.01).mean(1)
def along(g,n): p=np.linspace(0,g.shape[1]-1,n); a=np.minimum(p.astype(int),g.shape[1]-2); e=(p-a)[None,:,None]; return g[:,a]*(1-e)+g[:,a+1]*e
def tries(G,sg,R,c,m,rings,length,turn,sway,over):
    """m hairs laid along the coat: rings points of each"""
    ds=.05; f,u=c[0]+R.uniform(-10.,11.5,m),c[2]+R.uniform(-6.,6.,m); L=R.uniform(*length,m); n=int(length[1]/ds)+1; a0=np.radians(R.normal(0,turn,m).clip(-1.8*turn,1.8*turn)); am=R.uniform(*sway,m); wl=R.uniform(4.,8.,m); ph=R.uniform(0,6.28,m); C=np.zeros((m,n,3))
    for i in range(n): C[:,i,0],C[:,i,2]=f,u; d=_u(np.stack([G.at(a,f,u) for a in G.flow],1)).T; a=a0*(1-.4*i*ds/L)+am*6.283/wl*np.cos(6.283*i*ds/wl+ph); f=f+ds*.97*(d[0]*np.cos(a)-d[1]*np.sin(a)); u=u+ds*.97*(d[1]*np.cos(a)+d[0]*np.sin(a))
    s=np.arange(n)*ds; t=s[None]/L[:,None]; h=G.reach(G.top,C[...,0],C[...,2]); h=np.where(t<=1,h,np.take_along_axis(h,np.minimum((L/ds).astype(int),n-1)[:,None],1)); bad=(h<0).any(1); h=gaussian_filter1d(maximum_filter1d(h,7,axis=1),5,axis=1,mode='nearest')+over-.45*(1-_s(0,.14,t)); C[...,1]=sg*h; g=np.stack([[np.interp(np.linspace(0,l,rings),s,q[:,b]) for b in range(3)] for q,l in zip(C,L)]).transpose(0,2,1)
    y=along(g,40)[...,1]*sg; return g,L,~bad&(np.abs(np.diff(y,axis=1)[:,8:]).max(1)*39/L<.75)
def settle(V,CN,WW,CB,CI,loose,hs,moves,put,skin,free,m=4000,apart=2.6,length=(1.7,3.4),turn=14.,sway=(.10,.34),over=.07,seed=4401):
    """lays the hairs of the last group anew and changes V, CN and WW in place. moves(animation, key) -> how the bones move him; put(points, bones, weights, moves); skin: his skin (points, bones, weights); free: where on it they may lie"""
    w=len(CI)-1; a0,n,sg_=CI[w]; assert n==2*N and sg_==10,(n,sg_); rings=sg_+1; J=CB+a0+np.arange(n*rings*2).reshape(n,rings,2); C=coat(V,CB,CI,loose,w,hs); al=np.unique(np.concatenate([j.ravel() for j in C.values()])); st=np.unique(np.concatenate([j.ravel() for (_,_,lo),j in C.items() if not lo])); I_,W_=WW.i[al].astype('i8'),WW.w[al].astype('f8'); R=np.random.default_rng(seed); NB=WW.shape[1]; M=[moves(a,k) for a,k,_ in POSES]
    P=[]
    for q in M: p=np.full((len(V),3),np.nan,'f4'); p[al]=put(V[al],I_,W_,q); P.append(p)
    c=[np.nanmean(p[al],0) for p in P]; T=cKDTree(P[0][st]); sk=cKDTree(put(skin[0],skin[1],skin[2],M[0])); wide=np.linalg.norm(V[J[:,:,0]]-V[J[:,:,1]],axis=2)/2
    for b,sg in enumerate((1,-1)):
        G=[Side(p,C,sg,q) for p,q in zip(P,c)]; g,L,ok=tries(G[0],sg,R,c[0],m,rings,length,turn,sway,over); k=np.nonzero(ok&(G[0].seen(g,sg)>POSES[0][2])&free[sk.query(g[:,0])[1]]&free[sk.query(g[:,-1])[1]])[0]; g,L=g[k],L[k]
        near=st[T.query(g.reshape(-1,3),k=12,workers=-1)[1]]; D=np.zeros((g.shape[0]*rings,NB)); [np.add.at(D,(np.arange(len(D))[:,None],WW.i[near[:,x]].astype(int)),WW.w[near[:,x]]) for x in range(near.shape[1])]; D=gaussian_filter1d(D.reshape(len(g),rings,NB),2.,axis=1,mode='nearest').reshape(-1,NB); i=np.argsort(-D,1,kind='stable')[:,:8]; x=np.take_along_axis(D,i,1); x/=x.sum(1,keepdims=True)      # the bones of the locks beneath, evened out along the hair
        A=[np.einsum('nk,nkij->nij',x,q[i]) for q in M]; back=lambda p:np.linalg.solve(A[0][:,:,:3],(p-A[0][:,:,3])[...,None])[...,0]; mo=back(g.reshape(-1,3)); go=[(np.einsum('nij,nj->ni',a[:,:,:3],mo)+a[:,:,3]).reshape(g.shape) for a in A]; see=np.stack([q.seen(z,sg) for q,z in zip(G,go)],1); ln=np.stack([np.linalg.norm(np.diff(z,axis=1),axis=2).sum(1) for z in go],1)/L[:,None]
        fine=(see>[q[2] for q in POSES]).all(1)&(ln>.7).all(1)&(ln<1.4).all(1); mid=g[:,::2][:,:,[0,2]]; ch=[]
        for f0,f1,q in AREAS[::-1]:
            at=g[:,5,0]-c[0][0]; e=len(ch)+q
            for near_ in (1.,.8,.6,.4):      # closer together only where there is no room
                for i_ in np.nonzero(fine&(at>=f0)&(at<f1))[0]:
                    if len(ch)<e and i_ not in ch and all(np.linalg.norm(mid[i_][:,None]-mid[j][None],axis=2).min()>near_*apart*R.uniform(.5,1.) for j in ch): ch.append(i_)
        print('white hairs on his','left' if sg>0 else 'right','side: %d of %d tries will do, %d laid, %.1f cm long; share of each to be seen standing, walking, walking, sitting'%(fine.sum(),m,len(ch),L[ch].mean()),(100*see[ch].mean(0)).round().astype(int),'least',(100*see[ch].min(0)).round().astype(int)); assert len(ch)==N
        r=(np.array(ch)[:,None]*rings+np.arange(rings)).ravel(); j=J[b*N:(b+1)*N].reshape(-1,2); z=g[ch]; s=_u(np.cross(_u(np.gradient(z,axis=1)),np.array([0,sg,0.]))).reshape(-1,3); hw=wide[b*N:(b+1)*N].reshape(-1,1); full=np.zeros((len(r),NB),WW.w.dtype); np.put_along_axis(full,i[r],x[r].astype(full.dtype),1); B=A[0][r]
        nr=T.query(z.reshape(-1,3),k=40,workers=-1)[1]; nv=st[nr]; nn=np.zeros((len(r),3))
        for y in range(0,40,4): q=nv[:,y]; nn+=np.einsum('nij,nj->ni',np.einsum('nk,nkij->nij',WW.w[q].astype('f8'),M[0][WW.i[q].astype(int)][:,:,:,:3]),CN[q-CB])      # lit like the coat they lie on
        nn=_u(np.linalg.solve(B[:,:,:3],_u(nn+np.array([0,sg*2.,0]))[...,None])[...,0])
        for e,f in ((0,-1),(1,1)): V[j[:,e]]=np.linalg.solve(B[:,:,:3],(z.reshape(-1,3)+f*s*hw-B[:,:,3])[...,None])[...,0]; CN[j[:,e]-CB]=nn; WW[j[:,e]]=full
