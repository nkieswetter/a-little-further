"""A LITTLE FURTHER / 03. Local picture 0 is the frame after E17.
The workshop and actual E17 stock survive the join. The paper drawing
remains under the miniature, including both lesser studies."""
from rocker import *
from carving import join,carry
from forms import block,project
from folio import surroundings,sheet,LC,LU
from daylight import deck,veil_flux,attenuate
from dive import track,BASE,ORIGIN
from windlass import plinth,angle,rate,paid,cord,coordinates,ray,tangent,PER,RUN,LIP,EDGE
from helicoid import sail,skin,at_mm,ODDS,eyelet,radial,width,up
def ground():
    pieces=[surroundings(),block([0.,-8.442,-12.],[1240.,16.,904.],10,3.1),block([0.,111.,-391.],[1237.,366.,36.],14,3.2)]
    # Continue the rear wall, sitting 4 mm behind its last lapped board.
    # The extreme right ray passes X=900 mm at the low point of the turn.
    # No adjustment to the eye, machine, negative fill, window, or paper.
    pieces.append(block([851.,111.,-395.],[508.,366.,36.],14,3.2))
    v,f=join(pieces)
    v[:,:3]=(v[:,:3]+SHIFT)/MM
    return v,f
def rising(t):
    # Before the silhouette comes clear the drawing reads the equation
    # z = 25.6 - h + .243 depth. Keep its lower right tip at the exact nib.
    # Take the bearing plane out of the chart around the foot, easing open
    # the depth of the folds as the light travels past the viewer.
    f=ease(489.,531.,t)
    turn=ease(479.,501.,t)*(1.-ease(497.,518.,t))
    sweep=ease(483.,506.,t)*(1.-ease(495.,528.,t))
    k=.04363*(1.-ease(489.,517.,t))+.043*turn
    b=.020*(1.-ease(487.,531.,t))+.079*sweep
    a=.006+.994*f
    s=1.891-1.071*ease(477.,491.,t)-.82*ease(487.,502.,t)
    return np.array([[1.,0.,0.],[k,a,b],[0.,f-1.,.243+.757*ease(486.,526.,t)]]),s
def draw(pair,M,loc):
    v,f=pair
    d=v.copy()
    d[:,:3]=v[:,:3]@M.T+loc
    norm=unit(v[:,3:6]@np.linalg.inv(M))
    d[:,3:6]=norm
    return d,f
@lru_cache(1)
def stocks(t):
    a,b,z=sheet(t,True)
    return join([deck(),a])
def strike(v,field,limit=32.):
    # Use the E17 two-moment attenuation only on possible receivers.
    o,a,b=field
    x,z=v[:,0],v[:,2]
    ids=(v[:,1]<limit)&(x> -22.)&(x<137.)&(z>78.)&(z<297.)
    if not np.any(ids):return 0.
    p=v[ids].copy()
    k=attenuate((p,None),field)
    v[ids,3:6]=p[:,3:6]
    return k
@lru_cache(1)
def static_stage():
    return draw(plinth(),LU,BASE)
@lru_cache(1)
def moving_line(t):
    return cord(t)
def receivers(v,limit):
    # Cache light-space addresses on genuinely stationary stock. The moving
    # cloth and its two moment fields are still solved at every new pose.
    from daylight import AXES,PITCH
    x,z=v[:,0],v[:,2]
    ids=np.flatnonzero((v[:,1]<limit)&(x> -22.)&(x<137.)&(z>78.)&(z<297.))
    q=v[ids]
    return ids,(q[:,:3]@AXES*PITCH),q[:,1].copy()
def expose_stock(out,stock,bundle):
    ids,plane,height=stock
    base,field,level=bundle
    u,w=(plane-base).T
    sy,sx=field.shape
    x=np.clip(u.astype(np.int32),0,sx-2)
    y=np.clip(w.astype(np.int32),0,sy-2)
    a=np.clip(u-x,0.,1.)
    b=np.clip(w-y,0.,1.)
    def val(tex):
        return ((1.-a)*tex[y,x]+a*tex[y,x+1])*(1.-b)+((1.-a)*tex[y+1,x]+a*tex[y+1,x+1])*b
    loss=val(field)
    smooth=np.clip((val(level)-height+.36)/2.1,0.,1.)
    k=loss*smooth*smooth*(3.-2.*smooth)
    out[ids,3:6]*=(1.+k[:,None])
    return k.max()
@lru_cache(1)
def seated():
    # A single resting layout for the entire seated interval. Material
    # stations and topology of the reel never change. The free line has
    # a constant number of ply stations but deforms and is relaid in full.
    paper=stocks(484.)
    shoe=static_stage()
    solid=sail()[0]
    root=moving_line(548.)
    v,f=join([paper,shoe,solid,root])
    b=len(paper[0])
    a=b+len(shoe[0])
    m=a+len(solid[0])
    uv=receivers(paper[0],82.)
    sole=receivers(shoe[0],32.)
    v[:a,:3]=(v[:a,:3]+SHIFT)/MM
    return v,f,b,a,m,uv,sole,root[1]
@lru_cache(1)
def model(t,loss):
    turn=angle(t)
    reel=space_y(-turn)
    fold,s=rising(t)
    tr=LU@fold
    rot=tr@reel
    location=BASE-Y*s
    solid,panels,skin_a,skin_b=sail()
    linen=draw(panels,rot,location)
    line=draw(moving_line(max(t,548.)),tr,location)
    shadow=0.
    if not loss:
        top=(skin_a@rot.T+location)[None]
        edge=(skin_b@rot.T+location)[None]
        field=veil_flux(top,edge,.729,.422,1.)
        strike(line[0],field)
    if t>=531.:
        # Fill a private buffer for this sample. The shared rest layout
        # holds no light or pose computed for a preceding exposure.
        bed,f,b,a,m,uv,sole,cord_faces=seated()
        v=bed.copy()
        fixed=static_stage()
        v0=v[:b]
        timber=(v[a:m],solid[1])
        head=timber[0]
        head[:,:3]=solid[0][:,:3]@rot.T+location
        head[:,3:6]=unit(solid[0][:,3:6]@np.linalg.inv(rot))
        if not np.array_equal(cord_faces,line[1]):raise ValueError('Cord topology changed')
        v[m:]=line[0]
        if not loss:
            shadow=expose_stock(v0,uv,field)
            expose_stock(v[b:a],sole,field)
            strike(head,field,17.55)
        v[a:,:3]=(v[a:,:3]+SHIFT)/MM
    else:
        # During the actual emergence retain the original whole deformation,
        # including the last of the cover's independent fall at the join.
        fixed=draw(plinth(),LU@np.array([[1.,0.,0.],[0.,fold[1,1],0.],fold[2]]),location)
        timber=draw(solid,rot,location)
        v0,f0=stocks(min(484.,t))
        v0=v0.copy()
        if not loss:
            shadow=strike(v0,field,82.)
            strike(fixed[0],field)
            strike(timber[0],field,17.55)
        v,f=join([(v0,f0),fixed,timber,line])
        v[:,:3]=(v[:,:3]+SHIFT)/MM
    p,c=linen
    # Landmarks are in the very same physical space as the geometry.
    seam=np.array([.0,at_mm(ODDS),.06,.09,.16,.228,.31,.49,.71,1.])
    pts=skin(seam,0.)@rot.T+location
    pierced=skin(seam[1],eyelet(seam[1]))@rot.T+location
    marks=coordinates(np.array([PER*RUN+3.62,PER*RUN+5.898]),t,None)@tr.T+location
    shoe=BASE+LU@np.array([18.01,0.,0.])
    pivot=location+tr@(Y*EDGE)
    poles=location+tr@(Y*61.076)
    drum=pivot+LIP*np.array([X,Z,-X,-Z,ray(-.17)])@rot.T
    target=BASE+LU@np.array([35.6*cos(.43),0.,6.02+35.6*.243*sin(.43)-25.60])
    # The actual first mortise on the outer rim, a check of a fixed vertex
    # inside each submitted array. Ring sections have 193 columns.
    anchor=fixed[0][2*193,:3].copy()
    flags=[np.linalg.det(fold),turn,rate(t),paid(t),shadow,anchor[1]-.335,
           fixed[0][:,1].min()-.335,width(seam[1]),len(v0),len(fixed[0]),len(timber[0])]
    if flags[0]<=0:raise ValueError('Reversal in the wet paper')
    if t>=531.:
        if max(abs(flags[5]-.168),abs(flags[6]))>1.e-5:raise ValueError('Moving foot')
        if np.linalg.norm((poles-pivot)-Y*(61.076-EDGE))>1.e-6:raise ValueError('Shaft runout')
        if abs(np.linalg.norm(drum[0]-pivot)-LIP)>1.e-6:raise ValueError('Hub radius')
    loc=np.vstack([target,anchor,shoe,pivot,poles,drum,pts,pierced,marks])
    obs=np.r_[loc.reshape(-1),flags]
    p[:,:3]=(p[:,:3]+SHIFT)/MM
    return v,f,p,c,obs
def exposure(t,options):
    if 'study' in options:
        t=options['study'][round(t)]+(t-round(t))
    else:t=t+477.
    v,f,p,c,q=model(548. if 531.<=t<=548. else t,options.get('clear',False))
    eye,vp,a=track(t,options,q[33:36]*.413+q[60:63]*.587)
    obs=np.ascontiguousarray(np.r_[q,a,t])
    return v,f,p,c,obs,eye,vp,SUN,-2.75
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    p=pose[:69].reshape(23,3)
    reg=pose[69:80]
    a=np.c_[(p+SHIFT)/MM,np.ones(len(p))]@vp.T
    pix=a[:,:2]/a[:,3:4]*[960.,-540.]+[960.,540.]
    if pose[-1]>531.:
        # Compare measured submitted points with the agreed axle and foot.
        foot=v[int(reg[8])+386,:3].astype(float)*MM-SHIFT
        if np.max(abs(foot-p[1]))>3.e-5:raise ValueError('Check the seated rim')
    return dict(global_t=float(pose[-1]),lens=pose[-9:-1].tolist(),bearing=reg.tolist(),
        landmarks=p.tolist(),screen=pix.tolist(),range_mm=(a[:,3]*MM).tolist())
