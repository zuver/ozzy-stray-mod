"""reads a cooked UE 4.27 animation (per-track compression): tracks(file) finds each bone's data, keys() decodes it"""
import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys,struct; sys.path.insert(0,OZ+'/tools'); import numpy as np; from ue import bones
SK=bones(OZ+'/orig/Mesh/SKL_Cat.uasset'); NM=[b[0] for b in SK]
def header(h): return h&0xFFFFFF,(h>>24)&15,(h>>28)&15
def keys(u,o,rot,lim=400):
    if o<0: return np.array([[0,0,0,1.]]) if rot else np.zeros((1,3))
    n,fl,kf=header(struct.unpack_from('<I',u,o)[0]); q=o+4; ch=[i for i in range(3) if fl>>i&1]; m=min(n,lim)
    if kf==6: v=np.zeros((1,3)); 
    elif kf==1: 
        c=ch or [0,1,2]; r=np.frombuffer(u,'<f4',m*len(c),q).reshape(m,-1); v=np.zeros((m,3)); v[:,c]=r
    elif kf==2:
        c=ch or [0,1,2]; r=np.frombuffer(u,'<u2',m*len(c),q).reshape(m,-1).astype(float); v=np.zeros((m,3)); v[:,c]=(r-32767)/32767 if rot else (r-255)/(255>>7) if 0 else (r-32767)/32767*128
    elif kf==3:
        mn=np.zeros(3); rg=np.zeros(3)
        for i in ch or [0,1,2]: mn[i],rg[i]=struct.unpack_from('<2f',u,q); q+=8
        r=np.frombuffer(u,'<u4',m,q); v=np.stack([(r>>21)/1023.-1,((r>>10)&2047)/1023.-1,(r&1023)/511.-1],1)*rg+mn if rot else np.stack([(r&1023)/511.-1,((r>>10)&2047)/1023.-1,(r>>21)/1023.-1],1)*rg+mn
    elif kf==4: r=np.frombuffer(u,'<u4',m,q); v=np.stack([(r>>21)/1023.-1,((r>>10)&2047)/1023.-1,(r&1023)/511.-1],1)
    else: raise ValueError(('format',kf))
    if rot: return np.c_[v,np.sqrt(np.clip(1-(v*v).sum(1),0,1))]
    return v
def tracks(p):
    u=open(p[:-6]+'uexp','rb').read(); best=None
    for a in range(0,len(u)-8):      # the track table: count, then rising skeleton bone numbers
        n=int.from_bytes(u[a:a+4],'little')
        if not 30<n<=len(NM) or a+4+4*n>len(u): continue
        t=np.frombuffer(u,'<i4',n,a+4)
        if t[0]==0 and (np.diff(t)>0).all() and t[-1]<len(NM): best=(a,n,t); break
    if not best: raise ValueError('no track table')
    a,n,t=best
    for b in range(a+4+4*n,len(u)-8*n):      # the offsets: two per track, rising
        o0=int.from_bytes(u[b:b+4],'little',signed=True)
        if o0 not in (0,-1): continue
        o=np.frombuffer(u,'<i4',2*n,b); g=o[o>=0]
        if len(g)>n//2 and g[0]==0 and (np.diff(g)>0).all() and (g%4==0).all() and g[-1]<len(u): break
    else: raise ValueError('no offsets')
    o2=np.frombuffer(u,'<i4',2*n,b+4)      # the table proper starts one number later (checked: every bone's position then matches Stray's skeleton)
    for base in range(b+8*n,b+8*n+8*n+4,4):      # the key data starts after the (optional) scale offsets
        try:
            hs=[header(struct.unpack_from('<I',u,base+int(x))[0]) for x in g]
            if all(1<=h[0]<20000 and 1<=h[2]<=6 for h in hs): return u,base,{NM[i]:(int(o2[2*k]),int(o2[2*k+1])) for k,i in enumerate(t)}
        except struct.error: pass
    raise ValueError('no key data')
