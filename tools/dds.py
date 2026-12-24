"""decode cooked DXT1/DXT5 textures to numpy"""
import struct,os,numpy as np
def tex(p):
    u=open(p+'.uexp','rb').read(); i=u.find(b'PF_'); f=u[i:i+16].split(b'\0')[0].decode(); x,y,_=struct.unpack_from('<3i',u,i-16); d=open(p+'.ubulk','rb').read(); bs=8 if 'DXT1' in f else 16
    b=np.frombuffer(d,'u1',x*y//16*bs).reshape(-1,bs); c=b[:,-8:]; e=c[:,:4].copy().view('<u2').astype(int); ix=c[:,4:].copy().view('<u4')[:,0]
    q=np.stack([(e>>11)/31,((e>>5)&63)/63,(e&31)/31],-1); A,B=q[:,0],q[:,1]; f4=((e[:,0]>e[:,1])|(bs==16))[:,None]; pal=np.stack([A,B,np.where(f4,(2*A+B)/3,(A+B)/2),np.where(f4,(A+2*B)/3,0)],1)
    n=len(b); t=pal[np.arange(n)[:,None],(ix[:,None]>>(2*np.arange(16)))&3]
    if bs==16:
        a0,a1=b[:,0].astype(float),b[:,1].astype(float); g=(a0>a1)[:,None]; k=np.arange(1,7); r8=np.concatenate([a0[:,None],a1[:,None],((7-k)*a0[:,None]+k*a1[:,None])/7],1); k5=np.arange(1,5); r6=np.concatenate([a0[:,None],a1[:,None],((5-k5)*a0[:,None]+k5*a1[:,None])/5,np.zeros((n,1)),np.full((n,1),255.)],1); al=np.where(g,r8,r6)
        bits=np.zeros(n,'u8'); 
        for j in range(6): bits|=b[:,2+j].astype('u8')<<np.uint64(8*j)
        ai=((bits[:,None]>>(3*np.arange(16)).astype('u8'))&np.uint64(7)).astype(int); t=np.concatenate([t,(al[np.arange(n)[:,None],ai]/255)[...,None]],-1)
    ch=t.shape[-1]; return t.reshape(y//4,x//4,4,4,ch).transpose(0,2,1,3,4).reshape(y,x,ch)
