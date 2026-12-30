"""A firm pull. Detail, shared geometry, phase and bearing witnesses."""
from december17 import *
from drive import *
def ground():
    body=Y*CART
    g=outerset()
    # The full held airframe, still casting onto every moving subject.
    sub=group([(support_set(False),None,pt(body))])
    solid=scaleAll(stack([carriage(),beams(),bracket()]),SIZE,ORIGIN-body)
    return stack([g,sub,solid])
def moving(t,loss):
    body=Y*CART
    motor=angular(t)
    angle=boxes(t)
    parts,pins=drive_now(t,t<2655.62,not loss,False)
    lift,path,length,amp=tension(t,0,angle,False)
    parts+=[(fixed(lift,SIZE),None,O),(fixed(shroud(t),SIZE),None,O),(forward(),pitch(angle),BOW/SIZE)]
    ties,vib=string_now(t)
    parts.append((fixed(ties,SIZE),None,O))
    rigid=group([(g,b,p+pt(body)) for g,b,p in parts])
    measurements=[]
    for tr,u in zip(trains(),pins):
        lengths=np.linalg.norm(np.roll(u,-1,axis=0)-u,axis=1)
        measurements+=[tr.r,tr.R,tr.size,tr.num,lengths.min(),lengths.max()]
    transfer=np.concatenate([pins[0][[1,int(trains()[0].ell/trains()[0].size)-1]],pins[1][[0,57]],vib])
    return rigid,body,measurements,transfer
@lru_cache(1)
def forward():return fixed(elevator(),SIZE)
def string_now(t):
    a=arr([.782,.686,-.189]);b=arr([2.508,2.269,.273])
    s=np.linspace(0.,1.,33)
    q=a+s[:,None]*(b-a)
    bow=(.00141+.0053*swell(t))*sin(1.481*t+.166*sin(.209*t))
    q+=Z*(bow*np.sin(pi*s)+.0017*sin(t*.913)*np.sin(3*pi*s))[:,None]
    return strand(q,.00273,4,7,Z),q[[0,16,-1]]
# A two-stage focus move. The camera follows one clinched link across the
# crown, then clears the front of the bearing before following the shaft.
INSERT=railway([
 [2618,-1.52,1.57,.809,-1.605,1.511,.637,.146,.0039,-11.74],
 [2622,-1.519,1.566,.812,-1.607,1.5118,.637,.149,.00397,-11.7],
 [2625,-1.538,1.562,.819,-1.629,1.516,.638,.169,.0041,-12.41],
 [2630,-1.688,1.493,.86,-1.704,1.509,.638,.247,.0046,-14.4],
 [2635,-1.882,1.389,.873,-1.757,1.453,.704,.303,.0059,-11.6],
 [2639,-2.019,1.317,.855,-1.716,1.428,.867,.438,.0081,-7.2],
 [2642,-2.07,1.341,.876,-1.736,1.435,1.169,.513,.0091,-5.5],
 [2648,-2.006,1.509,1.055,-1.819,1.479,1.397,.414,.0062,-2.1],
 [2656,-1.941,1.616,1.099,-1.822,1.484,1.41,.371,.0052,.0]
],(6,7))
# Looking between the two screws from below the pair of rudders.
SECOND=railway([
 [2719,.951,.713,-.138,1.794,1.393,1.469,1.621,.021,2.2],
 [2731,1.091,.731,-.258,1.761,1.389,1.469,1.642,.019,1.37],
 [2750,1.36,.816,-.386,1.649,1.318,1.193,1.783,.012,-.71],
 [2771,1.814,1.037,-.412,1.669,1.389,.584,.847,.011,-2.86],
 [2788,2.129,1.267,-.36,1.676,1.381,.612,.858,.014,-1.81],
 [2795,2.192,1.294,-.311,1.687,1.414,.637,.92,.014,-1.19]
],(6,7))
def shoot(t):
    if t<2655.5:return INSERT(t)
    if t<2720.5:
        q=ease(2652.,2739.,t)
        cen=arr([-.024+.036*q,-.266+.036*q,4.07+.387*q])
        phi=(45.7-3.81*q)*D
        gaze=arr([.0,sin(phi),-cos(phi)])
        return np.r_[cen,cen+gaze*(3.027+.34*q),5.372+.657*q,.0048,.0]
    return SECOND(t)
def exposure(t,options):
    t,tap=time_at(t,options,options.get("start",2619))
    loss=options.get('plain',False)
    (v,f),body,meshdata,circuits=moving(t,loss)
    source=shoot(t)
    p=source[:3];r=source[3:6]
    eye,vp=lens(p+body-ORIGIN,r+body-ORIGIN,source[6],source[7],tap,SIZE,source[8]*D,.00023,104.,Y)
    (air,tri),flag=pennant(t,False)
    v,f=stack([(v,f),flag])
    return v,f,air,tri,np.r_[t,body,source,shafts(t),meshdata,circuits.ravel()],eye,vp,SUN,(1. if loss else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    where=pose[1:4]
    tr=pose[28:].reshape(-1,3)
    marks=np.vstack([PROPS[0],PROPS[1],KING,tr])+where
    return dict(global_t=float(pose[0]),truck=where.tolist(),lens_mount=pose[4:13].tolist(),rotation=pose[13:16].tolist(),pitchline=pose[16:28].tolist(),rods=tr.tolist(),landmarks=project_all(pt(marks),vp).tolist(),scene_origin=ORIGIN.tolist())
