"""One more millimetre. The same scale vehicle throughout the rise.
The body, both separate feathering hubs, a translucent cover and a single
fixed ground patch are photographed together at the recorded shutter."""
from basalt import *
@lru_cache(1)
def rover():
    parts,clear=packet(False)
    # Hold the close-side foot detail to the end. The body shares the
    # solar deck, swatch, mast and two hub profiles with the prior insert.
    b=stack([core(True),spindle(False),solar(False),place(parts,PACK)])
    hi,lo=fans(False)
    return (fixed(press(b),MM),fixed(place(clear,PACK),MM),fixed(hi,MM),fixed(lo,MM),
        fixed(press(granules(True)),MM))
@lru_cache(2)
def stand(strip):
    # Original draw order, UV registers and triangle numbers. Copy this
    # immutable rest state, including the weathered grains. Only the
    # moving groups need a fresh transform.
    base,screen,hi,lo,dust=rover()
    I=np.eye(3)
    tri=[(base,I,O),(hi,I,O),(lo,I,O)]
    if not strip:tri.append((dust,None,O))
    v,f=group(tri)
    a,b=group([(screen,I,O)])
    return v,f,a,b
def shift(v,s,b,c):
    v[:,:3]=s[0]@b.T+c
    v[:,3:6]=s[1]@b.T
def expose(t,options):
    frame0=frame(t)
    cam=frame0[:3];aim=frame0[3:6];w,ap,bank=frame0[6:]
    p,r=fly(t,options.get('stuck',False))
    k=phase(t,options.get('same',False))
    if options.get('park',False):k=phase(4513.)
    if options.get('sample',False):k=phase(round(t))
    base,screen,hi,lo,dust=rover()
    seed,faces,cover,veil=stand(options.get('strip',False))
    v=seed.copy();f=faces.copy()
    cloth=cover.copy();cf=veil.copy()
    apex=len(base[0]);u=apex+len(hi[0]);end=u+len(lo[0])
    if t>CONTACT and not options.get('stuck',False):
        shift(v[:apex],base,r,p/MM)
        shift(cloth,screen,r,p/MM)
    shift(v[apex:u],hi,r@spin(k[0]),(p+r[:,1]*TOP)/MM)
    shift(v[u:end],lo,r@spin(k[1]),(p+r[:,1]*BOTTOM)/MM)
    lower=v[:apex,1]
    j=np.argmin(lower)
    weak=v[j,:3].astype(float)*MM
    high=np.array([lower.max(),v[apex:u,1].max(),v[u:end,1].max()])*MM
    tips=np.array([v[apex:u,1].min(),v[u:end,1].min()])*MM
    marks=np.r_[t,p,r.ravel(),k,frame0,weak,high,tips]
    return v,f,cloth,cf,marks
def exposure(t,options):
    t,tap=time_at(t,options,options.get('start',4513))
    v,f,cloth,cf,marks=expose(t,options)
    fr=marks[16:25]
    cam,aim=fr[:3],fr[3:6];w,ap,bank=fr[6:]
    eye,vp=lens(cam,aim,w,ap,tap,MM,bank*D,.031,3024.)
    mode=options.get('loss',0)
    return v,f,cloth,cf,marks,eye,vp,SUN,t+1551.*mode
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    p=pose[1:4];r=pose[4:13].reshape(3,3);theta=pose[13:16];opt=pose[16:25]
    local=[*FEET,PACK,Y*TOP,Y*BOTTOM,Y*211.,O]
    for h,ang in zip([TOP,BOTTOM],theta[:2]):
        local.extend([h*Y+600.*spin(ang)[:,0],h*Y-600.*spin(ang)[:,0]])
    pts=np.stack(local)@r.T+p
    foot=pts[0]
    shadow=pts-light*(pts[:,1]/light[1])[:,None]
    # The actual last corner of the near tread. Index 0 stays the
    # contact reference, a little behind the photographed point.
    axis=unit(FEET[0]-footing(1,1)[0])
    side=unit(np.cross(Y,axis));forward=unit(np.cross(side,Y))
    edge=p+r@(FEET[0]+1.93*forward+2.41*Y-1.936*side)
    a=np.vstack([pts,shadow,CHIP,pose[25:28],edge])
    return dict(global_t=float(pose[0]),body=pose[1:13].tolist(),optics=opt.tolist(),phase=theta.tolist(),
        ray=light.tolist(),geometry=pose[25:].tolist(),foot=foot.tolist(),shard_mm=CHIP.tolist(),
        points=a.tolist(),landmarks=project_all(a/MM,vp).tolist(),origin_mm=PACK.tolist(),
        extent_mm=[384.,490.,1200.])

