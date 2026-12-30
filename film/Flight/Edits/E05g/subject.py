"""One pupil held fast as the ground falls away. The eye leaves the mount
only after the skids carry the load. It finds the left-hand sewn edge."""
from coast import *
from muslin import *
# Low, forward side key. Keep this direction for the entire passage.
SUN=unit([1.107,.827,-.313])
PERCH=arr([-7.793,1.4,.839,-5.221423644,.695890552,-2.3789013699999995,5.534077902,.0039102,-1.11])
TRACE=railway([
    [3775.,*PERCH],
    [3782.,-7.7831,1.397,.8389,-5.225,.695,-2.351,5.471,.00424,-1.123],
    [3801.,-7.514,1.312,.6954,-5.687,.585,-1.328,3.012,.00719,-1.641],
    [3816.,-7.128,1.173,.5116,-5.912,.501,-.843,1.697,.0101,-3.219],
    [3833.,-6.691,.953,.269,-5.98,.487,-.631,1.031,.00813,-6.214],
    [3849.,-6.414,.873,-.117,-5.997,.53,-.518,.514,.00667,-9.617],
    [3867.,-6.247,.781,-.264,-5.996,.539,-.504,.307,.00411,-11.3],
    [3896.,-6.167,.731,-.323,-6.,.542,-.478,.193,.00259,-12.7],
    [3923.,-6.121,.692,-.371,-6.,.5451,-.462,.121,.00211,-13.12],
    [3948.,-6.092,.665,-.391,-5.999,.5461,-.453,.064,.00191,-12.87],
    [3966.,-6.067,.644,-.407,-6.0007,.5473,-.449,.0281,.00196,-12.41]
],(6,7))
@lru_cache(1)
def hangar():return loft()[0],cradle()
def lift(t,options,flag):
    s,speed,x,m,a,p,b,h=approach(t)
    still=options.get('calm',False)
    # Keep the first-flight rig and compose the local movements once.
    o=arr([x,.0,-s])
    rigging,path,amp=rig(t,m,o,a,still,True)
    wing,shift=breathe(t,still)
    metal,skid=hangar()
    body=[(q,m,pt(o)) for q in (metal,skid,wing)]+rigging
    # One packed buffer. Keep the ranges of the full hull, rolling gear
    # and pennant explicit so each part receives only its own transform.
    dolly=truckset(t)
    nv=sum(len(g[0])for g,_,_ in body);nf=sum(len(g[3])for g,_,_ in body)
    nc=sum(len(g[0])for g,_,_ in dolly);nf0=sum(len(g[3])for g,_,_ in dolly)
    full,faces1=group(body+dolly+[(fixed(flag),None,O)])
    v=full[:nv]
    # Read the lowest of ALL occupied vertices. Apply one translation, in
    # the same frame, to every part. Never move the ground or the truck.
    lo=np.argmin(v[:,1]);low=float(v[lo,1]*SIZE+ORIGIN[1])
    height=stand(t,low,options.get('high',False))
    o+=height*Y;v[:,1]+=height/SIZE
    bottom=v[lo,:3].astype('f8')*SIZE+ORIGIN
    count=len(metal[0])+len(skid[0])
    rim=v[count:count+len(wing[0]),:3]
    q=rim[np.argmin(rim[:,1])].astype('f8')*SIZE+ORIGIN
    # The flat unobstructed centre path is wider than both skids. Make
    # an independent check of the actual off-centre clearance.
    side=abs(v[:,0]*SIZE+ORIGIN[0])>1.31
    col=np.ascontiguousarray(v[:,1])
    off=float(np.min(col,where=side,initial=1.e4)*SIZE+ORIGIN[1])
    runner=float(np.min(col,where=~side,initial=1.e4)*SIZE+ORIGIN[1])
    metric=arr([s,speed,p,b,h,a/D,amp,height,low,runner,off,float(v[:,0].min()*SIZE+ORIGIN[0]),float(v[:,0].max()*SIZE+ORIGIN[0]),
                float(v[:,2].min()*SIZE+ORIGIN[2]),float(v[:,2].max()*SIZE+ORIGIN[2])])
    cart=Y*CART-Z*onward(t)
    pts=np.stack([o+m@path[0],o+m@path[12],o+m@path[-1],o+m@shift[4:7],o+m@shift[7:10]])
    return full,faces1,o,m,metric,bottom,q,cart,pts,shift[:4],(nv,nf,nc,nf0)
def exposure(t,options):
    t,tap=time_at(t,options,options.get('start',3301))
    (air,tri),flag=pennant(t,False)
    v,f,o,m,readings,bottom,edge,cart,ties,wind,counts=lift(t,options,flag)
    opt=PERCH if t<=3775. else TRACE(t)
    cam=o+m@opt[:3];look=o+m@opt[3:6]
    w,ap,twist=opt[6:]
    eye,vp=lens(cam-ORIGIN,look-ORIGIN,w,ap,tap,SIZE,twist*D,.00047,104.,m[:,1])
    marks=np.r_[t,o,m.ravel(),opt,readings,bottom,edge,cart,ties.ravel(),wind,shafts(t),counts]
    return v,f,air,tri,marks,eye,vp,SUN,(-t if options.get('shade',False) else t)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    o=pose[1:4];m=pose[4:13].reshape(3,3)
    opt=pose[13:22];metric=pose[22:37]
    bottom=pose[37:40];edge=pose[40:43]
    cart=pose[43:46];ties=pose[46:61].reshape(-1,3)
    local=(bottom-o)@m
    base=edge-light*edge[1]/light[1]
    corner=o+m@bskin(LFT,.0,.0,-1.)
    marks=np.vstack([bottom,edge,base,corner,corner-light*corner[1]/light[1],*ties,cart,POST,POST+.623*Y,BOW@m.T+o])
    return dict(global_t=float(pose[0]),hull=pose[1:13].tolist(),lens_mount=opt.tolist(),
        drive=metric.tolist(),truck=cart.tolist(),lowest_point=bottom.tolist(),lowest_local=local.tolist(),
        landmarks=project_all(pt(marks),vp).tolist(),wing_low=edge.tolist(),hem=ties[4].tolist(),soundings=survey(pose[0],pose,v,f,cloth),wire=ties[1].tolist(),
        displacement=pose[61:65].tolist(),rotation=pose[65:68].tolist(),scene_origin=ORIGIN.tolist())
# These measurements are made on the posed triangles during the shutter.
# Static ground gets its own conservative paired height envelope every 25 cm.
# Adjacent bins include a crossing triangle, not only its lowest point.
@lru_cache(1)
def obstacles():
    v,f=ground()
    h=(v[:,:3].astype('f8')*SIZE)+ORIGIN
    # The sky shell and distant buildings cannot overlap the aperture bed.
    q=h[f]
    edge=np.max(abs(q),(1,2))<103.
    q=q[edge]
    xl=q[:,:,0].min(1);xh=q[:,:,0].max(1)
    zl=q[:,:,2].min(1);zh=q[:,:,2].max(1)
    yh=q[:,:,1].max(1)
    zone=(xl<7.23)&(xh> -7.23)&(zl< -3.)&(zh> -56.)
    # Post is separately enclosed, with the moving flag and its fringe.
    mast=zone&(xl> -2.3)&(xh< -2.147)&(zl> -19.814)&(zh< -19.663)&(yh>.043)
    postbox=np.vstack([q[mast].min((0,1)),q[mast].max((0,1))])
    rows=zone&(~mast)
    peak=np.full((2,216),-1.)
    lo=np.maximum(0,np.floor((-3.-zh[rows])*4.).astype(int))
    hi=np.minimum(215,np.floor((-3.-zl[rows])*4.).astype(int))
    near=(xl[rows]<1.31)&(xh[rows]>-1.31)
    away=(xl[rows]<-1.31)|(xh[rows]>1.31)
    height=yh[rows]
    for j in range(int((hi-lo).max()+1)):
        select=lo+j<=hi
        for i,mask in enumerate((near,away)):
            use=select&mask
            np.maximum.at(peak[i],lo[use]+j,height[use])
    return peak,postbox
def survey(t,pose,v,f,air):
    nv,nf,cart,cf=pose[68:72].astype(int)
    bounds=pose[33:37]
    lowest=pose[38]
    if t<LIFT:return [.0,.0,1.,1.,1.,1.,1.,1.,1.,1.,1.]
    peak,postbox=obstacles()
    start=max(0,int((-3.-bounds[3])*4.))
    end=min(215,int((-3.-bounds[2])*4.))
    centre,side=peak[:,start:end+1].max(1)
    if bounds[0]<-7.22 or bounds[1]>7.22 or bounds[2]<-56. or bounds[3]>-3.:raise ValueError('outside measured runway')
    # Box the actual pennant, including the moving transparent fringe.
    fin=np.vstack([v[nv+cart:,:3],air[:,:3]]).astype('f8')*SIZE+ORIGIN
    postmin=np.minimum(postbox[0],fin.min(0));postmax=np.maximum(postbox[1],fin.max(0))
    post0=postmax[1];a=postmin[0];b=postmax[0]
    c=postmin[2];d=postmax[2]
    # Freight bed and outer pair of keeper lips, independently.
    dolly=v[nv:nv+cart,:3].astype('f8')*SIZE+ORIGIN
    ce=dolly[f[nf:nf+cf]-nv]
    rim=(ce[:,:,0].max(1)<-.887)|(ce[:,:,0].min(1)>.887)
    stay=ce[~rim,:,1].max();keeper=dolly[:,1].max()
    start=dolly[:,2].min();stop=dolly[:,2].max()
    s=dolly[:,0].min();u=dolly[:,0].max()
    # Use a separating distance in Z when a whole object is astern.
    postD=max(bounds[2]-d,c-bounds[3])
    cartD=max(bounds[2]-stop,start-bounds[3])
    high=max(side,post0 if postD<=0. else -1.,keeper if cartD<=0. else -1.)
    gap=lowest-side
    flag=max(postD,lowest-post0)
    guide=max(cartD,lowest-keeper)
    bed=max(cartD,lowest-stay)
    if lowest<=high+.005:
        # The triangles with at least one low vertex contain every possible
        # contact with a higher obstruction, including a crossing long edge.
        sides=v[:nv,1]<(high+.006-ORIGIN[1])/SIZE
        idx=f[:nf]
        touches=sides[idx[:,0]]|sides[idx[:,1]]|sides[idx[:,2]]
        p=v[idx[touches],:3].astype('f8')*SIZE+ORIGIN
        if len(p):
            lo=p.min(1);hi=p.max(1)
            def clear(mask,target):
                return min(high+.005,lo[mask,1].min(initial=high+.005))-target
            gap=clear((lo[:,0]<-1.31)|(hi[:,0]>1.31),side)
            if postD<=0.:
                flag=clear((hi[:,0]>=a)&(lo[:,0]<=b)&(lo[:,2]<=d)&(hi[:,2]>=c),post0)
            if cartD<=0.:
                block=(lo[:,2]<=stop)&(hi[:,2]>=start)&(hi[:,0]>=s)&(lo[:,0]<=u)
                guide=clear(block&((lo[:,0]<-.887)|(hi[:,0]>.887)),keeper)
                bed=clear(block,stay)
    return [centre,side,lowest-centre,gap,flag,bed,guide,post0,keeper,stay,min(lowest-centre,gap,flag,bed,guide)]
