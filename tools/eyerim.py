"""the bare dark rim of his eyelids: a smooth thin band along the outline traced from his photos. it lies over the edge of the lid and moves with it"""
import numpy as np, eyeshape as ES; from scipy.spatial import cKDTree; from scipy.interpolate import LinearNDInterpolator
NT=96
def front(P,T,y,z):      # how far forward the skin lies at each point seen from the front
    if len(y)>64: return np.concatenate([front(P,T,y[a:a+64],z[a:a+64]) for a in range(0,len(y),64)])
    a,b,c=(P[T[:,k]] for k in range(3)); d=(b[:,1]-a[:,1])*(c[:,2]-a[:,2])-(c[:,1]-a[:,1])*(b[:,2]-a[:,2]); ok=np.abs(d)>1e-9; a,b,c,d=a[ok],b[ok],c[ok],d[ok]
    u=((y[:,None]-a[:,1])*(c[:,2]-a[:,2])-(c[:,1]-a[:,1])*(z[:,None]-a[:,2]))/d; v=((b[:,1]-a[:,1])*(z[:,None]-a[:,2])-(y[:,None]-a[:,1])*(b[:,2]-a[:,2]))/d
    x=a[:,0]+u*(b[:,0]-a[:,0])+v*(c[:,0]-a[:,0]); return np.where((u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6),x,-99.).max(1)
def outline(th): return np.interp(np.mod(th,2*np.pi),np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]])
UP=((-.40,.62),(.16,.78),(.79,.54)); DN=((-.10,.475),(.61,.65),(1.10,.47))      # Stray's lid bones: where each sits (cm outward from the eye centre) and how far it slides when the eye shuts
def lidweights(P,W,six,hs):
    """how strongly the skin follows the lid bones: just enough that upper and lower lid meet along one line when they shut, fading out over the lids"""
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); th=np.linspace(0,2*np.pi,721)[:-1]; o=outline(th); cu,cv=o*np.cos(th),o*np.sin(th); a,b=cu.argmin(),cu.argmax(); lo,hi=cu[a],cu[b]      # inner and outer corner
    g=np.linspace(lo,hi,60); line=np.interp(g,[lo,hi],[cv[a],cv[b]]); up=cv>np.interp(cu,[lo,hi],[cv[a],cv[b]]); pick=lambda m,f,x,l:f(cv[m&(np.abs(cu-x)<.03)]) if (m&(np.abs(cu-x)<.03)).any() else l; top=np.array([pick(up,np.max,x,l) for x,l in zip(g,line)]); bot=np.array([pick(~up,np.min,x,l) for x,l in zip(g,line)])
    u=np.abs(P[:,1])-ES.EYE[0]; v=P[:,2]-hs[2]-ES.EYE[2]; i=np.nonzero((P[:,0]-hs[0]>21.0)&(np.hypot(u,v)<2.3))[0]; u,v=u[i],v[i]; tp,bt=np.interp(u,g,top),np.interp(u,g,bot); upper=v>np.interp(u,g,line); slide=lambda B:np.interp(u,*zip(*B))
    t=np.clip(1.08*np.where((u>lo)&(u<hi),tp-bt,0)/(slide(UP)+slide(DN)),0,1); d=np.where(upper,v-tp,bt-v).clip(0); t=t*(1-ss(0,.85,d)); N=np.zeros((len(i),W.shape[1])); left=P[i,1]>0
    for B,n,m in ((UP,'up',upper),(DN,'dwn',~upper)):
        for j in range(3):      # each bone's share by how near it is, sideways
            h=np.interp(u,[q[0] for q in B],np.eye(3)[j])*m
            for c,on in (('l',left),('r',~left)): N[:,six[f'eyelid_{n}_0{j+1}_{c}_JNT']]=h*on
    q=W[i].copy(); q[:,[x for n,x in six.items() if 'eyelid' in n]]=0; q[q.sum(1)<.05,six['face_Head_JNT']]=1; q/=q.sum(1,keepdims=True); m=(1-ss(1.0,1.5,np.hypot(np.maximum(np.maximum(lo-u,u-hi),0),d)))[:,None]
    W=W.copy(); W[i]=W[i]*(1-m)+(q*(1-t[:,None])+N*t[:,None])*m; return W/W.sum(1,keepdims=True)
def refine(P,T,U,M,W,hs,size=.10):
    """split the lid skin round both eyes into small triangles, so that it can follow the curve. P points, T triangles, U uv per corner, M material per triangle, W weights"""
    for _ in range(5):
        near=(np.hypot(np.abs(P[:,1])-ES.EYE[0],P[:,2]-hs[2]-ES.EYE[2])<1.15)&(P[:,0]-hs[0]>21.8); e=np.stack([T,np.roll(T,-1,1)],2); el=np.linalg.norm(P[e[...,0]]-P[e[...,1]],axis=2); cut=near[e].all(2)&(el>size)
        if not cut.any(): break
        k=np.sort(e,2); key=k[...,0].astype(np.int64)*len(P)+k[...,1]; uq,first=np.unique(key[cut],return_index=True); a,b=k[cut][first].T; ix=np.full(T.shape,-1); hit=np.searchsorted(uq,key).clip(0,len(uq)-1); on=uq[hit]==key; ix[on]=len(P)+hit[on]; P=np.concatenate([P,(P[a]+P[b])/2]); W=np.concatenate([W,(W[a]+W[b])/2])
        n=(ix>=0).sum(1); q=np.nonzero(n==0)[0]; nT,nU,nM=[T[q]],[U[q]],[M[q]]
        for t in np.nonzero(n)[0]:
            pol=[]
            for j in range(3):
                pol.append((T[t,j],U[t,j]))
                if ix[t,j]>=0: pol.append((ix[t,j],(U[t,j]+U[t,(j+1)%3])/2))
            if n[t]==3: tr=[(0,1,5),(1,2,3),(3,4,5),(1,3,5)]
            else:
                s=[j for j in range(len(pol)) if pol[j][0]>=len(P)-len(a)][0]; m=len(pol); tr=[(s,(s+i)%m,(s+i+1)%m) for i in range(1,m-1)]
            nT.append(np.array([[pol[j][0] for j in w] for w in tr])); nU.append(np.array([[pol[j][1] for j in w] for w in tr])); nM.append(np.full(len(tr),M[t]))
        T,U,M=np.concatenate(nT),np.concatenate(nU),np.concatenate(nM)
    print('lid skin split into',len(T),'triangles'); return P,T,U,M,W
def clear(P,T,eye,hs,side):
    """slide lid skin that would show inside the outline out to it. also returns which triangles to keep: slivers left stretched across the opening go"""
    f=eye[eye[:,0]>eye[:,0].mean()]; ball=LinearNDInterpolator(f[:,1:],f[:,0]); u,v=P[:,1]*side-ES.EYE[0],P[:,2]-hs[2]-ES.EYE[2]; r=np.hypot(u,v); th=np.arctan2(v,u); lim=outline(th)+.035; i=np.nonzero((r<lim)&(P[:,0]-hs[0]>21.8))[0]; i=i[P[i,0]>np.nan_to_num(ball(P[i,1:]),nan=99.)-.25]
    P=P.copy(); P[i,1]=side*(ES.EYE[0]+lim[i]*np.cos(th[i])); P[i,2]=hs[2]+ES.EYE[2]+lim[i]*np.sin(th[i]); P[i,0]=np.maximum(P[i,0],np.nan_to_num(ball(P[i,1:]),nan=-99.)+.008); on=np.zeros(len(P),bool); on[i]=True; c=P[T].mean(1); cu,cv=c[:,1]*side-ES.EYE[0],c[:,2]-hs[2]-ES.EYE[2]; web=on[T].all(1)&(np.hypot(cu,cv)<outline(np.arctan2(cv,cu))+.03); print('lid points slid to the outline',side,len(i),'slivers removed',int(web.sum())); return P,~web
def make(P,T,W,eye,hs,side):
    """P,T,W: finished skin; eye: finished eyeball points of this side; returns points, triangles, weights"""
    th=np.linspace(0,2*np.pi,NT,endpoint=False); s=np.interp(th,np.radians(np.arange(0,361,5)),np.r_[ES.SEEN,ES.SEEN[0]]); k_=np.exp(-.5*(np.arange(-6,7)/1.6)**2); s=np.convolve(np.r_[s[-6:],s,s[:6]],k_/k_.sum(),'valid')
    w=np.where(ES.inpoly((s+.05)*np.cos(th),(s+.05)*np.sin(th),ES.TEAR,.05)|ES.inpoly((s+.05)*np.cos(th),(s+.05)*np.sin(th),ES.OUTER,.05),.75,1.); w=np.convolve(np.r_[w[-4:],w,w[:4]],np.ones(9)/9,'valid')      # thinner where bare skin shows beside it
    near=(np.hypot(P[:,1]-side*ES.EYE[0],P[:,2]-hs[2]-ES.EYE[2])<1.6)&(P[:,0]-hs[0]>21.8); fc=T[near[T].all(1)]; f=eye[eye[:,0]>eye[:,0].mean()]; ball=LinearNDInterpolator(f[:,1:],f[:,0]); pt=lambda r_:((ES.EYE[0]+r_*np.cos(th))*side,hs[2]+ES.EYE[2]+r_*np.sin(th)); gap=lambda r_:front(P,fc,*pt(r_))-np.nan_to_num(ball(*pt(r_)),nan=-50.)
    out=.10*w; st=np.arange(.02,.32,.02); cov=np.stack([gap(s+d_)>.004 for d_ in st],1); need=st[cov.argmax(1)]+.03; out=np.maximum(out,need); out=np.max([np.roll(out,k) for k in (-2,-1,0,1,2)],0); out=np.convolve(np.r_[out[-2:],out,out[:2]],np.ones(5)/5,'valid'); print('rim widest',round(float(out.max()),2),'where the lid stops short, degrees',np.degrees(th[need>.10]).round().astype(int).tolist())      # it always reaches the lid, so no eyeball shows outside it
    rr=s[:,None]+np.stack([0*out,.22*out,.55*out,out],1); y=((ES.EYE[0]+rr*np.cos(th)[:,None])*side).ravel(); z=(hs[2]+ES.EYE[2]+rr*np.sin(th)[:,None]).ravel()
    sk=front(P,fc,y,z).reshape(NT,-1); ey=np.nan_to_num(ball(y,z),nan=-99.).reshape(NT,-1)
    x=np.maximum(ey+np.array([.004,.030,.030,.0]),sk+np.array([.004,.016,.012,-.012])); x[:,3]=np.where(sk[:,3]>-50,sk[:,3]-.012,x[:,2]); v=np.stack([x.ravel(),y,z],1)
    i=np.nonzero(near)[0]; rim=np.repeat(np.stack([x[:,1],y.reshape(NT,-1)[:,1],z.reshape(NT,-1)[:,1]],1)[:,None],4,1); rim[:,2:]=v.reshape(NT,4,3)[:,2:]; d,j=cKDTree(P[i]).query(rim.reshape(-1,3),k=5); g=1/np.maximum(d,.02)**2; g/=g.sum(1,keepdims=True); wt=(W[i[j]]*g[...,None]).sum(1)
    print('lid shows inside the rim at degrees',[np.degrees(th[(gap(s-d_)>0)&(gap(s-d_)<9)]).round().astype(int).tolist() for d_ in (.02,.05,.09)])
    a=np.arange(NT)[:,None]*4+np.arange(3)[None]; b=(np.arange(NT)[:,None]+1)%NT*4+np.arange(3)[None]; F=np.concatenate([np.stack([a,b,b+1],-1).reshape(-1,3),np.stack([a,b+1,a+1],-1).reshape(-1,3)]); n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])
    if n[:,0].sum()<0: F=F[:,::-1]
    print('lid rim',side,'over skin',int((sk>-50).sum()),'of',sk.size,'stands off the eyeball by at most',round(float((x-ey)[ey>-50].max()),3)); return v,F,wt
