"""Outboard perch. All times independent and four evidence groups per
frame are integrated by the host. One continuous mount from the run."""
from dune import *
def sand(t,M,o,shard,rotation):
    # Saltating grains at the low tip, followed by a smaller spatter from
    # the shoe. Ballistic travel is in grade-space metres, including a
    # brief low skip, and ceases in the disturbed sand.
    c=clods()
    u=(t-c[:,0])/30.
    v=np.clip(u,.0,.481);q=c
    trail=np.maximum(.0,2*q[:,4]/9.81)
    active=v<=trail
    y=v*(q[:,4]-4.905*v)
    dt=v-trail
    h=dt*(q[:,4]*.254-4.905*dt)
    y=np.where(active,y,np.maximum(.0,h))
    r=np.minimum(trail,v)+np.clip(dt,.0,.147)*.519
    p=np.stack([q[:,1]+q[:,3]*r,y,q[:,2]+q[:,5]*r],1)
    a=np.linspace(0.,TAU,5)[None,None,:]+v[:,None,None]*41.
    b=arr([-1.31,.0,1.34])[None,:,None]
    n=np.stack(np.broadcast_arrays(np.cos(a)*np.cos(b),np.sin(b),np.sin(a)*np.cos(b)),3)
    size=q[:,6]
    p[:,1]-=size*(1.008-.63*np.clip(u*133.,.0,1.))*(1.-np.clip(y/.037,.0,1.))
    pos=p[:,None,None]+n*size[:,None,None,None]*[1.47,1.,.73]
    return scaleAll(batch(pos,n,pos[:,:,:,[0,2]],12),SIZE,ORIGIN)
@lru_cache(1)
def clods():
    rng=np.random.default_rng(136)
    qty=767
    t=HIT+rng.random(qty)**2*8.969
    gone=t>2471.49
    data=rng.normal(0.,1.,(qty,7))
    data[:,0]=t
    # Measured grade origin and centre of the tip path. The spray sits
    # where the structure was on emission, independent of viewing time.
    offsets=[]
    for a in t:
        s,v,x,b,aa,pitch0,bank,yaw=course(a)
        q=arr([-SKID,.005,SPLIT-.131]) if a>2471.49 else bskin(LFT,.0,.0,-1.)
        pos=b@q+arr([x,.0,-s])
        offsets.append(pos)
    p=np.array(offsets)
    data[:,1]=p[:,0]+.016*data[:,1]
    data[:,2]=p[:,2]+.036*data[:,2]
    data[:,3]=.611*data[:,3]-.59
    data[:,4]=.129+.442*abs(data[:,4])+.684*rng.random(qty)**3
    data[:,5]=1.127*data[:,5]-.344
    data[:,6]=.00123+.00593*rng.random(qty)**2.15
    return data

WALK=railway([
    [2192,0.747,1.658,-6.704,0,-0.208,-10.76,3.139,0.0194,-3.224],
    [2193,0.737,1.516,-7.052,0,-0.207,-10.964,2.992,0.01825,-4.61],
    [2194,0.727,1.414,-7.394,0,-0.207,-11.196,2.883,0.01705,-6.16],
    [2197,0.681,1.189,-8.324,0,-0.207,-12.07,2.638,0.015,-8.47],
    [2202,0.514,1.096,-9.016,0,-0.207,-13.73,3.611,0.0186,-4.49],
    [2209,-0.571,1.379,-7.835,0,-0.164,-15.168,8.541,0.0273,0.71],
    [2216,-1.826,2.641,-5.491,-0.05,0.073,-13.16,11.013,0.0328,2.256],
    [2222,-4.328,5.31,-1.876,-1.239,0.68,-9.74,11.969,0.0271,0.517],
    [2227,-6.379,5.766,-0.212,-1.746,0.903,-6.267,10.84,0.0298,1.047],
    [2231,-8.148,6.646,0.054,-1.613,0.856,-2.429,13.682,0.0264,-7.582],
    [2236,-9.91,7.164,0.091,-1.52,0.415,-0.514,17.724,0.0251,-18.102],
    [2246,-10.28,6.924,0.065,-1.439,0.401,-0.35,17.781,0.0269,-23.55],
    [2250,-9.991,6.437,0.033,-1.497,0.517,-0.571,16.927,0.0275,-20.571],
    [2255,-8.421,5.278,-0.163,-2.528,0.864,-4.248,11.937,0.0236,-3.876],
    [2258,-8.063,4.288,-0.253,-3.103,0.831,-6.013,10.427,0.0212,-0.581],
    [2261,-7.963,3.619,-0.25,-3.613,0.491,-6.644,10.536,0.0188,1.323],
    [2268,-7.822,2.023,0.161,-3.628,0.298,-5.727,9.882,0.0143,0.272],
    [2276,-7.793,1.4,0.839,-3.426996,0.204568,-4.62433,9.395718,0.0114,-1.11],
    [2280,-7.793,1.4,0.839,-3.426996,0.204568,-4.62433,9.395718,0.0114,-1.11]
],(6,7))
def view_at(t,o,m):
    p=WALK(min(t,2276.))
    u,v=p[:3],p[3:6]
    w,ap,twist=p[6:];twist*=D
    hold=ease(2259.,2276.,t)
    k=1.-.411*hold
    v=u+(v-u)*k
    w*=k
    ap*=1.-.657*hold
    p=np.r_[u,v,w,ap,twist/D]
    # The mount settles on the last key. All subsequent movement is the
    # same rigid aircraft motion. No gimbal, aiming correction or zoom.
    return o+m@u,o+m@v,w,ap,twist,m[:,1],p
def exposure(t,options):
    t,tap=time_at(t,options,2194)
    loss=options.get('smooth',False)
    (v,f),o,m,wire,cart,clock,shard,rotation=carry(t,not options.get('whole',False),options.get('rest',False))
    u,r,w,ap,b,up,base=view_at(t,o,m)
    eye,vp=lens(u-ORIGIN,r-ORIGIN,w,ap,tap,SIZE,b,.00047,104.,up)
    (air,tri),flag=pennant(t,False)
    # Exclude the wagon from lowest-aircraft measurement.
    cnt=len(fieldkit()[5][0])
    lowest=int(np.argmin(v[:-cnt,1]))
    low=v[lowest,:3].astype('f8')*SIZE+ORIGIN
    if not options.get('calm',False):
        spray=sand(t,m,o,shard,rotation)
        if spray is not None:v,f=stack([(v,f),spray])
    v,f=stack([(v,f),flag])
    pose=np.r_[t,o,m.ravel(),base,clock,cart,shard,rotation.ravel(),low,wire.ravel()]
    return v,f,air,tri,pose,eye,vp,SUN,(-t if loss else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    when=pose[0];o=pose[1:4];m=pose[4:13].reshape(3,3)
    optics=pose[13:22]
    values=pose[22:38];cart=pose[38:41]
    shaft=pose[41:53];lowest=pose[53:56]
    wire=pose[56:].reshape(-1,3)
    if abs(np.linalg.det(m)-1.)>1.e-9:raise ValueError("basis")
    loc=(lowest-o)@m
    s=POST+Y*.621
    check=np.vstack([s,POST,BOW@m.T+o,cart,lowest,wire[0],wire[12],wire[-1],shaft[:3],o+PROPS[0]@m.T,o+PROPS[1]@m.T])
    data=dict(global_t=float(when),hull=pose[1:13].tolist(),lens_mount=optics.tolist(),drive=values.tolist(),
        truck=cart.tolist(),breakaway=shaft.tolist(),lowest_point=lowest.tolist(),lowest_local=loc.tolist(),
        tie=wire[12].tolist(),landmarks=project_all(pt(check),vp).tolist())
    if when<2199.:
        a,b=np.meshgrid(np.linspace(-1.72,1.72,7)+optics[5],[.0,.03797,-.03797])
        q=np.stack([b,np.full_like(b,RAIL),a],2).reshape(-1,3)
        data.update(rail_face=project_all(pt(q),vp).tolist(),rail_metres=q.tolist())
    return data
