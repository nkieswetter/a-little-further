"""A Little Further 02. Armature and cues. Whole millimetres, Y up. t counts from the first image of the film."""
import numpy as np
from math import pi,sin,cos,radians,atan2,asin,acos,sqrt,hypot
from functools import lru_cache
from tendon import smooth,rot,positions,sat,state,drape_length
from studio import unit
O=np.array([0.,0.,0.])
X,Y,Z=np.eye(3)
D=pi/180.
MM=20.
SHIFT=np.array([85.,0.,0.])
SUN=unit(np.array([-.62,1.11,-1.23]))
# Positions measured with the original finger in its supported E13 pose.
R=np.array([-247.,54.,-93.])
W=np.array([-132.,62.,-107.])
P=np.array([-51.,15.,0.])
END=state(140.)
T=END[4]
HORN=END[5]
TRAIL=np.array([24.,14.,0.])+np.array([0.,24.*sin(END[1]),-1.82])
# Sheave, take up and horn are relative to the third pin.
DRUM=np.array([-29.5,22.73,7.55])
FALL=DRUM+[-14.,-19.,0.]
TONGUE=np.array([13.8,12.8,7.55])
# Two radiused bearings. At either end of a sagging parabolic run the
# tangent rotates by delta from the chord. This gives both contacts at once.
PITCH=3.224
CAPSTAN=1.455
HITCH=-2.486
STOW=.671
ANGLE=12.5*D
vec=FALL-DRUM
AL=atan2(vec[1],vec[0])-acos(PITCH/hypot(*vec[:2]))+2*pi
def radial(a):
    return np.array([cos(a),sin(a),0.])
def spool(q,delta):
    peg=rot(q)@TONGUE
    ab=peg-DRUM
    L=hypot(*ab[:2])
    c=cos(delta)
    slope=atan2(ab[1],ab[0])-asin((PITCH-CAPSTAN)*c/L)
    a=slope+pi/2.-delta
    b=slope+pi/2.+delta
    near=DRUM+PITCH*radial(a)
    far=peg+CAPSTAN*radial(b)
    chord=hypot(*(far-near)[:2])
    sag=.25*chord*sin(delta)/c
    amount=PITCH*(AL-a)+drape_length(chord,sag)+CAPSTAN*(b-q-HITCH)
    return amount,sag,a,b,near,far,peg
D0=spool(0.,0.)[0]
DHOME,BOW=spool(0.,STOW)[:2]
SLACK=DHOME-D0
COST=D0-spool(ANGLE,0.)[0]
ANGLE0=spool(0.,STOW)[2]
def ease(a,b,t):
    u=sat((t-a)/(b-a))
    return u*u*u*(10.+u*(-15.+6.*u))
def travel(t):
    take=SLACK*(1.-(1.-smooth(169.7,185.46,t))**2)
    return take+COST*(1.031*ease(184.97,203.6,t)-.031*ease(203.6,213.,t))
def lever(t,clutch=True):
    pay=travel(t) if clutch else 0.
    if pay<=1.e-10:return 0.,BOW,pay
    if pay<SLACK:
        low,high=0.,STOW
        for _ in range(30):
            ang=.5*(low+high)
            if spool(0.,ang)[0]>DHOME-pay:high=ang
            else:low=ang
        return 0.,spool(0.,.5*(high+low))[1],pay
    low,high=0.,ANGLE*1.17
    for _ in range(30):
        a=.5*(low+high)
        if D0-spool(a,0.)[0]<pay-SLACK:low=a
        else:high=a
    return .5*(low+high),0.,pay
def delta_of_bow(bow):
    if bow<=1.e-9:return 0.
    if bow>=BOW:return STOW
    lo,hi=0.,STOW
    for _ in range(30):
        d=.5*(lo+hi)
        if spool(0.,d)[1]<bow:lo=d
        else:hi=d
    return .5*(lo+hi)
def sweep(t,live=True):
    if not live:return 0.
    # A quiet initial resistance then a quick purchase on the air.
    # Endpoint value and direction match the rest and the lower seat.
    u=sat((t-325.215)/56.0)
    v=u*(.584+.416*u)
    base=u*u*(3.-2.*u)
    ramp=v**7*(1716.-v*(9009.-v*(20020.-v*(24024.-v*(16380.-v*(6006.-v*924.))))))
    return .23*base+.77*ramp
def shoulder(t,live=True):
    return D*(43.5*ease(196.,288.,t)-40.9*sweep(t,live))
def drop(t,live=True):
    base=R+rot(shoulder(325.,live))@(W-R)
    return float(base[1]-(R+rot(shoulder(t,live))@(W-R))[1]) if t>325. else 0.
def impulse(t,live=True):
    # A thresholded delay of the mounted stroke. No independent leaf key.
    # Integrate only after the downward motion has reached the lower sector.
    return smooth(32.,59.,drop(t-10.4,live))
def response(h):
    # An authored timing curve of accumulated travel, interpolated with
    # limited slopes to preserve the corner and accelerate the fall.
    x=np.array([.0,7.,18.,29.,52.,67.,76.,85.,92.,100.,104.29])
    y=np.array([.0,8.93,18.86,26.57,43.5,54.32,61.94,71.13,81.07,93.97,100.])
    b=np.diff(y)/np.diff(x)
    c=np.r_[b[0],2./(1./b[1:]+1./b[:-1]),b[-1]]
    i=np.searchsorted(x,h).clip(1,len(x)-1)-1
    step=x[i+1]-x[i]
    u=np.clip((h-x[i])/step,0.,1.)
    return y[i]+u*u*(3.-2.*u)*(y[i+1]-y[i])+step*u*(1.-u)*((1.-u)*c[i]-u*c[i+1])
@lru_cache(2)
def flight(live):
    # A fixed-time impulse accumulator. No displacement below threshold.
    # The continued motion, including the fall, is an authored response curve.
    ts=np.arange(322.*4,484.*4+1)/4
    force=np.array([impulse(t,live) for t in ts])
    result=np.cumsum(force)*.25-.125*force
    return ts,response(result)
def leaf_clock(t,live):
    ts,vals=flight(live)
    return float(np.interp(t,ts,vals))
def rig(t,live=True,clutch=True):
    theta=shoulder(t,live)
    # The turn of the outboard fork continues beyond the main hoist.
    # On the way down the fork follows the root and leads the last reed.
    hook=6.73*(ease(245.,287.,t)-sweep(t-2.83,live))
    beta=D*(7.32*ease(192.,272.,t)-11.15*sweep(t-2.3,live)+hook)
    # A canted fork lets the pin carrier turn under the spreading fan.
    roll=D*(13.7*ease(199.,271.,t)-12.1*sweep(t-5.21,live))
    c,s=cos(roll),sin(roll)
    fork=np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
    arm=fork@rot(beta);stem=rot(theta)
    w=R+stem@(W-R)
    p=w+arm@(P-W)
    q,bow,pay=lever(t,clutch)
    finger=arm@rot(q)
    offset=p-finger@P
    return w,p,stem,arm,finger,offset,q,bow,pay
def on(points,o,m):
    return points@m.T+o
def bend(p,u=119):
    # Cubic Bezier in physical space.
    t=np.linspace(0.,1.,u)[:,None] if np.ndim(u)==0 else np.asarray(u)[:,None]
    a,b,c,d=p
    return (1.-t)**3*a+3.*t*(1.-t)**2*b+3.*t*t*(1.-t)*c+t**3*d
def space_y(theta):
    c,s=cos(theta),sin(theta)
    return np.array([[c,0.,s],[0.,1.,0.],[-s,0.,c]])
def spot(x):
    return x-SUN*x[...,1:2]/SUN[1]
