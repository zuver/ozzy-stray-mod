# lods.py (run from fit_ozzy.py): lighter copies of his coat for when he is smaller on screen. Every nth hair stays and grows a little wider, so the coat keeps its cover; his skin, eyes and whiskers stay whole
SK={CI[i][0] for i in SOFT}
LODS=((.50,.72,1.55,1.20,.60),(.20,.42,2.60,1.55,.40))      # share of hairs kept on body and head, how much wider they get there, share of bends kept
VU=np.zeros((len(V),2)); VU[F.reshape(-1)]=U.reshape(-1,2); nb_=int((F.max(1)<CB).sum()); assert (F[:nb_]<CB).all() and sum(m*(s+1)*2 for _,m,s in CI)==len(CN)
for n_,(pb,ph,gb,gh,ks) in enumerate(LODS,1):
    rl=np.random.default_rng(700+n_); v_,f_,u_,w_,c_=[V[:CB]],[F[:nb_]],[U[:nb_]],[WW.take(slice(0,CB))],[vn[:CB]]; at=CB; m_=[MI[:nb_]]
    for a,m,sg in CI:
        i=np.arange(a,a+m*(sg+1)*2).reshape(m,sg+1,2); x=V[CB+i]; hd=x[:,0].mean(1)[:,0]-HM[0]>17; whole=sg>9      # sg>9: his whiskers
        k=np.arange(m) if whole else np.nonzero(rl.random(m)<np.where(hd,ph,pb))[0]
        if not len(k): continue
        r=np.arange(sg+1) if whole else np.unique(np.round(np.linspace(0,sg,max(2,int(np.ceil(sg*ks)))+1)).astype(int)); i=i[k][:,r]; x=x[k][:,r]; mid=x.mean(2,keepdims=True); g=np.ones(len(k)) if whole else np.where(hd[k],gh,gb); x=mid+(x-mid)*g[:,None,None,None]; s=len(r)-1
        b=((np.arange(len(k))*(2*s+2))[:,None]+2*np.arange(s)[None]).reshape(-1); q=np.concatenate([np.stack([b,b+1,b+3],1),np.stack([b,b+3,b+2],1)]); j=i.reshape(-1); y=x.reshape(-1,3); fl=(np.cross(y[q[:,1]]-y[q[:,0]],y[q[:,2]]-y[q[:,0]])*CN[j][q[:,0]]).sum(1)<0; q[fl]=q[fl][:,::-1]
        v_.append(y); f_.append(q+at); u_.append(VU[CB+j][q]); w_.append(WW.take(CB+j)); c_.append(CN[j]); m_.append(np.full(len(q),3 if a in SK else 4)); at+=len(y)
    v_,f_,u_,c_=map(np.concatenate,(v_,f_,u_,c_)); w_=slim.join(w_); mi=np.concatenate(m_)
    o=mk(f'SKM_Cat_LOD{n_}',v_,f_,u_,mi,w_,['CAT_Body','CAT_Head','EYE','EYE_Trans','CAT_Mustache']); o.data.normals_split_custom_set_from_vertices(c_.tolist()); LOD.append(o); print('cards, lighter version',n_,'has',len(f_),'triangles instead of',len(F))
