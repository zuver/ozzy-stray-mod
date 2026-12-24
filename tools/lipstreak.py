"""The white patch on the left corner of Ozzy's chin (his own left, +x), just under the lip. Traced from his photos (1.4 to 1.6 cm off the middle, 0.7 cm wide,
from the lip line to 0.9 cm below it) ; seen from below it carries on back along the jaw, then a small second fleck. Works in the reshaped head's frame (cm)"""
import numpy as np
C=np.array([1.50,21.70])
def streak(p):
    x,y,z=np.asarray(p,float).T; a=(x-C[0]-.22*(z-C[1]))/.36; b=(z-C[1])/.40; main=np.exp(-(a*a+b*b)**1.5)*np.clip((-23.1-y)/.5,0,1)
    back=np.exp(-(((x-1.98)/.35)**2+((z-21.45)/.33)**2)**1.5)*np.clip((-22.5-y)/.4,0,1)*.8          # runs back along the jaw
    fleck=np.exp(-(((y+22.15)/.28)**2+((z-21.1)/.20)**2)**1.5)*(x>1.6)*.45
    return np.maximum(np.maximum(main,back),fleck)
