"""Moving lower canvas. Keep the post, hoops, outer wire and old handwork.
The lines of rib tape and the spar stay put as the cloth takes pressure."""
from tow import *
# Photograph an extra folded seam and short free ends in the existing hem.
def selvage():
    # Folded tape drawn tightly over the ash tip. A worn face and a raised
    # return catch different sides of the light. Units on the profile are mm.
    parts=[]
    s=np.unique(np.r_[np.linspace(.0,.168,31),np.linspace(.17,.389,193),np.linspace(.391,1.,67)])
    base=bskin(LFT,s,.0,1.)
    root0=bskin(LFT,s,.0,-1.)
    a=arr([[-17.,-21.],[-16.71,-18.37],[-16.12,-13.97],[-15.56,-7.67],
        [-14.217,-2.97],[-12.74,1.11],[-11.2,3.714],[-9.14,4.42],[-7.61,4.136],
        [-6.11,3.924],[-4.48,4.31],[-3.91,4.49],[-3.49,4.91],[-3.171,5.417],
        [-2.66,5.934],[-1.37,6.11],[1.47,5.947],[3.97,5.417],[7.21,5.38],
        [10.3,5.571],[12.67,4.671],[15.4,4.18],[19.71,3.61],[24.31,2.91],[27.1,1.34]])
    x,y=a.T
    w=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]*.001
    # Recesses between the binder and the second row. The top stitch
    # compresses the tape. There is a tiny offset at a single splice.
    z=s*1.4142-.877
    shift=.00021*np.sin(743.*s)+.00013*np.sin(419.*s)+.0001*np.cos(273.*s)
    foot=.267*np.exp(-np.square((z+.46213)/.00631))
    raw=base[:,None]+.001*(x[:,None]*X+y[:,None]*Y)[None]
    raw[:,:,0]+=shift[:,None]+.000087*np.cos(413.41*s[:,None]-.411*x[None])
    raw[:,:,1]+=.000097*np.cos(294.41*s[:,None]+.711*x[None])-.0002*foot[:,None]
    raw[:,:,1]+=.00031*np.sin(z[:,None]*721.+x[None]*.21)*np.exp(-np.square((x[None]+5.34)/2.81))
    raw[:,:,1]+=.00031*np.cos(z[:,None]*137.+x[None]*.41)*np.exp(-np.square((x[None]-1.3)/6.2))
    raw[:,0]=root0*.421+.579*base-X*.0117
    uv=np.stack(np.broadcast_arrays(15.877+z[:,None],w[None]),2)
    parts.append(grid(raw,10,uv))
    for number in (7,15,21):
        line=raw[:,number]+Y*.000317
        parts.append(strand(line,.000381 if number==7 else .000326,10,7,Y,offset=17.61))
    # Two soft twisted plies through the pair of pinpricks. Dark return
    # where the bias bends, proud of the over-and-under on a sloping run.
    rng=np.random.default_rng(5813247)
    pathX=[-11.21,-10.93,-10.281,-9.017,-7.181,-6.09,-5.731,-5.66]
    pathY=[2.19,4.181,4.914,5.113,4.718,4.391,3.837,3.01]
    for i in range(67):
        u=.17+i*.00299+rng.uniform(-.000093,.000093)
        a0=rng.uniform(-.000144,.000123)
        b0=rng.uniform(.00089,.00128)
        phase0=rng.uniform(.0,TAU)
        step=33 if .267<u<.345 else 11
        v=np.linspace(.0,1.,step)
        q=bskin(LFT,u+v*b0,.0,1.)
        w0=np.linspace(.0,1.,len(pathX))
        rc=.001*np.interp(v,w0,pathX)+a0
        rise=.001*np.interp(v,w0,pathY)+.000079*np.sin(v*22.+phase0)
        rise+=.000112*np.sin(v*pi)*cos(i*1.622)+.00012*np.cos(16.*v+phase0)*np.sin(v*pi)
        rc+=.00014*np.sin(v*pi)*sin(i*3.917)
        st=q+rc[:,None]*X+rise[:,None]*Y
        if step>12:
            for side in (-1.,1.):
                phi0=phase0+TAU*2.8*v
                twist=.000114*(np.sin(phi0)[:,None]*Y+np.cos(phi0)[:,None]*Z)
                parts.append(strand(st+side*twist,.00017,10,7,Z,offset=18.63))
        else:
            parts.append(strand(st,.000281,10,5,Z,offset=18.63))
    # Short crown filaments. A slightly longer one is the cut's guide.
    n=941;v=np.r_[rng.uniform(.183,.359,501),rng.uniform(.277,.334,440)]
    pos=bskin(LFT,v,.0,1.)
    shift=rng.uniform(-.014,.008,n)
    y0=.001*np.interp(shift*1000.,x,y)
    pos+=shift[:,None]*X+(y0-.000061)[:,None]*Y
    d=unit(np.stack([-rng.uniform(.11,.73,n),rng.uniform(.07,1.,n),rng.normal(.27,.44,n)],1))
    q=np.linspace(.0,1.,5)[None,:,None]
    tip=(.00029+.00171*rng.random(n)**3.7)[:,None,None]
    line=pos[:,None]+tip*q*(d[:,None]+.372*q*Y+.671*q*q*Z)
    width=(.000021+rng.random((n,1,1))*.000024)*unit(np.cross(d,X))[:,None]*(1.-q*.912)
    silk=np.stack([line-width,line+width],2)
    parts.append(batch(silk,-unit(np.cross(width,d[:,None]))[:,:,None],silk[:,:,:,:2]+[25.72,1.],10))
    q=np.linspace(.0,1.,39)
    p0=bskin(LFT,.30081,.0,1.)-X*.0076+Y*.00399
    line=p0+q[:,None]*(Z*.00594-X*.00182)+(.00366*np.sin(q*2.789)+.000146*q*np.cos(q*11.21))[:,None]*Y
    parts.append(strand(line,.000083*(1.-.813*q),10,5,X,offset=18.74))
    return stack(parts)
def chron(j,s):
    return s*217.+.617*j+.276*np.cos(341.17*s)
@lru_cache(1)
def loft():
    # Remove all moving surfaces from the rigid list.
    other=fixed(stack([plane(1.),ladder(),apron(),rudder(),shoe(-1.,True)]),SIZE)
    bed=stack([plane(.0),handwork(),selvage()])
    p,n,uv,f=fixed(bed,SIZE)
    # Precompute the vector fields of three independent modes and their
    # spatial derivatives in material metres. Only amplitudes change.
    def wave(x,z):
        d=x-LFT
        u=(z-FRONT)/CHORD
        cell=np.sin(pi*d/STEP)
        bow=np.sin(pi*np.clip(u,.0,1.))
        g=(1.-fadev(1.119,3.041,d))
        # First supported panel, bound on three sides. Do not move the
        # forward ring used by the tension wire.
        free=fadev(-.742,.284,z)
        tip=(1.-fadev(.0,.435,d))*free
        rib=cell**2*g*bow*fadev(-.911,-.693,z)
        return np.column_stack([.0107*rib,.00543*np.cos(10.743*z+2.08*x)*rib,
          .0107*tip,.00431*tip*np.cos(4.392*z),.00482*cell**2*g*fadev(.337,.869,z)])
    x,z=p[:,0]*SIZE,p[:,2]*SIZE
    f0=wave(x,z)
    a=(wave(x+.0002,z)-wave(x-.0002,z))/.0004
    b=(wave(x,z+.0002)-wave(x,z-.0002))/.0004
    probe=np.argmin(np.linalg.norm(p*SIZE-bskin(LFT+STEP*.357,.376,0.,1.),axis=1))
    sel=np.argmin(np.linalg.norm(p*SIZE-bskin(LFT,.301,0.,1.),axis=1))
    return other,(p,n,uv,f),f0,a,b,probe,sel
def breathe(t,locked=False):
    other,(p,n,uv,f),f0,a,b,i,j=loft()
    z=t-3394.5;e=max(0.,t-ARRIVE0)
    flutter=.257*sin(.264*z+.308*sin(.0813*z))+.517*cos(.114*z)+.26*sin(.424*z+.631)
    thrust=.537+.463*fade(3385.,3426.,t)-.517*fade(3754.,3791.,t)
    r=exp(-.109*e)*sin(1.341*e)
    h=.39*sin(.197*z+.844*sin(.043*z))+.331*cos(.473*z)+.09*sin(.773*z)
    q=.65*sin(.284*z+.173)+.19*sin(.644*z)+.587*r
    coeff=thrust*arr([.531+.241*flutter+.356*h+.831*r,.76*sin(.282*z+.403*sin(.214*z)),flutter+.513*r,h+1.71*r,q])
    if locked:coeff*=0.
    shift=f0@coeff
    w=p.copy();w[:,1]+=shift/SIZE
    m=n.copy()
    m[:,0]-=n[:,1]*(a@coeff);m[:,2]-=n[:,1]*(b@coeff)
    return (w,unit(m),uv,f),np.r_[shift[i],shift[j],shift.min(),shift.max(),w[i]*SIZE,w[j]*SIZE]
ARRIVE0=3754.5

