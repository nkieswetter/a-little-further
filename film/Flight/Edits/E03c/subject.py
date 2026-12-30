"""Held. Two bars of optional score between the wire and its release."""
from quarry import *
from tow import *
# Angles and wheel rate continue where Across left them. Manual lens marks.
BEFORE=railway([
    [2793,-2.267,0.271,1.572,-0.901,0.33,1.401,0.981,0.0101,-1.17],
    [2804,-2.269,0.292,1.619,-0.891,0.343,1.373,0.962,0.0101,-1.01],
    [2826,-2.142,0.351,1.854,-0.926,0.379,1.328,0.777,0.0111,-0.642],
    [2841,-1.842,0.491,2.144,-0.925,0.466,1.246,0.676,0.0143,-0.174],
    [2847,-1.828,0.513,2.093,-0.93,0.473,1.268,0.695,0.0142,-0.146]
],(6,7))
WIND=railway([
    [2845,-1.955,0.081,-1.324,-0.873,0.189,-1.65,1.169,0.0114,0],
    [2860,-1.931,0.071,-1.376,-0.908,0.187,-1.659,1.138,0.0101,0],
    [2878,-1.852,0.055,-1.516,-1.051,0.142,-1.674,0.914,0.0113,0],
    [2906,-1.757,0.044,-1.707,-1.071,0.095,-1.707,0.612,0.0116,-0.173],
    [2926,-1.728,0.039,-1.835,-1.078,0.072,-1.712,0.531,0.0126,-0.187],
    [2941,-1.729,0.037,-1.857,-1.077,0.071,-1.761,0.56,0.0118,-0.06],
    [2957,-1.777,0.036,-1.782,-1.048,0.129,-1.74,0.7853579999999999,0.0091,0],
    [2988,-1.935,0.051,-1.7269999999999999,-0.907,0.189,-1.735,1.133118,0.0124,0],
    [2998,-1.949,0.056,-1.672,-0.899,0.198,-1.747,1.1514719999999998,0.013,0]
],(6,7))
TAKE=railway([
    [2997,-1.326,.51,3.199,-.965,.255,2.649,.449,.0061,-3.64],
    [3017,-1.341,.504,2.993,-.954,.303,2.279,.467,.0058,-4.81],
    [3053,-1.418,.492,2.257,-.939,.386,1.72,.449,.0069,-7.418],
    [3081,-1.389,.525,1.584,-.924,.461,1.301,.37,.0061,-4.849],
    [3106,-1.294,.53,1.394,-.927,.47,1.205,.261,.0067,-1.261],
    [3128,-1.218,.517,1.326,-.926,.472,1.184,.189,.00561,-.357],
    [3150,-1.198,.508,1.303,-.926,.472,1.179,.171,.00527,-.31]
],(6,7))
def ground():
    a=np.r_[np.linspace(.0,1.99,42),np.linspace(2.06,7.916,37),np.linspace(8.13,37.,63),np.linspace(37.66,83.,58),np.linspace(84.,166.,49),372.]
    x=np.r_[-a[:0:-1],a]
    x=np.unique(np.r_[x,np.linspace(-1.715,-.571,112)])
    z=np.r_[np.linspace(-312.,-83.,38),np.linspace(-82.,-8.,106),np.linspace(-7.941,-2.71,57),np.linspace(-2.694,-.624,197),np.linspace(-.59,4.1,99),np.linspace(4.2,17.,33),np.linspace(17.37,158.,133),410.]
    # A nick in the steel above the grain at -1.7, old paling and rippled bed.
    nick=arr([-.0384,.142,-1.683])
    dent=[pin(nick-.0065*Y-.004*Z,nick+.0053*Y+.004*Z,.0021,8,7),
          pin(nick-.0057*Y-.0015*Z,nick+.0051*Y+.0067*Z,.00091,3,6)]
    floor=scaleAll(stack([dome(),patch(*np.meshgrid(x,z)),rock(2136,1),track(),camp(),sprays(),peg(),*dent]),SIZE,ORIGIN)
    return stack([floor,keep()])
def shoot(t):
    if t<2845.5:return BEFORE(t)
    if t<2997.5:return WIND(t)
    return TAKE(t)
def exposure(t,options):
    t,tap=time_at(t,options,options.get('start',2794))
    rest=options.get('stillwire',False)
    quiet=options.get('quiet',False)
    origin=Y*CART
    moving,port,amp=rig(t,np.eye(3),origin,boxes(t),False,True)
    v,f=group(moving)
    cable0,line,eyelet,length=cable(t,rest,True)
    (air,tri),flag=pennant(t,False)
    grains,crumb=crumble(2846. if quiet else t)
    a=shoot(t)
    eye,vp=lens(a[:3]-ORIGIN,a[3:6]-ORIGIN,a[6],a[7],tap,SIZE,a[8]*D,.00023,104.,Y)
    v,f=stack([(v,f),flag,cable0,grains])
    values=np.r_[t,origin,a,shafts(t),amp,length,eyelet,line.ravel(),crumb.ravel()]
    return v,f,air,tri,values,eye,vp,SUN,(1. if rest else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    body=pose[1:4]
    points=np.vstack([EYE+body,[-.0384,.142,-1.683],CLOD,body+PULL,pose[18:21],pose[21:].reshape(-1,3)])
    return dict(global_t=float(pose[0]),truck=body.tolist(),lens_mount=pose[4:13].tolist(),rotation=pose[13:16].tolist(),
        vibration=float(pose[16]),cable_m=float(pose[17]),tools=points.tolist(),landmarks=project_all(pt(points),vp).tolist(),scene_origin=ORIGIN.tolist())

