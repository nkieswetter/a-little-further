"""A Little Further • The Last Rib / 02. Global indices used by all authoring, local 0 = F150."""
from rocker import *
from wright import build_fore,join,station,witness_wood,support
from vellum import canopy
from folio import surroundings,sheet,LC,LU
from daylight import paper_light,attenuate
from forms import block,project
from studio import camera
def ground():
    pieces=[surroundings(),block([0.,-8.442,-12.],[1240.,16.,904.],10,3.1),block([0.,111.,-391.],[1237.,366.,36.],14,3.2)]
    v,f=join(pieces)
    v[:,:3]=(v[:,:3]+SHIFT)/MM
    return v,f
# Frame, focus in the untouched E13 space, field width, altitude, yaw, pupil, lens distance factor.
A_RAIL=[
[146,39.41,6.59,.0,115.2,11.93,16.61,1.69,1.878],
[150,36.86,6.68,.0,115.,12.31,17.11,1.633,1.878],
[154,32.18,8.34,.0,114.76,11.396,17.5,1.56,1.859],
[160,14.3,13.82,1.29,111.9,9.07,16.4,1.546,1.815],
[167,-22.6,20.9,3.93,108.6,6.51,12.28,1.72,1.728],
[174,-49.41,25.41,4.71,99.42,5.91,9.24,1.77,1.695],
[183,-56.94,26.18,5.76,98.74,5.91,6.12,1.794,1.671],
[192,-57.16,26.41,5.17,108.65,6.84,3.18,1.68,1.673],
[201,-52.74,21.29,13.73,137.51,10.14,2.686,1.589,1.639],
[208,-52.37,4.37,48.61,198.94,15.17,3.17,1.701,1.41],
[214,-52.92,-15.72,80.41,250.4,18.06,4.761,1.883,1.35],
[219,-51.31,-19.81,85.61,261.74,19.57,5.62,1.94,1.359],
[225,-45.56,-9.84,71.9,242.62,18.85,6.64,1.88,1.543],
[232,-25.71,37.91,41.75,172.41,14.18,7.736,1.633,2.204],
[238,-18.2,74.31,24.65,107.19,10.31,7.15,1.359,3.229],
[242,-19.08,83.67,22.85,84.91,8.86,6.49,1.194,3.932],
[245,-21.95,87.48,22.38,79.61,8.59,6.03,1.054,4.163],
[248,-24.55,90.94,21.92,79.8,8.31,5.51,1.03,4.27],
[251,-27.31,94.08,21.83,85.81,8.32,4.863,1.134,4.041],
[254,-32.27,96.05,22.14,110.14,8.42,3.84,1.352,3.439],
[259,-55.74,96.27,24.94,200.29,9.6,0.57,1.799,2.677],
[266,-104.31,78.63,23.47,360.41,11.54,-6.74,2.24,2.06],
[274,-119.61,74.615,25.67,414.75,12.19,-10.91,2.39,2.081],
[288,-125.84,72.99,26.24,420.62,12.34,-15.06,2.51,2.221],
[325,-130.31,70.71,26.11,421.68,12.58,-18.77,2.664,2.323],
[360,-130.31,70.71,26.11,421.68,12.58,-18.77,2.664,2.323],
[369,-123.68,66.65,31.33,418.11,13.59,-18.42,2.7,2.262],
[377,-102.41,57.74,49.81,397.17,15.85,-17.47,2.708,2.044],
[386,-53.91,39.21,88.9,334.71,20.04,-16.51,2.697,1.795],
[393,-17.12,24.01,122.81,258.02,24.11,-15.38,2.81,1.63],
[397,-3.48,17.43,137.8,227.63,26.52,-15.43,2.95,1.593],
[403,6.55,14.3,148.,209.,28.24,-15.8,2.99,1.565]]
B_RAIL=[
[389,-17.11,21.32,175.3,136.,19.72,-32.12,1.53,1.864],
[398,-7.92,27.85,170.74,142.,22.,-36.,1.57,1.8],
[410,11.9,27.93,165.4,150,25.7,-37.9,1.612,1.71],
[426,30,28.31,147.9,164,29.4,-32.67,1.714,1.66],
[440,36.4,30,127,178,31.4,-29,1.854,1.7],
[450,37.4,35.6,117,181,31.7,-25,1.88,1.734],
[455,37,31.7,124,184,34,-21.4,1.834,1.759],
[461,36.69,15.2,139,162,41.47,-16.44,1.727,1.804],
[468,35.02,4.8,149,135,53.91,-10.96,1.633,1.879],
[476,32.98228634,.53,153.29683148,118.41,60.38,-7.16,1.557,1.93],
[485,31.1,.23,155.4,103.,65.88,-4.3,1.52,1.952]]
def dolly(x,y,which):
    # The rail knots describe composition. Share changes of velocity over
    # neighbouring instants, with zero weight at the two registrations
    # and through the locked pressure beat.
    if which==0:
        damp=np.minimum(np.clip((x-151.)/11.,0.,1.),np.clip((320.-x)/17.,0.,1.))
        damp+=np.minimum(np.clip((x-361.)/7.,0.,1.),np.clip((397.-x)/7.,0.,1.))
    else:
        damp=np.minimum(np.clip((x-398.)/8.,0.,1.),np.clip((475.-x)/7.,0.,1.))
    damp=damp*damp*(3.-2.*damp)
    l=y*0.
    reach=1.57 if which==0 else 1.19
    delta=np.arange(-9.,10.)*.51
    fractions=np.exp(-.5*(delta/reach)**2)
    # Use focal length and distance independently.
    v=y.copy()
    v[:,7]=np.log(v[:,3]*v[:,7])
    v[:,3]=np.log(v[:,3])
    for d,k in zip(delta,fractions/fractions.sum()):
        for j in range(v.shape[1]):
            l[:,j]+=np.interp(x+d,x,v[:,j])*k
    l[:,3]=np.exp(l[:,3])
    l[:,7]=np.exp(l[:,7])/l[:,3]
    return x,y+(l-y)*damp[:,None]
@lru_cache(None)
def rail(lens):
    x,y=station((A_RAIL,B_RAIL)[lens],sub=144)
    return dolly(x,y,lens)
# Normalised coordinates on a circular pupil. One per actual time bin centre.
# See Studio/pupil.py and Evidence/Pupil-A48.json, candidate 1.
PUPIL=(
    (0.091541833,0.055286628),
    (-0.741302826,0.567312435),
    (0.177901619,-0.634338425),
    (0.330995662,0.576807098),
    (-0.473689039,-0.092804118),
    (0.677747816,-0.465903366),
    (-0.116718762,0.288631066),
    (-0.073019446,-0.402797842),
    (0.626131367,0.182723306),
    (-0.981379874,-0.101687689),
    (0.622247826,-0.709996246),
    (0.130179479,0.869141548),
    (-0.453979764,-0.421036880),
    (0.300865648,0.034079908),
    (-0.519508746,0.592678217),
    (0.084798778,-0.836429772),
    (0.501851081,0.711301929),
    (-0.643740177,0.034440029),
    (0.802449815,-0.312907024),
    (-0.182547173,0.568244596),
    (-0.422027307,-0.731311023),
    (0.802031719,0.296627051),
    (-0.304793682,0.039259638),
    (0.149720006,-0.281712216),
    (0.104144720,0.301415745),
    (-0.774660033,-0.348314517),
    (0.495440440,-0.313743794),
    (-0.312550623,0.858603045),
    (-0.175565444,-0.658838564),
    (0.577444833,0.459060074),
    (-0.817551375,0.245793267),
    (0.395158899,-0.760691865),
    (0.104225114,0.615187850),
    (-0.121048677,-0.174267624),
    (0.722067841,-0.046160606),
    (-0.364575985,0.303622404),
    (-0.246237199,-0.926275635),
    (0.357234207,0.277984730),
    (-0.802322542,-0.105510697),
    (0.426290236,-0.508664623),
    (-0.057156929,0.832608302),
    (-0.353105834,-0.276757122),
    (0.955481001,0.093290378),
    (-0.647741219,0.438381016),
    (0.075716488,-0.527325041),
    (0.313463144,0.819173702),
    (-0.654163223,-0.569170248),
    (0.444985933,-0.043243677),
)
def track(t,options):
    # The portrait cut moves over the near corner after it has lifted.
    lens=int(t>=397.5)
    xx,values=rail(lens)
    # The lens anticipates the change in elevation by just over one frame,
    # with zero velocity and acceleration of the correction at both ends.
    # Use the real shutter time for the pupil and the entire mechanism.
    exposure_time=t
    if ('feather' in options and 'alternate' not in options
            and 'detail' not in options and 'reverse' not in options):
        ahead,at,up,back,after,end=options['feather']
        if at<t<end:
            def blend(left,right):
                q=min(1.,max(0.,(exposure_time-left)/(right-left)))
                return q*q*q*(10.+q*(6.*q-15.))
            t+=ahead*blend(at,up)-(ahead+after)*blend(up,back)+after*blend(back,end)
    # Identical knots through the first part of the stroke. Sample the
    # first one exactly so roundoff in the rail cannot move a still camera.
    aimTime=325. if 325.<=t<=360. else t
    # Stay with the turn of the shadow. Apply this small change of speed
    # to the path only. The clock still drives the aperture and stage.
    if (197.1<t<241. and 'linger' in options and
        'alternate' not in options and 'detail' not in options and 'reverse' not in options):
        a,b=options['linger']
        aimTime+=a*ease(197.1,211.1,t)-(a+b)*ease(211.1,225.1,t)+b*ease(225.1,241.,t)
    # Only the main tracking lens changes its pace, never the stroke
    # driving the arm, the response delay or the aperture schedule.
    wake=0.
    if lens==0 and 'bank' in options and not (
          'alternate' in options or 'reverse' in options or 'detail' in options):
        wait,carryx,carryy,wider,back,look=options['bank']
        wait*=ease(361.,383.55,t)*(1.-ease(384.32,397.5,t))
        aimTime-=wait
        wake=ease(360.4,380.87,t)*(1.-ease(381.9,397.5,t))
    x,h,z,width,elev,yaw,radius,ratio=(np.interp(aimTime,xx,col) for col in values.T)
    target=np.array([x,h,z])
    if 'alternate' in options:
        u=ease(320.,448.,t)
        target=np.array([-82.+9.63*u,58.24-6.01*u,22.8+18.*u])
        width=551.6-5.7*u
        elev=35.7+u*7.1
        yaw=-37.35-6.47*u
        radius=1.421
        ratio=1.493
    if 'gallery' in options:
        # Lens study alone. Select twelve views close to the hold.
        gallery=[[[-112.7,66.72,30.24],417.58,13.94,-8.23,2.37,1.978],[[-111,69.7,24.1],427,11.66,-14.4,2.4,2.13],[[-127.41,70.51,24.54],432.87,14.06,-20.16,2.436,2.051],[[-129.61,76.7,20.11],453.66,18.25,-22.9,2.475,1.86],[[-123.24,72.9,18.93],431.74,18.58,-12.47,2.623,1.924],[[-129.18,75.37,12.94],459.43,23.17,-19.52,2.61,1.83],[[-128.41,82.23,24.13],478.76,27.6,-21.17,2.01,1.851],[[-133.46,75.91,11.21],469.11,22.17,-27.38,2.14,1.893],[[-134.51,71.76,18.19],439.94,13.62,-28.84,2.57,2.146],[[-118.81,71.7,21.4],428.17,10.55,-20.33,2.64,1.73],[[-132,69.5,4.8],444.11,11.85,-24.4,2.842,1.93],[[-130,73.42,21.76],438.81,16.63,-23.85,2.703,2.154]]
        target,width,elev,yaw,radius,ratio=gallery[(round(t)-314)%len(gallery)]
        target=np.asarray(target,dtype=float)
    if 'reverse' in options:
        yaw+=options['reverse'];elev+=6.
        radius*=.636
    if 'detail' in options:
        target,width,elev,yaw,radius=options['detail']
        target=np.array(target,float)
        ratio=1.99
    # The second reed is much nearer the lens than the line beside it.
    # Bring the eye a little lower as the wrinkle reaches the hem.
    if 'detail' not in options and 'alternate' not in options and 'reverse' not in options:
        incline=options.get('incline',4.46)
        elev-=incline*ease(226.32,247.2,t)*(1.-ease(248.32,265.71,t))
    # Get the entire fan across the paper before the lift. A change
    # to the lens and its position only. Preserve the cut, the guide
    # and the pose of the hem as it takes the light.
    show=0.
    if 'detail' not in options and 'alternate' not in options and 'reverse' not in options:
        shiftX,shiftY,extra,move,tilt=options.get('reveal',[13.66,-6.92,.188,.061,4.791])
        show=ease(195.8,213.1,aimTime)*(1.-ease(222.8,240.2,aimTime))
        elev+=tilt*show
        extent=1.+extra*show
        width*=extent
        ratio*=(1.+move*show)/extent
    if wake>0.:
        # See the curl with the stem still planted, then travel into the
        # corner in time to meet the next lens. No screen translation.
        elev+=look*wake
        width*=1.+wider*wake
        ratio*=(1.+back*wake)/(1.+wider*wake)
    # Leave more room as we arrive at the leaf. Let the cut bring us
    # close to the corner and relieve the final acceleration of the rail.
    tail=0.
    if lens==0 and 'harbour' in options and not (
           'alternate' in options or 'reverse' in options or 'detail' in options):
        start,end,extraWidth,stepAway,followX,followY=options['harbour']
        tail=ease(start,end,t)
        width*=1.+extraWidth*tail
        ratio*=(1.+stepAway*tail)/(1.+extraWidth*tail)
    e,y=radians(elev),radians(yaw)
    d=np.array([sin(y)*cos(e),sin(e),cos(y)*cos(e)])
    xaxis=unit(np.cross(Y,d));yaxis=np.cross(d,xaxis)
    # Keep the length of the reed, the eye and the last turn of the
    # knot in the light together as the diagonal exits the near panel.
    # A translation of the lens and its target. No image registration.
    if 'detail' not in options and 'alternate' not in options and 'reverse' not in options:
        dx0,dy0=options.get('reach',[15.41,2.583])
        glide=ease(222.8,242.32,aimTime)*(1.-ease(248.3,269.4,aimTime))
        target=target+glide*(-dx0*xaxis+dy0*yaxis)
        width*=1.+options.get('allowance',.0419)*glide
    if wake>0.:target=target+wake*(carryx*xaxis+carryy*yaxis)
    if tail>0.:target=target+tail*(followX*xaxis+followY*yaxis)
    if show>0.:target=target+show*(shiftX*xaxis+shiftY*yaxis)
    span=width*.5;dist=width*ratio
    t=exposure_time
    count=options['samples']
    tap=max(0,min(count-1,int(((t-round(t))/.424+.5)*count)))
    if count==48 and options.get('pupil',True):
        # Camera only. The chart is identical for every frame of the film.
        # External clock and four exposure weights belong to the starter.
        x0,y0=PUPIL[tap]
        dx,dy=radius*x0,radius*y0
    else:
        j=tap*7%count
        ph=j*2.399963229728653+.13071
        r=radius*sqrt((j+.5)/count)
        dx,dy=r*cos(ph),r*sin(ph)
    if 'rotate' in options:
        # For a separate convergence estimate on the same shutter.
        cr=cos(options['rotate']);sr=sin(options['rotate'])
        dx,dy=dx*cr-dy*sr,dx*sr+dy*cr
    delta=dx*xaxis+dy*yaxis
    p=(target+SHIFT+d*dist+delta)/MM
    vp=camera(p,(target+SHIFT+delta)/MM,span/MM,True)
    # Set the view volume for the entire bench, including the wall on the wide.
    near,far=1.25,112.
    vp[2]=(far+near)/(far-near)*vp[3]
    vp[2,3]-=2.*far*near/(far-near)
    vp[0]+=dx/span*vp[3]
    vp[1]+=dy/span*(16/9)*vp[3]
    if 'caliper' in options:
        # Inspection only. Rigidly mount this very small lens on a fixture
        # over the walnut. The shaft has exactly the same projection through
        # the entire move. The incident light and occluders remain in motion.
        k=rig(max(164.,min(t,387.)))
        basis=k[4]
        foot=(k[5]+SHIFT-basis@SHIFT)/MM
        world_to_rest=np.eye(4)
        world_to_rest[:3,:3]=basis.T
        world_to_rest[:3,3]=-basis.T@foot
        p=basis@p+foot
        vp=vp@world_to_rest
    return p,vp
def points_above(panels,points):
    # Sample the clearance to the lowest triangle above each XZ station.
    # Return 500 if there is no cover. This check concerns the fittings only.
    a=panels[:,:-1,:-1].reshape(-1,3)
    b=panels[:,1:,:-1].reshape(-1,3)
    c=panels[:,:-1,1:].reshape(-1,3)
    d=panels[:,1:,1:].reshape(-1,3)
    lo=np.minimum(np.minimum(a,b),np.minimum(c,d))
    hi=np.maximum(np.maximum(a,b),np.maximum(c,d))
    # In the common projection retain all faces overlapping the bounds
    # of these stations before testing each one independently.
    xmin,ymin,zmin=np.min(points,axis=0)
    xmax,ymax,zmax=np.max(points,axis=0)
    adj=(lo[:,0]<=xmax)&(hi[:,0]>=xmin)&(lo[:,2]<=zmax)&(hi[:,2]>=zmin)
    a,b,c,d,lo,hi=[v[adj] for v in (a,b,c,d,lo,hi)]
    out=[]
    for x,y,z in points:
        keep=(x>=lo[:,0])&(x<=hi[:,0])&(z>=lo[:,2])&(z<=hi[:,2])
        r,s,t,u=a[keep],b[keep],c[keep],d[keep]
        base=np.vstack([r,u]);da=np.vstack([s,s])-base;db=np.vstack([t,t])-base
        det=da[:,0]*db[:,2]-da[:,2]*db[:,0]
        det=np.where(abs(det)<1.e-10,1.e-10,det)
        tx=(x-base[:,0]);tz=(z-base[:,2])
        g=(tx*db[:,2]-tz*db[:,0])/det
        h=(tz*da[:,0]-tx*da[:,2])/det
        got=(g>=0.)&(h>=0.)&(g+h<=1.)
        out.append((base[:,1]+g*da[:,1]+h*db[:,1]-y)[got].min(initial=500.))
    return np.array(out)
def drum_clearance(fabric,centre,arm):
    # The complete cloth and every return. In the local frame of the pulley,
    # enclose its dished rims in a 32-sided prism and check against every
    # triangle. A positive projection for all three vertices on any one
    # supporting plane separates the face. Unresolved values require review.
    v,f=fabric
    xyz=(v[:,:3].astype(float)-centre)@arm
    triangles=f.reshape(-1,3)
    # First remove only faces whose three vertices are on the same
    # far side of one of the six planes of a broad box.
    # A six-bit region code at each submitted vertex rejects faces only
    # where all three corners are beyond the same broad face of the box.
    mask=np.zeros(len(xyz),np.uint8)
    for i in range(3):
        mask|=((xyz[:,i]>9.).astype(np.uint8)<<(2*i))
        mask|=((xyz[:,i]<-9.).astype(np.uint8)<<(2*i+1))
    keep=(mask[triangles[:,0]]&mask[triangles[:,1]]&mask[triangles[:,2]])==0
    if not np.any(keep):return np.array([5.,5.])
    q=xyz[triangles[keep]]
    phi=np.arange(32)*(pi/16.)
    distance=(q[:,:,0,None]*np.cos(phi)+q[:,:,1,None]*np.sin(phi)).min(axis=1).max(axis=1)
    end=np.maximum(q[:,:,2].min(axis=1),-q[:,:,2].max(axis=1))
    # Outer blank, then boss and its axle including the peened near tip.
    return np.array([min(5.,np.max(np.stack((distance-rad,end-depth)),axis=0).min())
                     for rad,depth in [(3.727,1.835),(1.625,3.43)]])
@lru_cache(1)
def ceiling_of_stock():
    # Use the actual stationary submission, including the sides, fixed rag
    # fibres and desk. Only the magnitudes of normals change with the light.
    from daylight import deck
    v,f=deck()
    xyz=v[:,:3].astype(float)
    faces=f.reshape(-1,3)
    second=(v[:,8]==1.) & (v[:,6]>360.)
    mark=second[faces]
    if not np.all(mark==mark[:,:1]):raise ValueError('Crossed paper chart')
    field=faces[~mark[:,0]]
    if not len(field):raise ValueError('Missing desk')
    # The loose sheet always lies within this lower-right quadrant. Include
    # any broad-paper triangle whose bounding box enters the quadrant.
    window=(np.max(xyz[field,0],axis=1)>=-44.) & (np.max(xyz[field,2],axis=1)>=10.)
    desk=xyz[field[window],1].max()
    chart=faces[mark[:,0]]
    flat=(xyz-LC)@LU
    cutoff=flat[chart,2].min()
    along=flat[chart,0]
    middle=(along.min(axis=1)<=57.)&(along.max(axis=1)>=-57.)
    inner=xyz[chart[middle],1].max()
    outer=xyz[chart,1].max()
    return np.array([desk,inner,outer,cutoff])
def leaf_above_stock(loose):
    heights=ceiling_of_stock()
    xyz=loose[0][:,:3].astype(float)
    face=loose[1].reshape(-1,3)
    if xyz[:,0].min()<-43.99 or xyz[:,2].min()<10.01:
        raise ValueError('Check bounds of the desk')
    flat=(xyz-LC)@LU
    edge=flat[:,2]>=heights[3]-.021
    relevant=face[edge[face].any(axis=1)]
    # Entire selected faces against the middle of the drawn sheet. Any
    # triangle approaching a raised outer margin also clears its full crest.
    beyond=abs(flat[:,0])>56.977
    side=relevant[beyond[relevant].any(axis=1)]
    low=np.array([xyz[:,1].min(),xyz[relevant,1].min(),xyz[side,1].min(initial=5.)])
    room=low-heights[:3]
    if room.min()<.002:raise ValueError('Review landing heights '+str(room))
    return np.r_[room,heights]
def certify(leaf,subjects):
    # An L-shaped fence in plan view, in mm. The entire leaf has BOTH
    # z >= depth and dot(p,side) >= left. Prove that each triangle of the
    # rig fails at least one of those tests by a positive margin.
    side=LU[:,0]
    depth=float(leaf[:,2].min())
    def abscissa(v):
        return v[:,0]*side[0]+v[:,2]*side[2]
    left=float(abscissa(leaf).min())
    gap=[]
    for v,f in subjects:
        near=depth-4.0
        whole=depth-float(v[:,2].max())
        if whole>=4.:
            gap.append(whole)
            continue
        keep=v[:,2]>=near
        tri=f.reshape(-1,3)
        pick=keep[tri[:,0]]|keep[tri[:,1]]|keep[tri[:,2]]
        # Include all three corners even for a triangle straddling the cut.
        ab=abscissa(v)
        border=left-float(ab[tri[pick]].max())
        gap.append(min(4.,border))
    return gap
# Static intervals are genuine holds of the mechanism. The lens continues
# over them. Cache only identical geometry, never quantise a moving pose.
@lru_cache(1)
def mount(t,live,clutch):
    k=rig(t,live,clutch)
    return k,*build_fore(k)
@lru_cache(1)
def fan(t,live,clutch,flatrobe,shades,gap,tuck,arc_mask,dressed,draw_mm,start_bay,solar,tied,spool):
    k=rig(t,live,clutch)
    ribs,cloth,panels,rails,silk,bind=canopy(t,k,live,flatrobe,gap,tuck,arc_mask,dressed,draw_mm,start_bay,tied,spool)
    return ribs,cloth,panels,rails,silk,bind,*paper_light(panels,shades,cloth,solar)
@lru_cache(1)
def curl(t,live):
    return sheet(t,live)
@lru_cache(1)
def scene(t,live,clutch,flatrobe,shades,tableau=False,gap=0,tuck=True,arc_mask=63,dressed=True,draw_mm=12.25,start_bay=0,solar=None,tied=True,spool=1):
    kin,rigid,nap,corddata,ledger=mount(max(164.,min(t,387. if live else 288.)),live,clutch)
    w,p,b,arm,finger,off,q,bow,pay=kin
    tf=max(155.,min(t,395. if live else 320.))
    if tableau or 320.<=tf<=325.215:tf=320.
    ribs,cloth,panels,rails,silk,bind,plates,field,dark=fan(tf,live,clutch,flatrobe,shades,gap,tuck,arc_mask,dressed,draw_mm,start_bay,solar,tied,spool)
    saved,pos,h=curl(max(t,361.) if live else 361.,live)
    loose=(saved[0].copy(),saved[1])
    if shades:
        attenuate(loose,field)
        # Sun which has already passed through the sail. The launch normal
        # carries the path factor. Never write back to a cached assembly.
        rigid=(rigid[0].copy(),rigid[1])
        attenuate(rigid,field)
    tip=off+finger@T
    v,f=join([rigid,ribs,loose,plates])
    s,g=join([nap,cloth])
    # Direct distances along a separating vector for the lower stock against
    # each rigid group. The detailed contact test is separate from this drift log.
    n=len(rigid[0])+len(ribs[0])
    d=v[:n,:3]
    e=s[:,:3]
    leaf=v[n:n+len(loose[0]),:3]
    def clearance(x):
        return np.array([x[:,0].max(),x[:,1].min(),x[:,2].max(),np.max(x[:,0]+x[:,2])])
    # These stations are material points. Use actual corner, centre and bearing edge.
    feature=np.stack([tip,p,w,off+finger@HORN,*corddata,panels[0,33,189],panels[1,-1,189],panels[3,-1,162],
        pos[0,-1],pos[-1,-1],pos[52,-1],pos[52,53],pos[52,0],LC,rails[1,-1],rails[2,-1],rails[4,-1],
        spot(rails[1,-1]),spot(rails[2,-1]),spot(panels[3,-1,162]),spot(pos[0,-1])])
    # Recover the bottom of the submitted cap and its receiver at this time.
    # Use the cap radius as a search region, not as a measured gap.
    subset=rigid[0]
    picked=subset[(subset[:,8]==0.) & (subset[:,0]>tip[0]-.54),:3]
    patch=picked[np.linalg.norm(picked-tip,axis=1)<.522]
    bottom=patch[np.argmin(patch[:,1])]
    # The registration test is geometric. The camera and the actual softened
    # cast are evaluated separately. Six points in the screw drawing chart.
    path=np.concatenate([pos[:,0],pos[-1,1:],pos[-2::-1,-1],pos[0,-2:0:-1]],axis=0)
    plane=LC.copy()
    plane[1]=.335
    a0=(spot(path-plane)@LU)[:,[0,2]];a1=np.roll(a0,-1,axis=0)
    flags=[]
    for x0,z0 in [(32.51,9.63),(0.,0.),(-26.,-4.2),(.0,-28.7),(.0,25.6),(5.,-17.11)]:
        ids=(a0[:,0]<x0)!=(a1[:,0]<x0)
        aa,bb=a0[ids],a1[ids]
        crossing=aa[:,1]+(x0-aa[:,0])*(bb[:,1]-aa[:,1])/(bb[:,0]-aa[:,0])
        flags.append(np.count_nonzero(crossing>z0)%2)
    # Nine stations at and just above the outer limits of the moving guides.
    top=p+arm@DRUM
    other=p+finger@TONGUE
    near=off+finger@np.array([-31.,27.,0.])
    upper=[top+arm@[x,3.66,z] for x,z in [(0.,0.),(-3.67,1.64),(3.67,1.64),(-3.67,-1.64),(3.67,-1.64)]]
    upper+=[other+finger@[x,2.25,0.] for x in (-2.,0.,2.)]
    upper+=[near+finger@[0.,2.16,0.]]
    gear=points_above(panels,upper)
    room=drum_clearance(cloth,top,arm)
    # One material point under the double return, plus five stations in
    # the loaded diagonal. Compare them across motion and the stiff control.
    patch=panels[0]
    # Locate a fixed distance under the second ply from the free edge.
    # The old marker is almost on the pinched core. Sample beyond the cord.
    hoop=patch[-1,204]+2.038*unit(patch[-8,204]-patch[-1,204])
    rows=panels[1,41,[51,117,183,249,291]]
    edgeLength=np.linalg.norm(np.diff(panels[:,-1],axis=1),axis=2).sum(axis=1)
    fallen=np.linalg.norm(np.diff(pos,axis=1),axis=2).sum(axis=1)
    turning=np.linalg.norm(np.diff(pos,axis=0),axis=2).sum(axis=0)
    # A separate chart on the fixed sheet. Its first rim address is the
    # analytical start of penwork.helix, before the measured nib wobble.
    rim=plane+LU@np.array([.15+35.6*cos(.43),0.,6.02+35.6*.243*sin(.43)])
    # The crossed three points locate a patch on one piece of linen.
    # They are selected by the same uncut coordinates through each shot.
    yard=np.stack([near,rim,panels[1,51,51],panels[1,51,69],panels[1,53,51],
                  panels[1,47,117],panels[0,54,216],panels[3,35,129]])
    book=np.concatenate([bottom,flags,gear,hoop,rows.ravel(),edgeLength,[fallen[0],fallen[52],fallen[-1],turning[-1]],silk,yard.ravel(),room])
    # Read the real submitted positions and the registered chart indices
    # from the last timber in the rigid group.
    where,rest,uv=witness_wood()
    knots=rigid[0][where]
    if np.max(abs(knots[:,6:8]-uv))>1.e-6:raise ValueError('Drift off the registered vertex')
    compass=np.column_stack((knots[:,:3],knots[:,6:8],rest))
    scalars=np.array([q,bow,pay,h,drop(t,live),impulse(t,live),dark,leaf[:,1].min(),leaf[:,1].max(),e[:,1].min(),v[:n,1].min(),bottom[1],len(rigid[0]),n,len(loose[0]),len(nap[0])])
    lower_room=leaf_above_stock(loose)
    separation=certify(leaf,[rigid,ribs,nap,cloth])
    if min(separation)<=.001:
        raise ValueError('Leaf separation at %.7f requires review. Bounds %s'%(t,separation))
    if abs(ledger[3])>.00002 or abs(ledger[1]-ledger[0])>.003:
        raise ValueError('Recheck cord payout and station count')
    values=np.concatenate((feature.ravel(),scalars,clearance(d),clearance(e),separation,ledger,d[[0,5,11,23]].ravel(),book,compass.ravel(),lower_room,bind.ravel(),[1.,t]))
    v[:,:3]=(v[:,:3]+SHIFT)/MM;s[:,:3]=(s[:,:3]+SHIFT)/MM
    return v,f,s,g,np.ascontiguousarray(values)
def exposure(t,options):
    if 'study' in options:
        j=round(t)
        t=options['study'][j]+(t-j)
    else:t=t+150.
    # During a genuine stationary hold, reuse only the identical mesh.
    # The lens, shutter schedule, evidence and their observations stay live.
    hold=(t>=320. and (t<=325.215 or not options.get('stroke',True)))
    frozen=320. if hold else t
    # Bench inspection of the folds at the specified frame centre only.
    if options.get('still_linen',False):
        frozen=float(round(t));hold=True
    g=scene(frozen,options.get('stroke',True),options.get('clutch',True),options.get('stiff',False),options.get('shades',True),bool(options.get('gallery',False)),int(options.get('gap',0)),bool(options.get('tuck',True)),int(options.get('arc_mask',63)),bool(options.get('dressed',True)),float(options.get('draw_mm',12.25)),int(options.get('start_bay',0)),
        tuple(options['solar']) if 'solar' in options else None,bool(options.get('tied',True)),int(options.get('spool',1)))
    if hold or 'detail' in options:
        pose=g[-1].copy()
        # The close inspection lens sits in front of the paper.
        # Require full bounds on all film views, never on a local loupe.
        pose[-2]=float('detail' not in options)
        pose[-1]=t
        g=(*g[:-1],pose)
    if options.get('flat_grain',False):
        # Deliberately put one term back in shop coordinates. Only the
        # address group changes, leaving the lens, light and motion intact.
        v=g[0].copy()
        ids=((v[:,8]==0)|(v[:,8]==2)) & (v[:,6]<-120.)
        v[ids,7]+=1024.
        g=(v,*g[1:])
    p,vp=track(t,options)
    return (*g,p,vp,SUN,-2.75)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    xyz=pose[:72].reshape(24,3)
    a=pose[72:]
    points=[project((e+SHIFT)/MM,vp) for e in xyz]
    query=project((a[64:67]+SHIFT)/MM,vp)
    measure=a[108:132].reshape(8,3)
    places=np.array([project((q+SHIFT)/MM,vp)[:2] for q in measure])
    g=int(round(pose[-1]))
    sampled={}
    # Verify ten actual bindings by their vertex ranges. The mean of the
    # seven unique points of a thread section gives the core. A trapezoid
    # average over all its complete turns gives the centre of that winding.
    # It must be the corresponding shoulder of the wood. Keep the real UV
    # of the first surface point of each timber ring beside this result.
    tie=a[181:261].reshape(10,8)
    sampled['stitch_stock']=a[261:289].reshape(4,7).round(7).tolist()
    firsts=int(a[12])+np.rint(tie[:,:2]).astype(int)
    shaft=v[firsts[:,0]]
    if not np.all(shaft[:,8]==0.):raise ValueError('Rib register')
    core=np.empty((10,3))
    for j,n in enumerate((6,4)):
        pick=firsts[j::2,1,None]+np.arange((31*n+1)*8)[None]
        plies=v[pick]
        if not np.all((plies[:,:,8]==6.)|(plies[:,:,8]==8.)):
            raise ValueError('Whipping order')
        turns=plies[:,:,:3].reshape(5,31*n+1,8,3)[:,:,:7,:].mean(axis=2,dtype=float)
        core[j::2]=.5*(turns[:,:-1]+turns[:,1:]).mean(axis=1)*MM-SHIFT
    drifts=np.linalg.norm(core-tie[:,2:5],axis=1)
    if np.max(drifts)>.0001:raise ValueError('Misplaced whipping')
    co=core@vp[:,:3].T/MM+vp[:,3]+(SHIFT/MM)@vp[:,:3].T
    pxy=co[:,:2]/co[:,3:4]*[960.,-540.]+[960.,540.]
    sampled['whipping']=np.column_stack((tie[:,5:8],shaft[:,6:8],drifts,pxy)).round(7).tolist()
    if g in (279,294,304,308,312,320,325,332,338,344,351,360) and abs(pose[-1]-g)<.058:
        # The fourth reed. Recover the rightmost visible extent of each
        # actual cross-section on this lens and the film address of the
        # moving cloth very close to the timber. Includes no masking.
        start=int(firsts[6,0])-23*23
        timber=v[start:start+114*23].reshape(114,23,-1)[22:108]
        if np.any(timber[:,:,8]!=0.):raise ValueError('Fourth reed range')
        def top_right(x):
            q=x[...,:3].astype(float)@vp[:,:3].T+vp[:,3]
            return q[...,:2]/q[...,3:4]*[960.,-540.]+[960.,540.]
        plumb=top_right(timber)
        right=plumb[np.arange(len(plumb)),plumb[...,0].argmax(axis=1)]
        top=cloth[int(a[15]):].reshape(6,73,325,-1)
        test=top[3,15:52:3,-13]
        bright=top_right(test)
        incidence=np.abs(test[:,3:6].astype(float)@SUN)
        sampled['fourth_side']=np.rint(right*64.).astype(int).tolist()
        sampled['fourth_pick']=np.column_stack((bright,incidence)).round(5).tolist()
    if g in (150,175,182,202,219,228,231,237,241,242,244,245,246,247,248,249,251,252,254,258,265,281,308,320,325,343,355,361,364,371,377,385,397,412,465):
        # Signed distance from the local plane through the last few
        # millimetres of a reed to each edge and return near the binding.
        # Negative on the other side. A local diagnostic, not a contact test.
        clothrows=cloth[int(a[15]):].reshape(6,73,325,-1)
        if np.any(clothrows[:,:65,:,8]!=15) or np.any(clothrows[:,65:,:,8]!=16):
            raise ValueError('Check order of cloth')
        plies=clothrows[:,:,:,:3].astype(float)*MM
        edge=plies[:,64]
        edge0=edge[:,0];edge1=edge[:,-1]
        begin=unit(plies[:,56,0]-edge0)
        end=unit(plies[:,56,-1]-edge1)
        row=edge1-edge0
        def limits(sign,point,u):
            lateral=unit(sign*row-u*((sign*row*u).sum(axis=1)[:,None]))
            leaf=plies[:,64:,::sign][:,:,:55]
            offset=((leaf-point[:,None,None,:])*lateral[:,None,None,:]).sum(axis=3)
            return np.stack([offset[:,0].min(axis=1),offset[:,1:].min(axis=(1,2))],axis=-1)
        sampled['turn_seat']=np.stack([limits(1,edge0,begin),limits(-1,edge1,end)],axis=1).tolist()
        # Advance on the last three rows of the second ply compared to
        # the needle pitch. A reversal may produce a fret in the seam.
        p0=np.diff(edge,axis=1)
        steps=np.diff(plies[:,-3:],axis=2)
        ratios=np.sum(steps*p0[:,None],axis=3)/np.sum(p0*p0,axis=2)[:,None]
        worst=ratios.min(axis=2)
        sampled['cut_flow']=np.stack([worst,np.argmin(ratios,axis=2),
            (ratios<=0.).sum(axis=2)],axis=2).tolist()
    if (205<=g<=230 or 351<=g<=378) and abs(pose[-1]-g)<.055:
        # Midpoints and two neighbours along each hem at the true edge,
        # the back of its returned ply and the first flat length of cloth.
        # Also register one adjoining point on either side of the pitch.
        turn=cloth[int(a[15]):].reshape(6,73,325,-1)
        band=turn[:,[64,72,53],:,:3].astype(float)*MM-SHIFT
        sample=band[:,:,np.array([81,162,243])].copy()
        sample2=band[:,0][:,np.array([80,161,242])]
        sample3=band[:,0][:,np.array([82,163,244])]
        patch=spot(np.concatenate([sample,sample2[:,None],sample3[:,None]],axis=1))
        sampled['hem_sun_mm']=np.rint(patch[:,:,:,[0,2]]*256.).astype(int).tolist()
    if 436<=g<=476:
        # A rolling leaf can occlude a point twice. The projected boundary
        # alone gives only odd versus even. Here test light rays through
        # the actual triangles of the two faces, edges and attached wisps.
        begin=int(a[13])
        end=begin+int(a[14])
        faces=f.reshape(-1,3)
        lead=faces[:,0]
        select=(lead>=begin)&(lead<end)
        cand=faces[select].astype(np.int32)-begin
        if cand.min()<0 or cand.max()>=end-begin:raise ValueError('Loose sheet range')
        points3=v[begin:end,:3].astype(float)*MM-SHIFT
        sx=points3[:,0]-(points3[:,1]-.335)*SUN[0]/SUN[1]
        sz=points3[:,2]-(points3[:,1]-.335)*SUN[2]/SUN[1]
        marks=[measure[1]]+[LC+LU@np.array([xx,-.134,zz]) for xx,zz in
                     [(0.,0.),(-26.,-4.2),(0.,-28.7),(0.,25.6),(5.,-17.11)]]
        hits=[]
        for wx,wy,wz in marks:
            code=(sx<wx).astype(np.uint8)
            code|=(sx>wx).astype(np.uint8)*2
            code|=(sz<wz).astype(np.uint8)*4
            code|=(sz>wz).astype(np.uint8)*8
            fail=code[cand[:,0]]&code[cand[:,1]]&code[cand[:,2]]
            ix,iy,iz=cand[fail==0].T
            dx=sx[iy]-sx[ix];dz=sz[iy]-sz[ix]
            ex=sx[iz]-sx[ix];ez=sz[iz]-sz[ix]
            px=wx-sx[ix];pz=wz-sz[ix]
            area=dx*ez-dz*ex
            inv=1./np.where(abs(area)>1e-10,area,1.)
            u=(px*ez-pz*ex)*inv
            h=(dx*pz-dz*px)*inv
            level=(1.-u-h)*points3[ix,1]+u*points3[iy,1]+h*points3[iz,1]
            found=(abs(area)>1e-10)&(u>=0.)&(h>=0.)&(u+h<=1.)&(level>wy)
            hits.append(int(np.count_nonzero(found)))
        sampled['leaf_sun_faces']=hits
    if 205<=g<=230 and pose[-2]>.5:
        # Margins of the cast of every submitted moving piece, silk, pin
        # and fold at paper height, excluding the fixed plinth. Compare
        # to the actual finite-source shadow on the receiver as well.
        def cast_bounds(x):
            sx=x[:,0]-x[:,1]*(SUN[0]/SUN[1])
            sz=x[:,2]-x[:,1]*(SUN[2]/SUN[1])
            def at(i):
                return vp[i,0]*sx+vp[i,2]*sz+vp[i,3]
            w=at(3)
            if w.min()<=0.:
                raise ValueError('Cast behind lens')
            ax=at(0)/w
            ay=at(1)/w
            return np.array([(1.+ax.min())*960.,(1.-ay.max())*540.,
                             (1.-ax.max())*960.,(1.+ay.min())*540.])
        body=v[len(support()[0]):int(a[13])]
        sampled['paper_cast']=np.minimum(cast_bounds(body),cast_bounds(cloth)).tolist()
        ins=cloth[int(a[15]):]
        cy=ins[:,0]*vp[1,0]+ins[:,1]*vp[1,1]+ins[:,2]*vp[1,2]+vp[1,3]
        cw=ins[:,0]*vp[3,0]+ins[:,1]*vp[3,1]+ins[:,2]*vp[3,2]+vp[3,3]
        sampled['lowest_linen_y']=float((1.-np.min(cy/cw))*540.)
    if (264<=g<=397 or (398<=g<=476 and eye[0]<-8.)) and pose[-2]>.5:
        # The assembled miniature includes its feet, thread, nap and all
        # returns. Project every submitted vertex before viewport clipping.
        # The support and mechanism are first in the opaque array.
        def bounds(strip):
            pp=strip[:,:3]
            def clip(i):
                return pp[:,0]*vp[i,0]+pp[:,1]*vp[i,1]+pp[:,2]*vp[i,2]+vp[i,3]
            den=clip(3)
            if den.min()<.001:
                raise ValueError('Wide lens behind the miniature')
            x=clip(0)/den
            y=clip(1)/den
            return np.array([(1.+x.min())*960.,(1.-y.max())*540.,
                             (1.-x.max())*960.,(1.+y.min())*540.,
                             den.min()*MM,den.max()*MM])
        nw=int(a[13])
        near=bounds(v[:nw])
        soft=bounds(cloth)
        leaf=bounds(v[nw:nw+int(a[14])])
        sampled['spread']=np.concatenate([near,soft,leaf]).tolist()
    if 266<=g<=380 and pose[-2]>.5 and abs(pose[-1]-g)<.055:
        # Four actual rows on the second bay out from the root. Small,
        # regular hairlines may come from the pleat at the stitch. Read
        # a few of the open-face positions each side of mid-shutter.
        roll=cloth[int(a[15]):].reshape(6,73,325,-1)
        sheet=roll[4,[34,43,51,56],18:307:3,:3].astype(float)
        pix=sheet@vp[:,:3].T+vp[:,3]
        paired=pix[...,:2]/pix[...,3:4]
        sampled['gathers']=np.rint(32.*(paired*[960.,-540.]+[960.,540.])).astype(int).tolist()
    # At alternating frames read the actual optical pass either through
    # the folded edge or through one of the adjacent single layers.
    stops={231:6,236:5,237:6,239:5,241:5,242:2,243:6,244:-1,245:-1,246:5,
        247:6,248:-1,249:2,250:6,251:5,252:-1,253:2,254:-1,255:5,257:-1,266:7,279:5,
        287:-1,301:5,307:7,325:-1,342:7,358:5,364:7,366:5,370:-1,376:5,380:7}
    if g in stops:
        at=stops[g]
        here=query[:2] if at==-1 else places[at]
        if 2.<here[0]<1918. and 2.<here[1]<1078.:
            # The studio/1 material takes the chip observation (Recovery.md).
            sampled['chip']=list(here)
            sampled['loom_station']=int(at)
    return dict(stock_guard=a[174:181].tolist(),grain_knots=a[134:174].reshape(5,8).tolist(),sheave_guard=a[132:134].tolist(),ruled_mm=measure.tolist(),ruled_px=places.tolist(),global_t=float(pose[-1]),stations=xyz.tolist(),pixels=points,takeup=float(a[2]),slack=float(a[1]),wrist=float(a[0]),arrival=float(a[5]),thrust=float(a[4]),turn=float(a[3]),dark=float(a[6]),clear=a[7:12].tolist(),groups=a[12:16].tolist(),bounds=a[16:24].tolist(),leaf_margin=a[24:28].tolist(),transmission=a[28:34].tolist(),support_xyz=a[34:46].tolist(),lower_tip=a[46:49].tolist(),lower_pixel=project((a[46:49]+SHIFT)/MM,vp),outline=a[49:55].tolist(),fittings=a[55:64].tolist(),hem_px=list(query[:2]),diagonal=a[67:82].reshape(5,3).tolist(),seam_length=a[82:88].tolist(),rag_length=a[88:92].tolist(),silk_gauge=a[92:97].tolist(),member_cuts=a[97:108].tolist(),**sampled)
