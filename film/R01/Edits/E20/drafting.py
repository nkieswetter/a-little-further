"""Full chord, prick marks, paper and table. Distances in millimetres."""
from turningkit import *
S=1180.
SIZE=1981.2; BASE=-205.20
W,H=1219.2,609.60
LAMP=unit([-.518,.778,.54])
MX=SIZE/44.33
def surface(x,y):
    # A few curls, two creases and a cockle where the paper has taken a damp.
    u=y+.15*x
    v=x-.23*y
    d=3.78*np.exp(-((y-515.-.04*x)/71.)**2)+.623*np.sin(.018*u)*np.cos(.024*x+2.41)
    d+=3.123*np.sin(.014*x+.3)*np.exp(-((y+551.)/68.)**2)
    d+=2.8*np.exp(-((x+930.-.32*y)/46.)**2)+.46*np.exp(-((v-986.)/12.1)**2)
    d+=.829*np.exp(-((u-124.)/23.)**2)
    d+=7.281*(x/W)**14+7.17*(y/H)**16
    d+=.101*np.sin(.073*x+1.36)*np.sin(.119*y)
    return d
def source(s):
    d=(4.*(1.-2.*s)*(1.+(.5-s)*.897)-4.*s*(1.-s)*.897)*3.552/44.33
    normal=np.stack([-d,np.ones_like(s)],1)/np.sqrt(1.+d*d)[:,None]
    warp=.057*sin(49.57*.297)*np.sin(pi*s)+.023*sin(49.57*1.74+.847)*(s-.35)
    y=(4.*s*(1.-s)*(1.+(.5-s)*.897)-.999)*3.552-.148
    q=np.stack([SIZE*(s-.5),y*MX],1)+normal*(warp*MX)[:,None]
    return np.column_stack([q,surface(q[:,0],q[:,1])])
def ground():
    units=[]
    for i in range(11):
        y=-1080.+i*217.
        units.append(box([.0,y,-69.32],[3822.,216.35,119.],2))
    a,b=np.meshgrid(np.linspace(-W,W,245),np.linspace(-H,H,121),indexing='ij')
    x=a+np.sin(.091*b+.027*a)*.561*(abs(a)/W)**56
    y=b+.501*np.sin(.066*a+.053*b)*(abs(b)/H)**56
    f=surface(x,y)
    sheet=np.stack([x,y,f],2)
    uv=np.stack([b,a],2)*.06
    units.append(grid(sheet,1,uv))
    for edge in [sheet[:,0],sheet[:,-1],sheet[0],sheet[-1]]:
        units.append(grid(np.stack([edge,edge-Z*.777],1),4))
    return flat(stack(units),S)
def tack(x,y,r):
    c=arr([x,y,surface(x,y)+.27])
    return stack([pin(c-Z*18.,c+Z*3.,1.423,7,10),
        lathe(c,Z,[[.12,r*.67],[.315,r],[.976,r],[2.4,r*.83],[3.21,r*.44],[3.46,r*.04]],6,27),
        ring(c+2.61*Z,Z,r*.731,.18,7,20,5)])
def cube(c,d,mat,phi=.0):
    return box(c,d,mat,roll(phi))
def square():
    # Marked boxwood rule with a brass end, distant steel points.
    a=-.0692
    v=roll(a);c=arr([-345.,275.,17.2])
    items=[cube(c,[1084.,92.3,16.8],5,a)]
    for dx in [539.,-539.]:
        h=c+v[:,0]*dx
        items.append(cube(h,[13.3,92.71,17.5],6,a))
        for dy in [-27.,27.]:
            k=h+dy*v[:,1]+8.44*Z
            items.append(screw(k,2.8,Z,7,.922,False))
    for side in [-1.,1.]:
        p=c+v[:,1]*side*30.1+8.32*Z
        items.append(pin(p-526.*v[:,0],p+526.*v[:,0],.607,7,5))
    return stack(items)
def compasses():
    # Dividers splayed away from the plate, with a hinged crown.
    q=arr([758.71,357.,21.3]);u=[]
    for j in [0,1]:
        a=(.007-.328*j)
        p=roll(a)[:,0];end=q-p*473.
        u.append(tube(q,end,13.9,16.41,6 if j else 9,Z,.13,[[0.,1.213],[.165,1.],[.19,1.062],[.31,.743],[1.,.426]]))
        u.append(ring(end,p,5.31,.947,6,18,6))
        u.append(lathe(end,-p,[[0.,4.71],[55.,3.844],[89.84,.184]],7,14))
        c=q-p*71.+Z*6.36
        u.append(screw(c,4.,Z,7))
    u.append(lathe(q,Z,[[-14.,12.71],[-12.,19.3],[6.,19.3],[11.,18.71],[14.,16.9]],6,29))
    u.append(ring(q+14.2*Z,Z,14.1,.71,7,23))
    u.append(screw(q+14.1*Z,9.11,Z,6,.18))
    return stack(u)
def ruled():
    a,b=np.meshgrid(np.linspace(349.,1097.,488),np.array([-1.855,-1.592,-.393,.0,.211,1.637,1.855]),indexing='ij')
    q=.073*np.sin(a*1.821)+.061*np.sin(a*.651)+.031*np.sin(a*4.71)
    y=BASE+b+q*np.abs(b)*.26
    weight=np.clip((a-349.)/266.,.1,1.)
    height=.041+.18*(1.-(b/1.857)**2)*weight
    w=surface(a,y)+height+.031*np.cos(17.1*b+q)
    p=np.stack([a,y,w],axis=2)
    return grid(p,3,np.stack([a,b],2))
def scatter(n):
    # Seasonal grit in the paper, etched in at an angle to the graphite.
    rng=np.random.default_rng(8152)
    x=rng.uniform(592.,914.,n)
    y=rng.uniform(-299.,-113.,n)
    h=np.sqrt(np.square((x-751.)/204.)+np.square((y+202.)/96.))
    scale=np.clip(1.53-h,.12,1.)*rng.uniform(.146,.686,n)
    scale*=np.clip(np.abs(y-BASE)/3.18,.21,1.)
    z=surface(x,y)
    c=np.stack([x,y,z+.031],axis=1)
    a=rng.uniform(.0,2.*pi,(n,1,1))
    u=np.linspace(.0,1.,6)[None,None,:]*TAU+a
    b=np.array([-.35,.65,1.45])[None,:,None]
    f=scale[:,None,None]
    p=np.stack(np.broadcast_arrays(np.cos(u)*np.cos(b),np.sin(u)*np.cos(b),np.sin(b)),3)
    d=rng.uniform(.89,1.12,(n,1,1))
    g=np.stack([p[...,0]*d,p[...,1]/d,p[...,2]*.79],3)
    pt=c[:,None,None]+f[...,None]*g
    return batch(pt,p,pt[:,:,:,:2],8)
def lint():
    rng=np.random.default_rng(373)
    n=372
    t=np.linspace(.0,1.,8)
    x=rng.uniform(553.,870.,(n,1));y=rng.uniform(-303.,-104.,(n,1))
    speed=rng.uniform(.92,3.71,(n,1));yaw=rng.uniform(-3.,3.,(n,1))
    a=x+speed*t*np.cos(yaw);b=y+speed*t*np.sin(yaw)
    up=surface(a,b)+.081+np.sin(t*pi)*rng.uniform(.11,.41,(n,1))
    points=np.stack([a,b,up],2)
    w=.052*(1.16-.83*t)
    perp=np.cross(unit(np.gradient(points,axis=1)),Z)*w[None,:,None]
    p=np.stack([points-perp,points+perp],2)
    return flat(batch(p,Z,p[:,:,:,:2],15),S)
@lru_cache(1)
def tools():
    v=[square(),compasses(),ruled(),scatter(2307)]
    for x,y,r in [(-1136.,-451.,13.6),(1086.,441.,11.21),(-862.,182.,10.045),(1074.,-321.,13.84),(117.,-385.,10.36)]:
        v.append(tack(x,y,r))
    return flat(stack(v),S),lint()

