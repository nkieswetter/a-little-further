"""Port wing, inside the last turn of the hem. Millimetres. A plain
interlacing. Each curve is a section normal to the thread's centreline.
Compression broadens the face against the neighbouring crossing."""
from turningkit import *
DX=.2816;DY=.2938
WARP=.071
# Thin passage through the four nearest ribs. Both axes share the crossing
# marks. An individual slight change in lay is tied to material distance.
def race(row,s,horiz):
    ds=DX if horiz else DY
    pitch0=DY if horiz else DX
    a=(row+.5)*pitch0
    odd=(row%2)*2.-1.
    knots=pi*(s/ds-.5)
    press=np.cos(knots)**2
    ch=(-1. if horiz else 1.)*odd
    phi=row*4.917+.3+.471*horiz
    lift=WARP*ch*np.cos(knots)*(.922+.078*press)
    base=a+.0056*np.sin(4.9*s+phi)+.0029*np.cos(18.12*s+phi*1.573)
    drift=.00371*np.sin(5.77*s+phi)+.00241*np.sin(12.67*s-phi)
    rolloff=.0007*np.sin(39.26*s+phi)
    z=lift+drift+rolloff
    size=.971+.031*np.cos(22.16*s+phi)+.029*np.sin(7.91*s+.846*phi)+.018*np.cos(51.3*s+.881*phi)
    # Sizing is thinner in the underpass. Retain a few microns of
    # spring between the regular ribs. Loose hairs can enter that space.
    across=(.0924+.0213*press)*size
    height=(.0821-.0193*press)*size
    p=np.stack([s,base,z]if horiz else [base,s,z],1)
    dr=unit(np.gradient(p,axis=0))
    side=unit(np.cross(Z,dr))
    up=unit(np.cross(dr,side))
    return p,side,up,dr,across,height,press
def yarn(row,s,horiz,quality,unpicked):
    phi=3.47*row+.138+2.971*horiz
    p,x,y,t,a,b,knots=race(row,s,horiz)
    nz=[13,15,26][quality]
    z=np.linspace(.0,TAU,nz+1)[None,:]
    u=z+.081*np.sin(9.17*s[:,None]+phi)
    grain=s*TAU*(1.03+.094*sin(phi))+.047*np.sin(8.31*s+phi)+.71*phi
    v=u-grain[:,None]
    k=(1.+.011*np.cos(v*4.)+.019*np.cos(8.*v+1.53)*np.cos(3.*u+.141*s[:,None]))
    def frame(az,depth):
        c=np.cos(az)[:,:,None];d=np.sin(az)[:,:,None]
        q=x[:,None]*c;y0=y[:,None]*d
        a0=a[:,None,None];b0=b[:,None,None]
        return p[:,None]+depth[:,:,None]*(q*a0+y0*b0),unit(q/a0+y0/b0)
    line,n=frame(u,k)
    # Local axial distance and developed angle on the illustrated die.
    # A different strip of fibre on every warp and every weft.
    lane=((row+11)*2+int(horiz))%43
    texture=np.stack(np.broadcast_arrays(-11.4+lane*.533+z*.0764,48.+4.31*s[:,None]),2)
    layers=[grid(line,1,texture,n)]
    if quality==0:return layers[0]
    count=6 if quality==1 else 13
    j=np.arange(count)[None,:]
    # Ply varies through every section. A few close, long seed fibres
    # turn alongside it. All ends remain held by a crossing.
    az=grain[:,None]+TAU*j/count+.118*np.cos(j*14.73+phi+s[:,None]*11.57)+.043*np.sin(33.18*s[:,None]-j*7.89)
    exposed=1.-knots[:,None]
    ratio=.959+.024*np.sin(23.14*s[:,None]+j*19.36+phi)+.014*exposed+.017*np.cos(41.3*s[:,None]+phi+j*5.3)
    if unpicked:ratio*=.616
    cable,outer=frame(az,ratio)
    w=unit(np.cross(outer,unit(np.gradient(cable,axis=0))))
    b0=np.linspace(.0,TAU,8 if quality==2 else 6)[None,None,:,None]
    normal=w[:,:,None]*np.sin(b0)+outer[:,:,None]*np.cos(b0)
    r=(.011+.00314*np.cos(13.637*j+.77*phi)+.00211*np.cos(4.38*j+22.17*s[:,None]))
    centre=cable[:,:,None,:]+normal*r[:,:,None,None]
    # UV.y has fixed, unwrapped yarn phase. Clamp along exposed plies.
    coils=np.stack(np.broadcast_arrays(2.1+s[:,None,None],j[:,:,None]*.039+b0[:,:,:,0]*.0037+phi*.172),3)
    layers.append(batch(centre.transpose(1,0,2,3),normal.transpose(1,0,2,3),coils.transpose(1,0,2,3),3))
    return stack(layers)

def filaments(horiz,straight=False,steps=19):
    rng=np.random.default_rng(1889+horiz)
    parts=[]
    # Both many close ends and a dozen raised, curved seed hairs.
    for row in range(-4,4):
        count=151 if row in (-1,0) else 49
        for_close=abs(row+.5)<.61
        mid=rng.uniform(-.92,.92,count)
        if for_close:mid[:47]=rng.uniform(-.186,.186,47)
        length=rng.lognormal(-1.981,.596,count)+.0273
        turn=rng.uniform(.0,pi,count)
        lift=.008+.04371*rng.random(count)**4.1
        h=np.linspace(-.5,.5,steps)[None,:]
        s=mid[:,None]+length[:,None]*h
        p,x,y,t,a,b,knots=race(row,np.linspace(-2.2,2.2,677),horiz)
        book=np.clip((s+2.2)*(676./4.4),.0,675.999)
        i=book.astype(int);f=book-i
        def at(w):
            return w[i]+(w[i+1]-w[i])*f[:,:,None] if w.ndim>1 else w[i]+(w[i+1]-w[i])*f
        ang=turn[:,None]+.127*np.sin(h*7.3+mid[:,None]*85.)+.57*h
        rise=np.maximum(.0,np.cos(pi*h))**1.45*lift[:,None]-.0063
        n=unit(at(x)*np.cos(ang)[:,:,None]+at(y)*np.sin(ang)[:,:,None])
        if for_close:
            # A compressed aperture where the short ends are combed
            # into neighbouring plies under the knot. Leave only one
            # loose filament freestanding at the change of focus.
            bed=np.clip((.191-np.abs(s))/.133,.0,1.)
            bed=bed*bed*(3.-2.*bed)
            rise=rise*(1.-.943*bed)-.013*bed
        if straight:rise-=.088
        path=at(p)+at(x)*(at(a)*np.cos(ang))[:,:,None]+at(y)*(at(b)*np.sin(ang))[:,:,None]+n*rise[:,:,None]
        width=.000497+.001281*rng.random((count,1,1))
        axis=unit(np.cross(unit(np.gradient(path,axis=1)),n))
        taper=width*(1.-.611*(2.*h)**4)[:,:,None]
        wire=np.stack([path+axis*taper,path+n*taper,path-axis*taper,path-n*taper,path+axis*taper],2)
        normal=unit(wire-path[:,:,None,:])
        uv=np.stack(np.broadcast_arrays(s[:,:,None],turn[:,None,None]*1.711+.0071*np.arange(5)[None,None,:]),3)
        parts.append(batch(wire,normal,uv,4))
    return stack(parts)
def floss():
    # One twisted cotton filament with a collapsed lumen, attached to
    # a crossing at either end. The warm turn traverses the aperture.
    k=np.linspace(.0,1.,163)
    path=np.stack([-.1364+.2091*k+.00173*np.sin(24.79*k),-.0751+.1961*k-.041*np.sin(pi*k)+.0029*np.sin(12.43*k),.037+.0523*np.sin(pi*k)+.0092*np.cos(11.741*k)],1)
    # The lower extremity grows out of the flanking warp, confined
    # between it and the crossing. A root below the lay avoids a bright
    # sawn end in the dive towards the pupil.
    home=np.clip((.22-k)/.22,0.,1.)
    path[:,2]-=.093*home*home*(3.-2.*home)
    t=unit(np.gradient(path,axis=0))
    x=unit(np.cross(t,Z));y=unit(np.cross(t,x))
    spin=.307+8.317*k+1.043*np.sin(13.173*k)+.327*np.cos(33.1*k)
    side=x*np.cos(spin)[:,None]+y*np.sin(spin)[:,None]
    front=unit(np.cross(t,side))
    theta=np.linspace(.0,TAU,23)[None,:]
    a=.001195*(.931+.127*np.cos(34.81*k)+.051*np.sin(61.41*k))[:,None]
    shoulder=np.clip((k-.341)/.108,0.,1.)*np.clip((.834-k)/.093,0.,1.)
    a*=.413+.587*(shoulder*shoulder*(3.-2.*shoulder))[:,None]
    b=a*(.567+.08*np.cos(35.7*k))[:,None]
    u=np.cos(theta);v=np.sin(theta)
    core=1.-.37*v**6
    pts=path[:,None,:]+side[:,None]*(a*u)[:,:,None]+front[:,None]*(b*v*core)[:,:,None]
    n=unit(np.cross(np.gradient(pts,axis=1),np.gradient(pts,axis=0)))
    ran=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    uv=np.stack(np.broadcast_arrays(ran[:,None],theta),2)
    yarn=[grid(pts,5,uv,n)]
    for j in range(11):
        th=TAU*j/11.+.0275*np.sin(k*68.+j*.613)+.106*np.sin(24.1*k+2.11*j)
        wave=np.sin(th)
        k0=.986+.041*np.sin(48.*k+j*7.)+.119*np.exp(-((k-.17-j*.066)/.043)**2)
        radius=(.000077+.000029*cos(j*9.31))*(.951+.16*np.cos(41.*k+1.73*j))
        sel=path+side*(k0*np.cos(th)*a[:,0])[:,None]+front*(k0*wave*(1.-.37*wave**6)*b[:,0])[:,None]
        yarn.append(strand(sel,radius,5,5,Z,offset=1.34+j*.17))
    return stack(yarn)
@lru_cache(4)
def woven(plain=False,near=True):
    pieces=[]
    for horiz in (0,1):
        for row in range(-11,11):
            q=2 if row in (-1,0) else 1 if abs(row+.5)<3. else 0
            if (q==2)!=near:continue
            if not q:pieces.append(yarn(row,np.linspace(-3.5,3.5,234),horiz,q,plain));continue
            b=.901 if q==2 else 1.193
            # Do not carry each ply under the whole wing. Coarse, twisted
            # fibre and the painted slubs take over beyond the close pass.
            pieces.append(yarn(row,np.r_[np.linspace(-3.51,-b-.017,75),np.linspace(-b,b,155),np.linspace(b+.017,3.51,75)],horiz,q,plain))
        if near:pieces.append(filaments(horiz,plain))
    if near:pieces.append(floss())
    return stack(pieces)

@lru_cache(2)
def down():
    # A handful of sunward, partially transmissive ends rooted on
    # interrupted plies. Lay most a hair's breadth above the opaque whiskers.
    p,f=filaments(1)
    n=len(p)//95
    subset=np.arange(5,n,11)
    v=p.reshape(n,19,5,9)[subset, :, :2].copy()
    v[:,:,:,:3]+=v[:,:,:,3:6]*.00191
    v[:,:,:,8]=15.
    return batch(v[:,:,:,:3],v[:,:,:,3:6],v[:,:,:,6:8],15)
