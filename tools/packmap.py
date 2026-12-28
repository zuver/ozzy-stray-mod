"""packmap.py: where Stray's backpack covers him (ozzy_src/packmap.npz, measured by tools/dev/baginfo.py) as the picture his materials read -> build/tex/T_OzzyPack.png. Red: how strongly his fur is pressed there, green: how far from the axis of his trunk it may stand, 255 = 12 cm"""
import os,numpy as np; from PIL import Image
R=os.environ['OZZY_HOME']; D=np.load(R+'/ozzy_src/packmap.npz'); g=lambda a,k:np.uint8(np.clip(a*k,0,1)*255+.5); M,O=g(D['M'],1),g(D['R'],1/12)
Image.fromarray(np.stack([M,O,0*M],2)).save(R+'/build/tex/T_OzzyPack.png'); print('backpack map',M.shape,'covered %.0f%%'%(100*(M>127).mean()))
