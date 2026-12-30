"""Ozzy's whiskers, traced one by one from his photos (2975 and 7943). cm outward from the middle of his face, and up. his two sides differ"""
import numpy as np; from scipy.interpolate import CubicSpline
LEFT=[[(1.75,23.39),(3.06,23.43),(4.23,23.28),(4.79,23)],
 [(1.75,23.33),(3.45,23.04),(5.25,22.24),(7.01,21.13),(8.02,19.7)],
 [(1.96,23.49),(4.05,23.16),(5.44,22.34),(6.39,21.18),(6.74,19.96)],
 [(1.96,22.97),(4.05,22.66),(5.26,22.03),(6.11,20.68),(6.69,18.88)],
 [(2.28,23.18),(4.35,22.56),(5.9,21.38),(6.5,19.62)],
 [(1.86,22.97),(4.04,22.36),(5.51,21.1),(5.99,20.03),(5.88,18.83)],
 [(1.75,22.87),(3.94,22.26),(5.13,21.08),(5.58,20.01),(5.41,18.55)],
 [(2.17,22.97),(4.05,22.25),(5.7,20.9),(6.26,19.67)],
 [(1.86,22.76),(3.65,22.14),(4.59,21.31),(5.29,20.24)],
 [(2.17,22.76),(3.07,22.29),(3.65,21.83)],
 [(1.44,22.55),(2.65,21.8),(4,21.1)],
 [(1.55,22.45),(2.45,21.49),(3.02,20.46)],
 [(1.75,22.55),(2.65,21.5),(3.42,20.57)],
 [(2.38,23.28),(4.64,22.87),(6.29,21.98),(7.28,20.66)],
 [(1.55,23.18),(2.96,23.13),(3.93,22.87)],
 [(1.65,22.71),(2.86,22.21),(3.92,21.57),(4.57,20.94)],
 [(2.48,22.87),(4.26,22.14),(5.45,20.95)]]
RIGHT=[[(1.99,23.59),(4.06,23.67),(5,23.7),(5.87,23.93)],
 [(1.99,23.44),(4.06,23.36),(5.73,23.23),(7.21,22.54)],
 [(2.1,23.39),(4.25,23.16),(5.72,22.35),(6.71,21.01),(7.06,19.22)],
 [(2.1,23.49),(5,23.3),(6.86,22.14),(7.71,20.83)],
 [(2.31,23.39),(5.02,23.09),(6.79,21.93),(7.08,20.34),(6.84,19.16)],
 [(2.1,23.18),(4.63,22.68),(6.17,22.08),(6.83,21.19)],
 [(1.79,23.07),(4.04,22.67),(6.33,22.11)],
 [(1.99,22.87),(5,22.5),(7.99,22.11)],
 [(1.68,22.76),(4.03,21.97),(5.4,21.09),(5.98,20.21),(6.07,19.26)],
 [(1.68,22.66),(3.75,21.95),(5.21,20.89),(5.76,19.56)],
 [(1.79,22.45),(3.55,21.44),(4.94,20.47),(5.71,19.61)],
 [(1.68,22.45),(3.06,21.52),(4.11,21.19)],
 [(1.58,22.34),(2.47,21.68),(3.43,20.76)],
 [(2.1,22.76),(4.06,22.15),(6.17,21.59)],
 [(2.1,22.76),(3.09,22.2),(3.94,21.55)],
 [(1.58,23.07),(2.97,22.93),(4.03,22.77)],
 [(2.41,23.07),(4.46,22.76),(5.93,22.24),(6.7,21.44)]]
# over the eyes: they all leave from one small spot above the inner half of the eye
LEFT_BROW=[[(1.52,27.5),(1.74,27.8),(2.06,28.13),(2.42,28.35),(2.81,28.46),(3.08,28.51),(3.36,28.48),(3.67,28.36),(3.96,28.15),(4.17,27.95),(4.43,27.73),(4.54,27.63)],
 [(1.58,27.33),(1.85,27.75),(2.17,28.08),(2.53,28.32),(2.89,28.42),(3.25,28.45),(3.53,28.39),(3.84,28.22),(4.04,28.05),(4.22,27.78),(4.48,27.45),(4.63,27.28)],
 [(1.67,27.33),(1.91,27.73),(2.26,28.07),(2.65,28.33),(2.95,28.42),(3.31,28.44),(3.59,28.37)],
 [(1.55,27.27),(1.76,27.72),(1.94,28.09),(2.07,28.23),(2.13,28.45),(2.08,28.61),(1.99,28.7)],
 [(1.59,26.95),(1.78,27.15),(2.06,27.25),(2.37,27.28),(2.68,27.23),(3.05,27.08),(3.42,26.95),(3.81,26.86),(3.98,26.82)],
 [(1.53,26.8),(1.76,26.95),(1.9,26.96),(1.99,26.86),(2.13,26.64)]]
RIGHT_BROW=[[(1.34,27.51),(1.67,28.56),(2.02,29.43),(2.13,30.38),(2.01,31.32),(1.66,31.87)],
 [(1.42,27.69),(1.64,28.08),(1.95,28.46),(2.34,28.77),(2.73,29.01)],
 [(1.39,27.36),(1.64,27.79),(1.92,28.11),(2.2,28.34),(2.56,28.51),(3.2,28.61),(3.64,28.71),(4.05,28.9)],
 [(1.46,27.45),(1.77,27.88),(2.13,28.25),(2.41,28.45),(2.74,28.56),(3.08,28.6)],
 [(1.53,27.16),(1.76,27.52),(2.12,27.92),(2.48,28.17),(2.92,28.36),(3.36,28.47),(4,28.52),(4.46,28.56),(4.99,28.57)],
 [(1.52,27.1),(1.84,27.43),(2.12,27.59),(2.62,27.74),(3.18,27.85),(3.57,27.99),(3.90,28.17),(4.22,28.42),(4.50,28.72)],
 [(1.4,26.88),(1.57,27.01),(1.74,27.03),(1.9,26.94),(2.1,26.79)]]
# short and very fine, not all of them white: three on either side of his chin and a few below the corners of his mouth (2975, 8722, 7997)
LEFT_FINE=[[(.55,22.05),(.78,21.62),(1.08,21.3),(1.45,21.03),(1.92,20.75)],[(.58,21.9),(.74,21.5),(.86,21.1)],[(.95,21.55),(1.2,21.2),(1.6,20.95)],
 [(1.,22.95),(1.3,22.62),(1.48,22.2)],[(1.5,22.3),(1.62,22.),(1.68,21.55)],[(1.64,22.25),(1.8,21.92),(1.92,21.5)],[(1.95,22.3),(2.22,21.8),(2.32,21.2),(2.33,20.85)],[(1.45,22.55),(1.75,22.15),(1.98,21.75),(2.08,21.4)],[(2.4,22.),(2.62,21.5),(2.68,20.9),(2.72,20.3)]]
RIGHT_FINE=[[(.55,22.),(.78,21.68),(1.1,21.35),(1.42,21.08),(1.78,20.85)],[(.62,21.8),(.9,21.52),(1.2,21.25),(1.5,21.)],[(.68,21.7),(.8,21.35),(.92,21.05)],
 [(1.38,22.52),(1.65,22.2),(1.9,21.85),(2.03,21.5)],[(1.5,22.35),(1.72,22.),(1.85,21.6)],[(1.45,22.2),(1.6,21.9),(1.66,21.55)],[(2.12,22.1),(2.38,21.75),(2.6,21.4),(2.72,21.2)],[(2.06,21.5),(2.18,21.),(2.22,20.5)]]
def trace(t,n):
    """n points along a traced whisker, closer together where it bends. returns the points and how far along each one is"""
    t=np.array(t,float); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]; l=np.linspace(0,a[-1],200); p=CubicSpline(a,t,bc_type='natural')(l); h=np.unwrap(np.arctan2(*np.gradient(p,axis=0).T)); c=np.r_[0,np.cumsum(np.diff(l)+1.3*np.abs(np.diff(h)))]; k=np.interp(np.linspace(0,c[-1],n),c,l)
    return np.stack([np.interp(k,l,p[:,i]) for i in (0,1)],1),k
def make(skin,n=10):
    """skin: points of his head (his left +x, forward -y, up z). returns the whiskers as strands of n points, how thick each is, and which stand over the eyes"""
    g=[]; w=[]; b=[]
    for s,side,brow in ((1,LEFT,0),(-1,RIGHT,0),(1,LEFT_BROW,1),(-1,RIGHT_BROW,1)):
        f=skin[(skin[:,1]<-19)&(skin[:,2]>24)] if brow else skin[skin[:,1]<-22.5]
        for t in side:
            if not brow: r=np.array(t[0],float); e=np.array(t[1],float)-r; t=[tuple(r-.35*e/np.linalg.norm(e))]+list(t)      # the first few millimetres are hidden in his fur
            p,l=trace(t,n); d=np.hypot(f[:,0]-s*p[0,0],f[:,2]-p[0,1]); y0=f[np.argsort(d)[:6],1].min(); out=.95*(1-np.exp(-l/2.6)) if brow else .26*l
            g.append(np.stack([s*p[:,0],y0+(0 if brow else .10)-out,p[:,1]],1)); w.append(np.interp(l[-1],[2,8],[.75,1.15])); b.append(brow)
    return np.array(g),np.array(w),np.array(b,bool)
def thinner(g,b):
    """how many steps thinner than the thickest each whisker is, a fifth each: the long ones are the thickest, and no two neighbours are alike (2975, 7997). Those over his eyes stand so close together that the game blurs them into one band unless they are half as thick"""
    l=np.linalg.norm(np.diff(g,axis=1),axis=2).sum(1); return np.where(b,3+(l<3.),1+(l<6.5)+(l<4.)+(np.arange(len(g))%3==1))
def fan(seed=4301,n=7):
    """the faint hairs that fan out over his chin, n on each side, from below his mouth down and outward (7943, 7997; fewer of them show in 2975 and 8722). They start at any height and bend either way: in one row they looked like a brush"""
    r=np.random.default_rng(seed); o=[]
    for s in (0,1):
        t=[]
        for x in r.permutation(n):
            x=(x+r.uniform(0,1))/n*.95+.02; a=np.radians(4+48*x+r.normal(0,14)); L=r.uniform(.6,1.4); b=r.normal(.05,.28)*L; z=22.0-.16*x-r.uniform(0,.75); l=np.linspace(0,1,5); t.append([(x+L*q*np.sin(a)+b*q*q*np.cos(a),z-L*q*np.cos(a)+b*q*q*np.sin(a)) for q in l])
        o.append(t)
    return o
def fine(skin,n=10,chin=False):
    """chin: the fan of faint ones over his chin instead. the fine ones. returns them, how many steps thinner they are, and for each the point of his head it moves with: those on his chin go with his jaw, which chin.py puts .4 cm higher later on. They are the thinnest: two or three of them lie side by side and look like one stroke, which was 1.4 times as wide and twice as bright as in 2975"""
    g=[]; k=[]; o=[]; f=np.nonzero(skin[:,1]<-21.)[0]
    for s,side in zip((1,-1),fan() if chin else (LEFT_FINE,RIGHT_FINE)):
        for t in side:
            p,l=trace(t,n); c=p[0,0]<.97 and p[0,1]<22.2; d=np.hypot(skin[f,0]-s*p[0,0],skin[f,2]-p[0,1]+(.42 if c else 0)); q=f[np.argsort(d)[:6]]; q=q[np.argmin(skin[q,1])]; g.append(np.stack([s*p[:,0],skin[q,1]+.03-.24*l,p[:,1]],1)); k.append(6 if c else 4); o.append(q)
    return np.array(g),np.array(k),np.array(o)
def seat(v,skin,hs):
    """on the finished face (forward, left, up) every fine one starts at the skin again"""
    v=v.copy(); o=skin-hs; f=o[o[:,0]>20.5]
    for i in range(len(v)): r=v[i,0].mean(0)-hs; d=np.hypot(f[:,1]-r[1],f[:,2]-r[2]); v[i,...,0]+=f[np.argsort(d)[:6],0].max()-.03-r[0]
    return v
