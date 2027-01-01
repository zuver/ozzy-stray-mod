"""how far each joint of Ozzy's skeleton sits from Stray's, in its parent -> build/joints.txt, one line each: name x y z"""
import sys,os,struct,re,numpy as np
from lod import bones
def ref(p):
    u=open(p[:-6]+'uexp','rb').read(); B=bones(p); nb=len(B)
    for m in re.finditer(struct.pack('<i',nb),u):
        a=m.start()+4
        if a+12*nb<len(u) and struct.unpack_from('<i',u,a+8)[0]==-1 and struct.unpack_from('<i',u,a+12*nb)[0]==nb: break
    T=np.frombuffer(u,'<f4',10*nb,a+12*nb+4).reshape(nb,10); return [b if isinstance(b,str) else b[0] for b in B],T
X=os.environ['OZZY_STRAY_FILES']+'/x/Hk_project/Content/Character/Cat/Mesh/SKM_Cat.uasset'; O='Hk_project/Saved/Cooked/'+os.environ['OZZY_TARGET']+'/Hk_project/Content/Character/Cat/Mesh/SKM_Cat.uasset'
a,A=ref(X); b,B=ref(O); assert a==b,(len(a),len(b)); d=B[:,4:7]-A[:,4:7]; q=np.minimum(abs(A[:,:4]-B[:,:4]).max(1),abs(A[:,:4]+B[:,:4]).max(1)); L=[]
for i,n in enumerate(a):
    if np.linalg.norm(d[i])>.003: L.append('%s %.5f %.5f %.5f'%(n,*d[i])); print(L[-1],'| stock',A[i,4:7].round(3),'ratio',round(float(np.linalg.norm(B[i,4:7])/max(1e-6,np.linalg.norm(A[i,4:7]))),3))
print('largest turn',q.max(),'scale',abs(A[:,7:]-B[:,7:]).max()); open('build/joints.txt','w').write('\n'.join(L)+'\n')
