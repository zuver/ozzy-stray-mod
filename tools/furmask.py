"""where the short fur under his coat grows on his face, and where Stray's backpack and its straps lie on him: two smooth fields over his body, kept as a few numbers in ozzy_src/furmask.json"""
import os,json,numpy as np
K=json.load(open(os.environ['OZZY_HOME']+'/ozzy_src/furmask.json'))
def terms(q,n,s):
    x,y,z=np.abs(q[:,0])/s[0],(q[:,1]-s[1])/s[2],(q[:,2]-s[3])/s[4]; return np.stack([x**i*y**j*z**k for i in range(n+1) for j in range(n+1) for k in range(n+1) if i+j+k<=n],1)
def face(q): k=K['face']; return np.where(q[:,1]<-14,np.clip(terms(q,k['n'],k['s'])@np.array(k['c']),0,1),0)
def pack(q): k=K['pack']; return (q[:,1]>=-15)&(q[:,1]<2)&(terms(q,k['n'],k['s'])@np.array(k['c'])>.5)
