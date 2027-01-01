"""plant.py: his forepaws stay on the ground when he sits. His back is a quarter shorter than that of Stray's cat; when he sits it stands up steeply, and the shorter back let his chest and forelegs down, his paws nearly 4 cm into the ground.
So his forelegs follow the bones of his thighs a little: those turn up when he sits and lift the paws, and while he walks they hardly move them. Measured with tools/dev/ingame.py: sitting 4.4 -> 1.7 cm deep (Stray's cat 0.7), standing 0.6 as before, curled up half a centimetre above the ground; his steps shift by at most 1.5 cm"""
import numpy as np, slim
ss=lambda a,b,x:(lambda y:y*y*(3-2*y))(np.clip((x-a)/(b-a),0,1))
SHARE,FULL,NONE=.12,6.5,15.      # how much they follow, below this height fully and above that one not at all
DOWN=.5      # his soles stood 2 to 3 mm above the ground (Stray's cat too, but its claws reach down): in the sun a strip of light and a dark shadow edge showed under every paw. Down by this much they touch it; SHARE was .10 before and makes up for it when he sits
def lower(p): p=np.asarray(p,float).copy(); p[...,2]-=DOWN*(1-ss(2.,10.,p[...,2])); return p      # skin and fur alike: the paws as a whole, the lower legs grow by as much
def legs(S):      # the bones of both forelegs
    n=S['names']; o={n.index('shoulder_l'),n.index('shoulder_r')}
    for i,p in enumerate(S['parents']):
        if p in o: o.add(i)
    return np.array(sorted(o))
def apply(P,W,S):
    """P: points of his skin, z up; W: their weights, one row each -> new weights"""
    l=legs(S); t=[S['names'].index(b) for b in ('Left_Thigh','Right_Thigh')]; a=SHARE*W[:,l].sum(1)*(1-ss(FULL,NONE,P[:,2])); W=W*(1-a[:,None])
    for b in t: W[:,b]+=a/2
    slim.FIRST[:]=np.array(t),l      # his toes hang on eight bones already, all a point can have: without this the thighs would be dropped there and his toes would stay down
    print('forelegs that follow his thighs: points',int((a>.001).sum()),'most %.2f'%a.max()); return W
