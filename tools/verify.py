import os; OZ=os.environ['OZZY_HOME']      # folders come from env.sh and local.env
import sys; sys.path.insert(0,OZ+'/tools')
import numpy as np
from cookedmesh import load
from ue import names
K=OZ+'/Hk_project/Saved/Cooked/'+os.environ['OZZY_TARGET']+'/Hk_project/Content/Character/Cat/Mesh/'
for f in ('SKM_Cat','Cat_Furmesh'):
    a,b=load(OZ+f'/orig/Mesh/{f}.uasset'),load(K+f+'.uasset')
    import shorten; a['local']=shorten.scaled(a,float(np.load(OZ+'/build/shorten.npz')['k']))
    print('==',f,'names+order same:',a['names']==b['names'],'parents same:',a['parents']==b['parents'])
    if a['names']==b['names']:
        qa,qb=a['local'][:,:4],b['local'][:,:4]; ang=np.degrees(2*np.arccos(np.clip(np.abs((qa*qb).sum(1)),0,1))); dt=np.linalg.norm(a['local'][:,4:7]-b['local'][:,4:7],axis=1); i,j=ang.argmax(),dt.argmax()
        print('  max rotation error',ang[i].round(3),a['names'][i],'| max offset error',dt[j].round(4),a['names'][j],'| scale err',np.abs(a['local'][:,7:]-b['local'][:,7:]).max().round(5))
    for t,m in (('orig',a),('ozzy',b)): print('  ',t,'bbox',m['pos'].min(0).round(1),m['pos'].max(0).round(1),'verts',len(m['pos']),'sections',[(s['mat'],s['tris'],len(s['bonemap']),s['mx']) for s in m['secs']])
    m=b; fn=np.cross(m['pos'][m['tri'][:,1]]-m['pos'][m['tri'][:,0]],m['pos'][m['tri'][:,2]]-m['pos'][m['tri'][:,0]]); print('   winding ozzy',np.sign((fn*m['nor'][m['tri'][:,0]]).sum(1)).mean().round(2)); m=a; fn=np.cross(m['pos'][m['tri'][:,1]]-m['pos'][m['tri'][:,0]],m['pos'][m['tri'][:,2]]-m['pos'][m['tri'][:,0]]); print('   winding orig',np.sign((fn*m['nor'][m['tri'][:,0]]).sum(1)).mean().round(2))
