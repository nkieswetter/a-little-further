"""Frame-centred mechanics for the first attempt. The solid support condition
is evaluated on the same exposed geometry that goes to the rasterizer."""
from brothers import *
OFF=2361.50
HIT=2466.50
RAIL=.147
CART=.354
SPEED=10.52
ROLLTIME=OFF-2276.50
WHEEL=SPEED*ROLLTIME/60.
LAST=-18.006
FRONTCLIP=arr([0.,.0,SPLIT])-X*SKID
TRIM=railway([
    [2272,0.,0.,0.,0.],[2301,.0,.0,.0,.0],[2332,.0,.0,.0,.0],[2361.5,.0,.0,.0,.0],
    [2373,4.76,-.83,.14,-.012],[2385,12.31,-1.86,.27,.045],
    [2402,22.12,-.74,.48,.126],[2418,26.73,.376,.21,.114],
    [2429,24.6,.92,-.11,.028],[2443,16.31,3.49,-1.87,-.102],
    [2454,5.284,7.418,-3.93,-.253],[2461,-1.837,11.243,-4.18,-.419],
    [2466.5,-6.72,13.349,-4.96,-.57],[2469,-8.37,10.791,-5.64,-.693],
    [2472,-10.337,6.124,-7.39,-.813],[2476,-7.138,3.264,-10.61,-1.064],
    [2482,-.651,1.018,-12.61,-1.161],[2487,-2.312,2.387,-13.594,-1.227],
    [2494,.069,-.147,-13.503,-1.226],[2498,-.132,.126,-13.511,-1.229],
    [2503,0.,0.,-13.513,-1.23],[2545,0.,0.,-13.513,-1.23]
])
RISE=railway([[2355,-.29],[2361.5,.0],[2371,.514],[2386,1.518],[2406,3.263],[2426,4.02],[2435,3.901],[2447,3.117],[2456,2.182],[2464,1.041],[2474,-.729]])
DRIFT=railway([[2189,2.36],[2234,1.7],[2275,-.338],[2331,.0],[2350,1.846],[2362,7.11],[2384,8.271],[2409,3.471],[2427,-.805],[2448,-4.458],[2461,-1.485],[2467,1.54],[2472,-6.107],[2476,-1.217],[2484,-3.841],[2494,-3.410],[2507,-3.472],[2542,-3.472]])
def odometer(t):
    # Integrals of the quintic speed ramps. s is measured on the grade.
    u=t-2276.5
    if u<=0.:return .0,.0
    if t<=OFF:return .5*SPEED*u*u/(ROLLTIME*30.),SPEED*u/ROLLTIME
    q=t-OFF
    s=WHEEL+SPEED*q/30.
    v=SPEED
    for a,m,n in [(-.572,1.2,30.41),(-4.816,21.7,86.14),(.213,85.,105.),(-4.489,105.,117.8),(-.856,116.,137.)]:
        s+=a*ramp(q,m,n)/30.
        v+=a*ease(m,n,q)
    return s,max(.0,v)
def dolly(t):
    if t<=OFF:return odometer(t)[0]
    sigma=t-OFF
    return WHEEL+SPEED*(sigma-ramp(sigma,.0,12.2))/30.
def spindle(t):
    q=t-2193.
    # Two opposite shafts, eased in while still on the beam, coasting at impact.
    return .718+(.017*q+.871*ramp(t,2203.,2274.)+.022*ramp(t,2331.,2366.)-.718*ramp(t,2458.,2476.)-.192*ramp(t,2471.,2493.))
def course(t):
    # A high-frequency vibration in the cloth carriage never changes the rail.
    a,b,h,x=TRIM(t)
    s,v=odometer(t)
    basis=spin(h*D)@pitch(a*D)@roll(b*D)
    left=DRIFT(t)[0]*D
    return s,v,x,basis,left,a,b,h
@lru_cache(1)
def fieldkit():
    frame=stack([plane(0.),plane(1.),ladder(),apron(),beams(),rudder(),handwork()])
    classed=[frame,elevator(),screw_prop(1.),screw_prop(-1.),shoe(-1.,True),carriage()]
    return tuple(fixed(k,SIZE) for k in classed)
def support(t):
    return .173*(HIT-t)
def fracture(t,o,M):
    # Hinge at the non-planar scarf, then the splintered forward section
    # rolls independently and digs into the surface.
    twist=ease(2471.781,2476.807,t)
    part=ease(2472.19,2483.9,t)
    toss=ease(2472.44,2487.11,t)
    b=M@spin(-.341*twist-.418*part)@pitch(.183*twist-.094*toss)@roll(-1.16*part)
    w=o+M@FRONTCLIP-b@FRONTCLIP
    w=w+arr([-.421*part,.0,-.496*toss])
    return b,w,twist
@lru_cache(1)
def rested(axis,shift):
    # Keep the same pose through the opening sweep. A change in any
    # component selects a new entry. Hold no moving part of the drive.
    return group([(fieldkit()[0],np.asarray(axis).reshape(3,3),np.asarray(shift))])
def submit(t,entries):
    if t>2276.5:return group(entries)
    _,m,c=entries[0]
    mass=rested(tuple(m.ravel()),tuple(c))
    # Elevator, propellers, both stays and the truck remain live.
    return stack([mass,group(entries[1:])])
def carry(t,broken=True,quiet=False):
    s,v,x,m,aa,pitch0,bank,yaw=course(t)
    centre=arr([x,.0,-s])
    drive=spindle(t)
    bent=t if broken else 2250.
    d,w,crack=fracture(bent,centre,m)
    cart=arr([0.,CART,-dolly(t)])
    base=fieldkit()
    # Both controls keep the geometry and the same four mechanical clocks.
    rod,path,length,amp=tension(t,0,aa,quiet)
    entries=[(base[0],m,centre),(base[1],m@pitch(aa),centre+m@BOW),
        (base[2],m@roll(drive),centre+m@PROPS[0]),
        (base[3],m@roll(2.45-drive),centre+m@PROPS[1]),
        (fixed(rod,SIZE),m,centre)]
    if not (t>2471.781 and broken):entries.append((base[4],d,w))
    heights=np.array([(g[0]@u[1]).min()*SIZE+r[1] for g,u,r in entries])
    solidMin=heights.min()
    if t<=OFF:
        y=CART
    elif t<2456.:
        y=CART+RISE(t)[0]
    else:
        approach=fade(2456.,2464.,t)
        y1=CART+RISE(min(t,2464.))[0]
        y=y1+approach*(max(0.,support(t))-solidMin-y1)
        if t>=HIT:y=-solidMin
    # All rigid pieces that still form one body share translation.
    centre=centre+Y*y
    entries=[(g,u,pt(z+Y*y)) for g,u,z in entries]
    drop=w+y*Y
    lowest=(base[4][0]@d[1]).min()*SIZE
    if t>2471.781 and broken:
        free=fade(2471.781,2473.61,t)
        drop[1]=max(-lowest,drop[1]*(1.-free)-lowest*free)
        entries.append((base[4],d,pt(drop)))
    entries.append((base[5],None,pt(cart)))
    mesh=submit(t,entries)
    low=(heights[0]+y,heights[1]+y,heights[2]+y,heights[3]+y,heights[4]+y,drop[1]+lowest)
    return mesh,centre,m,path@m.T+centre,cart,np.r_[s,v,pitch0,bank,yaw,aa/D,drive,length,amp,crack,low],drop,d
