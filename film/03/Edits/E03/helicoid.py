"""A flax screw after our penwork.corkscrew. The mast stays vertical and the
rim runs clockwise as seen from above, in the X,Z chart. Millimetres."""
from windlass import *
from rocker import SUN
Q=1.972*TAU
START=.43
NREED=36
def radius(u):
    return 35.6*(1.-.914*u)**.917
def root(u):return 1.495-.564*u
def height(u):return 19.58+35.25*u
def phi(u):return START+Q*u
def width(u):return radius(u)-root(u)
def radial(u):
    a=phi(u)
    return np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],-1)
def crossgrain(u):
    a=phi(u)
    return np.stack([-np.sin(a),np.zeros_like(a),np.cos(a)],-1)
def up(u,e):
    return unit(np.asarray(Q*(radius(u)-e))[...,None]*Y-35.25*crossgrain(u))
def vlen(p):return np.linalg.norm(p,axis=-1)
def g(x):return np.exp(-x*x)
U=np.linspace(0.,1.,8193)
CURVE=radial(U)*radius(U)[:,None]+height(U)[:,None]*Y
L=np.r_[0.,vlen(np.diff(CURVE,axis=0)).cumsum()]
LENGTH=L[-1]
def station_mm(u):return np.interp(u,U,L)
def at_mm(s):return np.interp(s,L,U)
# The long seam has an odd bite at the first reed joint. Leave room for
# the wrap at the start and baste to a tighter pitch as the rim narrows.
STEPS=117
TIES=np.linspace(1.41,LENGTH-.991,STEPS)
TIES+=.081*np.sin(TIES*.751)+.047*np.cos(TIES*.418)
ODD=5
ODDS=TIES[ODD]
def eyelet(u):
    return np.minimum(1.29,.463*width(u))
def fold(u):
    return .124+.064*(1.-u)
def tuck(u):
    return .77*eyelet(u)+.33*fold(u)
def stations(u):
    k=np.interp(station_mm(u),TIES,np.arange(STEPS))
    return k
def pillow(u,e):
    # Height of the membrane measured off the rib tips. Cloth gathers at the
    # actual needle stations. The position of each hole also draws on the roll.
    u,e=np.broadcast_arrays(u,e)
    s=station_mm(u)
    f=e/width(u)
    a=NREED*u
    c=a-np.floor(a)
    shank=(1.-f)
    arch=.54*np.sin(pi*f)*(1.-u*.807)
    billow=np.sin(pi*c)**1.45
    seat=.058+.284*shank*(1.-.77*u)
    loose=.064*np.sin(7.681*u+.75)+.09*np.sin(47.*u+.17)+.042*np.cos(89.*u)
    recess=-(seat+loose*shank)*billow*(np.sin(pi*f)+.68)*(1.-.71*u)
    # Broad folds have different directions on either side of a rib.
    ripple=(.084*np.sin(4.11*c+f*7.32+.25*np.sin(11.*a))+
           .045*np.cos(12.64*c-f*13.+.61*a)+.016*np.sin(19.3*c-23.*f))
    ridge=ripple*np.sin(pi*c)*np.sin(pi*f)*(1.-u*.57)
    seam=stations(u)
    cent=eyelet(u)+.082*np.sin(.973*s)+.063*np.sin(2.97*s)
    kink=seam-.112+.073*e+.018*np.sin(e*5.+.75*s)
    spot=g(np.sin(pi*kink)/.41)
    pull=-.079*g((e-cent)/.47)*spot
    pull+=.047*g((e-cent-.31)/.44)*np.cos(TAU*kink+2.1)
    pull+=.037*np.sin(TAU*(kink+.087*e))*np.exp(-e*.489)*(1.-u*.38)
    # A single overdrawn stitch. Two creases leaving its eye in different
    # directions, a low ridge between them, both fading into the next bay.
    w=e-1.171; tc=s-ODDS-.153
    length=g((w-1.17)/2.77)
    small=-.169*g((tc+.231*w)/.251)*length-.126*g((tc-.463*w)/.179)*length
    small+=.184*g((tc-.121*w-.113)/.451)*length
    puck=.088*np.cos(2.94*e-.718*s)*g((s-.3)/2.77)*np.exp(-e*.052)
    return arch+recess+ridge+pull+small+puck
def skin(u,e):
    u,e=np.broadcast_arrays(u,e)
    a=up(u,e)
    r=radius(u)-e
    return r[...,None]*radial(u)+height(u)[...,None]*Y+pillow(u,e)[...,None]*a
def trace(p):return np.r_[0.,vlen(np.diff(p,axis=0)).cumsum()]
def seamuv(u,e):
    # First chart follows the measured arc. The second is transverse to the
    # hem. Adjacent turns never share the same lengths or fibres.
    return np.stack((1024.+station_mm(u),e),-1)
def fabric():
    # More resolution where the needle turns the fabric than in the bay.
    count=NREED*32
    a=np.linspace(0.,1.,count+1)
    b=np.r_[np.linspace(0.,1.79,17),np.linspace(2.15,3.5,6),np.linspace(4.1,34.1,40)]
    u,d=np.meshgrid(a,b)
    m=np.minimum(1.79,.626*width(u))
    e=np.where(d<1.79,d*m/1.79,m+(d-1.79)/(34.1-1.79)*(width(u)-m))
    sheet=skin(u,e)
    tex=seamuv(u,e)
    n=unit(np.cross(np.gradient(sheet,axis=0),np.gradient(sheet,axis=1)))
    top=grid_surface(sheet,15,tex,n)
    # The far side of the edge rolls through half a circle around the
    # buried strand. The return is sewn back under the upper cloth.
    u,st=np.meshgrid(a,np.r_[np.linspace(0.,1.,11),np.linspace(1.077,2.,10)])
    end=np.clip(st-1.,0.,1.)*np.minimum(1.648,width(u)*.614)
    q=pi*np.minimum(1.,st)
    face=skin(u,end);N=up(u,end);t=fold(u)
    hoop=face+(t*np.sin(q))[...,None]*radial(u)-(t*(1.-np.cos(q)))[...,None]*N
    uv=seamuv(u,end+t*q)
    under=unit(np.cross(np.gradient(hoop,axis=1),np.gradient(hoop,axis=0)))
    back=grid_surface(hoop,16,uv,under)
    return join([top,back]),sheet,hoop
def hem():
    # A buried running cord, then an oblique tie through both plies.
    a=np.linspace(0.,1.,1441)
    r=fold(a)
    inn=skin(a,0.)-.06*r[:,None]*radial(a)-r[:,None]*up(a,0.)
    parts=[cable(inn,r*.883,6,8,station_offset=1132.,axis=Y)]
    x=np.array([.873,1.,1.,.96,.807,.564,.23,.0,-.063,-.151,-.198,-.174,-.102,-.021,.184,.439,.708,.938,1.,1.])
    h=np.array([-1.411,-.54,.263,.58,.62,.587,.505,.413,.314,-.042,-.723,-1.547,-2.21,-2.43,-2.50,-2.58,-2.47,-2.35,-1.713,-.497])
    curve=np.linspace(0.,1.,len(h))
    s=TIES[:,None]
    u0=at_mm(s)
    line=s+.781*curve-.107+.092*np.sin(s*1.641)*np.sin(pi*curve)
    u=at_mm(line)
    penetration=eyelet(u)+.082*np.sin(.973*s)+.063*np.sin(2.97*s)
    e=np.where(x<0.,x*fold(u)/.15,x*penetration)
    bore=skin(u,np.maximum(e,0.))
    n=up(u,np.maximum(e,0.))
    p=bore-np.minimum(e,0.)[...,None]*radial(u)+(h*fold(u))[...,None]*n
    for i,path in enumerate(p):
        # The red stitch has been pulled a little harder. The rest of the run
        # alternates dark wax and raw flax over groups of three.
        sel=i==ODD
        slot=8 if sel or i in [0,1,38,79] else 6
        off=651. if slot==8 else -800. if i%5 in [2,3] else 2.45*i
        rr=(.081 if sel else .058+.012*cos(1.634*i))*(1.-.26*u0[i,0])
        guide=crossgrain(u0[i,0])
        parts.append(cable(path,rr,slot,7,station_offset=off,axis=guide))
        if sel:
            # Lock and tail. The loose interrupted filament tapers out of the twist.
            s0=ODDS+.213
            k=np.linspace(0.,1.,67)
            su=at_mm(s0+.518*k+.27*np.sin(5.43*k))
            e=.973-.868*k
            q=skin(su,e)+(.117+.466*np.sin(pi*k)**2)[:,None]*up(su,e)
            parts.append(cable(q,.065-.018*k,8,7,639.,axis=guide))
            k=np.linspace(0.,1.,65)
            for j in range(4):
                su=at_mm(s0+.322+(.637+.44*j)*k+.127*np.sin(9.32*k))
                e=.712-(1.61-.25*j)*k+.165*np.sin(5.17*k)
                h0=.364+.395*k+.091*j*k+.277*np.sin(k*(2.913+.272*j))
                rag=skin(su,np.maximum(0.,e))-np.minimum(e,0.)[:,None]*radial(su)+h0[:,None]*up(su,0.)
                parts.append(cable(rag,.018*(1.-k)+.003,6,5,axis=ray(.81)))
    return parts

def ribs():
    bits=[]
    # Each spring runs from a socket in the mast to the underside of the turn.
    # A shallow bow follows the radial tension of the cloth.
    for i in range(NREED+1):
        u=i/NREED
        phi0=phi(u)
        r=radius(u)
        face=(1.-.43*u)*(.463 if i==0 else .339 if i%4==0 else .227+.026*cos(3.11*i))
        e=np.linspace(r-root(u)+.23,.127,24)
        s=np.linspace(0.,1.,len(e))
        w=face*(1.20-.517*s+.041*np.cos(7.6*s+1.172*i))
        y=w*(1.17-.17*np.cos(3.19*s))
        y0=np.maximum(0.,(1.-np.minimum(e/1.92,1.)))
        h=y*.916+.006+(2.*fold(u)-.028)*y0**.638
        path=skin(u,e)-h[:,None]*up(u,e)
        # Sections are indexed by station in the rest shape.
        bits.append(spruce(path,w,y,off=16.7*i+4.,axis=Y,sides=12 if i%4==0 else 8,fac=.716))
        if i%4==0 and i<34:
            seat=path[0]+.582*radial(u)
            bits.append(bearing(seat,radial(u),face*1.437,.785,4,False))
        if i%3==0 and u<.751:
            # A loop passing through to the rib. Both ends finish under
            # the timber in the lee of its own rib.
            e0=width(u)*(.312+.043*cos(3*i))+.131
            a=np.linspace(.0,TAU*2.07,52)
            reed=skin(u,e0)
            ax=up(u,e0)
            w0=face*.936
            p=reed+(w0*1.19*np.cos(a))[:,None]*crossgrain(u)+(.139*a/TAU)[:,None]*radial(u)
            p+=((1.265*np.sin(a)-1.06)*w0)[:,None]*ax
            bits.append(cable(p,.052,6,6,axis=radial(u)))
    u=0.
    # The hand that closed the lip left the end of its needlework visible.
    # Front edge of the first gore, followed by a fold over a tapered spar.
    d=radial(0.);n=up(0.,.0);cross=crossgrain(0.)
    a,b=np.meshgrid(np.linspace(0.,1.,14),np.linspace(0.,width(0.),259))
    head=skin(0.,b)
    nl=up(0.,b)
    elbow=a*pi
    width0=.35+.26*b/width(0.)
    depth=width0*(1.-np.cos(elbow))
    q=head-depth[...,None]*nl-(width0*np.sin(elbow))[...,None]*cross
    st=np.stack([1024.+2.03-elbow*.439,b],-1)
    leading=grid_surface(q,16,st)
    # The strong sewing is continuous over the folded rim, through the
    # two photographs of its sides and on to the lower radial spar.
    for k in range(22):
        e=1.079+k*1.47+.117*cos(k*3.17)
        path=np.linspace(-.371,pi+.297,16)
        delta=np.linspace(-.231,.231,len(path))
        rd=.35+.26*e/width(0.)
        p=skin(0.,e+delta)-rd*up(0.,e+delta)
        p+=(rd+.062)*(-np.sin(path)[:,None]*cross+np.cos(path)[:,None]*up(0.,e+delta))
        bits.append(cable(p,.049 if k else .072,6 if k>1 else 8,7,611.+k,axis=d))
    # Round nose. The standing end is bound over a little iron shoe.
    end=skin(.0,.0)-.326*n-.091*cross
    bits.append(bearing(end-.175*d,d,.497,1.568,4))
    bits.append(stud(end+.548*d,d,.393,3,24))
    for j in range(2):
        a=np.linspace(.0,TAU*3.07,83)
        off=.341 if j==0 else -.413
        loop=end+(off-.181*a/TAU)[:,None]*d+.528*(np.cos(a)[:,None]*Y+np.sin(a)[:,None]*cross)
        bits.append(cable(loop,.097,6 if j==0 else 8,7,0. if j==0 else 617.,axis=d))
    return bits,leading
def spindle():
    bits=[]
    y=np.linspace(14.41,61.17,72)
    width=np.interp(y,[14.4,17.,19.,52.,57.,61.17],[1.582,1.611,1.561,.979,.924,.796])
    bits.append(spruce(y[:,None]*Y,width,width*.991,off=124.,axis=Z,sides=36,fac=.944))
    bits.extend([ringstock(17.84,18.406,1.51,1.87,.094,4,58),
           ringstock(18.342,18.571,1.515,2.02,.068,3,60),
           ringstock(54.965,55.533,.83,1.287,.081,11,54),
           ringstock(55.715,56.095,.79,1.186,.065,3,54),
           ringstock(59.533,60.68,.747,1.238,.094,0,60),
           ringstock(60.663,60.981,.74,1.368,.068,4,60),
           stud(61.076*Y,Y,.878,3,39)])
    # A tan leather shoe binds each guy just proud of the outer seam.
    for i in (0,5,11,17,23,29):
        u=i/NREED
        radial0=radial(u)
        rib=skin(u,0.)
        p=rib+radial0*.176-Y*(.106 if i else .198)
        q=Y*(60.276-.647*i/29.)+radial0*1.035
        # Lay a short seized return against the same tension line.
        d=unit(q-p)
        bits.append(cable(np.linspace(p,q,31),.087-.026*u,8 if i==0 else 6,7,-779. if i else 19.4,axis=crossgrain(u)))
        bits.append(sleeve(p+d*1.345,d,.109,slot=8,n=4,tw=.074,axis=crossgrain(u)))
        bits.append(sleeve(q-d*1.923,d,.113,slot=6,n=4,tw=.072,axis=crossgrain(u)))
        if i>0:
            bits.append(bearing(p-.249*radial0,radial0,.331,.71,5))
            bits.append(stud(p+.071*radial0,radial0,.221,3,12))
    return bits
@lru_cache(1)
def sail():
    fabric_mesh,sheet,bound= fabric()
    ribset,front=ribs()
    solid=join(drive()+spindle()+ribset+hem())
    panels=join([fabric_mesh,front])
    return solid,panels,sheet,bound
