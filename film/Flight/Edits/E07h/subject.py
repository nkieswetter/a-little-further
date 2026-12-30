"""Another sky. Everything on the flight vehicle is in one space.
Mounted inserts and the portrait of the mast use the same working parts.
The local world is centred on the sample. Thirty-two mm per render unit."""
from glints import *
MM=32.
SUN=unit([.687,1.167,.437])
def ground():
    # No geography or tell-tale colour here. Narrow field against sky.
    a=np.linspace(-pi,pi,53)
    b=np.linspace(-1.5704,1.5704,29)
    a,b=np.meshgrid(a,b,indexing='ij')
    d=np.stack([np.cos(b)*np.sin(a),np.sin(b),np.cos(b)*np.cos(a)],2)
    parts=[grid(d*84.,14,uvGrid(a,b),-d),scaleAll(press(core(False)),MM,PACK)]
    return stack(parts)
@lru_cache(4)
def captured(missing=False,flat=False):
    bundle,shell=packet(True,missing,not flat)
    base=stack([solar(),spindle(True)])
    p=stack([scaleAll(base,MM,PACK),scaleAll(press(bundle),MM)])
    return p,scaleAll(shell,MM)
@lru_cache(1)
def blades():
    a,b=fans(True)
    return fixed(a,MM),fixed(b,MM)
@lru_cache(4)
def seated(missing=False,flat=False):
    s,w=captured(missing,flat)
    hi,lo=blades()
    a,b,z=phase(4208.)
    base=group([(hi,spin(a),((Y*TOP)-PACK)/MM),(lo,spin(b),((Y*BOTTOM)-PACK)/MM)])
    return stack([s,base]),w
def exposure(t,options):
    t,tap=time_at(t,options,options.get('start',4208))
    same=options.get('same',False)
    lost=options.get('loss',0)
    tie=options.get('bare',False)
    flat=options.get('flat',False)
    camera=opt(t)
    theta=phase(t,same)
    parked=options.get('stopped',False)
    if t<=4435.5 or parked:
        (v,f),(air,tri)=seated(tie,flat)
        theta=phase(4208.)
    else:
        base,(air,tri)=captured(tie,flat)
        hi,lo=blades()
        a,b,z=theta
        rotor=group([(hi,spin(a),(TOP*Y-PACK)/MM),(lo,spin(b),(BOTTOM*Y-PACK)/MM)])
        v,f=stack([base,rotor])
    r,u,behind=basis(camera[:3]-camera[3:6],camera[8]*D)
    eye,vp=lens(camera[:3],camera[3:6],camera[6],camera[7],tap,MM,camera[8]*D,.0011,108.)
    if options.get('dry',False):lost=3
    show=np.r_[t,camera,theta,faceted()[1].ravel()]
    return v,f,air,tri,show,eye,vp,SUN,t+lost*1551.
def opt(t):
    if t<4435.5:return MOVE(t)
    if t>4777.5:return RECALL(t)
    a=BELLS(t)
    a[:3]-=PACK;a[3:6]-=PACK
    return a
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    theta=pose[10:13]
    points=[O,cover(NOD,STARTANGLE,.91),rootPoint(-1.1,.01,.17),rootPoint(-6.5,-6.5),rootPoint(6.5,6.5),
        ravel(arr(15.3)),ravel(arr(-16.3)),co(NOD,.17,3.561),co(NOD-.17,.17,3.561)]
    for h,a in zip([TOP,BOTTOM],theta):
        p=Y*h-PACK
        points.extend([p,p+spin(a)@(X*600.),p-spin(a)@(X*600.)])
    pts=np.vstack([*points,pose[13:].reshape(-1,3)])
    return dict(global_t=float(pose[0]),face=pose[1:10].tolist(),phase=theta.tolist(),pack_mm=PACK.tolist(),
        reference_pts=pts.tolist(),landmarks=project_all(pts/MM,vp).tolist(),
        piece=float(13.),scale_mm=float(MM))

