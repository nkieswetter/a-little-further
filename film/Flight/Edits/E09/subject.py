"""05A. The river has one clock for the two shadows. Bring the lens up from
the water in the company of the shadow, keeping the two axes separate."""
from airkit import *
from watershed import K,S
from aerostat import W,spar,frame
from copses import world
from ciconia import bird,pattern
import continuum as old
REFERENCE=np.array([-3.81,0.,-21.643])
def ground():
    v,f=world()
    v[:,:3]-=REFERENCE/S
    return v,f
A=railway([
# Camera relative to unbanked machine shadow. Aim until the turn onto the bird.
 [1253,-3.53,10.115,9.13,-3.137,0.,-.15,19.571,-1.453,.0051],
 [1261,-4.5,10.17,8.34,-4.32,0.,-.01,17.3,-1.1,.0049],
 [1273,-6.192,8.23,6.18,-6.43,.0,.286,11.38,-.35,.0049],
 [1286,-6.586,5.39,4.27,-7.026,.0,-.201,6.994,1.99,.0052],
 [1296,-6.43,4.204,3.4,-7.437,0.,-.524,5.41,3.66,.0061],
 [1304,-6.401,5.842,4.906,-7.991,.072,-.456,5.261,2.67,.0065],
 [1311,-3.612,9.89,9.021,-7.826,.71,-.271,9.71,-.51,.0099],
 [1321,-.683,13.12,13.424,-5.49,4.81,4.34,12.231,-1.36,.012],
 [1333,.718,13.6,14.395,-1.46,8.46,8.103,6.35,-3.71,.0096],
 [1345,-.3,13.22,14.51,.0,11.,11.,3.27,-4.33,.0081],
 [1365,-.72,12.386,12.933,.0,11.,11.,2.1,-.84,.0061],
 [1381,-.633,12.3,12.086,.0,11.,11.,1.641,1.763,.0057],
 [1405,.01,12.826,11.682,.0,11.,11.,1.082,1.005,.0053]
],(6,8))
BIRD=railway([
# Find a shallow approach on port, follow the neck, climb over the primary fan.
 [1313,-3.4,2.11,4.96,-1.28,-1.73,-1.865,2.,0.],
 [1323,-1.785,2.129,3.61,-.579,-.46,-.883,3.,0.],
 [1333,-.807,2.277,3.36,-.21,-.161,-.394,3.905,.0],
 [1344,-.962,1.66,2.786,-.098,.0,-.136,3.25,.0],
 [1357,-1.69,1.232,2.321,-.043,.023,-.109,2.914,.051],
 [1368,-2.071,1.319,1.839,-.044,.051,-.111,2.673,.051],
 [1379,-1.976,1.476,1.271,-.053,.09,-.183,2.202,.116],
 [1389,-1.447,1.629,.819,-.258,.122,-.128,1.78,.326],
 [1397,-1.061,1.414,.381,-.604,.163,-.016,1.354,.891],
 [1405,-.874,1.369,.32,-.813,.184,-.021,1.247,1.],
 [1410,-.86,1.376,.329,-.86,.178,-.013,1.156,1.]
],(6,))
def flight(t):
    p,b=old.flight(t)
    correction=-6.9*ease(1287.,1306.,t)+5.6*ease(1313.,1338.,t)
    return p,b@roll(correction*D)
def shadow(t):
    g=old.pool(old.origin(t))
    return g+X*(-8.248-.81*ease(1274.,1319.,t)+.51*ease(1339.,1409.,t))+Z*(5.319-.171*(t-1255.-ramp(t,1279.,1301.)))
def chest(t):
    return shadow(t)+K*((10.35+.66*ease(1309.,1345.,t)+.086*sin((t-1279.)*.067))/K[1])
def carriage(t):
    s=chest(t)
    a=(chest(t+.02)-chest(t-.02))*25.
    direction=atan2(a[0],-a[2])
    heel=4.73-9.66*ease(1271.,1287.,t)+5.71*ease(1293.,1325.,t)+3.24*sin(t*.062+1.727)
    att=spin(direction)@pitch(D*(1.61+.61*sin(.112*t)))@roll(D*heel)
    return s,att
def rail(t,body,b):
    p=old.pool(old.origin(t))
    c=A(t);e=BIRD(max(1313.,t))
    centre=c[:3]+p;target=c[3:6]+p
    w,angle,ap=c[6:]
    if t<1276.:
        origin0,aim0,field0,ap0,angle0,h=old.rail(t)
        mix=ease(1254.22,1276.,t)
        centre=origin0+(centre-origin0)*mix
        target=aim0+(target-aim0)*mix
        w=field0+(w-field0)*mix;ap=ap0+(ap-ap0)*mix
        angle=angle0+(angle-angle0)*mix
    if t>1315.:
        mix=ease(1315.,1344.,t)
        centre=centre+(body+b@e[:3]-centre)*mix
        target=target+(body+b@e[3:6]-target)*mix
        w=exp(log(w)+(log(e[6])-log(w))*mix)
    horizon=unit(Y*(1.-e[-1])-Z*e[-1])
    return centre,target,w,ap,angle,horizon
@lru_cache(1)
def packed():
    # The wing and stork have the same local registration and draw
    # order on both paths. Copy one rest buffer including face offsets.
    (v,f),lace=frame()
    w,g,_=pattern()
    a,b=stack([(v,f),(w,g)])
    return a,b,len(v)
def exposure(t,options):
    t,tap=time_at(t,options,1255)
    p,b=flight(t);body,att=carriage(t)
    cen,target,w,ap,angle,h=rail(t,body,att)
    eye,vp=lens(cen-REFERENCE,target-REFERENCE,w,ap,tap,S,angle*D,.0055,108.,h)
    obj,lace=frame()
    q,c=posed(lace,b,p/S)
    clipped=options.get('shut',False)
    stiff=options.get('stiff',False)
    if options.get('packed',False):
        rest,faces0,n=packed()
        v=rest.copy();f=faces0.copy()
        v[:n,:3]=obj[0][:,:3]@b.T+p/S
        v[:n,3:6]=obj[0][:,3:6]@b.T
        hen,joints,fan=bird(t,body/S,att,clipped,stiff,v[n:])
        if options.get('smooth'):v[n:,1]-=40.
    else:
        wing=posed(obj,b,p/S)
        hen,joints,fan=bird(t,body/S,att,clipped,stiff)
        if options.get('smooth'):hen[0][:,1]-=40.
        v,f=stack([wing,hen])
    v[:,:3]-=REFERENCE/S
    q[:,:3]-=REFERENCE/S
    j=joints@att.T+body;tips=fan@att.T+body
    beak=body+att@np.array([0.,.072,-.891])
    eyeL=body+att@np.array([-.053,.117,-.622])
    points=np.array([old.pool(p),old.pool(p+b@spar(-W)),shadow(t),body,beak,eyeL])
    pose=np.r_[t,p,b.ravel(),body,att.ravel(),cen,target,w,ap,angle,h,j.ravel(),points.ravel(),tips[:,:,-1].ravel()]
    pose=np.r_[pose,tips[0].ravel()]
    return v,f,q,c,pose,eye,vp,K,t
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    hinges=pose[37:55].reshape(6,3)
    if not np.allclose(np.linalg.norm(hinges[::3]-hinges[1::3],axis=1),np.linalg.norm(np.array([.256,.048,.093])),rtol=.0001):raise ValueError('shoulder')
    points=pose[55:73].reshape(6,3)
    remiges=pose[73:133].reshape(20,3)
    k=dict(global_t=float(pose[0]),rig=pose[1:55].tolist(),where=points.tolist(),screen=project_all((points-REFERENCE)/S,vp).tolist(),
       primary=project_all((remiges-REFERENCE)/S,vp).tolist(),penumbra=project_all((old.pool(remiges)-REFERENCE)/S,vp).tolist())
    if pose[0]>1400.:
        k['guide']=project_all((pose[133:].reshape(-1,3)-REFERENCE)/S,vp).reshape(10,6,2).tolist()
    return k
