import bpy,sys,struct,numpy as np
C,OUT=sys.argv[sys.argv.index('--')+1:]
def dec(p,size):
    u=open(p+'.uexp','rb').read(); i=u.find(b'PF_'); x,y,_=struct.unpack_from('<3i',u,i-16); d=open(p+'.ubulk','rb').read(); o=0
    while x>size: o+=x*y//2; x//=2; y//=2
    b=np.frombuffer(d,'u1',x*y//2,o).reshape(-1,8); c=b[:,:4].copy().view('<u2').astype(int); ix=b[:,4:].copy().view('<u4')[:,0]
    e=np.stack([(c>>11)/31,((c>>5)&63)/63,(c&31)/31],-1); a,b_=e[:,0],e[:,1]; f=(c[:,0]>c[:,1])[:,None]; p4=np.stack([a,b_,np.where(f,(2*a+b_)/3,(a+b_)/2),np.where(f,(a+2*b_)/3,0)],1)
    k=(ix[:,None]>>(2*np.arange(16)))&3; t=p4[np.arange(len(p4))[:,None],k].reshape(y//4,x//4,4,4,3).transpose(0,2,1,3,4).reshape(y,x,3); return t
ims=[]
for n in ('export/Cat_furmesh_FurGrowth','export/Cat_furmesh_CO','export/CAT_Head_LP'):
    t=dec(C+'/Texture/'+n,512); ims.append(t); print(n,'RGB percentiles',np.percentile(t.reshape(-1,3),[5,50,95],axis=0).round(2).tolist())
g=ims[0]; sheet=np.concatenate([np.concatenate([np.repeat(g[...,[k]],3,2) for k in range(3)],1),np.concatenate([ims[1],ims[2],g],1)],0)
im=bpy.data.images.new('s',sheet.shape[1],sheet.shape[0]); im.pixels.foreach_set(np.concatenate([sheet,np.ones(sheet.shape[:2]+(1,))],2)[::-1].astype('f4').ravel()); im.filepath_raw=OUT; im.file_format='PNG'; im.save()
