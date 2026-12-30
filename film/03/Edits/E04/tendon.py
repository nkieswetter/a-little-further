"""A LITTLE FURTHER   /   one pull, in millimetres. Elevation Y. Silk flees toward -X."""
import numpy as np
from math import pi,sin,cos,sqrt,asin,radians,hypot
from functools import lru_cache
A=np.array([0.,14.,0.])
G=np.array([-31.,27.,0.])
L1,L2=34.,39.
R=.50
A1=radians(-8.)
A2=asin((R-A[1]-L1*sin(A1))/L2)
HOLE=np.array([6.6,7.25,0.])
# The working strand comes to the bottom of the bore, carries across it and
# bends down around the outer rim. The centre of the eye is only a datum.
PORT=HOLE+[-.88,-.297,0.]
SAG=2.50
SEAT=.095
def sat(v):
    return min(1.,max(0.,v))
def smooth(a,b,x):
    r=sat((x-a)/(b-a))
    return r*r*(3.-2.*r)
def rot(a):
    c,s=cos(a),sin(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
def mode(q):
    a=A1+radians(2.30)*q
    b=A2+radians(2.30*q+1.70*q**1.25)
    return a,b
def positions(q):
    a,b=mode(q)
    B=A+[L1*cos(a),L1*sin(a),0]
    C=B+[L2*cos(b),L2*sin(b),0]
    H=B+rot(b)@HOLE
    return a,b,B,C,H
def chord(q):
    a,b=mode(q)
    dx=L1*cos(a)+PORT[0]*cos(b)-PORT[1]*sin(b)-G[0]
    dy=A[1]+L1*sin(a)+PORT[0]*sin(b)+PORT[1]*cos(b)-G[1]
    return hypot(dx,dy)
def drape_length(s,depression):
    # Exact excess length of a transverse parabola with half-slope 4s/d at the end.
    if depression < 1.e-7:return s
    u=4.*depression/s
    return .5*s*(sqrt(1+u*u)+np.arcsinh(u)/u)
D0=chord(0.)
SLACK=drape_length(D0,SAG)-D0
def solve_shortening(length):
    if length<1.0e-10:return 0.
    low,high=0.,1.08
    for i in range(40):
        q=(low+high)*.5
        if D0-chord(q)<length:low=q
        else:high=q
    return (low+high)*.5
def pull(t):
    # Rest, progressive take-up, compliant seating, load and one quiet give.
    slack=SLACK*(1.-(1.-smooth(65.,85.,t))**2)
    bed=SEAT*smooth(85.,94.79,t)
    # All rays of F095 are still seated. One small easing of the draw near the apex.
    f=sat((t-95.216)/21.784)
    phase=f+.126*f*(1.-f)
    travel=(D0-chord(1.034))*phase**2*(3.-2.*phase)-(chord(1.)-chord(1.034))*smooth(117.,129.,t)
    return slack+bed+travel
def state(t,connected=True):
    take=float(pull(t))
    slack=max(0.,SLACK-take)
    low,high=0.,SAG
    for i in range(29):
        test=(low+high)*.5
        if drape_length(D0,test)-D0<slack:low=test
        else:high=test
    bow=(low+high)*.5 if slack>1e-11 else 0.
    squeeze=sat((take-SLACK)/SEAT) if connected else 0.
    q=solve_shortening(max(0.,take-SLACK-SEAT)) if connected else 0.
    a,b,B,C,H=positions(q)
    end=B+rot(b)@PORT
    if not connected:
        # Loose cut upstream of the drilled eye. It can spend the whole pull without torque.
        end-=((end-G)/D0)*(2.2+max(0.,take-SLACK))
    return q,a,b,B,C,H,end,bow,squeeze,take
def filing(x):
    """Centre line of the actual drawing under the upstream silk."""
    return .165*(-31.-x)+.26*np.sin((x+31.)*.16)+.037*np.sin((x+31.)*.62)
def leader(x,t):
    # Directed peel from the page into the top of a fixed guide. There is
    # no change in visibility, alpha, thread identity or surface over time.
    def span(x0,x1):
        u=np.clip((x-x0)/(x1-x0),0.,1.)
        return u*u*(3.-2.*u)
    # Keep both paths above the root even in the off-camera part of the peel.
    # Approach the guide with a horizontal tangent, including the plugged return.
    v=np.clip((x+110.)/79.,0.,1.)
    early=.86*span(-66.,-42.8)+.14*span(-56.,-31.)
    later=1.-(1.-v*v*(2.-v))*(1.-span(-63.,-31.))
    blend=smooth(16.5,49.,t)
    blend*=.36+.64*blend
    shoulder=np.clip((x+56.)/25.,0.,1.)
    g=shoulder**2*(3.-2.*shoulder)
    z=filing(x)*(1-g)
    top=(1-blend)*early+blend*later
    return np.stack([x,.139+26.861*top,z],-1)
def hanging(u,h,bow):
    vec=h-G
    across=np.array([vec[1],-vec[0],0.])/np.linalg.norm(vec)
    return G+vec*u[...,None]+across*(4.*bow*u*(1.-u))[...,None]
REST_B,REST_C,REST_H=positions(0.)[2:]
