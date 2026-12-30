"""F855-1254. One pupil at the timber, one free trajectory to the shadow."""
from airkit import *
from watershed import K,S,land
from aerostat import W,PULL,spar,oval,frame
from copses import world
def ground():return world()
def origin(t):
    return np.array([12.24+.146*(t-1254.)-.169*(ramp(t,1101.,1209.)-99.),
        53.55-.111*(t-918.)-.077*ramp(t,1087.,1131.)+.172*ramp(t,1175.,1237.),
        13.4-.650*(t-1254.)+.021*(ramp(t,1180.,1236.)-46.)])
def flight(t):
    p=origin(t)
    a=(origin(t+.002)-origin(t-.002))*250.
    yaw=atan2(a[0],-a[2])
    heel=(1.41*sin(.037*(t-964))+.64*sin(.081*t-7.6)+23.24*ease(1102.,1135.,t)-24.4*ease(1164.,1232.,t))
    incidence=4.7+.88*sin(.055*t-7.9)+1.69*fade(1188.,1242.,t)
    return p,spin(yaw)@pitch(atan2(a[1],hypot(a[0],a[2]))+incidence*D)@roll(heel*D)
def pool(q):return q-(q[...,1:2]/K[1])*K
def footprint(t):
    p,b=flight(t)
    return pool(p),pool(p+spar(-W)@b.T),pool(p+spar(W)@b.T)
# station, depth below/above rail, distance aft of leading face, width at aim,
# elevation and azimuth relative hull, iris radius, dolly ratio, roll
NEEDLE=railway([
 [852,-3.234,-.043,.056,.115,-8.,-3.1,.0058,3.05,14.6],
 [855,-3.2328,-.0378,.047,.099,-8.8,-2.8,.0186,2.95,14.7],
 [859,-3.2278,-.032,.047,.097,-9.8,-2.2,.0077,2.831,14.95],
 [866,-3.214,-.024,.049,.127,-13.7,-.91,.00225,2.42,15.61],
 [878,-3.201,-.007,.051,.228,-20.1,1.6,.0021,1.93,16.42],
 [890,-3.242,.008,.077,.409,-25.,4.4,.0032,1.53,16.1],
 [903,-3.396,.021,.155,.791,-24.,10.5,.0045,1.21,15.8],
 [918,-3.84,-.057,.196,1.631,-14.1,16.5,.0081,1.034,15.3],
 [934,-4.302,-.313,.128,3.16,-4.1,18.3,.013,.831,13.82],
 [947,-4.567,-.677,.049,4.82,1.67,17.6,.0253,.713,11.31],
 [954,-4.68,-.827,.018,5.73,3.71,15.92,.0201,.659,9.84],
 [963,-4.831,-1.026,-.09,6.96,5.4,13.44,.0087,.621,7.59],
 [989,-4.94,-1.397,-.46,8.04,7.1,9.6,.0032,.609,4.3],
 [1030,-4.732,-1.425,-.83,8.53,10.19,4.41,.0028,.657,3.2],
 [1079,-4.248,-1.187,-.54,7.73,10.24,2.56,.0037,.71,1.46],
 [1103,-4.14,-1.132,-.33,7.24,9.3,3.8,.0059,.72,.48],
 [1126,-4.316,-1.094,-.136,7.92,11.07,7.48,.0058,.688,.16],
 [1145,-4.696,-1.34,-.471,8.87,13.97,10.6,.0053,.709,-2.9],
 [1163,-5.126,-1.91,-.936,9.21,15.56,13.17,.0042,.728,-8.61],
 [1184,-5.48,-2.67,-1.29,10.43,16.39,16.26,.004,.775,-9.13],
 [1254,-6.23,-4.61,-1.61,12.62,17.6,19.3,.004,.81,-10.51]
],(3,6,7))
# displaced camera from the shadow, look-ahead and field angle
BROOK=railway([
 [1113,21.4,33.7,30.1,-3.32,0.,-4.2,1.43,25.],
 [1155,16.3,22.7,26.3,-1.13,.45,-4.62,1.392,19.13],
 [1183,10.9,17.2,20.19,-.52,.49,-3.74,1.299,8.2],
 [1209,3.76,12.1,14.34,-.65,.143,-1.19,1.312,2.1],
 [1233,-1.38,9.48,10.88,-1.86,.005,-.31,1.366,-1.67],
 [1254,-3.65,10.137,9.077,-3.167,0.,-.126,1.413,-1.43],
 [1279,-5.83,10.52,7.604,-4.73,.0,-.035,1.39,-.63],
 [1308,-6.62,10.87,7.086,-5.11,.0,.046,1.39,-.26],
 [1380,-6.68,11.92,7.,-5.,.0,.2,1.41,.0]
])
def rail(t):
    p,b=flight(t)
    x,dy,z,w,el,az,ap,ar,bank=NEEDLE(t)
    if t<872.:
        # Look through the *next* pair of lashings. The real knot can only
        # enter when the eye has travelled inboard, a cord interval later.
        step=ease(854.29,872.,t)
        x-=.06892*(1.-step)
        dy+=.0034*(1.-step)
        z+=.002*(1.-step)
        w+=.002*(1.-step)
        el+=.9*(1.-step)
        ap+=.0024*(1.-step)
    target=spar(x)+Y*dy+Z*z
    cen=orbit(target,w,el,az,ar)
    target=p+b@target;cen=p+b@cen
    horizon=b@Y
    if t>1132.:
        f=ease(1132.,1176.,t)
        g=ease(1141.,1199.,t)
        data=BROOK(t);s=pool(p)
        cen=cen*(1.-g)+(s+data[:3])*g
        target=target*(1.-f)+(s+data[3:6])*f
        w=hypot(*(cen-target))*(1./ar+(data[6]-1./ar)*f)
        bank=bank+(data[7]-bank)*g
        ap=ap+(.0051-ap)*f
        horizon=unit(horizon*(1.-g)+Y*g)
    return cen,target,w,ap,bank,horizon
def lens_at(t,tap):
    cen,target,w,ap,bank,h=rail(t)
    near=.0026+.0046*fade(904.,939.,t)
    eye,vp=lens(cen,target,w,ap,tap,S,bank*D,near,108.,h)
    return eye,vp
def travel(t):
    p,b=flight(t);x,y,z=footprint(t)
    return np.r_[p,rail(t)[0],x,y,z]
def exposure(t,options):
    t,tap=time_at(t,options,855)
    p,b=flight(t)
    obj,lace=frame()
    v,f=posed(obj,b,p/S)
    q,c=posed(lace,b,p/S)
    if options.get('unpick'):
        v[v[:,8]==2,1]-=4.
        q[:,1]-=4.
    eye,vp=lens_at(t,tap)
    cen,target,w,ap,bank,h=rail(t)
    point=spar(-W)@b.T+p;stitch=oval(PULL,-.493,.0056)@b.T+p
    pose=np.r_[t,p,b.ravel(),cen,target,w,ap,bank,h,*footprint(t),point,stitch]
    return v,f,q,c,pose,eye,vp,K,(-t if options.get('smooth') else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    time=float(pose[0]);s=pose[25:40].reshape(5,3)
    if np.max(abs(s[:3,1]))>.0001:raise ValueError('shadow has left the water plane')
    if abs(np.linalg.det(pose[4:13].reshape(3,3))-1.)>.00001:raise ValueError('sail flex')
    return dict(global_t=time,course=pose[1:].tolist(),shadow_tip_knot=project_all(s/S,vp).tolist())
