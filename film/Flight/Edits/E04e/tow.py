"""An eye against a nick. All distances in level field metres.
The running surface, pins, wheel odometry and the holdback use one datum.
The cable is part of the field after release. The fork stays bolted on."""
from december17 import *
from drive import *
START=3148.50
LIFT=3394.50
RUN=12.192
PERIOD=(LIFT-START)/30.
RATE=RUN*2./PERIOD
AXLE=-.131
RUNNER=.076
PULL=arr([-.918,.118,1.163])
EYE0=PULL+Y*CART
STAKE=arr([-.986,.122,3.473])
def on_rail(t):
    dt=max(.0,(t-START)/30.)
    return .5*RATE*dt*dt/PERIOD,RATE*dt/PERIOD
def onward(t):
    if t<=LIFT:return on_rail(t)[0]
    q=t-LIFT
    return RUN+RATE*(q-ramp(q,.0,86.))/30.
def pull(t):
    return ease(3148.5,3152.13,t)
def temper(mesh,center=O):
    # Stamp the bearing in its own coordinates, before any assembly
    # transform. Its polished lines must not slide across the loaded eye.
    v,f=mesh
    p=v[:,:3]-center
    v[:,6]=-113.+p[:,2]+.173*p[:,0]
    v[:,7]=p[:,1]+.719*p[:,0]
    return v,f
def ear():
    # Wing shoe joins to the bracket by a dorsal strap and a folded cheek.
    # The chain is anchored to the motor. This wire alone holds the carriage.
    parts=[]
    for s in (-1.,1.):
        m=arr([-.814+.049*s,.098,1.047])
        parts.append(tube(m-.131*Z,m+.083*Z,.0098,.068,3,Y,.141))
        for z in (-.092,-.026,.033):
            p=m+z*Z-.007*Y
            parts.append(lathe(p,s*X,[[.0,.0109],[.005,.0118],[.0063,.0102],[.0071,.006]],3,21))
            parts.append(lathe(p,s*X,[[.0069,.0079],[.0084,.0094],[.015,.0094],[.0166,.0086]],4,6,phase=.72+z*3.))
            parts.append(pin(p+.0163*s*X,p+.0185*s*X,.0061,3,15,.00058))
    parts.extend([box([-.862,.132,1.089],[.143,.017,.062],3),
                  box([-.861,.077,1.089],[.143,.018,.062],3)])
    for s in (-1.,1.):
        p=PULL+s*X*.0196
        a=p-.083*Z-.014*Y
        parts.append(tube(a,p-Z*.0053,.0227,.0102,3,X,.143,[[.0,.97],[.041,1.],[.697,.928],[.86,.997],[1.,1.161]]))
        parts.append(lathe(p,X,[[-.0069,.013],[-.0058,.0169],[.0038,.0169],[.0051,.0151]],3,57))
        parts.append(ring(p+.0051*s*X,X,.0092,.0017,5,28,6))
        parts.append(ring(p+.0053*s*X,X,.0076,.00083,8,29,5))
    # A split tapered head and its guide on the far side. Lanyard rises
    # to a guide just aft of the wing. Visible through compression.
    for x in (.051,.126):
        c=PULL+x*X
        parts.append(tube(c-.062*Z-.008*Y,c,.023,.015,3,Y))
        parts.append(lathe(c,X,[[-.012,.014],[-.009,.017],[.006,.016],[.009,.011]],3,18))
        parts.append(ring(c+.005*X,X,.016,.0016,5,18,5))
    a=PULL+.18*X-.14*Z
    b=arr([-.592,.491,.607])
    parts.append(tube(a-.11*X,a+.06*X,.014,.019,3,Z))
    parts.append(pin(a-.049*Y,a+.038*Y,.009,3,9))
    parts.append(ring(a+.021*Y,Y,.022,.00314,4,21,6))
    parts.append(strand([a+.021*Y-.021*X,b],.0029,4,7,X))
    for s in (-1.,1.):
        # Recessed dark seat inside the phosphor bronze bush.
        a=PULL+s*X*.0196
        parts.append(ring(a-.0061*X,X,.0093,.00079,8,41,8))
        parts.append(ring(a-.0063*X,X,.0077,.00068,5,51,9))
        parts.append(ring(a-.0059*X,X,.01317,.00029,4,44,7))
    return temper(stack(parts),PULL)
@lru_cache(1)
def latch():
    p=lathe(O,X,[[-.0317,.0041],[-.0309,.0056],[-.0281,.00621],[-.0237,.00661],
        [.067,.00671],[.072,.00851],[.076,.0086],[.078,.0061]],5,63)
    # A crescent of wear where the pin carries the load. Two fine lines
    # cut in the head so we can see the plunger go.
    bits=[p,ring(-X*.0281,X,.0061,.00047,4,30,5),
        ring(-X*.0231,X,.0066,.00056,3,30,5),ring(.014*X,X,.0066,.00043,3,25,5),
        pin(.077*X,.116*X,.00546,3,11),ring(.12*X,Z,.0082,.0029,3,24,6)]
    bits.append(pin(-.0318*X-.0026*Y-.00076*Z,-.0318*X+.0026*Y+.00076*Z,.00051,8,6))
    bits.append(ring(-.03137*X,X,.00484,.000263,4,35,6))
    bits.append(ring(-.03151*X,X,.00337,.000136,5,29,6))
    return fixed(temper(stack(bits)),SIZE)
def lever(t):
    p=PULL+.0571*X*pull(t)
    n=PULL+.18*X-.14*Z+Y*.021
    l=ring(n,Y,.021,.0027,3,22,6)
    cord=strand([p+.128*X,n-.021*X],.0029,4,7,X)
    return [(latch(),None,p/SIZE),(fixed(stack([l,cord]),SIZE),None,O)]
def peg():
    bits=[lathe(STAKE,Y,[[-.192,.032],[-.101,.029],[.021,.029],[.048,.034],[.054,.031]],3,17),
        ring(STAKE+.024*Y,Y,.029,.0031,3,22,6),
        ring(STAKE-.032*Z,X,.017,.0053,3,21,6)]
    for j in range(3):
        bits.append(ring(STAKE-Y*(.01+j*.006),Y,.031,.0036,4,22,5))
    return stack(bits)
@lru_cache(1)
def keeper():
    # The loaded cable carries a swaged eye with a bound thimble.
    bits=[ring(O,X,.0183,.00357,3,77,12),
        ring(O,X,.0225,.00304,4,79,12),
        ring(O-.00231*X,X,.0192,.0013,5,71,8)]
    for i in (-1.,1.):
        p=arr([[.0,.0211*i,.006],[0.,.0188*i,.016],[0.,.012*i,.024],[0.,.006*i,.036],[0.,.0021*i,.054]])
        bits.append(strand(p,.00311,4,8,X))
    bits.append(lathe(O,Z,[[.033,.0079],[.036,.0094],[.051,.0085],[.052,.0081],[.067,.0078],[.071,.0054]],3,23))
    for l in (.036,.068):
        bits.append(ring(Z*l,Z,.00872 if l<.042 else .00673,.00119,5,27,6))
    k=np.linspace(0.,1.,379)
    q=.00871*np.cos(k*TAU*8.)[:,None]*X+.00871*np.sin(k*TAU*8.)[:,None]*Y+(.039+k[:,None]*.021)*Z
    bits.append(strand(q,.00113,5,5,Z))
    q=np.linspace(0.,1.,37)
    bits.append(strand(.059*Z+.0085*X+(.0038*X+.0032*Y+.0042*Z)*q[:,None]+.00221*np.sin(6.92*q)[:,None]*Y,.00081,5,5,Z))
    # A tucked cut end, short channels in the binding and nick on the eye.
    bits.append(strand([[.0,.0081,.052],[-.0071,.0081,.053],[-.0088,.0037,.056],[-.0091,.0014,.063]],.000734,4,7,X))
    bits.append(ring(.032*Z,Z,.00827,.00117,5,31,6))
    for a in [.0253,.0271,.0293]:
        bits.append(ring(a*Z,Z,.00941,.000411,4,23,6))
    for a in [-.77,1.12,3.141]:
        v=arr([0.,cos(a),sin(a)])
        bits.append(pin(.0202*v-.00287*X,.02383*v-.00291*X,.000361,8,7))
    return fixed(temper(stack(bits)),SIZE)
def eye_of_wire(t,held=False):
    tt=3147. if held else t
    e=max(0.,(tt-3151.61)/30.)
    u=fade(3151.,3154.47,tt)
    # The eye pulls out of the clevis, then leaves a short heel print.
    end=sqrt(2.*(EYE0[1]-.0239)/9.81)
    drop=.5*9.81*min(end,e)**2
    bounce=max(.0,e-end)
    h=EYE0[1]-drop+max(.0,(.474-4.905*bounce)*bounce)
    p=arr([EYE0[0]-.014*fade(3153.,3166.,tt),h,EYE0[2]+.00786+.0379*u+.032*fade(3152.,3162.,tt)])
    slide=fade(3150.6,3156.,tt)
    angle=.147-.461*slide+.24*fade(3157.,3161.,tt)+.076*exp(-9.*e)*sin(22.*e)-.086*exp(-27.*bounce)*sin(52.*bounce)
    return p,pitch(angle)
def twists(line,k,right,up):
    # Same five windings, same per-vertex tangent, one array operation.
    az=TAU*(k[None,:]/.046+np.arange(5)[:,None]*.2)
    u=line[None]+.00273*(np.cos(az)[:,:,None]*right[None]+np.sin(az)[:,:,None]*up[None])
    w=unit(np.gradient(u,axis=1))
    x=unit(np.cross(w,X));y=np.cross(w,x)
    phi=np.linspace(.0,TAU,8)
    n=x[:,:,None]*np.cos(phi)[None,None,:,None]+y[:,:,None]*np.sin(phi)[None,None,:,None]
    ran=np.zeros((5,len(k)))
    ran[:,1:]=np.linalg.norm(np.diff(u,axis=1),axis=2).cumsum(axis=1)
    uv=np.stack(np.broadcast_arrays(ran[:,:,None]-76.,phi[None,None,:]),3)
    return batch(u[:,:,None]+.00147*n,n,uv,4)
@lru_cache(1)
def fixed_keeper():
    p,a=eye_of_wire(2871.)
    return group([(keeper(),a,pt(p))])
@lru_cache(1)
def fixed_lever():return lever(2871.)
def cable(t,held=False,detail=True):
    p,R=eye_of_wire(t,held)
    a=p+R@(.07*Z);b=STAKE-.035*Z
    u=np.r_[np.linspace(.0,.125,157),np.linspace(.125,1.,365)[1:]] if detail else np.linspace(.0,1.,36)
    x=u[:,None]
    t0=t if not held else 3147.
    t=t0
    on=1.-ease(3148.5,3155.,t0)
    release=fade(3151.,3162.,t0)
    length=np.linalg.norm(b-a)
    lift=np.sin(pi*u)
    hum=sin(1.278*t+.41*sin(t*.214))
    chime=.00173*hum+.00076*sin(.674*t+.781)
    z=.001846*np.sin(4.*pi*u-.057*t)*sin(1.67*t)
    vertical=on*(chime+z-.00264)
    flight=fadev(3150.,3169.,t0-4.*u)
    idle=np.maximum(.0,(t0-3153.)/30.)
    vertical+=.0361*(1.-on)*exp(-4.17*idle)*np.sin(18.*u-49.*idle)
    # The sag runs from the moving end to the stake.
    floor=.0057+.0011*np.sin(19.*u)
    y=np.maximum(floor,a[1]*(1.-u)+b[1]*u+lift*vertical-flight*lift*.139)
    xz=a+(b-a)*x+X*(lift*(.00117*on*np.cos(8.41*u-1.26*t)+.113*release*np.sin(5.81*u+.831)))[:,None]
    line=xz.copy();line[:,1]=y
    if t>3151.:
        # The transverse arc receives length lost as the end falls.
        # The ring clears the pin before the cable opens laterally.
        lock=EYE0+.00786*Z+pitch(.147)@(.07*Z)
        free_length=np.linalg.norm(b-lock)
        ringdown=sin(22.1*idle)*exp(-5.71*idle)
        basis=lift*np.sin(11.78*u+.317*ringdown+.967)
        a0,b0=.0,.311
        dl=np.diff(line,axis=0)
        dx=dl[:,0].copy();dy2=dl[:,1]**2+dl[:,2]**2
        dy=np.diff(basis)
        for j in range(13):
            amp=(a0+b0)*.5
            if np.sqrt((dx+amp*dy)**2+dy2).sum()>free_length:b0=amp
            else:a0=amp
        line[:,0]+=a0*basis
    tangent=unit(np.gradient(line,axis=0))
    right=unit(np.cross(Y,tangent));up=unit(np.cross(tangent,right))
    # Five outer strands and a core only along the part we photograph.
    bits=[strand(line,.00311 if detail else .00411,4,8,X,offset=-76.)]
    if detail:
        k=np.r_[.0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        bits.append(twists(line,k,right,up))
    points=stack(bits)
    g=fixed_keeper() if t<=3150.6 else group([(keeper(),R,pt(p))])
    return stack([scaleAll(points,SIZE,ORIGIN),g]),line[np.searchsorted(u,[.0,.25,.5,.75,1.])],p,float(np.linalg.norm(np.diff(line,axis=0),axis=1).sum())

def hub():
    # A bicycle hub used as a wheel. The body rolls on the strip while
    # two flanges bear against its sides. Bore, ring of empty spoke holes,
    # dust cap and a narrow yellow witness on the hub shell.
    sleeve=lathe(O,X,[[-.057,.077],[-.054,.086],[-.051,.087],[-.041,.087],[-.039,.085],
        [-.0387,.076],[-.034,.076],[.034,.076],[.0387,.076],[.039,.085],[.041,.087],[.051,.087],[.055,.086],[.057,.077]],3,44)
    q=sleeve[0];q[:,6]=q[:,0]-34.;q[:,7]=q[:,1]+.837*q[:,2]
    bits=[sleeve]
    for s in (-1.,1.):
        bits.append(lathe(O,s*X,[[.054,.041],[.058,.049],[.063,.052],[.067,.048],[.07,.036]],4,24))
        bits.append(ring(.058*s*X,s*X,.077,.00149,5,36,5))
        bits.append(ring(.063*s*X,s*X,.044,.00221,3,36,5))
        for j in range(18):
            a=TAU*j/18.
            m=.057*s*X+.0661*(Y*cos(a)+Z*sin(a))
            bits.append(pin(m,m+s*X*.0012,.00487,8,8))
            if j in (1,2):bits.append(ring(m+.001*s*X,X,.0052,.00057,5,9,4))
            if j%4==0:
                d=Y*cos(a)+Z*sin(a)
                bits.append(pin(m+s*X*.00064+d*.00637,m+s*X*.00111+d*.01631,.00091,3,6))
                bits.append(pin(m+s*X*.00061+d*.00694+.00084*Z,m+s*X*.00088+d*.01161+.0008*Z,.000579,5,5))
        bits.append(ring(.05634*s*X,X,.0841,.00086,3,53,5))
        bits.append(ring(.05726*s*X,X,.0593,.00087,4,52,5))
    return stack(bits)
def sled():
    a=[]
    for i in [-1.,1.]:
        centre=arr([.0,AXLE,i*.394])
        a.append(pin(centre-.127*X,centre+.127*X,.0133,3,12))
        for side in (-1.,1.):
            x=side*.096
            c=centre+x*X;d=side*X
            a.append(tube(c,arr([x,-.05,i*.246]),.041,.043,3,X,.174))
            a.append(tube(c,arr([x,-.05,i*.502]),.043,.045,3,X,.131))
            a.append(lathe(c,d,[[-.02,.026],[-.014,.031],[.006,.031],[.018,.026]],3,22))
            a.append(lathe(c,d,[[.017,.023],[.018,.025],[.027,.025],[.029,.022]],5,6))
            a.append(pin(c+.027*d,c+.033*d,.0121,4,16,.00131))
    a.append(box([0.,-.056,.0],[.173,.068,1.047],2))
    for z in [-.146,.418]:
        a.append(box([0.,-.043,z],[1.91,.086,.121],2))
        for s in [-1.,1.]:
            k=arr([s*.923,-.017,z])
            a.append(box(k,[.067,.156,.133],3,cut=.112))
            a.append(screw(k+.0341*s*X,.01671,X*s,5,.42+z,True))
            a.append(box([s*.787,-.089,z],[.271,.011,.123],3))
            for d in (-1,1):
                p=arr([s*.731,-.043,z+d*.061])
                a.append(pin(p,p+.0047*Z*d,.0149,3,9))
                a.append(pin(p+.0043*d*Z,p+.0081*d*Z,.0097,5,6))
        for s in (-1.,1.):
            a.append(tube(arr([.0,-.046,z]),arr([.331*s,-.081,z-.144]),.043,.029,7,Y))
    # The bearing guides sit down on their journals. A washer with a
    # slotted cap, black behind brass, keeps direction readable.
    for z in (-.394,.394):
        c=Y*AXLE+z*Z
        a.append(ring(c-X*.115,X,.0236,.00183,8,23,6))
        a.append(ring(c-X*.126,X,.0126,.00152,5,29,6))
        a.append(pin(c-X*.12921+Y*.0091+Z*.004,c-X*.12921-Y*.0091-Z*.004,.0018,8,6))
    return stack(a)
@lru_cache(1)
def wheels():return fixed(sled(),SIZE),fixed(hub(),SIZE)
def truckset(when):
    s=onward(when);where=Y*CART-Z*s
    truck,rims=wheels()
    # Forward is -Z. The point on the bottom of each hub moves aft
    # against the carriage, at the current forward speed.
    axle=pitch(-s/RUNNER)
    moving=[(rims,axle,pt(where+AXLE*Y+i*.394*Z)) for i in (-1.,1.)]
    return [(truck,None,pt(where))]+moving
@lru_cache(1)
def cradle():return fixed(stack([beams(),bracket(),ear()]),SIZE)
@lru_cache(1)
def front():return fixed(elevator(),SIZE)
def rig(t,m,where,angle,plain=False,stationary=False):
    entries,pins=drive_now(t,False)
    wire,path,length,amp=tension(t,0,angle,plain)
    entries.extend([(front(),pitch(angle),BOW/SIZE),(fixed(wire,SIZE),None,O),(fixed(shroud(t),SIZE),None,O)])
    if not stationary:entries.extend([(support_set(False),None,O),(cradle(),None,O)])
    entries+=fixed_lever() if t<=3148.5 else lever(t)
    target=pt(where)
    craft=[(g,m if r is None else m@r,target+m@c) for g,r,c in entries]
    return craft,path,amp
def keep():
    return group([(support_set(False),None,pt(Y*CART)),(cradle(),None,pt(Y*CART))]+truckset(2800.))
