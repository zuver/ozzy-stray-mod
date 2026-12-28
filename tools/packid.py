"""packid.py: gives the stand-in for Stray's backpack setting (ue_pack.py) the number Stray's own has, read from the player's copy of Stray. The game finds the setting by this number"""
import os,struct,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from exports import parse
R=os.environ['OZZY_HOME']; X=os.environ['OZZY_STRAY_FILES']+'/x/Hk_project/Content/Character/Cat/Fur/MC_CatFur'; O=R+'/Hk_project/Content/Character/Cat/Fur/MC_CatFur.uasset'
def at(b,N):      # where the 16 bytes of StateId stand: tag, type, size, Guid, no id of its own
    q=b.index(struct.pack('<4i',N.index('StateId'),0,N.index('StructProperty'),0)+struct.pack('<2i',16,0)+struct.pack('<2i',N.index('Guid'),0)+b'\0'*17); return q+49
N=list(parse(X+'.uasset')[1]); u=open(X+'.uexp','rb').read(); a=at(u,N); his=u[a:a+16]; b=bytearray(open(O,'rb').read())

def uncooked(b):      # the names in a file saved by the editor
    q=20; n,=struct.unpack_from('<i',b,q); q+=4+20*n+4; k,=struct.unpack_from('<i',b,q); q+=4+k+4; n,q=struct.unpack_from('<2i',b,q); o=[]
    for _ in range(n): k,=struct.unpack_from('<i',b,q); o.append(b[q+4:q+3+k].decode()); q+=8+k
    return o
q=at(b,uncooked(b)); old=bytes(b[q:q+16]); b[q:q+16]=his; open(O,'wb').write(b); print('backpack setting',old.hex(),'->',his.hex())
