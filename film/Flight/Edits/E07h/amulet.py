"""The keepsake. Cable datum in millimetres. The short straight measure
on the bench, before curving, is thirteen by thirteen. One continuous
deck harness is used for the first sight, the turn and the return.
Positive Z on the visible side. The orange skin is separate from its bond.
"""
from turningkit import *
PACK=arr([57.8,468.4,53.2])
NOD=4.77
STARTANGLE=-.357
FILM=3.359
BACK=2.786
def sc(v):
    w=np.minimum(1.,np.maximum(.0,v))
    return w*w*(3.-2.*w)
def slope(u):
    t=np.asarray(u,float)
    z=.046*t-.00155*t*t-.0167*t*t/(1.+(t/17.)**2)
    y=.173*t+.00534*t*t/(1.+(t/19.)**2)
    bend=.97*np.sin(.127*t)
    y+=.347*bend+3.01*sc((-t-8.)/26.)-4.677*sc((t-19.)/31.)
    return np.stack([t,y,z],-1)
def holder(s):
    a=slope(s)
    h=unit(slope(s+.0001)-slope(s-.0001))
    y=unit(np.cross(Z,h))
    z=unit(np.cross(h,y))
    return a,h,y,z
def co(s,ang,r):
    s,ang,r=np.broadcast_arrays(s,ang,r)
    a,h,y,z=holder(s)
    return a+(np.sin(ang)[...,None]*y+np.cos(ang)[...,None]*z)*r[...,None]
def rootPoint(x,y,thick=0.):
    return co(x,y/BACK,BACK+thick)
def ridge(x,a,c):
    return np.exp(-np.minimum(144.,((x-a)/c)**2))
def crinkle(s,v,pressed=True):
    # Two long stretching lines run from the knuckle. Shorter
    # compression fans spread away from them under the return.
    h=.026*np.sin(1.91*s+.88*v)+.027*np.sin(4.36*v-2.67*s)
    h+=.039*np.cos(.661*s-2.314*v)
    h+=.018*np.sin(8.376*s-4.76*v+.563*np.sin(2.8*v))
    d=v+.41*s+.26*np.sin(s*.881)+.23
    h+=.151*ridge(d,.88,.174)-.042*ridge(d,.6,.397)
    h+=.061*ridge(d,-.079,.216)
    h+=.141*ridge(s-.323*v+.091*np.sin(v*5.77),-4.617,.269)
    f=1.-sc((s-2.27)/2.87)
    h+=.113*ridge(v,.24-.39*s+.016*s*s,.065+.093*f)*sc((3.94-s)/3.)
    h+=.132*ridge(v,-1.87+.019*s-.041*s*s,.118+.068*f)*f
    h+=.087*ridge(v,1.68+.347*s-.043*s*s,.169)*f
    h+=.012*np.sin(7.114*v+2.114*s+np.cos(5.4*s+.72*v))
    h+=.0037*np.sin(13.41*v-15.3*s+.17*np.sin(19.*s))
    q=s+4.098
    # A radiating family of short pressure creases rising from the first
    # matched facet. Their profile has a pressed trough, a lip and a heel.
    for j in (.0,1.,2.,3.,4.,5.,6.):
        r=q*.711+.247*j
        curl=.049*np.sin(3.48*q+j)+.021*np.sin(8.71*q+.314*j)
        u=v+3.058-.276*q+.173*j+.091*q*j-.091*q*q-curl
        z=ridge(q,.48-.11*j,1.186+.153*j)
        h+=z*(.047*ridge(u,.0,.118+.0041*j)-.031*ridge(u,-.116,.147))
        c=s-.61*v+2.43+.067*np.sin(4.31*v+.69*j)+.138*v*j-.403*j
        h+=ridge(v,-.47+.241*j,2.137)*(.031*ridge(c,.0,.083)-.027*ridge(c,-.136,.113))
    # Three impressions below crossing cord, a lip on both sides.
    for j in (-1.,.0,1.):
        turn=(v/FILM-STARTANGLE)
        x=NOD+.813*j*np.sin(turn)+j*.674*(1.-np.cos(turn))
        t=s-x
        h-=.041*ridge(t,.0,.163)-.017*ridge(t,.263,.121)
    return h if pressed else h*.011
def cover(s,ang,amount=.0,crease=True):
    r=FILM+crinkle(s,ang*FILM,crease)
    # Cinched ends. Thicker seam towards the far side.
    r-=.647*sc((np.abs(s)-6.67)*.553)
    r+=.067*np.sin(2.*ang-.221*s)
    r-=.112*ridge(s,NOD,.479)
    return co(s,ang,r+amount)
def uvGrid(s,t):
    return np.stack(np.broadcast_arrays(s,t),2)
def skin(crease):
    # A separate transparent interface, between the taped ends.
    s=np.r_[np.linspace(-8.731,-5.2,34),np.linspace(-5.17,6.007,187),np.linspace(6.074,8.749,34)]
    a=np.r_[np.linspace(-pi,-.779,31),np.linspace(-.769,.681,93),np.linspace(.697,pi,31)]
    x,q=np.meshgrid(s,a,indexing='ij')
    p=cover(x,q,.0,crease)
    return grid(p,15,uvGrid(x,q))

def square(detail=True):
    # Thirteen by thirteen, measured in the developed cloth. The fine
    # batting is compressed under the film, matte against the adhesive.
    full=np.linspace(-6.5,6.5,99 if detail else 24)
    x,y=np.meshgrid(full,full,indexing='ij')
    f=.016*np.sin(x*12.15+y*5.23)+.013*np.cos(x*8.21-y*18.47)
    scale=.063*sc((np.abs(y)-5.71)*1.16)
    g=grid(rootPoint(x,y,f-scale),1,uvGrid(x,y))
    if not detail:return g
    # A few real lengths of the old weave survive at the turn of the light.
    # Helical fibres, a core and the contact flats. All held by the same film.
    parts=[g]
    rng=np.random.default_rng(921903)
    for across in (0,1):
        n=29 if across else 27
        u=np.arange(n)
        offset=(u-14.5)*(.2938 if across else .2816)+(.257 if across else -.84)
        ds=.2816 if across else .2938
        s=np.linspace(-5.34,5.78,223)
        idx,t=np.meshgrid(offset,s,indexing='ij')
        sign=(-1. if across else 1.)*(1.-2.*(u%2))[:,None]
        lift0=np.cos(pi*((t+(.84 if across else -.257))/ds-.5))
        phase=rng.uniform(-pi,pi,n)[:,None]
        x0=idx+.00413*np.cos(t*7.183+phase)+.00352*np.sin(t*11.71-phase)
        x,y=(t,x0) if across else (x0,t)
        hold=sc(5.009-np.maximum(np.abs(t),np.abs(idx)))
        h=.114+.059*lift0*sign+.0074*np.sin(4.73*t+phase)-.25*(1.-hold)
        mid=rootPoint(x,y,h)
        ray=unit(np.gradient(mid,axis=1))
        side=unit(np.cross(rootPoint(x,y,h+.32)-mid,ray))
        normal=unit(np.cross(ray,side))
        warp=.102+.0093*np.sin(17.414*t+phase)+.014*lift0**2
        weft=.073-.016*lift0**2
        a=np.linspace(.0,TAU,9)[None,None,:]
        turn0=7.41*t+phase
        d=1.+.061*np.sin(4.*(a-turn0[:,:,None]))
        shell=mid[:,:,None]+d[:,:,:,None]*(side[:,:,None]*(warp[:,:,None]*np.cos(a))[:,:,:,None]+normal[:,:,None]*(weft[:,:,None]*np.sin(a))[:,:,:,None])
        N=unit(side[:,:,None]*(weft[:,:,None]*np.cos(a))[:,:,:,None]+normal[:,:,None]*(warp[:,:,None]*np.sin(a))[:,:,:,None])
        along=d*warp[:,:,None]*np.cos(a)
        # Carry the spun surface right over the shoulder of each yarn.
        # The dark valley is in the same chart as the high cotton.
        x1=x[:,:,None]-(1-across)*along+.00013*a
        y1=y[:,:,None]+across*along+.00013*a
        tex=np.stack([x1,y1],3)
        # Main warp is buried behind the return and the head fold.
        # Keep the entire structure of the square. Terminate only
        # the added lengths of fine plies inside their enclosed seat.
        # Use the full grid for the gradients and the turn profile.
        if across:
            near=(offset>=-4.57)&(offset<=2.981)
            run=(s>=-5.21)&(s<=5.21)
        else:
            near=(offset>=-5.21)&(offset<=5.21)
            run=(s>=-4.57)&(s<=2.981)
        def within(p,b,z):
            return batch(p[near][:,run],b[near][:,run],z[near][:,run],1)
        parts.append(within(shell,N,tex))
        # Raised short yellow hairs visible behind the aperture.
        pick=turn0+.179*np.sin(t*11.3+phase)
        h1=mid+(warp*.967*np.cos(pick))[:,:,None]*side+(weft*np.sin(pick))[:,:,None]*normal
        z=unit(h1-mid)
        r=unit(np.cross(ray,z))
        j=np.linspace(.0,TAU,5)[None,None,:,None]
        e=z[:,:,None]*np.cos(j)+r[:,:,None]*np.sin(j)
        tx=np.stack([x[:,:,None]-(1-across)*np.cos(pick)[:,:,None]*warp[:,:,None]+.003*np.cos(j[:,:,:,0]),y[:,:,None]+across*np.cos(pick)[:,:,None]*warp[:,:,None]+.003*np.sin(j[:,:,:,0])],3)
        parts.append(within(h1[:,:,None]+e*.0084,e,tx))
        h2=mid+(warp*.964*np.cos(pick+2.14))[:,:,None]*side+(weft*np.sin(pick+2.14))[:,:,None]*normal
        z1=unit(h2-mid);r1=unit(np.cross(ray,z1))
        e1=z1[:,:,None]*np.cos(j)+r1[:,:,None]*np.sin(j)
        parts.append(within(h2[:,:,None]+e1*.00637,e1,tx+.037))
    # A small broken end is completely buried beneath the seal.
    for j in range(171):
        k=np.linspace(.0,1.,14)
        x=rng.uniform(-3.11,2.184)+k*rng.normal(.14,.21)
        y=rng.uniform(-1.179,1.781)+k*rng.normal(.0,.191)
        h=np.sin(k*pi)*rng.uniform(.051,.156)+.087
        p=rootPoint(x,y,h)
        parts.append(strand(p,rng.uniform(.0018,.0061),5,5,Z,offset=19.+j*.317))
    return stack(parts)

def tapes(crease=True,detail=True):
    # A dark amber return pulled over the back of the film. An asymmetric
    # fold leaves a strip of the gauze visible. Its ragged edge is sealed.
    l=243 if detail else 51
    h=77 if detail else 14
    nodes=[]
    c=np.linspace(-1.,1.,l)[:,None];w=np.linspace(.0,1.,h)[None,:]
    s=8.977*c+.064*np.sin(8.*c+4.*w)
    def seal(x,a,t):
        p=cover(x,a,t,crease)
        return grid(p,6,uvGrid(x,a*FILM))
    ir=.027*np.cos(s*4.19+.961)+.021*np.cos(s*8.71)*np.sin(4.*s)
    top=.386-.041*s+.149*np.cos(s*.593+.6)+.14*sc((s-2.93)*.517)+ir*.49
    base=-.571-.036*s+.113*np.sin(s*.473)+.141*np.sin(s*.791+.314)-.391*sc((s-.14)*.683)+ir*.26
    # Tuck the second tape a few tenths under the first.
    for j,(f,g) in enumerate(((top,pi+.122),(base,-pi-.132))):
        a=f+(g-f)*w
        edge=.013+.039*np.exp(-137.*w)+.021*np.exp(-33.*w)
        offset=.027+.0063*np.cos(6.*s-2.1*w)+edge+.026*j
        offset+=.097*ridge(c,.281,.093)*np.sin(w*pi)
        nodes.append(seal(s,a,offset))
        seam=cover(s[:,0],a[:,0],offset[:,0],crease)
        nodes.append(strand(seam,.031,6,6,Y))
    # Broad anchoring turns on the sheath. Thumb-pressed corners and
    # a second thickness along one side are modelled even in the wide.
    for i in (-1,1):
        theta=np.linspace(-2.61,4.14,l)[:,None]
        x=i*(5.76+.367*np.sin(theta+.278)+.077*np.sin(3.66*theta)+3.614*w)+.076*theta
        t=.149+.013*np.cos(theta*7.72+w*3.84)+.116*sc((theta-3.471)*2.16)
        t+=.081*ridge(w,.037,.038)
        t+=.083*ridge(theta-4.31*w,-1.61+i*.41,.227)
        nodes.append(seal(x,theta,t))
        rim=cover(x[:,0],theta[:,0],t[:,0]-.036,crease)
        nodes.append(strand(rim,.079,6,8,X))
    return stack(nodes)
def bead(c,radii,k,rot=None,detail=1,wet=.0):
    if rot is None:rot=np.eye(3)
    a,b=np.meshgrid(np.linspace(-1.562,1.562,17*detail),np.linspace(.0,TAU,23*detail),indexing='ij')
    radial=np.stack([np.cos(a)*np.cos(b),np.sin(a),np.cos(a)*np.sin(b)],2)
    depth=1.+wet*(.349*np.sin(a*5.931)+.971*np.cos(a*2.331+b*3.)+.299*np.sin(13.*b+6.*a))
    p=radial*radii*depth[:,:,None]
    d=unit(radial/radii)
    n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    outward=np.sign((n*d).sum(2,keepdims=True))
    return grid(p@rot.T+c,k,uvGrid(a,b),unit(.35*d+.65*n*outward)@rot.T)

def ravel(s,method=1):
    # The return wire dips under the wraps, beside the matte cable.
    y=1.-sc((np.abs(s)-7.23)/8.221)
    a=-1.034+.731*y+.243*np.sin(.117*s)
    r=1.674*y+(1.-y)*(2.18+.31*np.cos(.117*s))
    return co(s,a,r)
def lacing(detail=True,lost=False,crease=True):
    pieces=[]
    # Impregnated white braid. Three consecutive clove turns. They touch
    # at a single locking point, where the tack wicks between the fibres.
    for j in [-1.,.0,1.]:
        a=np.linspace(-pi,pi,183 if detail else 75)+STARTANGLE
        turn=a-STARTANGLE
        x=NOD+.813*j*np.sin(turn)+j*.674*(1.-np.cos(turn))
        if lost:x-=16.7
        tie=.193+.175*(j+1.)*ridge(turn,.0,.436)
        tie+=.144*sc((x-5.196)*2.357)
        p=cover(x,a,tie,crease)
        pieces.append(strand(p,.171,5,11 if detail else 6,X,offset=.13))
        if detail:
            z=unit(cover(x,a,tie+.041,crease)-p)
            v=unit(np.gradient(p,axis=0))
            u=unit(np.cross(z,v))
            for i in range(6):
                phase=a*18.17+i*(TAU/6.)+.317*np.sin(13.*a)+.261*i
                path=p+.158*(z*np.sin(phase)[:,None]+u*np.cos(phase)[:,None])
                pieces.append(strand(path,.0197,5,4,X,offset=7.71))
            # A single tapered free end at the leading knot.
            if j==1.:
                k=np.linspace(.0,1.,57)
                # Take the short tie under the anchoring turn and into
                # the adhesive. It passes behind both film interfaces.
                tuck=sc((k-.593)/.407)
                point=cover(NOD+.983*k+.221*tuck,STARTANGLE-.221*np.sin(pi*k)-.153*k,.471+.039*k-.791*tuck,crease)
                pieces.append(strand(point,.119*(1.-.641*k),5,7,Z))
    c=cover(NOD,STARTANGLE,.618,crease)
    _,sa,sy,sz=holder(arr(NOD))
    ey=sy*cos(STARTANGLE)-sz*sin(STARTANGLE)
    ez=unit(np.cross(sa,ey))
    m=np.stack([sa,ey,ez],1)
    d=c+.031*ey+.0091*ez
    if lost:d-=16.7*X
    pieces.append(bead(d,[.556,.461,.287],8,m,2 if detail else 1,.069))
    pieces.append(bead(d+.226*sa-.258*ey-.091*ez,[.366,.277,.169],8,m,1,.057))
    if detail:
        for i in range(8):
            a=1.174*i
            radius=.027+.0111*sin(5.86*i)
            p=d+.314*cos(a)*sa+.226*sin(a)*ey+.211*ez
            pieces.append(bead(p,[radius,radius*.96,radius*.811],8,m,1,.119))
    return stack(pieces)
def trunk(detail):
    # A continuous graphite sleeve and its blue return. Both disappear
    # between the folded ends. Fair the cable into the underside sockets.
    x=np.linspace(-38.,57.,317 if detail else 125)
    pieces=[strand(slope(x),2.273,4,23,Y,offset=-91.),strand(ravel(x),.831,7,17,Y)]
    for j in (-1.,1.):
        p0=slope(arr(x[-1] if j>0 else x[0]))
        p1=ravel(arr(x[-1] if j>0 else x[0]))
        # End at the gland, below the panel, or under the hub.
        end=arr([118.,482.7,27.]) if j>0 else arr([3.7,470.4,13.17])
        end-=PACK
        d=Z if j<0 else -Y
        t=np.linspace(.0,1.,61)[:,None]
        u=1.-t
        for start,r,k in ((p0,2.273,4),(p1,.831,7)):
            tip=end if k==4 else end+1.931*X+1.791*Y
            curve=start*u**3+3.*(start+X*(6.35*j)+.746*Y)*t*u**2+3.*(tip+9.37*d)*t*t*u+tip*t**3
            pieces.append(strand(curve,r,k,11,Y if j<0 else Z,offset=-91.))
        pieces.append(lathe(end,d,[[-1.27,2.41],[.26,4.071],[1.074,4.071],[1.86,3.872],[2.97,2.98],[4.361,2.83]],3,16))
        for x0 in (j*14.73,j*15.31,j*15.91,j*26.32,j*26.91):
            a=np.linspace(.0,TAU,53)
            p=co(x0+.18*np.sin(a),a,2.434+.616*ridge(a,5.34,.817))
            pieces.append(strand(p,.272,5,5,X))
    return stack(pieces)
@lru_cache(4)
def packet(detail=True,loss=False,crease=True):
    solid=stack([trunk(detail),square(detail),tapes(crease,detail),lacing(detail,loss,crease)])
    return solid,skin(crease)
