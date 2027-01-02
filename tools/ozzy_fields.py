"""Ozzy's coat, described as functions of rest-pose position (cm, facing -Y, +Z up, his right = -X).
Everything here is measured from Reference/Ozzy: markings, coat length, flow."""
import numpy as np
EYE=np.array([1.98,-22.6,25.91])
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
_r=np.random.default_rng(7); _g=nrm(_r.normal(size=(24,3))); _p=_r.uniform(0,6.28,24)
# eye opening seen from the front, in cm, measured from photos (eye spacing 3.95 cm)
HW,HU,HL,TILT=.80,.28,.57,np.radians(18)
def aperture(th):
    """radius of the opening in direction th (already un-tilted, +u to the outer corner); the upper lid hangs low over the inner half"""
    r=np.linspace(.02,1.2,240)[:,None]; u,v=r*np.cos(th)[None],r*np.sin(th)[None]; k=np.clip(1-(np.abs(u)/HW)**2.1,0,None); inside=(v<HU*k**.68*(1+.30*u/HW))&(v>-HL*k**.62*(1-.10*u/HW)); return .02+(1.18/239)*np.maximum(inside.sum(0)-1,0)
def lid_gap(p):
    """cm of skin between p and the edge of the eyelids"""
    ax=np.abs(p[:,0]); u,v=ax-EYE[0],p[:,2]-EYE[2]; g=np.full(len(p),9.); m=(np.hypot(u,v)<2)&(p[:,1]<EYE[1]+.9); g[m]=np.hypot(u,v)[m]-aperture(np.arctan2(v,u)[m]-TILT); return g
def noise(p,f):
    """cheap smooth 3D noise in about [-1,1]"""
    q=p@_g.T*f*(1+.35*np.arange(24)%1.7)[None]+_p; return np.sin(q).sum(1)/5.0
def regions(p):
    x,y,z=p.T; ax=np.abs(x); r={}
    tail=ss(16.5,18.5,y)*(z>22); r['tail']=tail
    head=np.maximum(ss(-15.2,-18.0,y)*ss(20.2,21.6,z),(y<-20.5)*1.); r['head']=head
    r['face']=ss(-20.3,-22.6,y)*head
    r['ear']=head*ss(29.6,31.0,z)*ss(1.4,2.2,ax)
    r['fleg']=ss(12.8,9.5,z)*(y<1)*(1-head); r['hleg']=ss(13.5,9.5,z)*(y>1)*(1-tail)
    r['paw']=ss(3.0,1.6,z)
    r['tailt']=np.clip((y-15)/17.7,0,1)*tail
    r['neck']=ss(-8.5,-12.5,y)*(1-head)*(z>12)
    r['under']=ss(17.5,13.5,z)*(1-np.maximum(r['fleg'],r['hleg']))*(1-tail)
    return r
# ---------------------------------------------------------------- markings
def socks(p):
    """his four socks, no two alike (5696, 6273, 7989, and the floor-level video RingVideo_20261003): right fore white to just under the elbow, higher behind; left fore a mitten;
    left hind the toes, lower at the heel; right hind white all round to 4 cm or so, then only up the front to the hock, with black running down behind it, and from there a stripe that narrows to a point some 4 cm up the front and the inside of his shin (3412, IMG_6993 at 11.6 s)"""
    x,y,z=p.T; n=noise(p,1.1)*.5+noise(p,2.6)*.35; fore=y<0; hind=y>1; r=x<-.8; l=x>.8
    zs=np.arange(1,10); f=np.interp(z,zs,[7.6,8.1,11.5,12.3,13.,13.4,12.9,12.1,10.9]); b=(y-f)/(np.interp(z,zs,[12.9,14.,15.1,16.1,17.1,17.7,17.7,17.1,16.6])-f)+.30*n      # 0 at the front of the hind leg, 1 at its back
    hr=7.5-ss(.30,.80,b)*(1.5+2.9*ss(-5.0,-6.4,x))
    o=np.interp(z,[7,9,10,11],[-5.9,-5.6,-5.4,-5.])-x; shin=ss(.10,-.10,b+.22*ss(-.1,1.1,o)-np.interp(z,[6.5,8.,9.5,11.],[.50,.40,.26,.06]))*ss(.5,-.5,z-(10.5+.6*n))*ss(6.2,6.8,z)      # o: how far to the outside of the middle of the shin
    return np.maximum.reduce([fore*r*ss(.35,-.35,z-(7.8+.35*n+.30*(y+8.2))),fore*l*ss(.3,-.3,z-(2.1+.30*n-.10*(y+9))),hind*r*np.maximum(ss(.45,-.45,z-(hr+.5*n)),shin),hind*l*ss(.3,-.3,z-(3.2-1.4*ss(9.5,13.,y)+.25*n))])
def sockline(p):
    """True where his legs are white in the end, with a hard edge (sockedge.py, make_tex.py). socks() is where the coat was dealt white and fades out; the stripe up his right shin fell apart into single hairs there.
    In 3412 and in video 6993 it is solid white, a good third as wide as the leg, and ends round some 4 cm above the hock"""
    x,y,z=p.T; n=noise(p,1.1)*.5+noise(p,2.6)*.35; zs=np.arange(1,10); f=np.interp(z,zs,[7.6,8.1,11.5,12.3,13.,13.4,12.9,12.1,10.9]); b=(y-f)/(np.interp(z,zs,[12.9,14.,15.1,16.1,17.1,17.7,17.7,17.1,16.6])-f)+.10*n
    hr=7.5-ss(.30,.80,b)*(1.5+2.9*ss(-5.0,-6.4,x)); o=np.interp(z,[7,9,10,11],[-5.9,-5.6,-5.4,-5.])-x; shin=(b+.30*ss(-.1,1.1,o)<np.interp(z,[6.5,8.,9.2,10.1,10.7,11.],[.52,.46,.38,.28,.14,-.1]))&(z>6.)&(z<11.)&(b>-.45)&(o<1.3)
    return np.where((y>1)&(x<-.8),(z<hr+.35*n)|shin,socks(p)>.5)
def white(p):
    """1 where the coat is white"""
    x,y,z=p.T; n=noise(p,1.1)*.5+noise(p,2.6)*.35; w=np.zeros(len(p)); R=regions(p); body=1-R['head']
    w=np.maximum(w,socks(p))
    w=np.maximum(w,bib(p))
    # white in patches along the belly
    bel=ss(14.2,13.0,z)*ss(.5,-.4,np.abs(x+.3)-(1.9+.8*n))*body*ss(-7,-5,y)*ss(12,10,y)*(noise(p,.55)>-.25); w=np.maximum(w,bel)
    return np.clip(w,0,1)
def bib(p):
    """how white his throat and chest are, traced from 7997 on a centimetre grid: a point under the chin that widens to about 5 cm within 2 cm below it (2975, 8722, 7943); on his left it stops halfway down, on his right it keeps its width almost to the forelegs"""
    x,y,z=p.T; n=noise(p,1.1)*.5+noise(p,2.6)*.35; Z=[10.8,11.6,12.6,14.0,15.4,16.4,17.7,18.8,19.7,20.3,20.8]
    a=np.interp(z,Z,[-1.3,-2.55,-3.05,-3.30,-3.4,-3.4,-3.20,-2.85,-2.20,-1.20,.10]); b=np.interp(z,Z,[-1.0,-.50,-.25,.0,.50,1.95,2.95,2.90,2.40,1.60,.35]); c,h=(a+b)/2,(b-a)/2
    return ss(.60,-.60,np.abs(x-c)-(h+.8*n*np.minimum(h,1)))*ss(.05,.3,h)*ss(-9.0,-10.5,y)
# where the locks at the lower edge of his bib end: how far to his left, how high (7997)
POINTS=np.array([(-3.9,10.6),(-2.75,8.9),(-1.65,8.0),(-.55,9.0),(.42,11.0),(1.6,13.2),(2.8,13.7),(4.0,14.3)]); WIDTH=np.array([.5,.5,.5,.5,.17,.5,.5,.5])      # one thin lock hangs by itself in the dark gap (7997)
def biblow(x):
    """the height at which white hair ends: long at the middle of a lock, short between two"""
    return (POINTS[:,1]+3.6*(np.abs(np.asarray(x)[...,None]-POINTS[:,0])/WIDTH)**1.6).min(-1).clip(None,16.6)
def chest(p): x,y,z=p.T; return (y<-9)&(y>-23.3)&(z>11.3)&(z<21.4)
def throat(p): x,y,z=p.T; return (y<-9)&(y>-24.4)&(z>11.3)&(z<np.where(y<-20,22.4,21.6))
def under(p):
    """the white underneath him: a fan on his lower belly, from a point between his hind legs to nearly half way to his forelegs, a little more on his left (8444, 8930, 9359, 4433); a large patch in his left armpit, on his chest and not on the leg, which is black all round (IMG_0360, 4922, 7989), a small one in his right (7248, IMG_6968).
    These are the places the hair grows from; it lies backward, so the fan is seen about 2 cm further back"""
    x,y,z=p.T; n=noise(p,1.1)*.5+noise(p,2.6)*.35; h=np.interp(y,[-1.5,1.2,2.4,4.,6.5,8.8,10.6,11.8],[1.8,2.7,3.1,3.3,3.0,1.9,.9,.4]); c=np.interp(y,[2,7,11],[.35,.3,.1])      # no wider than the skin that faces the ground, and narrow between his hind legs, or it shows in his groin when one of them swings back
    e=lambda a,b,c_,u,v,w:np.sqrt(((x-a)/u)**2+((y-b)/v)**2+((z-c_)/w)**2)+.28*n
    return np.maximum.reduce([ss(.5,-.5,np.abs(x-c)-h-.7*n)*ss(-.5,.5,y+.6*n-1.5+2.4*np.exp(-((x-c)/2.4)**2))*ss(12.2,11.4,y)*ss(14.7,13.7,z)*(z>8.5),ss(1.15,.85,e(1.75,-6.9,12.7,1.35,3.5,1.6))*ss(11.6,12.1,z),ss(1.15,.85,e(-2.6,-5.5,12.0,1.4,1.8,1.8))])
def blaze(p):
    """chance that a hair on the face is white. Positions read off his photos:
    a salt-and-pepper wisp just above the eye line that thins out up the forehead, a greying bridge, and the patch under the nose"""
    x,y,z=p.T; ax=np.abs(x); f=(y<-19)&(ax<1.4)
    c=.08-.14*np.clip((z-25.8)/1.6,0,1); hw=.29+.05*ss(25.6,26.4,z)
    b=.80*np.exp(-(np.abs(x-c)/hw)**1.35)*ss(25.60,26.4,z)*ss(27.7,26.5,z)*(1+.6*noise(p,2.4))
    b=np.maximum(b,.13*np.exp(-((x+.10)/.24)**2)*ss(29.6,27.6,z)*ss(26.5,27,z))
    b=np.maximum(b,.042*ss(.60,.20,ax)*ss(23.95,24.1,z)*ss(25.3,24.5,z)*(y<-23))
    lip=.90*np.exp(-np.abs((x-.13)/.30)**3-np.abs((z-23.27)/.35)**3)*(y<-24.2)*(1+.5*noise(p,3.0)); b=np.maximum(b,lip)
    return np.clip(b*f,0,.96)
# ---------------------------------------------------------------- coat shape
def length(p):
    x,y,z=p.T; ax=np.abs(x); R=regions(p); H=R['head']
    L=np.full(len(p),5.0)
    L+=1.6*ss(23,17,z)*ss(-12,-6,y)                                # flanks
    L+=1.3*R['under']                                              # belly skirt
    L=L*(1-R['neck'])+R['neck']*(4.6+2.4*ss(23,17,z)*ss(-9.5,-12,y))    # nape shorter, chest long
    L=L*(1-.50*R['neck']*ss(1.3,2.6,ax)*ss(17.5,20.0,z)*ss(-9.5,-11.5,y))     # sides of the throat: short, or it fans out when he tucks his chin
    L=np.where((y>1),L+2.0*ss(10.5,15.5,y)*ss(8.5,12,z)*(1-R['tail']),L)     # britches
    t=R['tailt']; T=4.6+3.8*np.sin(np.clip(t*1.12,0,1)*np.pi*.72); L=L*(1-R['tail'])+T*R['tail']
    back=np.where(y<1,ss(-9.2,-7.0,y),ss(11.5,15.5,y))
    leg=np.maximum(R['fleg'],R['hleg']); lk=1.15+.17*np.clip(z,0,12)+back*.20*np.clip(z-2.0,0,9); L=L*(1-leg)+lk*leg
    L=L*(1-R['paw'])+(.85)*R['paw']
    # head: velvet on the muzzle, a shaggy brow, long cheeks that hide the real width of his skull, and the ruff
    d=np.linalg.norm(p-np.array([0,-25.6,23.9]),axis=1); h=.34+.36*ss(1.0,2.4,d)+.85*ss(2.3,5.2,d)+.35*ss(27.0,29.0,z)*(ax<3)
    side=ss(3.0,5.4,ax)*ss(29.3,27.6,z); h=h+1.7*side
    ruff=ss(-22.4,-18.4,y)*ss(28.0,24.0,z)*ss(1.5,4.2,ax+np.clip(23-z,0,3)); h=h+4.4*ruff
    h=np.where(z<22.4,h+2.2*ss(-24.9,-21.5,y),h)
    h=h*(.22+.78*ss(.10,.95,lid_gap(p)))
    h=h*(1-R['ear'])+.42*R['ear']; h=h+1.6*ss(-20.0,-17.0,y)*(1-R['ear'])
    return L*(1-H)+h*H
def lift(p):
    R=regions(p); x,y,z=p.T; a=.46+.10*R['under']
    a=a*(1-R['tail'])+.72*R['tail']; leg=np.maximum(R['fleg'],R['hleg']); a=a*(1-leg)+.40*leg
    ax=np.abs(x); a=a*(1-R['head'])+(.27+(.22*ss(2.2,5.0,ax)+.50*ss(-22.4,-18.6,y))*(1-R['ear']))*R['head']; return a
def flow(p,n):
    """unit growth direction in the skin's tangent plane"""
    x,y,z=p.T; ax=np.abs(x); sg=np.sign(x); R=regions(p); o=np.zeros_like(x)
    side=ss(27.0,20.0,z)
    f=np.stack([sg*.38*ss(0,2.5,ax)*(1-side),o+1.0-.25*side,-.12-.75*side],1)                      # trunk: back and down
    ch=(ss(-8.0,-11.5,y)*ss(24.5,21,z))[:,None]; f=f*(1-ch)+ch*np.stack([sg*.18,o-.10,o-1.0],1)      # chest: straight down
    br=(ss(11,15,y)*ss(24,20,z))[:,None]; f=f*(1-br)+br*np.stack([sg*.1,o+.35,o-1.0],1)
    leg=np.maximum(R['fleg'],R['hleg'])[:,None]; f=f*(1-leg)+leg*np.stack([o,o+.22,o-1.0],1)
    pw=R['paw'][:,None]; f=f*(1-pw)+pw*np.stack([o,o-.85,o-.5],1)
    tx=np.array([0,.58,.81]); tl=R['tail'][:,None]; f=f*(1-tl)+tl*tx[None]
    # head: radiates from the nose leather, up the bridge, out over the cheeks
    c=np.stack([o,o-26.0,o+24.1],1); h=nrm(p-c); h[:,0]*=.85-.65*ss(24.6,25.8,z)*ss(2.2,.6,ax); h[:,1]+=.35
    ck=(ss(26.5,23.0,z)*ss(-23.5,-20,y))[:,None]; h=h*(1-ck)+ck*np.stack([sg*.35,o+.75,o-.75],1)
    e=R['ear'][:,None]; h=h*(1-e)+e*np.stack([sg*.15,o+.12,o+1.0],1)
    H=R['head'][:,None]; f=f*(1-H)+nrm(h)*H
    f=f-(f*n).sum(1,keepdims=True)*n; return nrm(f)
def bare(p,n):
    """1 = no fur: nose leather, eye rims, pads, inside of the mouth"""
    x,y,z=p.T; ax=np.abs(x); q=p*np.array([1,1,1]); q=np.stack([ax,y,z],1); d=np.linalg.norm(q-EYE,axis=1)
    b=((d<1.29)|(lid_gap(p)<.12+.12*ss(2.1,1.3,ax)))*1.; b=np.maximum(b,nose(p))
    b=np.maximum(b,(z<.55)*(n[:,2]<-.55)); 
    b=np.maximum(b,(y<-21.0)*(np.abs(z-mouth_line(ax))<.08)*(ax<2.4))
    return b
def mouth_line(ax):
    """height of the gap between the lips"""
    return np.interp(ax,[0,.5,1.0,1.5,2.0,2.4,3.0],[22.46,22.35,22.23,22.45,22.80,22.98,23.10])
def nose(p):
    x,y,z=p.T; ax=np.abs(x); return (y<-25.2)*(z>23.34)*(z<24.10)*(ax<.09+.43*ss(23.36,23.82,z)-.12*ss(23.97,24.1,z))*1.
def nostril(p):
    """0..1 in the comma-shaped nostrils, low on the leather"""
    x,y,z=p.T; u=np.abs(x)-.31; v=z-23.70+.35*u; return np.exp(-(u/.155)**2-(v/.085)**2)*(y<-25)
def inner_ear(p,n):
    x,y,z=p.T; ax=np.abs(x); return regions(p)['ear']*(n[:,1]<-.15)
