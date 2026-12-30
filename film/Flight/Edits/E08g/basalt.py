"""A bed of paler fines on dark broken rock. Two converging old scarps.
Nothing moves across this set except the shadow of the aircraft."""
from journey import *
def sq(q):return q*q
def hump(q):
    a=np.clip(q,.0,1.)
    return a*a*(3.-2.*a)
def free(x,z):return hump((np.sqrt(x*x+z*z)-498.)/543.)
def sfc(x,z):
    # Very shallow relief at the shoes. Leave the contact area itself level.
    a=x*.001;b=z*.001
    c0=np.cos;si=np.sin
    v=.417*a+.841*b
    w=-.817*a+.517*b
    wide=.617*si(.117*a+.141*b)+.541*c0(.0841*a-.0317*b)
    toe=.371*c0(1.91*a+.49*b)+.41*si(2.636*b+.486*a)+.28*si(5.446*w+.281*si(3.131*v))
    pressure=.5+.5*si(1.73*w-.21*v+.721*si(3.89*w+.471*si(.437*v)))
    rumple=.467*c0(36.1*w+.737*c0(6.11*v)+.201*si(11.31*w))
    grit=.343*si(21.639*a-27.314*b)+.311*c0(33.81*b+7.38*a)+.276*si(54.16*v)
    radius=np.hypot(a,b)
    grit=(2.8*grit+1.62*rumple)*hump((7.43-radius)*.413)
    f=.036*v-.014*w
    pockets=np.exp(-sq((w-.831-.341*si(2.742*v))/.713)-sq((v-2.711)/1.641))
    slump=np.exp(-sq((w+1.571+.677*si(.831*v))/.731)-sq((v-4.714)/3.046))
    far=109.7*wide+114.75*c0(.174*a-.097*b)+47.63*si(.491*b+.092*a)+61.31*si(.3714*a+.173*b)
    berm=56.11*pockets+76.3*slump
    layer=far*hump((radius-4.54)/16.3)+101.4*si(f*5.84)*hump((radius-1.43)/8.41)
    layer+=15.71*toe+16.31*pressure**4+grit+berm
    rim=si(.024*a+.008*b)*si(.017*b-.014*a)+.47*c0(.069*a+.09*b)+.354*si(.144*a+.014*b)
    layer+=hump((radius-22.)/83.)*(611.4+851.*rim)
    return layer*free(x,z)
def bed(casters):
    # Concentrate sub-millimetre rises under the closest shard.
    X0=np.r_[-128000.,-90000.,np.linspace(-79100.,-15800.,37),np.linspace(-15340.,-5500.,53),
        np.linspace(-5411.,-2322.,49),np.linspace(-2273.,-521.,49),np.linspace(-491.,129.,31),
        np.linspace(133.,329.,71),np.linspace(338.,1184.,38),np.linspace(1217.,4190.,63),
        np.linspace(4310.,13070.,57),np.linspace(13440.,50210.,42),68110.,93310.,129600.]
    Z0=np.r_[-129700.,-97510.,np.linspace(-85000.,-17100.,31),np.linspace(-16670.,-8300.,37),
        np.linspace(-8143.,-4371.,32),np.linspace(-4287.,-1320.,47),np.linspace(-1291.,76.,51),
        np.linspace(81.,383.,88),np.linspace(394.,1664.,41),np.linspace(1707.,6104.,77),
        np.linspace(6194.,16110.,51),np.linspace(16731.,75000.,39),96300.,131710.]
    x,z=np.meshgrid(X0,Z0)
    h=sfc(x,z);blush=np.zeros_like(x)
    # Shadow side of a small wind tail. Its broad end embraces the shard.
    shape=np.array([[0.,0.,1.],[17.4,-5.71,.207],[-54.21,-31.77,.541],[61.31,-49.21,.613],
        [109.71,49.11,.367],[-14.71,91.17,.341]])
    for sx,sz,r in shape:
        dx=x-CHIP[0]-sx;dz=z-CHIP[2]-sz
        u=(LEE[0]*dx+LEE[2]*dz)/r
        v=(LEE[2]*dx-LEE[0]*dz)/r
        tail=hump((u+.31)/11.)*hump((43.17-u)/31.)*np.exp(-sq((v+1.27+.0034*sq(u))* (.124+.0011*np.clip(u,.0,29.))))
        collar=np.exp(-sq(np.hypot(u,v*1.34)/13.7))
        lip=np.exp(-sq((np.hypot(u+3.,v*1.311)-14.)/2.61))
        clear=hump((np.hypot(x-FEET[0,0],z-FEET[0,2])-10.)/13.)
        h+=r*(2.134*tail+.596*lip-.36*collar)*clear
        blush+=clear*(1.039*tail-.769*collar+.287*lip)
    f0=np.sqrt(sq(x-FEET[0,0])+sq(z-FEET[0,2]))
    t0=np.sqrt(sq(x-CHIP[0])+sq(z-CHIP[2]))
    h+=hump((f0-11.4)/12.3)*(.113*np.cos(.49*x-.121*z)+.083*np.cos(.213*x+.427*z))*(1.-hump((t0-131.)/54.))
    # A slightly paler apron where the wash rakes the previously smooth silt.
    h+=hump((f0-4.6)/5.7)*(1.-hump((f0-11.)/26.))*.173
    # Ground contact of fixed broken stones beyond the moving shadow
    # map. Derive each footprint and its little lee from the same scatter.
    occl=np.zeros_like(h)
    for x0,z0,a,b,r in casters:
        i,j=np.searchsorted(X0,[x0-2.6*r,x0+2.6*r])
        l,m=np.searchsorted(Z0,[z0-2.6*r,z0+2.6*r])
        if i>=j or l>=m:continue
        step=max(X0[min(len(X0)-1,i+1)]-X0[i],Z0[min(len(Z0)-1,l+1)]-Z0[l])
        if step>r*2.3:continue
        u=(x[l:m,i:j]-x0)/r;v=(z[l:m,i:j]-z0)/r
        contact=np.exp(-1.417*(u*u+v*v))
        flank=np.exp(-1.84*((u-a)**2+(v-b)**2))
        soft=min(1.,1.14*r/step)
        t=occl[l:m,i:j]
        np.maximum(t,soft*(.397*contact+.781*flank),out=t)
    return grid(np.stack([x,h,z],2),0,uvGrid(blush,-occl))
def scars():
    # A delta seen obliquely and, beyond that, the far wall through dust.
    parts=[]
    a=np.linspace(-pi,pi,1287)
    for i,(R,n,th,shift) in enumerate([(102000.,11,.0371,-.441),(247100.,13,.0463,.931),(843100.,14,.0874,1.944),(1632000.,11,.1024,-1.421)]):
        q=a+shift
        c=np.cos;s=np.sin
        broad=.06+.371*s(3.*q)+.403*c(5.*q+.673)+.173*s(10.*q)+.077*s(17.*q-.173)
        cuts=.137*s(13.*q+.717)+.063*c(23.*q)+.052*s(71.*q+.784)+.041*c(106.*q)+.024*s(183.*q)+.011*c(389.*q)
        h=th*R*(.59+.47*broad+.11*hump(3.1*c(9.*q))+.513*cuts)
        if i==0:
            h*=.711+.349*c(5.*q)
            h+=2411.*np.exp(-sq((q-.417)/.094))
        if i==1:
            mesa=hump((c(q+.238)-.541)*11.)
            h+=mesa*(1417.+1183.*hump((.29+s(q*39.71))*9.))
        uu=np.linspace(.0,1.,n)[:,None];qq=q[None]
        edge=.617+.087*c(23.*qq+shift)+.031*s(91.*qq)
        y=(-.023*(1.-uu))*R+h*(.279*uu+.401*hump((uu-.274)*1.94)+.207*hump((uu-edge)*9.)+.117*uu**3)
        y+=R*.00149*uu*(1.-uu)*(c(284.*qq-3.*uu)+s(176.*qq+8.*uu))
        radius=R*(.671+.513*uu+.049*c(6.*qq+uu)+.017*s(21.*qq)+.011*s(43.*qq+uu)+.003*c(137.*qq))
        p=np.stack([radius*np.sin(a),y,-radius*np.cos(a)],2)
        d=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
        # The inward face slopes up and away from us.
        d*=np.where(d[:,:,1:2]<0.,-1.,1.)
        parts.append(grid(p,0,uvGrid(uu+.113*c(qq*12.),1.+i+np.zeros_like(p[:,:,0])),d))
    return stack(parts)
def skyBowl():
    a,b=np.meshgrid(np.linspace(-pi,pi,56),np.linspace(-1.571,1.571,26))
    u=np.stack([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)],2)
    return grid(u*2650000.,14,uvGrid(a,b),-u)
def splitFace(p,f,tex,small=False):
    # Jointed basalt and a fracture between strata. Keep two different
    # planar normals across a cut so that an edge can light on its own.
    a=p[:,f].reshape(-1,3,3)
    u=tex[:,f].reshape(-1,3,2)
    d=unit(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))
    v=unit(a-a.mean(1,keepdims=True))
    n=unit(d[:,None]+(.074 if small else .123)*v)
    return vertices(a,n,u,12),np.arange(len(d)*3,dtype='i4').reshape(-1,3)
def splinter():
    # The imbedded shard. Three spalls cut away at its upper face.
    # Windward edge is lower. Carve planes in its lee over darker grit.
    rim=arr([[-12.13,2.81],[-9.7,6.79],[-2.3,7.21],[5.84,6.32],[11.97,5.93],[10.62,-1.27],[8.77,-8.969],[2.1,-7.77],[-6.3,-5.21],[-9.87,-4.91]])
    top=arr([1.31,2.77,2.64,4.37,6.917,2.86,3.76,1.79,2.76,1.3])
    hi=np.stack([rim[:,0],top,rim[:,1]],1)
    inner=arr([[-8.9,2.7,1.6],[-7.4,4.1,4.3],[-2.7,5.2,5.76],[4.93,6.371,4.741],[10.81,8.199,4.81],
        [8.67,5.147,-1.31],[7.812,6.13,-6.2],[.642,4.83,-5.29],[-5.47,3.91,-4.3],[-8.006,2.73,-2.51]])
    cap=arr([[-5.93,4.1,1.471],[-4.741,4.533,2.6],[-2.417,5.12,3.72],[4.97,6.81,3.61],[9.71,8.616,4.11],
        [7.63,6.13,-1.1],[5.417,6.73,-4.1],[1.17,5.741,-3.51],[-4.7,4.19,-2.617],[-6.31,3.96,-2.06]])
    p=np.vstack([hi*[1.064,.0,1.064]-2.131*Y,hi,inner,cap,[.73,6.11,-1.317]])
    unit0=[]
    for i in range(10):
        j=(i+1)%10
        for d in (0,10,20):
            unit0.extend([[d+i,d+j,d+i+10],[d+j,d+10+j,d+i+10]])
        unit0.append([30+i,30+j,40])
    # Keep the bevels on the stone and let the painted strata cross them.
    k=arr([.781,.171,-.217])
    coords=np.stack([.072*(p@k)+.053*p[:,2],.109*(p[:,2]+.341*(p[:,1]-2.))],1)
    coords=np.clip(coords,-.993,.993)
    c,f=splitFace(p[None],np.asarray(unit0,'i4'),coords[None])
    c[:,3:6]*=np.where(((c[:,:3]-[.0,2.63,.0])*c[:,3:6]).sum(1,keepdims=True)<.0,-1.,1.)
    c[:,:3]+=CHIP
    return c,f
def scatter(x,z,r,rng,detail,casters=None):
    # Make clipped, irregular fragments in sizes from silt to slabs.
    n=len(x)
    ang=rng.random(n)*TAU
    wide=.613+rng.random(n)*.467;thick=.369+rng.random(n)*.546
    tilt=rng.uniform(-.17,.23,n)
    root=rng.random(n)*TAU
    u=np.array([-.94,-.418,.741,.94,.377,-.694])
    v=np.array([.21,.91,.71,-.176,-.761,-.57])
    cut=rng.uniform(.894,1.11,(n,len(u)))
    ax=rng.uniform(.31,.871,(n,len(u)))
    core=np.stack([u*cut,v*cut],2)
    tip=np.stack([ax*u+.177,ax*v-.177],2)
    uv=np.concatenate([core,tip,rng.uniform(-.16,.14,(n,1,2))],1)
    b=uv[:,:,0];c=uv[:,:,1]
    y=np.column_stack([rng.uniform(-.43,-.13,core.shape[:2]),rng.uniform(.26,.71,core.shape[:2]),rng.uniform(.71,.891,n)])
    y+=tilt[:,None]*b
    ca=np.cos(ang)[:,None];sa=np.sin(ang)[:,None];d=c*wide[:,None]
    h=sfc(x,z)
    loc=np.stack([x,h,z],1)
    if casters is not None:
        pitch0=thick*y.max(1)
        a,b=-SUN[[0,2]]/SUN[1]
        casters.extend(zip(x,z,a*pitch0,b*pitch0,r))
    p=loc[:,None]+r[:,None,None]*np.stack([b*ca-d*sa,y*thick[:,None],b*sa+d*ca],2)
    f0=[]
    for i in range(6):
        j=(i+1)%6
        f0.extend([[i,j,i+6],[j,j+6,i+6],[i+6,j+6,12]])
    f=np.asarray(f0,dtype='i4')
    st=uv*rng.uniform(.24,.711,(n,1,1))+rng.uniform(-.213,.213,(n,1,2))
    st[:,:,1]+=.293*y
    st=np.clip(st,-.991,.991)
    if detail:
        return splitFace(p,f,st,True)
    normals=unit(np.stack([b*ca-d*sa,y+.347,b*sa+d*ca],2))
    return vertices(p,normals,st,12),(f[None]+np.arange(n,dtype='i4')[:,None,None]*13).reshape(-1,3)
def granules(local,casters=None):
    rng=np.random.default_rng(4192021 if local else 18509)
    bits=[]
    # Clusters at the old lip and an open patch where we rise.
    if local:
        shape=np.array([[17.4,-5.71,.207],[-54.21,-31.77,.541],[61.31,-49.21,.613],[109.71,49.11,.367],[-14.71,91.17,.341]])
        bits=[splinter(),scatter(CHIP[0]+shape[:,0],CHIP[2]+shape[:,1],shape[:,2]*9.471,rng,True)]
        layers=[(383,0.,112.,.21,1.991,True),(1297,.0,174.,.074,.591,False),(217,167.,1261.,.91,16.31,False)]
    else:
        layers=[(1224,1141.,7731.,6.31,98.11,False),(2167,5141.,27141.,27.17,210.91,False),
            (1217,25107.,69731.,93.3,617.7,False)]
    for count,u,v,w,h,detail in layers:
        r=np.sqrt(rng.random(count)*(v*v-u*u)+u*u);a=rng.random(count)*TAU
        x=r*np.cos(a);z=r*np.sin(a)
        if v<181.:
            x+=CHIP[0];z+=CHIP[2]
        grain=w+(h-w)*rng.random(count)**3.11
        side=.811*np.sin(.013*x-.017*z)+.617*np.sin(.00317*x+.00211*z)+.761*np.cos(.00193*x-.00113*z)
        lay=np.cos(x*.0026+.00147*z+.31*np.sin(.623*x))
        priority=rng.random(count)<np.clip(.617+.32*side+.249*lay,.143,.947)
        if local:
            priority&=np.hypot(x-CHIP[0],z-CHIP[2])>10.7+grain
            for toe in FEET:
                priority&=np.hypot(x-toe[0],z-toe[2])>grain*1.07+np.where(grain<.47,4.7,9.61)
        else:
            priority&=np.hypot(x,z)>1497.
            # The shadow passes over an apron of swept, finer material.
            # Keep the same clasts. Place the larger ones along the
            # broken margins of the apron instead of at its centre.
            u=-.844*x-.537*z
            v0=.537*x-.844*z
            ridge=57.*np.sin(.0064*u)+26.*np.cos(.0091*u)
            edge=(441.+.56*grain)*hump((u-813.)/761.)*hump((3311.-u)/711.)
            s=hump((grain-16.)/15.)
            q=s*np.sign(v0-ridge)*np.maximum(.0,edge-.811*abs(v0-ridge))
            x+=q*.537
            z-=q*.844
        bits.append(scatter(x[priority],z[priority],grain[priority],rng,detail,casters))
    return stack(bits)
def ground():
    casters=[]
    talus=granules(False,casters)
    return scaleAll(stack([bed(casters),skyBowl(),scars(),press(talus)]),MM)
