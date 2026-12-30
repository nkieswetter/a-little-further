"""The scarf and its footprint. All distances in metres in the launch
coordinate system. Every moving part is attached to one of E14's bodies."""
from dune import *
ANCHOR=arr([-.814,.047,-1.916])
@lru_cache(2)
def rives(fore):
    # Fibres start INSIDE each of the old torn sections. Wedges have a
    # bright split face and a cambium side. Several strands curl away.
    rng=np.random.default_rng(7224+int(fore))
    xz=arr([[.041,.0],[.049,.008],[.049,.084],[.042,.093],[-.042,.093],[-.049,.084],[-.049,.008],[-.041,0.]])
    edge=np.column_stack([xz[:,0]-SKID,xz[:,1],irregular(SPLIT)])
    bits=[]
    for i in range(41):
        fac=[5,5,4,3,6,2,1,5,3,5,4,5,3,0][i%14]
        alpha=rng.uniform(.02,.985)
        side=edge[fac]*(1.-alpha)+edge[(fac+1)%8]*alpha
        d=1. if fore else -1.
        mid=ANCHOR-.006*d*Z
        base=side+(mid-side)*rng.uniform(.046,.926)
        length=rng.uniform(.018,.065)*(.624 if fore else 1.)
        radius=rng.uniform(.00044,.00291)
        splay=.139
        if i<8:
            length=[.116,.089,.042,.089,.051,.059,.049,.074][i]*(.67 if fore else 1.)
            base=side+(mid-side)*.111
            radius=[.0047,.0036,.0068,.0028,.0033,.0048,.0057,.0054][i]
            splay=[.286,-.163,.439,.376,.146,.19,-.19,.13][i]
        else:splay=rng.uniform(-.192,.295)
        pos=base-d*.013*Z
        bias=rng.uniform(-.22,.187)*X+splay*Y
        span=unit(bias+d*Z)
        turn=rng.uniform(.0,TAU)
        wide=cos(turn)*X+sin(turn)*Y
        high=unit(np.cross(span,wide))
        section=arr([[-1.,.0],[-.621,.443],[.96,.171],[.314,-.334]])
        t=arr([.0,.23,.67,.89,1.])
        bend=wide*rng.uniform(-.14,.14)+high*rng.uniform(-.083,.221)
        core=pos+length*(t[:,None]*span+t[:,None]**3*bend)
        core[:,1]=np.maximum(radius*1.1,core[:,1])
        scale=arr([.819,1.,.639,.33,.029])*radius
        w=section[:,:1]*wide+section[:,1:]*high
        q=core[:,None]+scale[:,None,None]*w
        v,f=wrap(q,11,True,sign=-1.,facets=True)
        v[:,6]=v[:,2]
        v[:,7]=v[:,0]+.163*v[:,1]
        bits.append((v,f))
    # Face checks on the bright lower facet. A few flakes follow
    # the opening angle, layered above the break datum.
    for i in range(13):
        d=1. if fore else -1.
        j=5 if i<8 else 7
        v=(.56+.406*(i+.4)/8.) if j==5 else .067+.139*(i-8)
        a=edge[j]*(1.-v)+edge[(j+1)%8]*v
        a+=arr([.0035 if j==5 else .0,.0029,-d*.034])
        run=np.array([0.,.26,.61,.743,.84,.935,1.])[:,None]
        dy=.0013+rng.random()*.0064
        dx=rng.uniform(-.017,.004) if j==5 else rng.uniform(-.006,.007)
        span=rng.uniform(.045,.08)*(.797 if not fore else 1.)
        centre=a+run*Z*span*d+(dx*X+dy*Y)*run**2.21
        scale=rng.uniform(.0021,.0056)*np.array([.723,.988,.931,.664,.34,.136,.012])
        main=Y if j==5 else X
        out=X if j==5 else Y
        w=main-.136*out
        strip=np.array([-.81,-.3,.48,1.,.11])[:,None]*w+np.array([.36,-.05,-.21,.13,.95])[:,None]*out
        position=centre[:,None]+strip[None]*scale[:,None,None]
        position[:,:,1]=np.maximum(position[:,:,1],.00056)
        v0,ix=wrap(position,11,True,sign=-1.,facets=True)
        v0[:,6]=v0[:,2]
        v0[:,7]=v0[:,0]+.483*v0[:,1]
        bits.append((v0,ix))
    return fixed(stack(bits),SIZE)
def loose(t,o,m,shard,r,broken):
    t0=max(.0,t-2471.781)
    a=fade(.0,.61,t0)*(1.-ease(18.,38.,t0))*exp(-.123*t0) if broken else .0
    q=np.linspace(.0,1.,45)
    tied=TANG+Y*.0058
    wire=tied+(STAY-tied)*q[:,None]
    swing=np.sin(pi*q)*(.0431*sin(1.619*t0)-.0152*sin(2.019*t0))+.008*np.sin(3.*pi*q)*cos(1.71*t0)
    wire+=a*(swing[:,None]*(Y+.584*Z)+.016*np.sin(TAU*q)[:,None]*X*sin(2.194*t0))
    pieces=[strand(wire,.0016,3,8,X)]
    for k in [-1.,1.]:
        angle=q*TAU*6.+k*1.57
        node=TANG+.0056*Y+q[:,None]*.027*unit(STAY-tied)
        pieces.append(strand(node+.00127*(np.cos(angle)[:,None]*X+np.sin(angle)[:,None]*(Y+.584*Z)),.00071,5,5,X))
    d=Y*(-3. if t0==.0 or not broken else .0)
    return group([(rives(False),m,pt(o+d)),(rives(True),r,pt(shard+d)),(fixed(stack(pieces),SIZE),m,pt(o))])

# The blade marks two runs. A small lip separates the sliding heel of
# the forward part from the groove ending underneath the surviving part.
def trackline(x,z,course,w):
    best=np.full_like(x,np.inf)
    side=np.zeros_like(x)
    time=np.zeros_like(x)
    for (i,a,b),(j,c,d) in zip(course,course[1:]):
        p=c-a;q=d-b
        u=np.clip(((x-a)*p+(z-b)*q)/(p*p+q*q),.0,1.)
        dx=x-(a+u*p);dz=z-(b+u*q)
        r=dx*dx+dz*dz
        change=r<best
        side[change]=np.sign((dz*p-dx*q)[change])
        time[change]=i+(j-i)*u[change]
        best=np.minimum(best,r)
    jag=.0023*np.sin(137.*x+27.*z)+.0016*np.cos(184.*z-88.*x)+.0038*np.cos(76.*z-21.*x)
    s=np.sqrt(best)+jag
    width=w*(1.+.083*np.sin(34.*z-12.*x)+.029*np.sin(112.*z-8.*x))
    low=np.exp(-np.abs(s/width)**3.1)
    up=np.exp(-((s-width*1.24)/(.417*w))**2)
    ledge=up*(1.+.267*side+.263*np.sin(51.*z-34.*x)+.243*np.sin(129.*z-14.*x))
    ledge*=.51+.361*np.cos(22.*x+8.31*z)+.66*np.sin(6.45*z-1.17*x)**2
    return low,ledge,time
@lru_cache(1)
def impression():
    z,x=np.meshgrid(np.linspace(-46.116,-44.093,188),np.linspace(-3.369,-1.469,179),indexing='ij')
    back=trackline(x,z,[(2472.05,-1.875,-44.554),(2473.,-1.94,-44.604),(2474.,-2.04,-44.698),
        (2476.,-2.204,-44.797),(2479.,-2.31,-44.92),(2483.,-2.397,-44.98),(2486.,-2.461,-45.033),(2491.,-2.465,-45.087)],.053)
    tip=trackline(x,z,[(2471.88,-1.875,-44.77),(2473.,-1.98,-44.846),(2474.,-2.119,-44.908),
        (2475.,-2.241,-44.923),(2476.,-2.357,-44.951),(2478.,-2.504,-45.042),
        (2481.,-2.739,-45.336),(2483.,-2.811,-45.471),(2487.,-2.888,-45.59),(2491.,-2.871,-45.662)],.046)
    raw=np.sin(x*154.-z*111.)*.00183+np.sin(x*51.+z*209.)*.00111
    penumbra=fadev(.0,.097,np.minimum(np.minimum(x+3.369,-1.469-x),np.minimum(z+46.116,-44.093-z)))
    # Static part of the moving bed. Same lattice and same face order.
    template,tri=scaleAll(grid(np.stack([x,x*.0,z],2),0,np.zeros((*x.shape,2)),Y),SIZE,ORIGIN)
    return x,z,back,tip,raw,penumbra,template,tri
def nearwood(x,z,y,centre,m,fore):
    # Fill light lost to the actual moving solid. Separate from the
    # directional depth shadow, so there is weight even under the wing.
    a=x-centre[0];b=y-centre[1];c=z-centre[2]
    u=a*m[0,0]+b*m[1,0]+c*m[2,0]+SKID
    v=a*m[0,1]+b*m[1,1]+c*m[2,1]
    w=a*m[0,2]+b*m[1,2]+c*m[2,2]-SPLIT
    dx=np.maximum(.0,abs(u)-.047)
    dy=np.maximum(.0,abs(v-.047)-.045)
    if fore:
        dz=np.maximum(.0,w-.026)
        dy+=np.maximum(.0,-w-.227)*.234
    else:dz=np.maximum(.0,-w+.004)
    return dx*dx+dy*dy+dz*dz
@lru_cache(1)
def pressed(t):
    x,z,(a,b,s),(c,d,u),raw,_,plate,tri=impression()
    r=fadev(s-.44,s+.49,t);w=fadev(u-.37,u+.51,t)
    dent=np.maximum(r*a,w*c)
    rim=np.maximum(r*b,w*d)*(1.-dent*.89)
    y=-dent*.0125+rim*.0099+raw*(dent+.86*rim)
    dz,dx=np.gradient(y,2.023/187.,1.9/178.)
    norm=np.sqrt(dx*dx+1.+dz*dz)
    return y,-dx/norm,1./norm,-dz/norm,dent
def furrow(t,o,m,shard,rotation):
    x,z,back,tip,raw,mask,plate,tri=impression()
    # The last footprint is fully pressed at 2491.51. Cache the static
    # surface from there. Transmitted shade keeps following the actual
    # pose. Distance falloff is monotone so take it only once per point.
    y,nx,ny,nz,dent=pressed(min(t,2492.))
    distance=np.sqrt(np.minimum(nearwood(x,z,y,o,m,False),nearwood(x,z,y,shard,rotation,True)))
    shade=1./(1.+(distance/.030)**1.57)
    shade*=mask
    folded=plate.copy()
    folded[:,1]=(y.astype('f4').ravel()-ORIGIN[1])/SIZE
    folded[:,3]=nx.ravel()
    folded[:,4]=ny.ravel()
    folded[:,5]=nz.ravel()
    folded[:,6]=dent.ravel()
    folded[:,7]=shade.ravel()
    return folded,tri
def flooring(a,b,c,d):
    z,x=np.meshgrid([c,d],[a,b],indexing='ij')
    p=np.stack([x,x*.0,z],2)
    return grid(p,0,np.zeros_like(p[:,:,:2]),Y)
def ground():
    bits=[dome(),flooring(-26.,34.,-73.,-46.116),flooring(-26.,34.,-44.093,-18.),
        flooring(-26.,-3.369,-46.116,-44.093),flooring(-1.469,34.,-46.116,-44.093)]
    rng=np.random.default_rng(104121)
    # Windrow of heavy sand and a few tiny shell chips.
    n=5557
    x=rng.uniform(-4.68,.0,n);z=rng.uniform(-47.,-43.,n)
    w=x*.847+z*.416+.028*np.sin(4.11*z)
    size=.00041+.00151*rng.random(n)**3+.00477*rng.random(n)**17
    size*=.664+.844*np.sin(24.79*w)**8
    height=-.161*size
    pos=np.stack([x,height,z],1)
    bits.append(druse(pos,size,rng.random(n)*TAU))
    return scaleAll(stack(bits),SIZE,ORIGIN)
def druse(p,size,phase):
    angle=np.linspace(.0,TAU,6)[None,None,:]+phase[:,None,None]
    b=arr([-1.16,.21,1.472])[None,:,None]
    n=np.stack(np.broadcast_arrays(np.cos(angle)*np.cos(b),np.sin(b),np.sin(angle)*np.cos(b)),3)
    pos=p[:,None,None]+n*size[:,None,None,None]*[1.17,.75,.837]
    return batch(pos,n,pos[:,:,:,[0,2]],12)

@lru_cache(1)
def jetsam():
    # First sand comes off the actual point of load. Slower and later a
    # few little stones spill off the oversteepened shoulder into the cut.
    rng=np.random.default_rng(90612)
    a=348
    n=a+62
    late=np.arange(n)>=a
    t=np.where(late,2487.1+17.8*rng.random(n),2471.97+11.9*rng.random(n)**2.14)
    x=np.interp(t,[2471.94,2473.,2474.,2476.,2479.,2482.,2486.],[-1.886,-1.98,-2.119,-2.357,-2.584,-2.78,-2.881])
    z=np.interp(t,[2471.94,2473.,2474.,2476.,2479.,2482.,2486.],[-44.755,-44.846,-44.908,-44.951,-45.17,-45.391,-45.59])
    r=rng.uniform(.0,1.,n)
    x=np.where(late,-2.558-r*.251-.042,x)+rng.standard_normal(n)*.027
    z=np.where(late,-45.121-r*.348+.037,z)+rng.standard_normal(n)*.025
    vx,vy,vz=rng.standard_normal((3,n))
    vx=np.where(late,.163+.061*vx,vx*.418-.281)
    vy=np.where(late,.053+.078*abs(vy),.103+.446*abs(vy)+.458*rng.random(n)**3)
    vz=np.where(late,-.142+.068*vz,.383+.591*vz)
    size=.00067+.0034*rng.random(n)**2.4
    return t,x,z,vx,vy,vz,size,late
def sand(t):
    time,x,z,vx,vy,vz,sz,late=jetsam()
    dt=np.clip((t-time)/30.,.0,.749)
    h0=np.where(late,.014,.0)
    end=(vy+np.sqrt(vy*vy+19.62*h0))/9.81
    elapsed=np.maximum(.0,dt-end)
    sk=vy*.238
    loft=np.minimum(dt,end)+.61*np.minimum(elapsed,sk*2./9.81)
    y=np.maximum(h0+dt*(vy-4.905*dt),.0)+np.maximum(.0,elapsed*(sk-4.905*elapsed))
    y+=sz*(.34-1.41*(time>t))-np.where(late,.008,.0)*fadev(.0,.092,dt)
    y-=np.where(time>t,.034,.0)
    p=np.stack([x+vx*loft,y,z+vz*loft],1)
    return scaleAll(druse(p,sz,loft*69.+x*51.),SIZE,ORIGIN)
