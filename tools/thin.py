"""thin.py (run from fit_ozzy.py): makes his finished coat lighter without changing how he looks. Hairs that cannot be seen from anywhere in Stray's poses go, and nearly straight hairs get fewer pieces. OZZY_THIN=0 leaves it out"""
import os,time,numpy as np,numba as nb; from PIL import Image; import idlepose as IP, shorten, slim, drape; from cookedmesh import load
R=os.environ['OZZY_HOME'].replace('\\','/'); nb.set_num_threads(min(nb.get_num_threads(),int(os.environ.get('OZZY_THREADS','8'))))
POSES=(('CAT_Stand_Idle',0),('CAT_Sit_Idle',0),('CAT_WALK_NEUTRAL_SPEEDNORMAL_LOOP_L',4),('CAT_SitBalled_Idle',0)); HEAD=17.      # further forward than this is his face
BODY=dict(px=.05,most=7,share=.25,off=.04); WHITE=dict(most=3,share=.10); FACE=dict(px=.02,off=.015); SINGLE=.02      # px: size of a dot in cm. Out goes what shows at most this many dots and less than this share of itself; in his face only what never shows; off: how far a hair may move when it gets fewer pieces
def views():      # 42 directions, evenly round him
    g=(1+5**.5)/2; v=[(0,a,b*g) for a in(-1,1) for b in(-1,1)]; v+=[x[1:]+x[:1] for x in v]+[x[2:]+x[:2] for x in v]; v=np.array(v); v/=np.linalg.norm(v,axis=1,keepdims=True); e=np.array([v[i]+v[j] for i in range(12) for j in range(i) if v[i]@v[j]>.4]); d=np.concatenate([v,e/np.linalg.norm(e,axis=1,keepdims=True)])
    x=np.cross(np.where(np.abs(d[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]),d); x/=np.linalg.norm(x,axis=1,keepdims=True); return [a.astype('f4') for a in (d,x,np.cross(d,x))]
@nb.njit(parallel=True,fastmath=True,cache=True)
def dots(v,F,one,uv,A,px):
    """every dot of every piece of hair, holes in its drawing left out: where the dots of each piece begin, and their places. The same from every side, so it is worked out once for each pose"""
    H,W=A.shape; at=np.zeros(len(F)+1,np.int64); P=np.empty((0,3),v.dtype)
    for ps in range(2):
        for t in nb.prange(len(F)):
            p,q,s,u=v[F[t,0]],v[F[t,1]],v[F[t,2]],v[F[t,3]]; ka=min(int(np.sqrt(((u-p)**2).sum())/px)+1,90); kb=min(int(np.sqrt(((q-p)**2).sum())/px)+1,40); ua,ub,uc,ud=uv[F[t,0]],uv[F[t,1]],uv[F[t,2]],uv[F[t,3]]; k=0
            for i in range(ka):
                m=(i+.5)/ka
                for j in range(kb):
                    n=(j+.5)/kb; c0=(1-m)*(1-n); c1=(1-m)*n; c2=m*n; c3=m*(1-n)
                    if not one[t]:
                        U=c0*ua[0]+c1*ub[0]+c2*uc[0]+c3*ud[0]; T=1-(c0*ua[1]+c1*ub[1]+c2*uc[1]+c3*ud[1])
                        if A[int(T*H)%H,int(U*W)%W]<.36: continue
                    if ps:
                        for a in range(3): P[at[t]+k,a]=c0*p[a]+c1*q[a]+c2*s[a]+c3*u[a]
                    k+=1
            if ps==0: at[t+1]=k
        if ps==0: at=np.cumsum(at); P=np.empty((at[-1],3),v.dtype)
    return at,P
@nb.njit(parallel=True,fastmath=True,cache=True)
def look(v,F,HF,one,uv,A,nh,B,BF,D,X,Y,c,wide,px):
    """most dots of every hair to be seen in one view, and how many dots it has. Holes in its drawing (A) let the hairs behind show"""
    nd=len(D); best=np.zeros((nd,nh),np.int32); own=np.zeros((nd,nh),np.int32); N=int(wide/px); at,P=dots(v,F,one,uv,A,px)
    for d in nb.prange(nd):
        w=D[d]; x=X[d]; y=Y[d]; z=np.empty((N,N),np.float32); z[:]=-1e9; ox=wide/2-(c[0]*x[0]+c[1]*x[1]+c[2]*x[2]); oy=wide/2-(c[0]*y[0]+c[1]*y[1]+c[2]*y[2])
        for t in range(len(BF)):      # his skin hides hair too
            p,q,s=B[BF[t,0]],B[BF[t,1]],B[BF[t,2]]; L=max(np.sqrt(((q-p)**2).sum()),np.sqrt(((s-p)**2).sum()),np.sqrt(((s-q)**2).sum())); k=min(int(L/px*1.3)+1,140)
            for i in range(k+1):
                for j in range(k+1-i):
                    e=p+(q-p)*(i/k)+(s-p)*(j/k); a=int((e[0]*x[0]+e[1]*x[1]+e[2]*x[2]+ox)/px); b=int((e[0]*y[0]+e[1]*y[1]+e[2]*y[2]+oy)/px); f=e[0]*w[0]+e[1]*w[1]+e[2]*w[2]
                    if 0<=a<N and 0<=b<N and f>z[a,b]: z[a,b]=f
        for ps in range(2):
            for t in range(len(F)):
                h=HF[t]; o=0; g=0
                for k in range(at[t],at[t+1]):
                    e0,e1,e2=P[k,0],P[k,1],P[k,2]; a=int((e0*x[0]+e1*x[1]+e2*x[2]+ox)/px); b=int((e0*y[0]+e1*y[1]+e2*y[2]+oy)/px); f=e0*w[0]+e1*w[1]+e2*w[2]
                    if not(0<=a<N and 0<=b<N): continue
                    if ps==0:
                        o+=1
                        if f>z[a,b]: z[a,b]=f
                    elif f>=z[a,b]-.004: g+=1
                own[d,h]+=o; best[d,h]+=g
    return best,own
def pieces(x,t,off):
    """which rings of every hair are needed so that none of the others is more than off away from where it was. x: hairs, rings, two edges; t: how far along its drawing"""
    m,r=x.shape[:2]; k=np.zeros((m,r),bool); k[:,0]=k[:,-1]=True; I=np.arange(m)[:,None]
    for _ in range(r-2):
        lo=np.maximum.accumulate(np.where(k,np.arange(r),0),1); hi=np.minimum.accumulate(np.where(k,np.arange(r),r)[:,::-1],1)[:,::-1]; w=((t-t[I,lo])/np.maximum(t[I,hi]-t[I,lo],1e-9))[:,:,None,None]; e=np.linalg.norm(x-x[I,lo]*(1-w)-x[I,hi]*w,axis=3).max(2); e[k]=0; j=e.argmax(1); b=np.nonzero(e[np.arange(m),j]>off)[0]
        if not len(b): break
        k[b,j[b]]=True
    return k
def coat(V,F,U,MI,CN,WW,CB,CI,SOFT,head,log=print):
    """-> the same, lighter, with a new list of hair groups. head: middle of his head bone"""
    T0=time.time(); nb_=int((F.max(1)<CB).sum()); assert (F[:nb_]<CB).all(); VU=np.zeros((len(V),2),'f4'); VU[F.reshape(-1)]=U.reshape(-1,2); IM=np.asarray(Image.open(R+'/build/tex/T_OzzyHair.png')).astype('f4')/255; A=IM[...,3].copy(); D,X,Y=views(); Q=[];HF=[];h=0
    for a,m,s in CI: c=((a+np.arange(m)*2*(s+1))[:,None]+2*np.arange(s)[None]).reshape(-1); Q.append(np.stack([c,c+1,c+3,c+2],1)); HF.append(np.repeat(np.arange(h,h+m),s)); h+=m
    Q=np.concatenate(Q).astype('i4'); HF=np.concatenate(HF).astype('i4'); one=VU[CB+Q[:,0],0]>=1; first=np.concatenate([a+np.arange(m)*2*(s+1) for a,m,s in CI]); single=VU[CB+first,0]>=1; face=V[CB+first,0]-head[0]>HEAD; pale=[]
    for a,m,s in CI:      # how bright its drawing is along its middle
        i=np.arange(a,a+m*(s+1)*2).reshape(m,s+1,2); q=[VU[CB+i[:,min(k,s)]].mean(1) for k in (0,1,(s+1)//2)]; pale.append(np.mean([IM[(((1-u[:,1])%1)*IM.shape[0]).astype(int)%IM.shape[0],((u[:,0]%1)*IM.shape[1]).astype(int)%IM.shape[1],:3].mean(1) for u in q],0))
    pale=np.concatenate(pale)>.45; IM=None
    S=dict(load(R+'/orig/Mesh/SKM_Cat.uasset')); S['local']=shorten.scaled(S,float(np.load(R+'/build/shorten.npz')['k'])); G0=IP.glob(S['parents'],[IP.mat(t[:4],t[4:7]) for t in S['local']]); f=np.diag([1,-1,1,1.]); best=np.zeros(h,int); own=np.zeros(h,int); tr=F[:nb_].astype('i4')
    for i,(n,fr) in enumerate(POSES):
        M=(f@IP.glob(S['parents'],IP.locals_(S,n,False,keep=shorten.BONES,k=fr))@np.linalg.inv(G0)@f)[:,:3].astype('f4'); v=drape.put(V,WW.i,WW.w,M.astype('f8')).astype('f4')
        x=v[CB:]; b,o=look(x.astype('f8'),Q,HF,one,VU[CB:],A,h,v[:CB],tr,D,X,Y,((v.min(0)+v.max(0))/2).astype('f4'),float(np.ptp(v,0).max()*1.2),BODY['px']); u=~face; best[u]=np.maximum(best[u],b.max(0)[u]); own[u]=np.maximum(own[u],o.max(0)[u])
        if i<2: c=x[first[face]].mean(0); q=np.linalg.norm(x[Q[:,0]]-c,axis=1)<17; e=np.linalg.norm(v[tr[:,0]]-c,axis=1)<17; b,o=look(x.astype('f8'),Q[q],HF[q],one[q],VU[CB:],A,h,v[:CB],tr[e],D,X,Y,c.astype('f4'),24.,FACE['px']); best[face]=np.maximum(best[face],b.max(0)[face]); own[face]=np.maximum(own[face],o.max(0)[face])
        log('seen in',n,'%.0f%% of his hairs, %.0fs'%(100*(best>0).mean(),time.time()-T0),flush=True)
    most,share=np.where(pale,WHITE['most'],BODY['most']),np.where(pale,WHITE['share'],BODY['share']); keep=single|np.where(face,best>0,(best>most)|((best>0)&(best>=share*own))); log('white hairs %.0f%%, of them kept %.0f%%'%(100*pale.mean(),100*keep[pale].mean())); np.savez(R+'/build/seen.npz',best=best,own=own,keep=keep,face=face); at=CB; h=0; v_,f_,u_,m_,n_,w_,ci,so=[V[:CB]],[],[],[],[],[WW.take(slice(0,CB))],[],[]
    for g,(a,m,s) in enumerate(CI):
        k=keep[h:h+m]; fa=face[h:h+m][k]; h+=m; i=np.arange(a,a+m*(s+1)*2).reshape(m,s+1,2)[k]
        if not len(i): continue
        x=V[CB+i]; t=VU[CB+i][:,:,0,1].astype('f8'); t=np.abs(t-t[:,:1]); r=np.ones((len(i),s+1),bool)
        if 1<s<10:
            for z,off in ((fa,FACE['off']),(~fa,BODY['off'])):
                if z.any(): r[z]=pieces(x[z],t[z],SINGLE if single[h-1] else off)
        c=r.sum(1)
        for n in np.unique(c):
            q=np.nonzero(c==n)[0]; j=i[q][r[q]].reshape(len(q),n,2); y=V[CB+j].reshape(-1,3); s1=n-1; b=((np.arange(len(q))*2*n)[:,None]+2*np.arange(s1)[None]).reshape(-1); tq=np.concatenate([np.stack([b,b+1,b+3],1),np.stack([b,b+3,b+2],1)]); j=j.reshape(-1); fl=(np.cross(y[tq[:,1]]-y[tq[:,0]],y[tq[:,2]]-y[tq[:,0]])*CN[j][tq[:,0]]).sum(1)<0; tq[fl]=tq[fl][:,::-1]
            if g in SOFT: so.append(len(ci))
            ci.append((at-CB,len(q),s1)); v_.append(y); f_.append(tq+at); u_.append(VU[CB+j][tq]); m_.append(np.full(len(tq),3 if g in SOFT else 4)); n_.append(CN[j]); w_.append(WW.take(CB+j)); at+=len(y)
    f1,u1,m1=map(np.concatenate,(f_,u_,m_)); q=np.argsort(np.where(m1==4,0,np.where(u1[:,0,0]<1,1,2)),kind='stable')
    log('coat made lighter: hairs %d -> %d, points %d -> %d, triangles %d -> %d, %.0fs'%(h,keep.sum(),len(V),at,len(F),nb_+len(f1),time.time()-T0),flush=True)
    return np.concatenate(v_),np.concatenate([F[:nb_],f1[q]]),np.concatenate([U[:nb_],u1[q]]),np.concatenate([MI[:nb_],m1[q]]),np.concatenate(n_),slim.join(w_),ci,so
