"""A Little Further. 17th. One body frame for the level launch."""
from dune import *
ANCHOR=arr([-.814,.047,-1.916])
def shroud(t):
    a=.0283+.0191*fade(2694.,2716.,t)
    t0=t-2541.71
    q=np.linspace(.0,1.,45)
    tied=TANG+Y*.0058
    wire=tied+(STAY-tied)*q[:,None]
    swing=np.sin(pi*q)*(.0431*sin(1.619*t0)-.0152*sin(2.019*t0))+.008*np.sin(3.*pi*q)*cos(1.71*t0)
    wire+=a*(swing[:,None]*(Y+.584*Z)+.016*np.sin(TAU*q)[:,None]*X*sin(2.194*t0))
    return stack([strand(wire,.0016,3,8,X),coil()])
@lru_cache(1)
def coil():
    q=np.linspace(.0,1.,45)
    tied=TANG+Y*.0058
    pieces=[]
    for k in [-1.,1.]:
        angle=q*TAU*6.+k*1.57
        node=TANG+.0056*Y+q[:,None]*.027*unit(STAY-tied)
        pieces.append(strand(node+.00127*(np.cos(angle)[:,None]*X+np.sin(angle)[:,None]*(Y+.584*Z)),.00071,5,5,X))
    return stack(pieces)
@lru_cache(2)
def support_set(plain):
    ob=[plane(0.),plane(1.),ladder(),apron(plain),rudder(),handwork(),shoe(-1.,True,plain)]
    return fixed(stack(ob),SIZE)
@lru_cache(2)
def at_rest(plain):
    pieces=[(support_set(plain),None,O)]
    pieces.extend([(fixed(p,SIZE),r,c/SIZE) for p,r,c in [
        (beams(),None,O),(elevator(),pitch(.019),BOW),
        (screw_prop(1.),roll(.41),PROPS[0]),(screw_prop(-1.),roll(2.742),PROPS[1]),(carriage(),None,O)]])
    return fixed(group(pieces),1.)
def carried(t,plain):
    body=Y*CART
    wire,d,len0,amp=tension(t,0,.019,False)
    parts=group([(at_rest(plain),None,pt(body)),(fixed(stack([wire,shroud(t)]),SIZE),None,pt(body))])
    return parts,body
