"""Departure from the hill. The mounted camera owns independent optics.
Across the cut, scale the physical gate and pupil with the ribs."""
from airkit import *
from hill import S,REFERENCE,KEY,groundY
from sward import ground
from lift import glider,damask
from segel import flying
RAIL=railway([
 [1537,-3.022,-0.037,0.183,-0.386,1.273,-1.034,0.931,0.012,-1.881,1],
 [1556,-3.147,-0.103,0.068,-0.316,0.346,-0.893,0.603,0.0091,-2.384,1],
 [1559,-3.165,-0.128,0.046,-0.325,0.267,-0.874,0.571,0.008,-2.421,1],
 [1572,-3.22,-0.209,0.285,-0.646,0.006,-1.482,1.26,0.012,-1.61,1],
 [1586,-3.381,-0.434,0.483,-1.562,-0.177,-2.516,2.132,0.014,0.871,1],
 [1603,-3.891,-0.761,0.82,-1.394,0.842,-4.09,3.935,0.017,2.477,1],
 [1618,-4.241,-1.318,1.73,-1.287,2.608,-4.64,5.422,0.018,4.911,1],
 [1635,-4.536,-2.215,2.34,-1.245,4.052,-4.366,8.350643999999999,0.02,5.13,1.08],
 [1650,-4.83,-3.382,3.357,-0.812,5.213,-3.434,9.240559999999999,0.022,4.415,1.336],
 [1670,-5.401,-4.337,4.06,-0.335,7.337,-2.149,10.740444,0.017,2.38,1.52],
 [1689,-5.601,-4.892,4.191,0.631,7.993,-1.31,11.884133999999998,0.017,1.96,1.703],
 [1708,-5.671,-4.683,3.857,1.489,7.44,-1.378,10.679210999999999,0.019,0.415,1.911],
 [1717,-4.991,-4.379,3.472,1.996,7.016,-1.813,9.758535,0.019,-1.13,2.024]
],(6,7))
def camera(t,o,b):
    q=RAIL(t)
    c=q[:3];e=c+q[3:6]
    w,ap,angle,k=q[6:]
    up=unit(Y*k+Z*(k-1.))
    return o+b@e,o+b@c,w,ap,angle*D,b@up
@lru_cache(1)
def vessel():
    pair,veil,marks,bay=flying()
    return flat(pair,S),flat(veil,S),marks,bay
def exposure(t,options):
    t,tap=time_at(t,options,1557)
    o,b=glider(t)
    origin=(o-REFERENCE)/S
    c,target,w,ap,bank,h=camera(t,o,b)
    eye,vp=lens(c-REFERENCE,target-REFERENCE,w,ap,tap,S,bank,.0024,99.,h)
    pair,veil,marks,bay=vessel()
    v,f=posed(pair,b,origin);q,d=posed(veil,b,origin)
    pos=marks@b.T+o
    pose=np.r_[t,o,b.ravel(),c,target,w,ap,bank,h,bay,pos.ravel()]
    return v,f,q,d,pose,eye,vp,KEY,(-t if options.get('smooth') else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    first=pose[0]
    p=pose[1:4];b=pose[4:13].reshape(3,3)
    marks=pose[30:].reshape(-1,3)
    q=np.vstack([marks[[0,2,3,4,13]],p,p+b@np.array([3.376,-.327,.636])])
    below=damask(q) if j==1 and abs(t-round(t))<.064 else None
    k=dict(global_t=float(first),centre=np.r_[REFERENCE,S].tolist(),mount=pose[1:25].tolist(),bay=pose[25:30].tolist(),knots=q.tolist(),positions=project_all((q-REFERENCE)/S,vp).tolist(),clearance=(q[:,1]-groundY(q[:,0],q[:,2])).tolist())
    if below is not None:
        k.update(grass_shadow=below.tolist(),projected=project_all((below-REFERENCE)/S,vp).tolist())
    return k
