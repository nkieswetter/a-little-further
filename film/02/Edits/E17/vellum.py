"""The fan. Six unequal bays, backstitch and a captured silk stay."""
from rocker import *
from wright import spruce,join,carry,grid_surface,cable,sleeve,turn,bearing,cord,beard,fluff,TAU,braided,pad
from tendon import G
from studio import mesh
# Effective length, spread, start y, raised y, low y, swept arc, taper, phase.
FINGERS=[
    (183.,47.,63.,103.,29.,19.06,2.03,.4),
    (212.,65.,60.,85.6,19.,23.48,2.27,1.1),
    (221.,79.,55.,38.5,13.,20.7,2.11,.7),
    (176.,104.,52.,63.4,16.,11.4,1.83,1.9),
    (135.,124.,52.,78.5,22.,9.15,1.59,2.4)]
SCALLOP=[10.4,21.3,24.1,24.8,19.31,21.47]
# Distances at the first sail are wood, silk and hem chord. The bearing,
# last finger and first long reed form a spatial triangle on a moving hand.
INDEX=183.
STAY=43.
SPAN=54.
def fixed_point(w,off,finger):
    g=off+finger@G
    end=off+finger@TRAIL
    axis=unit(end-g)
    L=np.linalg.norm(end-g)
    side=(L*L+STAY*STAY-SPAN*SPAN)*.5/L
    mid=g+axis*side
    radius=sqrt(STAY*STAY-side*side)
    a=w-mid
    b=a-axis*(axis@a)
    u=unit(b)
    v=np.cross(axis,u)
    c=(a@a+radius*radius-INDEX*INDEX)/(2.*radius*np.linalg.norm(b))
    if abs(c)>=1.:raise ValueError('Index too short')
    return mid+radius*(c*u+sqrt(1.-c*c)*v)
def points(t,k,live):
    w,p,stem,arm,tip,origin,q,bow,pay=k
    first=fixed_point(w,origin,tip)
    h=[first[1]-w[1]]
    lengths=[INDEX]
    # The shoulder lifts each blade by a different amount. On the
    # stroke the reed with the largest surface arrives last.
    for i,(length,theta,idle,high,low,arc,radius,phi) in enumerate(FINGERS):
        if i==0:continue
        lag=4.35+4.63*sin(i*.779+.04)
        pulse=sweep(t-lag,live)
        hoist=ease(198.+2.3*i,293.+3.*i,t)
        thrust=ease(155.+4.83*i,204.+5.7*i,t)
        y1=idle+(high-idle)*hoist+(low-high)*pulse+(9.2+2.1*i)*thrust*(1.-hoist)
        # The last two shafts rest nearest the paper. The line going taut
        # opens their shadows over the small study, each in its own time.
        onset,finish,amount,reach=((199.,227.,7.66,16.),(197.,231.,3.74,22.),
            (193.,226.,34.,14.),(198.,230.,33.,9.))[i-1]
        ride=ease(onset,finish,t)
        y1-=amount*(1.-ride)
        # The rising hand opens the near shadows right over the pen marks.
        # Yield this length into the hoist when the top rail takes the load.
        y1+=reach*ride*(1.-ease(finish-.5,272.+2.*i,t))
        y1+=.92*sin(3.45*phi)*ease(258.+i*2.,320.,t)
        h.append(y1-w[1]);lengths.append(length)
    last=R+stem@[5.71,1.83,.32]
    h.append(last[1]-w[1]);lengths.append(np.linalg.norm(last-w))
    h,L=np.array(h),np.array(lengths)
    start=atan2(*(first-w)[[2,0]])
    stop=atan2(*(last-w)[[2,0]])
    r=np.sqrt(L*L-h*h)
    stock=np.array([65.86015,62.92427,89.05299,62.78567,87.21107])
    arg=(L[:-1]**2+L[1:]**2-stock**2-2*h[:-1]*h[1:])/(2*r[1:]*r[:-1])
    delta=np.arccos(np.clip(arg,-1.,1.))
    extra=stop-start-np.sum(delta)
    # Share the angular change between the bays. The wider, near-root
    # panel gathers the greatest length as the forearm comes up.
    weights=np.array([-.152,-.047,.236,.33,.633])
    delta+=weights*extra
    angles=np.r_[start,start+np.cumsum(delta)]
    tips=w+np.stack([r*np.cos(angles),h,r*np.sin(angles)],-1)
    return tips,angles
# The outer rail is a rigid truss. Its rounded heel rides the cam inside
# the wrist. The leading pin lives on the moving finger. Keep the cut
# profile in a body frame so neither rail nor the three braces can grow.
BOW_CUT=np.array([[0.,0.,0.],[45.03635328,23.70883522,-39.45779917],
    [146.03925025,-1.40794239,-18.05555054],[191.85,0.,0.]])
BOW_UP=np.array([-9.17597149,12.89117333,-10.39325250])
def brace_frame(heel,b):
    h=unit(b-heel)
    transverse=unit(np.cross(h,Y))
    up=np.cross(transverse,h)
    return np.stack([h,up,transverse],1)
def truss(w,b,arm):
    r=6.445
    z=-3.33
    length=191.85
    p=arm.T@(b-w)
    L=hypot(*p[:2])
    target=(L*L+r*r+(p[2]-z)**2-length**2)/(2.*r*L)
    angle=atan2(p[1],p[0])+acos(target)
    heel=w+arm@np.array([r*cos(angle),r*sin(angle),z])
    out=BOW_CUT@brace_frame(heel,b).T+heel
    if np.linalg.norm(out[-1]-b)>1.e-7:raise ValueError('Unseated bow')
    return out
FINGER_CUT=np.array([181.69,210.63,217.94,170.76,129.02])
U=np.linspace(0.,1.,114)
BERN=np.stack([(1.-U)**3,3.*U*(1.-U)**2,3.*U**2*(1.-U),U**3],axis=1)
def spring(r):
    # Hold both ends. Solve only the deflection normal to the chord
    # for the measured length along the finished cut.
    p=r[1:6]
    d=p[:,3]-p[:,0]
    a=p-p[:,:1]
    axis=unit(d)
    chord=p[:,:1]+axis[:,None]*np.sum(axis[:,None]*a,axis=2)[:,:,None]
    delta=p-chord
    first=np.diff(BERN@chord,axis=1)
    second=np.diff(BERN@delta,axis=1)
    d1=np.sum(first*first,axis=2)
    d2=np.sum(second*second,axis=2)
    k=np.ones_like(FINGER_CUT)
    for j in range(6):
        parts=np.sqrt(d1+k[:,None]**2*d2)
        k-=(parts.sum(axis=1)-FINGER_CUT)/(k*(d2/parts).sum(axis=1))
    result=chord+delta*k[:,None,None]
    r[1:6]=result
    return r
def head(t,k,live):
    w,p,stem,arm,tip,origin,q,bow,pay=k
    distal=origin+tip@TRAIL
    highArm=ease(196.,288.,t)-sweep(t-3.1,live)
    bays=[truss(w,distal,arm)]
    tips,angles=points(t,k,live)
    for i,(length,theta,idle,high,low,arc,radius,phi) in enumerate(FINGERS):
        distal=tips[i]
        a=angles[i]
        far=np.array([cos(a),0.,sin(a)])
        left=np.array([-sin(a),0.,cos(a)])
        v=Y*arc
        rake=(.11,.042,-.14,-.174,-.107)[i]*highArm
        arrest=(14.26-3.14*i)*highArm
        hinge=w+far*(6.+.44*i)+Y*(.605-.34*i)
        knee=hinge+(.276-rake*.33)*(distal-hinge)+1.47*v-left*(9.58-1.14*i+arrest*.33)
        toe=hinge+(.709+rake*.56)*(distal-hinge)+v*(.935-rake-1.026*highArm)+left*(2.13-1.93*i-arrest)
        bays.append([hinge,knee,toe,distal])
    bays.append([w+stem@[-4.,0.,2.9],w+stem@[-39.,5.61,6.8],R+stem@[39.,5.,4.21],tips[-1]])
    return spring(np.array(bays))
def eval_rail(k,u):
    q=u[...,None]
    return (1.-q)**3*k[0]+3.*(1.-q)**2*q*k[1]+3.*(1.-q)*q*q*k[2]+q**3*k[3]
def pilot(t,k,live=True):
    panels=head(t,k,live)
    return panels
def paired(rail,v):
    arch=np.maximum(np.sin(pi*U),.0)**1.14
    delta=brace_frame(rail[0],rail[3])@BOW_UP
    return v+np.outer(arch,delta)
def stock_path(rail,v,reference,registered):
    # The material of the same long cut lies at the same physical stations
    # on every pose. Fixed-parameter cubics alone would let the silk crawl
    # several mm along the stock. Use the cubic to set the intended bend.
    measured=np.r_[0.,np.linalg.norm(np.diff(v,axis=0),axis=1).cumsum()]
    addr=np.interp(reference,measured,U)
    preferred=eval_rail(rail,addr)
    if not registered:return v,0.
    run=preferred[-1]-preferred[0]
    gain=np.linalg.norm(run)
    axis=run/gain
    offset=preferred-preferred[0]
    rise=offset-np.outer(offset@axis,axis)
    rise[0]=rise[-1]=0.
    # One scalar on the transverse offsets. For a given bend each
    # component along the chord follows by Pythagoras. Adjust the bend
    # so the endpoint condition is closed, retaining every cut interval.
    ds=np.diff(reference)**2
    dh=np.sum(np.diff(rise,axis=0)**2,axis=1)
    k=1.
    for j in range(5):
        dx=np.sqrt(ds-k*k*dh)
        k+=(dx.sum()-gain)/(k*np.sum(dh/dx))
    increments=np.sqrt(ds-k*k*dh)
    rendered=preferred[0]+np.outer(np.r_[0.,increments.cumsum()],axis)+k*rise
    rendered[0]=v[0]
    rendered[-1]=v[-1]
    gap=np.linalg.norm(rendered-preferred,axis=1).max()
    if not gap<.084 or not np.max(abs(np.linalg.norm(np.diff(rendered,axis=0),axis=1)-np.diff(reference)))<.000001:
        raise ValueError('Check the bend and fixed material stations')
    return rendered,gap

@lru_cache(None)
def tie_stations():
    # Measurements on a single master cut. The same timber remains when
    # the driving cord is disengaged and under the inspection lenses.
    skin=head(247.,rig(247.,True,True),True)
    points=BERN@skin
    return np.concatenate([np.zeros((7,1)),np.linalg.norm(np.diff(points,axis=1),axis=2).cumsum(axis=1)],axis=1)
def members(panels,tied):
    ribs=[];records=[]
    for i,rail in enumerate(panels[:-1]):
        u=np.linspace(0,1.,114)
        v=eval_rail(rail,u)
        start_wood=sum(len(item[0]) for item in ribs)
        if i:
            ref=tie_stations()[i]
            v,error=stock_path(rail,v,ref,tied)
        s=2.6 if i==0 else FINGERS[i-1][-2]
        ru=(1.-u)
        heel=.176*np.exp(-((u-.19)/.039)**2)
        r=(.301+.789*ru**.898+.23*np.exp(-u/.14)+heel)*s
        length=np.r_[0.,np.linalg.norm(np.diff(v,axis=0),axis=1).cumsum()]
        r[-1]*=.83
        if i==1:
            # Subdivide the actual material line at the tip, retaining
            # every original vertex, including the binding centre.
            z=np.r_[length[:-25],np.linspace(length[-25:-1],length[-24:],15,endpoint=False).T.ravel(),length[-1]]
            path=np.stack([np.interp(z,length,c) for c in v.T],1)
            radii=np.interp(z,length,r)
            rib=spruce(path,radii,radii*.94,off=422.83,fac=.78,axis=Y,sides=40,
                bites=[(length[-5],1.123,.087),(length[23],1.831,.051)],uvw=z)
        else:
            rib=spruce(v,r,r*.94,off=11.24*i,fac=.772+.012*i,axis=Y,sides=22,
                bites=[(length[-5],1.37,.058),(length[23],1.943,.034)],uvw=length)
        ribs.append(rib)
        if i==0:
            # Hollow double spar. A second path set back from the long, lit
            # arris, mortised at both ends. Let the linen lie in front of it.
            extra=paired(rail,v)
            h=.92+1.33*(1.-u)**1.24
            ribs.append(spruce(extra,h,h*.804,37.42,.8,axis=Y,sides=18,uvw=u*190.))
            for j in (26,62,93):
                end=min(110,j+4)
                p=np.linspace(extra[j],v[end],7)
                r0=np.array([.63,.73,.74,.642,.66,.73,.69])
                ribs.append(spruce(p,r0,r0*.923,9.4+j,sides=15,axis=X))
                ribs.append(sleeve(extra[j],extra[j+1]-extra[j-1],h[j],6,4,.191,axis=Y))
            for j in (40,76):
                ribs.append(cable(np.linspace(v[j-12],extra[j+15],31),.229,8,9,axis=Y))
        for j in [23,len(u)-5]:
            n=6 if j==23 else 4
            if i:
                row=j if i!=1 or j<89 else 89+15*(j-89)
                at=start_wood+row*(41 if i==1 else 23)
                helix=sum(len(item[0]) for item in ribs)
                records.append([at,helix,*v[j],length[j],ref[j],error])
            ribs.append(sleeve(v[j],v[j+1]-v[j-1],r[j]*.968,6 if (i+j)%3 else 8,n=n,tw=.242 if n==6 else .178,axis=Y))
        # A blunt, dark face behind the cut and an uneven end turn.
        ribs.append(bearing(v[-1]-.11*unit(v[-1]-v[-2]),v[-1]-v[-2],r[-1]*.58,.391,11 if i==0 else 4))
    return join(ribs),np.array(records)
RES=3
HIGH=7
@lru_cache(None)
def chart(j,width=108*RES+1,height=59):
    # Resolve each entry toward the bound edge. Retain the original broad
    # stations and split only the last run across the thread into short steps.
    along=np.linspace(0.,1.,height)
    along=np.r_[along[:-1],np.linspace(along[-2],1.,HIGH+1)[1:]]
    u,v=np.meshgrid(np.linspace(0.,1.,width),along)
    # First unequal panel is substantially longer. Integrate its seam at the hem.
    size=(198.,183.,212.,221.,176.,135.,112.)
    sweep=(66.,76.,72.,99.,68.,84.)
    a,b=size[j],size[j+1]
    # Coordinates on the stock. Hold them through every tension state.
    mm=(a*(1.-u)+b*u)
    flank=np.sin(pi*u).clip(.0,1.)
    lag=np.power(v,2.13)*flank**.879*SCALLOP[j]*(1.+.09*np.sin(6.*u+j*4.8))
    k=.032+.966*v-lag/mm
    uv=np.stack([1024.+j*256.+k*mm,u*sweep[j]*k],-1)
    return u,v,k,flank,uv
# Total thread path at the outside of each cut panel in mm. The arc is
# parameterised by the two moving ends, a gather perpendicular to the
# chord, and a travelling height. Solve only the remaining depth of cut.
CUT_LENGTH=(58.84,80.33,82.8,106.1,80.7,109.45)
def hem_arc(j,base,kicks,marks,a,b,rolled):
    u=np.linspace(0.,1.,len(kicks))
    x=base[-1,0]
    y=base[-1,-1]
    length=np.linalg.norm(y-x)
    edge=unit(y-x)
    ray=.5*(base[0,-1]+base[0,0]-x-y)
    inward=unit(ray-edge*(ray@edge))
    out=unit(np.cross(edge,-inward))
    curve=np.sin(pi*u).clip(0.,1.)**(.768+.05*sin(j+.32))
    curve*=1.+.063*np.sin(4.*u+j*2.46)
    # The bound cut takes up less of the travelling crest than the open field.
    # Ease the crest over several holes, keeping the tooth of the stitches.
    pad=np.pad(kicks,(6*RES,6*RES),mode='edge')
    weights=np.exp(-((np.arange(-6*RES,6*RES+1)/(3.63*RES))**2))
    tide=np.convolve(pad,weights/weights.sum(),mode='valid')
    rise=(.158 if j==0 else .201 if j==1 else .263)*tide*curve**.252+marks
    rise[0]=rise[-1]=0.
    if rolled:
        # Mark a scallop on the ruled field of the two ACTUAL bent rails.
        # Moving the whole cut toward the chord normal can carry the
        # doubled edge bodily past the longer reed. Here the depth runs
        # along the stock. Keep a finite slope where it reaches wood.
        z=.998
        b1=1.-z
        rail=np.stack([a,b])
        derivatives=np.diff(rail,axis=1)
        ss=np.diff(derivatives,axis=1)
        third=ss[:,1]-ss[:,0]
        first=3.*(derivatives[:,0]*b1*b1+derivatives[:,1]*(2.*z*b1)+derivatives[:,2]*z*z)
        second=3.*(ss[:,0]*b1+ss[:,1]*z)
        def in_field(d):
            return d[0]+np.outer(u,d[1]-d[0])
        one=in_field(first)
        two=in_field(second)
        three=in_field(third)
        sine=np.sin(pi*u).clip(0.,1.)
        factor=sine*((sine*sine+.082**2)/(1.+.082**2))**((.768+.05*sin(j+.32)-1.)*.5)
        factor*=1.+.063*np.sin(4.*u+j*2.46)
        # The sharpest part of the curl dies away before the lashing.
        flat=np.clip(np.minimum(u,1.-u)*length/7.9,0.,1.)
        rise*=flat*.916+.084
        u1=-factor[:,None]/np.linalg.norm(one,axis=1)[:,None]
        one*=u1
        two*=u1**2
        three*=u1**3
        if rolled==2:
            # Fan the depth ruling. An early part of the cut, closest to
            # the short brass tip, can be cut squarer to the chord. Carry
            # the outer portion out along the long reed before closing it.
            q=np.clip((u-.063)/.813,0.,1.)
            fraction=(.119+.881*q*q*(3.-2.*q))[:,None]
            across=np.outer(factor,inward)
            one=fraction*one+(1.-fraction)*across
            two*=fraction;three*=fraction
        start=base[-1]+np.outer(rise,out)
        goal=CUT_LENGTH[j]
        path=np.diff(start,axis=0)
        if np.linalg.norm(path,axis=1).sum()>=goal:
            raise ValueError('Roll exceeds allowance '+str(j))
        d1=np.diff(one,axis=0)
        d2=np.diff(two,axis=0)
        d3=np.diff(three,axis=0)
        depth=.693*sqrt(goal*goal-length*length)
        for _ in range(7):
            step=path+depth*(d1+depth*(d2+depth*d3))
            arc=np.linalg.norm(step,axis=1)
            change=((step*(d1+depth*(2.*d2+3.*depth*d3))).sum(axis=1)/arc).sum()
            depth-=(arc.sum()-goal)/change
        shaped=start+depth*(one+depth*(two+depth*three))
        if not .01<depth<91. or abs(np.linalg.norm(np.diff(shaped,axis=0),axis=1).sum()-goal)>.000003:
            raise ValueError('Untrue roll '+str(j)+' cut '+str(depth))
        return shaped
    d0=np.diff(u)**2*length**2+np.diff(rise)**2
    d1=np.diff(curve)**2
    goal=CUT_LENGTH[j]
    if np.sqrt(d0).sum()>=goal:raise ValueError('Insufficient allowance at edge '+str(j))
    depth=.625*sqrt(goal**2-length**2)
    for _ in range(6):
        arc=np.sqrt(d0+depth**2*d1)
        depth-=(arc.sum()-goal)/(depth*(d1/arc).sum())
    return x+np.outer(u,y-x)+np.outer(curve*depth,inward)+np.outer(rise,out)
PITCHES=(31,31,32,41,33,42)
def needle(u,j):
    # One stroke of the needle defines surface pinch, hole and thread.
    # Ease the pitch slightly around the turn nearest the brass.
    off=1.82*j/TAU+.089*np.sin(TAU*3.37*u+1.02*j)+.037*np.sin(49.7*u+.56*j)
    return PITCHES[j]*u+off
@lru_cache(None)
def cut_pattern(j):
    # The rails only vary down the grain. This cut and the needle holes
    # are the same for every shutter sample, including the losses.
    u,v,x,edge,uv=chart(j)
    x=.032+.966*v[:,:1]
    mat=(.11+.89*v**.68)*edge**.83
    bias=u+.712*(v-.65)+.039*np.sin(v*6.28+j*1.13)
    along=.7*np.cos(18.*u+3.5*v+.54*j)+.33*np.cos(35.*u-5.31*v+1.44*j)
    run=np.cos(7.*u-3.*v+1.7*j)
    still=(.14+.163*np.sin(v*pi))*np.cos(17.37*u-5.8*v+.817*j)+.18*np.cos(29.*u+2.23*v+.87*j)
    # Pinch the folded edge where the topstitch returns. Same pitch and
    # phase as the actual thread. Use a groove that dies into each face.
    sew=1.-np.sin(pi*u)**.54
    reel=needle(u,j)
    nick=(.5+.5*np.cos(TAU*reel*2.))**1.27
    tight=.5+.5*np.sin(TAU*reel)
    bite=.154+(.124+.053*np.sin(57.*u+1.45*j))*nick+.132*tight
    scallop=-bite*np.exp(-((v-.9887)/.0196)**2)*edge**.31
    seam=-.771*sew*np.sqrt(np.maximum(.01,1.-v))+.175*edge*np.sin(7.21*pi*v)*sew
    settle=1.-v**6.87
    press=(1.-v**3.41)*seam+scallop*(1.-v**107.)
    remain=still+(.43+.28*np.cos(v*4.2))*along
    return u,v,x,uv,mat,bias,along,run,remain,scallop[-1],settle,v[...,None]**2.81,press
def panel(t,live,k,j,stiff=False,rolled=True,draw_mm=12.25):
    u,v,x,uv,mat,bias,along,run,remain,pinch,settle,power,press=cut_pattern(j)
    a,b=k[j:j+2]
    l=eval_rail(a,x)
    r=eval_rail(b,x)
    base=l+(r-l)*u[...,None]
    plane=unit(np.cross(np.gradient(base,axis=1),np.gradient(base,axis=0)))
    # One bias crossing, passed inboard. In the wide, the last part
    # runs down the broad third reed while the spar is already up.
    start,stop,kick=((193.,259.,6.91),(216.,282.,10.41),(230.,304.,7.31),
        (251.,318.,8.57),(267.,319.,4.73),(268.,320.,3.51))[j]
    charge=ease(start,stop,t)
    tension=smooth(173.+3.*j,256.+8.*j,t)
    drive=sweep(t,live)
    lag=sweep(t-8.3-j*.949,live)
    cup=(drive-lag)*(1.03+.061*j)
    # A travelling bias crease. As the near corner takes the load the
    # high spot moves across the initial fold and leaves a smooth field.
    reach=charge*1.219+.021
    jolt=np.exp(-((bias-reach)/.141)**2)-.416*np.exp(-((bias-reach-.172)/.092)**2)
    slip=(1.-tension)*run
    diagonal=np.exp(-((u-.66+.47*(v-.641)-.277*charge)/.058)**2)
    crease=(1.-charge)*(4.6*diagonal+3.75*slip+2.11*along)
    high=2.91+1.01*np.sin(2.9*j+.87)+1.42*charge
    bend=(high+1.92*(1.-v))*mat
    if not stiff:
        bend+=mat*(crease+kick*jolt+31.21*cup+remain)
        bend+=mat*(1.-smooth(254.+j*5.,319.,t))*1.74*np.sin(6.44*v-4.35*u+2.46*charge)
    # Shape the draft of the field relative to the true scallop.
    # The crease loses height over the last few centimetres of linen.
    # Its projection continues into the doubled hem along the same bias.
    bound=hem_arc(j,base,bend[-1],.49*pinch,a,b,rolled)
    shell=base+power*(bound-base[-1])
    if draw_mm>0. and rolled:
        # Keep the true edge and its stitching, right through the return.
        # Only the very short ripples at the needle die back into the open
        # linen. They are carried along out in hem_arc, not the panel normal.
        # First .03448 of the cut behind the edge stays untouched, including
        # the rows which seat and steer the turnback.
        cut=base[-1,-1]-base[-1,0]
        across=unit(cut)
        avg=.5*(base[0,-1]+base[0,0]-base[-1,-1]-base[-1,0])
        tangent=unit(avg-across*(avg@across))
        out=unit(np.cross(across,-tangent))
        um=u[0]
        span=np.minimum(um,1.-um)*np.linalg.norm(cut)
        marks=.49*pinch*(.084+.916*np.clip(span/7.9,0.,1.))
        marks[[0,-1]]=0.
        idx=np.arange(-13,14)
        weight=np.exp(-.5*(idx/4.05)**2)
        trend=np.convolve(np.pad(marks,(13,13),mode='edge'),weight/weight.sum(),mode='valid')
        short=marks-trend
        short*=np.clip(span/2.635,0.,1.)
        # Fixed to the cut. This is a local attenuation, not a field
        # solution for orthotropic cloth. Vary the length on the bias.
        lengths=(198.,183.,212.,221.,176.,135.,112.)
        depth=np.maximum(0.,56./58.-v)*(lengths[j]*(1.-um)+lengths[j+1]*um)
        runout=depth/(draw_mm*(1.+.163*np.sin(j*1.83+um*6.7)+.092*np.sin(23.*um+.56)))
        attenuation=.785*np.exp(-runout**2)+.215*np.exp(-.203*runout**2)
        shell-=power*((1.-attenuation)*short)[...,None]*out
    pos=shell+plane*(settle*bend+press)[...,None]
    norm=unit(np.cross(np.gradient(pos,axis=1),np.gradient(pos,v[:,0],axis=0)))
    return pos,norm,uv
def borders(a,n,q,j,tuck,dressed,spool):
    # Cut back a second, real, optical return by a few millimetres.
    stockWidth=(66.,76.,72.,99.,68.,84.)[j]
    rim=a[-1]
    # Lay the return in the direction of the shoulder of the fold. Its
    # angle is not governed by a single pierced thread immediately at the rim.
    # Hold the circular section, including the real groove around the silk.
    b=a[-HIGH-1]-rim
    def ease_side(q):
        steps=np.array([.064,.127,.198,.222,.198,.127,.064])[:,None,None]
        bed=np.pad(q,((3,3),(0,0)),mode='edge')
        return unit((steps*np.array([bed[x:x+len(q)] for x in range(7)])).sum(0))
    back=ease_side(unit(b))
    line=ease_side(unit(np.gradient(rim,axis=0)))
    row=unit(np.cross(line,-back))
    # Mitre back into the cut where the return meets a reed. A direction
    # perpendicular to the edge all the way out would leave a flap.
    walk=np.r_[0.,np.linalg.norm(np.diff(rim,axis=0),axis=1).cumsum()]
    room=np.minimum(walk[-1]-walk,walk)
    t=np.clip((room-.52)/7.73,0.,1.)
    blend=(t*t*(3.-2.*t))[:,None]
    # At the narrow angle of the second reed a normal to the cut carried
    # to full width would put the fold through the adjoining bay. Cut
    # on the straight of the panel up to the binding, shelter the turn
    # under it, and draw the running stitch on this same line.
    if tuck and j in (1,2):
        run_out=walk[-1]-walk if j==1 else walk
        u0=np.clip((run_out-3.672)/10.72,0.,1.)
        fade=(u0*u0*(3.-2.*u0))[:,None]
        blend*=fade
    raw=unit(b)
    mitre=unit(np.cross(line,row))
    bias=.835 if j<2 else .73
    back=unit(raw*(1.-bias*blend)+mitre*bias*blend)
    # At a tip the fold lies flat against the wrapping before it turns
    # to form the tube. Carry the silk and the stitch over the same fold.
    row=unit(row*(.284+.716*blend)+unit(n[-HIGH-1])*(.716-.716*blend))
    if dressed:
        # The shoulder of one stitch is too small to steer a whole width
        # of folded stock. Set the broad turn over a few picks. Keep the
        # needle pinch and the small gathered edge in place on the rim.
        span=18 if j in (0,1,2) else 16
        q0=np.arange(-span,span+1,dtype=float)
        h=np.exp(-.5*(q0/(.411*span))**2);h/=h.sum()
        def across(x):
            s=np.pad(x,((span,span),(0,0)),mode='edge')
            return unit(np.stack([np.convolve(d,h,mode='valid') for d in s.T],axis=-1))
        tangent=across(unit(np.gradient(rim,axis=0)))
        broad=across(raw)
        normal=unit(np.cross(tangent,-broad))
        orthogonal=unit(np.cross(tangent,normal))
        degree=np.clip((room-3.71)/12.42,0.,1.)
        amount=(degree*degree*(3.-2.*degree))[:,None]
        bow=.47 if j in (0,1) else .379
        weight=amount*bow
        back=unit(broad+weight*(orthogonal-broad))
        near=np.clip(room/6.82,0.,1.)[:,None]
        near=near**2*(3.-2.*near)
        back=unit(raw*(1.-near)+near*across(back))
        row=unit(normal*(.579+.421*amount)+across(unit(n[-HIGH-1]))*(.421-.421*amount))
        row=unit(row*near+unit(n[-HIGH-1])*(1.-near))
    if tuck and j in (1,2):
        # Hold the folded edge down for the last locking stitches.
        fold=np.clip(run_out/8.725,0.,1.)
        flare=(fold*fold*(3.-2.*fold))[:,None]
        row=row*(.701+.299*flare)
        needle_scale=.682+.318*flare
    else:
        needle_scale=np.ones((len(row),1))
    # The binding pinches the turn into a shorter roll under the lashing.
    return_axis=back*needle_scale
    p=rim+back*.416
    faces=[]
    for h,offset in [(.149,.046),(.297,.173),(.289,.34),(.19,.53),(.0,.59),(-1.,.62),(-2.,.59),(-3.65,.58)]:
        faces.append(rim-(return_axis if h<0. else back)*h+row*(offset-.18))
    v=np.stack(faces)
    travel,selvedge=np.meshgrid(np.linspace(0.,stockWidth,len(rim)),[.149,.297,.289,.19,.0,-1.,-2.,-3.65])
    uv=np.stack((1024.+256.*j+8.-selvedge,travel),-1)
    c=grid_surface(v,16,uv)
    strands=[]
    core=p+row*.168
    # A cord laid along the roll. Keep the chart on the original cut.
    cut=np.linspace(0.,CUT_LENGTH[j],len(rim)) if spool else None
    if j:strands.append(cable(core,.181,8,7,registered=cut,axis=Y))
    strands.append(cable(rim+row*.045+back*.074,.134,6,6,registered=cut,axis=Y))
    # The seam locks back through the rolled cloth. Uneven entry of a waxed needle.
    u=np.linspace(0.,1.,len(rim))
    m=PITCHES[j]
    x=np.linspace(0.,1.,m*(22 if j<2 else 12)+1)
    phase=needle(x,j)*TAU
    face=unit(np.stack([np.interp(x,u,col) for col in row.T],1))
    side=unit(np.stack([np.interp(x,u,col) for col in back.T],1))
    foot=np.stack([np.interp(x,u,y) for y in rim.T],-1)
    creep=.077*np.sin(37.61*x+.82*j)+.039*np.sin(132.4*x+1.78*j)
    y=.184+.397*np.tanh(1.88*np.sin(phase))+.029*np.sin(83.4*x)
    h=2.658+creep+.119*np.cos(phase)+.038*np.cos(29.287*x-.691*j)
    wax=None
    if j>=2:
        # On the cutting table, trace that same uneven stitch on a straight
        # hem before it is curled around the reed and before the last tuck.
        sew=np.stack((x*CUT_LENGTH[j],y,h),1)
        laid=np.r_[0.,np.linalg.norm(np.diff(sew,axis=0),axis=1).cumsum()]
    if tuck and j in (1,2):
        h*=np.interp(x,u,needle_scale[:,0])
        y*=np.interp(x,u,np.linalg.norm(row,axis=1))
    thread=foot+face*y[:,None]+side*h[:,None]
    if j in (0,1):
        # Paired strands with a slight gap. Lay measured in the uncut stock.
        tilt=TAU*CUT_LENGTH[j]*x/1.498+.82*j
        turn=.051*(face*np.cos(tilt)[:,None]+side*np.sin(tilt)[:,None])
        for hand in (-1.,1.):
            strands.append(cable(thread+hand*turn,.069+.009*np.cos(tilt*1.33),6,6,
                station_offset=211.+13.*j,registered=CUT_LENGTH[j]*x,axis=Y))
    else:
        offset=-800. if spool==2 else -1600. if spool==3 else 0.
        along=laid if spool else None
        stitch=cable(thread,.097+.009*np.sin(x*16.4*pi),6,5,
                     station_offset=offset,registered=along,axis=Y)
        strands.append(stitch)
        # Check the real six UVs across each section of the five-sided yarn.
        uActual=stitch[0][:,6].reshape(len(thread),6).astype(float)-offset
        err=np.max(np.abs(uActual-laid[:,None]))
        if spool and err>.00012:raise ValueError('Walking station on a sewn thread')
        liven=np.linalg.norm(np.diff(thread,axis=0),axis=1).sum()
        wax=np.r_[liven,laid[-1],err,uActual[::len(thread)//4,0][1:5]]
        if len(wax)!=7:raise ValueError('Stitch witness count')
    if j==1:
        # One loose flax end. Its base exits the fourth stitch into the light,
        # kinks on the roll and hangs clear against the dark under the sail.
        i=np.argmin(abs(phase-TAU*4.216))
        f=np.linspace(0.,1.,63)
        tangent=unit(foot[i+1]-foot[i-1])
        p0=thread[i]
        p1=p0+.89*face[i]-1.462*side[i]+.648*tangent
        p2=p0+.419*face[i]-2.61*side[i]+1.759*tangent
        p3=p0-.301*face[i]-3.695*side[i]+1.877*tangent
        p4=p3-.713*face[i]-1.027*side[i]+.114*tangent
        p5=p4-.416*face[i]-.304*side[i]+.476*tangent
        p6=p4-.635*face[i]-.951*side[i]+1.329*tangent
        out=np.vstack((bend([p0,p1,p2,p3],f)[:-1],bend([p3,p4,p5,p6],f)))
        t=np.linspace(0.,1.,len(out))
        out+=np.outer(.031*np.sin(22.*t)*np.sin(pi*t),tangent)
        strands.append(cable(out,.053*(1.-.794*t**1.301),6,7,axis=tangent))
    return c,join(strands),core,wax
def over_eye(e,finger,fixed):
    # Across the drilled eye, up its flat side and over the outer arris.
    # The old line enters .192 mm below the axis of the bore. Cut through
    # the two quarter-rounds by the meridian containing the first reed.
    axis=-finger[:,0]
    across=unit((fixed-e)-axis*(axis@(fixed-e)))
    seat=.192*finger[:,1]
    m=across@seat
    def hit(r):return m+sqrt(r*r-(seat@seat-m*m))
    # Centreline of the three plies on the worn lip.
    gauge=.2655
    inside=hit(.78)+.13
    outside=hit(1.93)-.245
    ca=np.array([.77,inside])
    cb=np.array([.655,outside])
    a=acos((gauge+.13)/np.linalg.norm(ca))-atan2(ca[0],ca[1])
    f=np.array([(fixed-e)@axis,(fixed-e)@across])
    v=f-cb
    b=atan2(v[1],v[0])+asin((gauge+.245)/np.linalg.norm(v))
    if not .0<a<pi*.5<b<pi:raise ValueError('Silk contact angles')
    def arc(c,r,start,stop,n):
        phi=np.linspace(start,stop,n)
        return c+r*np.stack([np.sin(phi),-np.cos(phi)],-1)
    lower=arc(ca,gauge+.13,a,pi*.5,28)
    upper=arc(cb,gauge+.245,pi*.5,b,31)
    between=np.linspace(lower[-1],upper[0],29)
    lead=np.linspace([-.058,0.],lower[0],26)
    free=np.linspace(upper[-1],f,523)
    uv=np.concatenate([lead[:-1],lower[:-1],between[:-1],upper[:-1],free])
    line=e+np.outer(uv[:,0],axis)+np.outer(uv[:,1],across)
    return line
def reed_head(rail,tail):
    # A very short iron seat, with a split brass ferrule drawn into
    # the walnut by five turns. Keep the centre wood visible in end view.
    tip=rail[-1]
    d=unit(tip-rail[-2])
    v=unit(np.cross(Y,d))
    o=np.cross(d,v)
    matrix=np.stack([v,o,d],1)
    parts=[]
    def collar(t,r,t2,r2,mat,cut):
        parts.append(carry(pad(r,r2,t,t2,0.,slot=mat,bev=cut,sides=40),tip,basis=matrix))
    collar(-2.141,.938,-.949,.529,11,.063)
    collar(-1.751,.966,-1.643,.844,8,.024)
    collar(-1.372,.956,-1.293,.828,8,.018)
    collar(-1.089,1.024,-.796,.612,11,.091)
    collar(-.697,.897,.085,.418,4,.081)
    collar(-.596,1.214,-.187,.804,11,.092)
    collar(-.201,1.229,-.067,.867,4,.044)
    collar(-.091,1.172,.146,.833,11,.069)
    collar(-.034,.71,.19,.473,11,.043)
    # Two clench marks in the face of the ferrule.
    for a in (.679,3.54):
        k=tip+.148*d+(.997 if a<1. else 1.017)*(v*cos(a)+o*sin(a))
        parts.append(bearing(k,d,.107,.038,13))
    u=np.linspace(0.,1.,414)
    a=5.31*u*TAU+.432
    waist=tip+np.outer(-4.117+1.991*u+.033*np.sin(a*3.31),d)
    path=waist+np.outer(.843*np.cos(a),v)+np.outer(.832*np.sin(a),o)
    parts.append(braided(path,waist,.204,.362,6,1.142))
    catch=tail[-16]
    arch=bend([tail[-10],catch+.621*o,catch+.94*o-.741*d,tail[-19]],np.linspace(0.,1.,36))
    parts.append(cable(arch,.064,6,6,axis=v))
    return join(parts)
def canopy(t,k,live,flat=False,gap=0,tuck=True,arc_mask=63,dressed=True,draw_mm=12.25,start_bay=0,tied=True,spool=1):
    parts=[];pieces=[];faces=[];hems=[]
    rails=head(t,k,live)
    bars,bindings=members(rails,tied)
    thread_marks=[]
    pieces.append(bars)
    for j in range(6):
        method=int(bool(arc_mask & (1<<j)))
        if j==1 and method and (arc_mask & 64):method=2
        a,n,q=panel(t,live,rails,j,flat,method,draw_mm if j>=start_bay else 0.)
        parts.append(mesh(a,n,q,15))
        cloth,bound,core,wax=borders(a,n,q,j,tuck,dressed,spool)
        if wax is not None:thread_marks.append(wax)
        hems.append(core)
        pieces.append(bound);parts.append(cloth)
        faces.append(a)
    # Carry the same three plies out of the drilled eye. Round the first
    # finger and thread the return between the main ply and the folded edge.
    w,p,b,arm,finger,origin,q,bow,pay=k
    e=origin+finger@G
    fixed=rails[1,3]
    line=over_eye(e,finger,fixed)
    pieces.extend(cord(line,.251,1.355,6,0.))
    paid=np.linalg.norm(np.diff(line,axis=0),axis=1).sum()
    hem=hems[0][::-1].copy()
    # Bring both lays to the same hidden point under the end cap.
    # Leave the edge by the inside of the reed's binding.
    hem[:16]+=np.outer((1.-np.linspace(.0,1.,16))**2,fixed-hem[0])
    z=np.linspace(0.,1.,len(hem))
    run=np.linspace(0.,1.,817)
    core=np.stack([np.interp(run,z,y) for y in hem.T],axis=1)
    sewn=cord(core,.218,1.355,6,paid)
    # A material station for the same thread where the fold shelters it.
    for v,f in sewn:v[:,6]+=1200.
    # Same-station textile tests. First withdraw only the buried length.
    # Then remove its short-range occlusion from the two faces as well.
    if not gap:pieces.extend(sewn)
    if gap==2:
        for panel_pair in parts[:2]:
            panel_pair[0][:,6]+=2048.
    pieces.append(reed_head(rails[1],hem[::-1]))
    if np.linalg.norm(line[-1]-core[0])>1.e-7:raise ValueError('The working silk must continue into its hem')
    end=rails[0,3]
    fixed=rails[1,3]
    check=np.array([np.linalg.norm(fixed-w),np.linalg.norm(fixed-e),np.linalg.norm(fixed-end),
        paid,np.linalg.norm(np.diff(core,axis=0),axis=1).sum()])
    # Drawing-room checks include both rails and the tenon-to-tenon
    # length of all three stays, as well as the six working hems.
    paths=BERN@rails
    scale=np.linalg.norm(np.diff(paths,axis=1),axis=2).sum(axis=1)
    goal=np.array([201.1387292,*FINGER_CUT,106.7784913])
    if np.max(np.abs(scale-goal))>1.e-5:raise ValueError('Untrue reed')
    upper=paired(rails[0],paths[0])
    top=np.linalg.norm(np.diff(upper,axis=0),axis=1).sum()
    stays=np.linalg.norm(upper[[26,62,93]]-paths[0,[30,66,97]],axis=1)
    check=np.r_[check,scale,top,stays]
    marks=np.concatenate((bindings.ravel(),np.array(thread_marks).ravel()))
    return join(pieces),join(parts),np.array(faces),rails,check,marks
