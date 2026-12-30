"""The flying machine. Original rig in metres, with independent port
member, forward planes, airscrews and tie. X to starboard. Travel -Z."""
from turningkit import *
SIZE=12.
ORIGIN=arr([-2.753,.161,-27.38])
AX=arr([-5.517,-3.976,-2.371,-.804,.796,2.508,4.184,5.831])
LFT=-5.992;RGT=6.301;CUTS=42
CHORD=1.9812;STEP=(RGT-LFT)/CUTS
GAP=1.827
LOW=.4861
FRONT=-1.013
# Front and aft spar lines in the straight part of the wing.
STN=[.047,.681]
PROPS=[arr([-1.716,1.421,1.437]),arr([1.731,1.421,1.476])]
KING=arr([.467,.896,.633])
BOW=arr([0.,1.149,-3.506])
SKID=.814
def pt(p):return (arr(p)-ORIGIN)/SIZE
def bskin(x,s,deck,sign,inside=False):
    x,s=np.broadcast_arrays(x,s)
    t=np.maximum((LFT+.467-x)/.467,(x-RGT+.467)/.467)
    e=np.maximum(0.,t)
    # A short turn at the nose, the long one at the trailing corner.
    toe=.136*(1.-np.sqrt(np.maximum(.0,1.-e*e)))
    heel=.431*e**2.24
    z=FRONT+toe+(CHORD-toe-heel)*s
    f=4.*s*(1.-s)*(1.+(.5-s)*.897)
    y=LOW+deck*GAP+.151*f-.023*s-.121*(x/6.26)**2
    thick=.014+.0093*np.sin(pi*s)+.0073*np.exp(-np.square((s-.11)/.176))
    thick*=1.-.761*s**3
    if not inside:
        delta=np.sin(pi*(x-LFT)/STEP)**2
        wave=np.sin(47.43*x+5.365*s)*np.sin(41.23*x-6.139*s)
        y-=np.sin(pi*s)*(delta*.0121+.00094*wave)
        y+=.0036*np.cos((x-LFT)*TAU/STEP*3.+2.43*s)*s**8
    return np.stack([x,y+thick*sign,z],-1)
def cloth(x,s):
    a,b=np.broadcast_arrays(x,s)
    return np.stack([(b-.5)*20.,a*10.],-1)
def batten(a,b,r=.009,mat=2,k=6,edge=0.):
    return pin(a,b,r,mat,k,edge)
def cords(cs,m=4,sides=5):
    # Array of two-ended wires. Cylinder basis stable at all angles.
    p=np.array([z[0] for z in cs]);q=np.array([z[1] for z in cs])
    radii=np.array([z[2] for z in cs])
    forward=unit(q-p)
    e=np.eye(3)[np.argmin(abs(forward),1)]
    a=unit(np.cross(e,forward));b=np.cross(forward,a)
    u=np.linspace(0.,TAU,sides+1)[None,:,None]
    n=a[:,None]*np.cos(u)+b[:,None]*np.sin(u)
    line=np.stack([p,q],1)
    xyz=line[:,:,None]+n[:,None]*radii[:,None,None,None]
    uv=np.zeros((*xyz.shape[:3],2))
    uv[:,1,:,0]=np.linalg.norm(forward*0.+q-p,axis=1)[:,None]
    uv[...,1]=u[None,:,:,0]*radii[:,None,None]
    return batch(xyz,n[:,None],uv,m)
def plane(j):
    parts=[]
    x=np.linspace(LFT,RGT,CUTS*3+1)
    x=np.unique(np.r_[x,LFT+.021,LFT+.006,RGT-.021,RGT-.006])
    t=.5-.5*np.cos(np.linspace(.0,pi,17))
    xg,sg=np.meshgrid(x,t,indexing='ij')
    a=bskin(xg,sg,j,1.)
    b=bskin(xg,sg,j,-1.)
    uv=cloth(xg,sg)
    parts.extend([grid(a,1,uv),grid(b,1,uv)])
    for side in [0,-1]:
        z=arr([.0,.0,-.013 if not side else .003])
        path=.5*(a[:,side]+b[:,side])
        n=np.stack([a[:,side],path+z,b[:,side]],1)
        parts.append(grid(n,2 if not side else 10))
        parts.append(grid(np.stack([a[side,:],b[side,:]],1),10))
        tip=.5*(a[side,:]+b[side,:])
        parts.append(strand(tip,.0147,2,8,X))
        if not side:
            parts.append(strand(tip+Y*.0107+.004*X,.0042,10,5,X))
            parts.append(strand(path+z,.0086,2,6,Y))
    # Light catches the raised tape over the outer ribs.
    for ix in range(8 if not j else 4):
        u=LFT+STEP*ix
        for face in (-1.,1.):
            r=bskin(u,t,j,face)
            if ix==0 and j==0 and face>0.:continue
            w=.0127 if ix else .01538
            seg=np.stack([r-w*X,r+face*.0048*Y,r+w*X],1)
            parts.append(grid(seg,10))
    return stack(parts)
def root(x,j,z):
    return bskin(x,STN[z],j,1. if j==0 else -1.)
def sockets(x,j,k,more):
    c=root(x,j,k)
    d=Y*(1. if not j else -1.)
    outer=.0237 if not k else .0211
    bits=[lathe(c,d,[[-.023,outer*1.4],[.008,outer*1.4],[.013,outer*1.12],[.063,outer*1.07]],3,9)]
    if more:
        bits.append(ring(c+d*.052,d,outer*1.07,.0034,5,11,5))
        bits.append(screw(c+.026*d-.025*X,.0102,-X,5,.328,False))
        bits.append(pin(c+.04*d-.042*Z,c+.04*d+.041*Z,.0065,3,6))
        for n in range(3):
            bits.append(ring(c+d*(.094+n*.008),d,.0237,.00382,10,10,4))
    return bits
def ladder():
    parts=[];wires=[];other=[]
    for i,x in enumerate(AX):
        for k in range(2):
            a=root(x,0,k);b=root(x,1,k)
            # Split oval, straight grained and copper ferruled.
            length=b[1]-a[1]
            w=.023 if not k else .021
            d=np.linspace(.0,TAU,13 if i<2 else 9)[:-1]
            u=arr([.008,.126,.624,.925,.997])
            f=arr([.89,1.015,1.,.949,.81])
            side=w*(np.sin(d[:,None])*X+1.283*np.cos(d[:,None])*Z)
            outline=a+(b-a)*u[:,None]
            parts.append(wrap(outline[:,None]+side[None]*f[:,None,None],2))
            for j in range(2):parts.extend(sockets(x,j,k,i==0))
            if i<len(AX)-1:
                for j in range(2):
                    p=root(x,j,k)+(.065-.130*j)*Y
                    q=root(AX[i+1],1-j,k)-(.065-.130*j)*Y
                    if (i,j,k)!=(0,0,0):wires.append((p,q,.00206))
                    if i in (0,1) or k==0:
                        n=unit(q-p)
                        parts.append(lathe(p,n,[[.031,.0049],[.042,.0071],[.128,.0067],[.166,.0031]],3,6))
                        if i==0:
                            parts.append(ring(p+.049*n,n,.00731,.00143,5,9,4))
        for j in range(2):
            a=root(x,j,0);b=root(x,1-j,1)
            wires.append((a,b,.00176))
            if i in (0,1):
                c=.946*a+.054*b
                parts.append(pin(a,c,.0073,3,7,.0014))
    parts.append(cords(wires))
    return stack(parts)

def elbow(p,q,size):
    d=q-p
    angle=np.linspace(0.,1.,8)
    line=p+d*angle[:,None]+np.sin(angle*pi)[:,None]*Y*.0135
    return strand(line,size,3,6,X)
def motor():
    p=KING.copy()
    parts=[
        box(p+[0.,-.104,-.447],[.415,.317,.758],3,cut=.144),
        box(p+[0.,-.238,-.449],[.513,.159,.874],8),
        box(p+[0.,.019,-.408],[.426,.094,.836],7),
        lathe(p,Z,[[-.385,.086],[-.177,.154],[-.124,.154],[-.092,.044],[.054,.044]],3,15),
        ring(p-.155*Z,Z,.158,.018,2,19,6)
    ]
    # Four water jackets, horizontal heads and inlet hose.
    for i in range(4):
        a=p+X*.196-Y*.0764-Z*(.124+i*.192)
        parts.append(lathe(a,X,[[-.03,.078],[.012,.091],[.081,.091],[.092,.083],[.121,.081],[.124,.064]],3,10))
        for h in [.031,.059,.076,.097]:
            parts.append(ring(a+h*X,X,.083,.006,8,10,4))
        c=a+.137*X+.064*Y
        parts.append(pin(a+.111*X,c,.022,5,8))
        parts.append(elbow(c,p+.151*X+.13*Y-(.102+.189*i)*Z,.013))
    parts.append(pin(p+[.151,.13,-.908],p+[.151,.13,-.044],.027,3,8))
    for x in [SKID,.12]:
        parts.append(tube([x,.592,-.821],[x,.593,.574],.103,.079,2,Y))
    # Thin vertical cooling pipes on the inboard face of a post.
    for i in range(7):
        c=arr([.736,.624,-.894+.041*i])
        parts.append(pin(c,c+Y*1.177,.0146,8,6))
    for y in [.645,1.34,1.825]:
        parts.append(box([.738,y,-.771],[.0526,.053,.306],3))
    parts.append(elbow(p+arr([.151,.13,-.908]),arr([.743,1.799,-.731]),.021))
    parts.append(elbow(p+arr([.073,-.091,-.822]),arr([.735,.649,-.658]),.0174))
    return parts
def chain(a,b,flip):
    axis=Z
    delta=b-a
    run=unit(delta)
    h=unit(np.cross(axis,run))
    d=np.linalg.norm(delta[:2])
    r,s=.036,.108
    bits=[pin(a-.021*Z,a+.021*Z,r*1.09,3,11),pin(b-.027*Z,b+.027*Z,s*.86,8,12),
        ring(b,axis,s,.0124,3,21,5)]
    # The return side crosses in depth and reverses one shaft.
    for direction in (-1.,1.):
        u=direction
        v=-u if flip else u
        p=a+h*(r*u)+.007*u*Z;q=b+h*(s*v)+.007*v*Z
        y=np.linspace(.0,1.,14)
        line=p+(q-p)*y[:,None]
        line+=np.sin(y[:,None]*pi)*(.0145*u*Z-.016*Y)
        bits.append(strand(line,.0104,8,6,Z))
        points=np.linspace(.06,.95,17)
        small=p+(q-p)*points[:,None]+np.sin(points[:,None]*pi)*(.0145*u*Z-.016*Y)
        bits.append(cords([(c-.011*Z,c+.011*Z,.0059) for c in small],5,4))
    return bits
def beams():
    parts=motor();braces=[]
    for i,c in enumerate(PROPS):
        drive=c[0]*X+Y*c[1]+Z*(KING[2]-.056*i)
        rod=AX[2+i*3]
        for j in range(2):
            a=root(rod,j,1)
            parts.append(batten(a,c-.178*Z,.0164,2,8))
            parts.append(batten(root(AX[3+i],j,1),drive,.0176,2,7))
            braces.append((root(AX[3+i],j,1),c-.18*Z,.0023))
            braces.append((a,drive,.0019))
        parts.append(lathe(c,Z,[[-.274,.034],[-.203,.043],[-.143,.043],[-.121,.039],[-.097,.039]],5,12))

    parts+= [cords(braces)]
    return stack(parts)
def screw_prop(hand):
    # Two hand-shaped blades on one shaft. Geometry twists through the
    # chord. Every tap takes the actual angular position in the shutter.
    def blade(s):
        r=np.array([.044,.135,.217,.395,.582,.706,.837,.918,1.02,1.123,1.213,1.268,1.294,1.301])
        y=r/1.301
        theta=hand*(.223+.943*np.exp(-y*2.19))
        chord=np.array([.109,.127,.132,.156,.193,.226,.237,.246,.236,.201,.15,.085,.045,.009])
        h=.021*(1.-.81*y)+.0055
        b=arr([.0,.016,.109,.387,.713,.94,.9999,.914,.665,.37,.083,.012])
        # Tangential chord vector rolled around the radial axis.
        u=s*(np.cos(theta)[:,None]*Y+np.sin(theta)[:,None]*Z)
        n=s*(-np.sin(theta)[:,None]*Y+np.cos(theta)[:,None]*Z)
        ordinate=arr([0.,.524,.884,1.,.61,.274,-.01,-.246,-.437,-.569,-.397,-.215])
        rise=ordinate[None,:]*h[:,None]+.05*chord[:,None]*(4.*b*(1.-b))
        offset=(.434-b[None,:])*chord[:,None]+.132*y[:,None]**2.37
        path=r[:,None]*s*X
        p=path[:,None]+u[:,None]*offset[:,:,None]+n[:,None]*rise[:,:,None]
        return wrap(p,2)
    parts=[blade(1.),blade(-1.),lathe(O,Z,[[-.081,.06],[-.042,.093],[.044,.093],[.069,.071],[.074,.044]],3,15),
        pin(O,Z*.104,.024,5,9)]
    for m in range(6):
        a=arr([.047*cos(m*pi/3),.047*sin(m*pi/3),.067])
        parts.append(pin(a,a+.017*Z,.0087,5,6))
    return stack(parts)
def rudder():
    parts=[];stays=[]
    for s in (-1.,1.):
        c=arr([s*.283,1.244,2.944])
        p=[c+Y*h+Z*d for h,d in [(-.689,-.267),(-.689,.291),(.665,.291),(.665,-.267)]]
        # Paired vertical vanes, scalloped aft tape and horn.
        a,b=np.meshgrid(np.linspace(-1.,1.,10),np.linspace(-1.,1.,9),indexing='ij')
        q=np.stack([.0182*np.sin(a*3.71)*np.cos(b*4.194),a*.668,b*.292],2)+c
        parts.append(grid(q,10,q[:,:,[1,2]]))
        for i in range(4):parts.append(pin(p[i],p[(i+1)%4],.0147,2,6))
        for j in [-1.,1.]:
            y=c+.642*j*Y-.282*Z
            q=root(AX[3+(s>0)],int(j>0),1)
            parts.append(batten(y,q,.017,2,7))
            stays.append((y,root(AX[4-(s>0)],int(j>0),1),.0024))
            stays.append((y,root(AX[3+(s>0)],int(j<0),1),.002))
            if s<0:parts.append(pin(y,y+.564*X,.013,2,6))
    parts.append(cords(stays))
    return stack(parts)

def elevator():
    # Hinge is the local X axis through the centre of the forward box.
    parts=[];stays=[]
    for d in (-1.,1.):
        x,s=np.meshgrid(np.linspace(-1.926,1.926,35),np.linspace(0.,1.,10),indexing='ij')
        turn=np.clip((abs(x)-1.691)/.235,.0,1.)
        z=(s-.5)*(.744-.161*turn*turn)
        h=np.sin(pi*s)
        y=d*.363+h*(.0442-.00681*np.sin(x*9.68)**2)
        q=np.stack([x,y,z],2)
        parts.append(grid(q,1,np.stack([(s-.5)*20.,x*10.],2)))
        for j in [0,-1]:
            parts.append(strand(q[j],.009,10,6,X))
            parts.append(strand(q[:,j],.0121,2,7,Y))
        for row in q[1::3]:
            parts.append(strand(row-.008*Y,.00617,2,5,X))
    for x in [-1.756,-.817,.817,1.756]:
        for z in [-.282,.287]:
            a=arr([x,-.338,z]);b=arr([x,.391,z])
            parts.append(batten(a,b,.0127,2,7))
            stays.append((a,b-Z*(z*2.),.00168))
        parts.append(pin([x,0.,-.282],[x,0.,.287],.0127,2,6))
        if abs(x)<1.:
            parts.append(lathe(X*x,X,[[-.079,.0228],[-.044,.039],[.027,.039],[.031,.032],[.068,.0231]],3,10))
    for y in [-.33,.39]:
        for a,b in [(-1.756,-.817),(-.817,.817),(.817,1.756)]:
            stays.append(([a,y,-.282],[b,y,.287],.00173))
    parts.append(cords(stays))
    return stack(parts)
SPLIT=-1.916
def irregular(z,k=1.):
    # Non-planar saw across the same eight vertices of each broken end.
    return arr([-.030,.012,.068,-.015,-.041,.035,.021,.009])*k+z
EYE=arr([-.871,.052,-1.697])
TANG=arr([-.873,.077,-1.716])
STAY=BOW+arr([-.873,.0,.0])
def seat():
    # Two millimetres of steel turned back over the shoulder. Slot follows
    # the screwdriver, not the long axis of the rail.
    d=-X
    a=EYE-.008*d
    p=[lathe(a,d,[[-.004,.018],[.0002,.0214],[.0013,.0214],[.002,.0196]],3,42),
       lathe(a,d,[[.0016,.0184],[.0022,.0188],[.0039,.0187],[.0043,.017]],5,42),
       lathe(a,d,[[.004,.0139],[.0046,.0146],[.0057,.0145],[.0067,.0128],[.0076,.0094],[.008,.0032]],5,50),
       ring(a+.00397*d,d,.0147,.00048,4,37,5)]
    h=.787
    i=Z*cos(h)-Y*sin(h)
    j=np.cross(d,i)
    def score(offset,width,kind,rise):
        t=np.linspace(-.0129,.0129,17)
        h=rise-.00148*(np.abs(t)/.0129)**2.43
        path=EYE+t[:,None]*i+h[:,None]*d+offset*j
        return strand(path,width,kind,7,j)
    p.extend([score(.0,.00099,8,.00005),score(.00099,.00022,5,.00014)])
    # Bonded end of a stay on a single bent rather than a wire in space.
    p.append(tube(a-.0007*X+.012*Y-.008*Z,TANG-.0031*Y,.012,.0047,3,X))
    p.append(ring(TANG,-X,.0061,.00255,3,26,8))
    return stack(p)
def shake(a,fore):
    """Each side retains the eight measured corners. Continue the
    tear around the lower bevel and the bright, receding cheek."""
    sections=[]
    for j,k in enumerate([7,36,7,28,9,38,8,43]):
        rng=np.random.default_rng(350718+j*3)
        b=a[:,j];c=a[:,(j+1)%8]
        for i in range(k):
            v=i/k
            if i:v+=rng.uniform(-.246,.246)/k
            q=b+(c-b)*v
            if i:
                amp=.446 if k<13 else (.937 if j!=7 else .736)
                z=.0061*sin(v*17.371)+.0097*sin(v*5.124)+rng.uniform(-.0081,.0091)
                if i in (4,16,24,25,31):z-=rng.uniform(.019,.038)
                if i in (3,8,9,14,28,29,34,41):z+=rng.uniform(.008,.024)
                if j==5 and i in (20,21,23,26,27,33):z+=rng.uniform(.007,.021)
                # Leave the load path on E14's actual bevel. A splinter
                # protruding past the sole becomes a new fulcrum.
                corner=0 if fore else -1
                throat=np.clip((q[corner,1]-.008)/.018,0.,1.)
                q[corner,2]+=amp*z*throat*throat*(3.-2.*throat)
            sections.append(q)
    return np.stack(sections,1)
def splinter(end,c,d):
    rng=np.random.default_rng(44442)
    n=len(end)
    paths=[]
    for t in [1.,.883,.583,.32,.126]:
        q=c+(end-c)*t
        noise=rng.uniform(-.0078,.0047,n)
        if t<.999:q[:,2]+=noise-.0051*d[2]*sin(t*4.23)
        paths.append(np.vstack([q,q[0]]))
    parts=[]
    a=np.stack(paths)
    p=np.stack([a[:,:-1],a[:,1:]],2).transpose(1,0,2,3)
    normal=unit(np.cross(p[:,:,1]-p[:,:,0],np.gradient(p.mean(2),axis=1)))
    normal=np.where(normal[:,:,2:]*d[2]<0.,-normal,normal)
    # Score each cross section in one unbroken two-dimensional wood
    # coordinate, even over the little triangles in the centre.
    tc=np.stack([10.+SKID+p[:,:,:,0],p[:,:,:,1]],axis=-1)
    v,f=batch(p,normal[:,:,None,:],tc,11)
    parts.append((v,f))
    v,f=fan(a[-1],c,d,11)
    v[:,6]=10.+SKID+v[:,0];v[:,7]=v[:,1]
    parts.append((v,f))
    return stack(parts)
def spruce(a):
    # A single plank through the break. Coordinates follow fibres on the
    # bevels, with no shift between the two sides of the damaged end.
    v,f=wrap(a,2,caps=False,sign=-1.,facets=True)
    v[:,6]=v[:,2]-SPLIT+20.
    v[:,7]=v[:,1]+.363*(v[:,0]+SKID+.049)
    return v,f
def oldshoe(side,fore):
    # Both halves share the irregular scarf when whole. The split on port
    # separates under load. The other rail has a straight shoulder.
    x=side*SKID
    o=arr([[.041,.0],[.049,.008],[.049,.084],[.042,.093],[-.042,.093],[-.049,.084],[-.049,.008],[-.041,0.]])
    r=irregular(SPLIT,1. if side<0. else .21)
    def rib(z,h=.0,phi=0.,k=1.):
        return np.column_stack([x+o[:,0]*k,h+o[:,1]*cos(phi),z+o[:,1]*sin(phi)])
    if fore:
        q=[rib(r),rib(-2.113,.0),rib(-2.294,.024,.173),rib(-2.536,.092,.379),rib(-2.784,.223,.651),rib(-3.032,.469,.87),rib(-3.214,.698,.98,.774)]
    else:
        q=[rib(1.12,.044),rib(.953,.0),rib(-.156),rib(-1.817),rib(r)]
    a=np.asarray(q)
    wood=shake(a,fore) if side<0. else a
    parts=[spruce(wood) if side<0. else wrap(a,2,caps=False,facets=True)]
    for j in [0,-1]:
        broken=(j==0 and fore) or (j==-1 and not fore)
        m=a[j]
        d=Z if j==0 else -Z
        c=m.mean(0)-d*(.006 if broken else .0)
        if broken and side<0.:parts.append(splinter(wood[j],c,d))
        else:parts.append(fan(np.vstack([m,m[0]]),c,d,2))
    if side<0. and not fore:parts.append(seat())
    if fore:
        if side<0.:
            # The first torn corner of the original shoe really takes
            # weight as the toe rolls over. Its thin arris and its root
            # remain fully modelled among the new torn fibres.
            tip=a[0,1]
            parts.append(pin(tip,tip+.086*Z+.019*Y,.0042,11,4))
        parts.append(tube([x,.703,-3.203],BOW+x*X,.026,.033,2,X))
        for i in range(3):
            p=a[4].mean(0)+(Z-Y)*(.017*i-.02)
            parts.append(pin(p-.058*X,p+.058*X,.006,7,6))
        for i in [1,3,6]:
            k=q[i].mean(0)
            parts.append(pin(k-.06*X,k+.06*X,.0092,3,8))
            if i==1 and side<0.:
                # The plain hex pin on the toe is captive in a thin
                # dished washer. Its worn edge flashes as it rotates away.
                parts.append(lathe(k-X*.049,-X,[[-.0008,.0142],[.0006,.0154],[.0018,.0151],[.00248,.0126]],4,32))
                parts.append(ring(k-X*.0515,-X,.0127,.00057,3,29,6))
                parts.append(lathe(k-X*.0595,-X,[[.0,.00875],[.00082,.00854],[.0014,.00738],[.00171,.00453]],3,8))
    else:
        for z in [-1.42,-.895,.28,.778]:
            c=arr([x,.064,z])
            parts.append(pin(c-.062*X,c+.065*X,.0101,3,8))
        # A single long sole, worn to a round at the back.
        parts.append(tube([x,.006,1.01],[x,.006,-1.822],.077,.0119,7,Y))
    return stack(parts)
def shoe(side,fore,plain=False):
    if side>0.:return oldshoe(side,fore)
    # A close scarf with both arrises relieved at the cut. The old
    # varnished cheek and screwdriver mark stay in their rest coordinates.
    xy=arr([[.041,.0],[.049,.008],[.049,.084],[.042,.093],[-.042,.093],[-.049,.084],[-.049,.008],[-.041,0.]])
    def course(z,h=.0,a=.0,w=1.,k=1.):
        x,y=xy.T
        return np.column_stack([-SKID+w*x,h+.0465*(1.-k)+k*y*cos(a),z+y*sin(a)])
    s=SPLIT+.878*(xy[:,1]-.047)+.081*xy[:,0]
    q=[course(s),course(-2.113),course(-2.294,.024,.173),course(-2.536,.092,.379),course(-2.784,.223,.651),course(-3.032,.469,.87),course(-3.214,.698,.98,.774)]
    if fore:seq=[course(s,w=.979,k=.977),course(s-.00117)]+q[1:]
    else:seq=[course(1.12,.044),course(.953),course(-.156),course(-1.817),course(s+.00086),course(s,w=.979,k=.977)]
    if plain:
        if fore:seq=q
        else:seq=seq[:-2]+[course(s)]
    v,f=spruce(np.array(seq))
    if fore and not plain:v[:,6]+=5.
    out=[(v,f)]
    k=-1 if fore else 0
    out.append(fan(np.vstack([seq[k],seq[k][0]]),seq[k].mean(0),-Z if fore else Z,2))
    if fore:
        out.append(tube([-SKID,.703,-3.203],BOW-X*SKID,.026,.033,2,X))
        for i in range(3):
            p=q[4].mean(0)+(Z-Y)*(.017*i-.02)
            out.append(pin(p-.058*X,p+.058*X,.006,7,8))
        for i in (1,3,6):
            p=q[i].mean(0)
            out.append(pin(p-.057*X,p+.059*X,.0089,3,9,.00079))
            out.append(lathe(p-X*.049,-X,[[-.0008,.0142],[.0006,.0154],[.0018,.0151],[.00248,.0126]],4,32))
            out.append(ring(p-X*.0515,-X,.0127,.00057,3,29,6))
            out.append(lathe(p-X*.0567,-X,[[.0,.00875],[.00082,.00854],[.0014,.00738],[.00171,.00453]],3,8))
        # Two flush, peened cross pins break the light at the splice.
        if not plain:
            for y,z in ((.071,.0007),(.0231,-.0425)):
                a=arr([-.86281,y,SPLIT+z])
                out.append(lathe(a,-X,[[0.,.00541],[.00042,.00518],[.0011,.00448],[.00161,.00281]],3,17))
                out.append(ring(a-.00012*X,X,.00561,.00051,5,22,5))
    else:
        out.append(seat())
        for z in [-1.42,-.895,.28,.778]:
            c=arr([-SKID,.064,z])
            out.append(pin(c-.062*X,c+.065*X,.0101,3,8))
        out.append(tube([-SKID,.006,1.01],[-SKID,.006,-1.822],.077,.0119,7,Y))
    return stack(out)
def apron(plain=False):
    parts=[];stays=[]
    for sign in [-1.,1.]:
        x=SKID*sign
        pivot=BOW+x*X
        front=root(AX[3+(sign>0)],0,0)
        nose=arr([x,.706,-3.219])
        p=arr([x,.062,-1.397])
        post=arr([x,.075,.415])
        a=arr([x,.075,-.901])
        upper=root(AX[3+(sign>0)],1,0)
        for start,end,w in [(a,front,.06),(p,front,.042),(post,root(AX[3+(sign>0)],0,1),.061),
                 (p,pivot,.034),(upper,pivot,.036),(front,pivot,.028)]:
            parts.append(tube(start,end,w,.86*w,2,X,.121))
        parts.append(pin(pivot-.118*X,pivot+.118*X,.0166,3,8))
        for k in [a,p,post]:
            parts.append(box(k,[.116,.072,.096],3,cut=.173))
            parts.append(screw(k-.058*X,.0204,-X,5,.472+.37*k[2],True))
        for r in (0,1):
            stays.append((root(AX[2+3*(sign>0)],r,0),pivot,.0026))
            stays.append((upper if r else front,BOW-x*X,.0019))
        stays.append((p,BOW-x*X,.0022))
        stays.append((upper,post,.0028))
        parts.append(shoe(sign,False,plain))
    for z in [.14,.682,-1.394]:
        parts.append(tube([-SKID,.117,z],[SKID,.117,z],.068,.056,2,Y))
    parts.append(shoe(1.,True))
    parts.append(batten(BOW-X*.814,BOW+X*.814,.0175,3,8))
    parts.append(cords(stays))
    # Inboard timber platform behind the upper canvas, included in the
    # shadow hull. No body, dummy, mark or human-shaped occluder.
    for i in range(6):
        parts.append(box([-.651+.091*i,.645,-.143],[.0867,.037,1.336],2))
    return stack(parts)
def carriage():
    a=[]
    for i in [-1.,1.]:
        centre=arr([.0,-.131,i*.394])
        a.append(lathe(centre,X,[[-.054,.088],[-.052,.061],[-.036,.061],[-.029,.076],[.034,.076],[.041,.06],[.046,.06],[.052,.086]],3,12))
        a.append(pin(centre-.1*X,centre+.1*X,.023,5,8))
        for x in [-.094,.094]:
            a.append(tube(centre+x*X,arr([x,-.038,.13*i]),.054,.084,7,X,.148))
    a.append(box([0.,-.056,.0],[.173,.068,1.047],2))
    for z in [-.146,.418]:
        a.append(box([0.,-.043,z],[1.91,.086,.121],2))
        for s in [-1.,1.]:
            a.append(box([s*.923,-.017,z],[.067,.156,.133],3))
    return stack(a)
def tension(t,left,angle,lost):
    # Front tension line. The far eye moves with the canard. The near
    # winding is fixed on the forward post, six centimetres above its shoe.
    u=np.linspace(.0,1.,25)
    foot=root(AX[0],0,0)+.065*Y
    a=bskin(LFT,.0,0.,-.18)+arr([.008,.045,.008])
    box=root(AX[1],1,0)-Y*.065
    b=BOW+pitch(angle)@arr([-.817,.391,-.282])
    path=(b-a)*u[:,None]+a
    phase=-1.
    late=sat(phase/1.5)*exp(-max(.0,phase)*.029)
    e=max(.0,t-3754.5)
    bend=(.0028+.0042*fade(2694.,2722.,t))*sin(t*1.749)+.0017*cos(t*.812)
    bend=bend*(1.-.73*ease(3754.5,3796.,t))+.026*sin(1.18*e)*exp(-.097*e)
    if phase>0.:
        bend=.118*late*(sin(1.289*phase)+.147*sin(.673*phase))
        bend+=.021*late*sin(1.529*phase)
    if lost:bend=0.
    vibration=bend*np.sin(pi*u)+.23*abs(bend)*np.sin(u*3.*pi+sin(phase))*np.sin(pi*u)
    path+=Y*(vibration-.007*np.sin(pi*u))[:,None]
    path+=Z*(.367*vibration)[:,None]
    path2=box+(foot-box)*u[:,None]
    path2+=Z*(.391*vibration)[:,None]
    length=np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
    p=[strand(path,.00371,4,6,Y),strand(path2,.00237,4,6,Z)]
    return stack(p),path,length,bend

def handwork():
    # Close allowance. The selvedge is turned back over the ash. No two
    # tape crossings have quite the same spacing or depth. The lacing
    # and shallow rivet heads belong to this face of the actual airframe.
    q=[]
    t=np.linspace(.0,1.,31)
    z=np.linspace(.0,1.,38)
    top=bskin(LFT+.022,z,0,1.)
    rail=bskin(LFT+.013,z,0,-.06)
    q.append(strand(top,.00583,10,12,X,offset=20.11))
    q.append(strand(rail-.0178*X,.00431,2,6,X))
    for i in range(29):
        v=.0291*i+.0381+.00319*sin(.733*i)
        pin0=bskin(LFT+.0431,v,0,1.)
        top0=bskin(LFT+.022,v-.00137,0,1.)
        # A slack return over the cord would float in the close view.
        # Press the two feet below the fabric on either side of the welt.
        curve=np.array([pin0-Y*.0062,pin0-Y*.00068-X*.00036,
            pin0-X*.00134+Y*.00084,pin0-X*.00271+Y*.00131,
            top0+X*.00894+Y*.00368,top0+X*.00427+Y*.00569,
            top0+X*.00212+Y*.00639,top0+Y*.00661,
            top0-X*.00317+Y*.00637,top0-X*.00748+Y*.00541,
            top0-X*.01053+Y*.00476,top0-X*.01141+Y*.00291,
            top0-X*.01174-Y*.00676])
        # Two corner cuts retain the pressure at the endpoints.
        for j in range(2 if i in range(4,15) else 1):
            curve=np.vstack([curve[0],np.stack([.74*curve[:-1]+.26*curve[1:],.26*curve[:-1]+.74*curve[1:]],axis=1).reshape(-1,3),curve[-1]])
        core=curve
        v1=unit(np.gradient(core,axis=0))
        v2=unit(np.cross(v1,Z))
        v3=unit(np.cross(v2,v1))
        r0=.000393+.0000463*cos(3.91*i)
        for part in range(2):
            tone=np.linspace(.0,15.48,len(core))+part*pi+i*.3
            spin=v2*np.cos(tone)[:,None]+v3*np.sin(tone)[:,None]
            q.append(strand(core+spin*r0,r0*1.28,10,6,Z,offset=18.16))
    for j in range(1,7):
        x=LFT+STEP*j
        a=bskin(x,.0,.0,-.744)
        c=bskin(x,.0,.0,.81)
        for i in range(3):
            base=X*(.0048*(i-1))
            points=np.vstack([bskin(x,.017,.0,-1.),a-Z*.008,.5*(a+c)-Z*.018,c-.008*Z,bskin(x,.019,.0,1.)])
            points=points+base
            q.append(strand(points,.002386,10,5,X))
        if j<4:
            for i in range(14):
                s=.041+i*.0467
                a=bskin(x,s,.0,1.)
                q.append(pin(a-.0132*X+.0039*Y,a+.0147*X+.0046*Y,.00188,10,6))
    a=bskin(LFT,.0,0.,-.18)+arr([.008,.024,.008])
    q.append(pin(a-.0182*Y,a+.012*Y,.0117,5,10))
    q.append(ring(a+.0147*Y,X,.0147,.00343,3,13,6))
    q.append(screw(a-.0101*X,.0087,-X,3,.821,False))
    foot=root(AX[0],0,0)
    for j in range(3):
        # Bent gussets on the port foot.
        dx=.931*j*pi+.021
        v=X*cos(dx)+Z*sin(dx)
        q.append(tube(foot+.047*Y+v*.022,foot+.004*Y+v*.072,.015,.011,3,Y))
        q.append(screw(foot+v*.066+.007*Y,.00914,Y,5,dx,False))
    return stack(q)
