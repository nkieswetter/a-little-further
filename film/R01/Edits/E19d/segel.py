"""The folding glider. Dimensions in scenic metres, heading -Z.
Spokes are sprung ash and willow with fixed curvatures. Cloth, safety stays,
and the soft hem span those curves. The same assembly travels out of doors.
The axis of the nose comb stays still in local space."""
from airkit import *
WOOD,COTTON,COIR,STEEL,BRASS,TAPE=0,1,2,3,4,5
IRON=6
PIN=np.array([-.167,.097,-.756])
BRIDLE=np.array([-.576,-.835,.947])
PANEL=np.array([
 [3.376,-.327,.636],[3.086,-.333,1.233],[2.691,-.284,1.576],[2.184,-.213,1.749],
 [1.646,-.138,1.875],[1.107,-.082,1.979],[.619,-.049,1.975],[.231,-.014,1.821]])
OPP=np.diag([-1.,1.,1.])
SEP=2.*pi
FALL=-.146
HANG=np.array([-.21,-.941,-.069])
def ang(t):
    return FALL*(1.-ease(1467.,1511.,t))
def cubic(q,a,b,c,d):
    r=1.-q
    return r**3*a+3.*r*r*q*b+3.*q*q*r*c+q**3*d
def point(i,u):
    # Seven slender radial ribs plus the curved front rail. Socket offsets
    # disambiguate the surfaces under the little common brass comb.
    a=PIN+i*np.array([-.0006,-.0038,.003])
    d=PANEL[i]*np.array([-1.,1.,1.])
    u=np.asarray(u)[...,None]
    if i==0:return cubic(u,a,np.array([-1.29,.25,-.872]),np.array([-3.305,.105,-.714]),d)
    r=d-a
    bow=.167+.258*(1.-i/8)
    b=a+r*.382+[-.216+.03*i,bow*.79,-.182]
    c=a+r*.751+[-.276+.037*i,bow*.67,.003]
    return cubic(u,a,b,c,d)
def pivot(q,b):return PIN+(q-PIN)@b.T
def edge(i,b,u):return pivot(point(i,u),b) if i==0 else point(i,u)
def ringAt(axis,centre,radius,tube,typ=BRASS,offset=0.,teeth=19):
    a=unit(axis)
    b=unit(np.cross(a,np.eye(3)[np.argmin(abs(a))]))
    c=np.cross(a,b)
    z=np.linspace(0.,TAU,teeth)[:,None]
    return strand(centre+radius*(b*np.cos(z)+c*np.sin(z)),tube,typ,6,a,offset)
def wrapping(x,d,R,pit,start,turns,r=.0016,typ=COIR,n=10):
    d=unit(d);v=unit(np.cross(Y,d));w=np.cross(d,v)
    u=np.linspace(0.,turns,n*turns+1)[:,None]
    g=TAU*u+start
    q=x+d*pit*(u-.5*turns)+(v*np.cos(g)+w*np.sin(g))*(R+.00023*np.sin(2.*g+.87))
    return strand(q,r,typ,6,d)
def lance(i,local):
    d=point(i,local+.0001)-point(i,local-.0001)
    return unit(d)
def gauge(i,u):
    return (.026-.011*u+.0012*np.cos(u*15.)) if i==0 else (.015-.0078*u)
def bone(i):
    v=[]
    u=np.linspace(0.,1.,128 if i==0 else 47)
    p=point(i,u)
    r=gauge(i,u)
    v.append(strand(p,r,WOOD,17 if i==0 else 10,Y,3.291*i))
    # A pair of copper bands and a hard leather button arrest splitting.
    s=p[-1];d=lance(i,1.)
    w=r[-1]
    v.append(strand([s-.043*d,s-.04*d,s-.009*d,s-.005*d,s+.006*d,s+.013*d],
       np.array([w*1.01,w*1.206,w*1.18,w*1.256,w*1.14,w*.131]),BRASS,14,Y))
    v.append(ringAt(d,s-.0371*d,w*1.219,.00127,IRON))
    v.append(ringAt(d,s-.00931*d,w*1.184,.0013,BRASS))
    v.append(wrapping(s-.055*d,d,w+.0017,.0033,.21*i,6,.0018))
    for j,z in enumerate((.105,.384,.631,.813,.934) if i==0 else (.473,.773)):
        m=point(i,z);t=lance(i,z);rad=gauge(i,z)
        v.append(wrapping(m,t,rad+.0014,.0034,1.+z,4 if i==0 else 3,.00178,n=11 if i==0 else 8))
        if i==0:
            # The free end crosses its own untwisted leader underneath the rail.
            side=unit(np.cross(Y,t));down=np.cross(t,side)
            knot=np.array([m+side*(rad+.002)-t*.013,m+side*(rad+.003)-down*.009,
                m+side*.003-down*(rad+.005)+t*.004,m-side*(rad+.003)+t*.006,
                m-side*(rad+.002)+t*.012,m-side*rad-t*.003-down*.006,
                m-side*(rad+.006)-t*.012-down*.014,m-side*(rad+.01)-t*.029-down*.011])
            v.append(strand(knot,np.linspace(.0024,.00136,8),COIR,7))
    return stack(v)
@lru_cache(1)
def rail():
    s=point(0,.816);d=lance(0,.816);r=gauge(0,.816)
    collar=strand([s-.012*d,s-.009*d,s+.012*d,s+.013*d],r*np.array([1.057,1.195,1.18,1.067]),BRASS,17,Y)
    link=ringAt(d,s-Y*.028,.0122,.00263,STEEL)
    # The two witness turns are blackened on their underface.
    pieces=[bone(0),collar,link]
    for z in (-.0086,.0087):
        pieces.append(ringAt(d,s+z*d,r*1.196,.00096,IRON,.1,32))
        pieces.append(ringAt(d,s+1.279*z*d,r*1.18,.00102,BRASS,.35,34))
    tray=-unit(np.cross(d,Y))
    centre=s+tray*(r*1.166)-Y*.003
    pieces.append(strand([centre-tray*.003,centre+tray*.0012,centre+tray*.0017],np.array([.00381,.00373,.00142]),STEEL,13,Y))
    pieces.append(strand([centre+tray*.00162-.0021*d,centre+tray*.00162+.0021*d],.000454,IRON,5,Y))
    v=stack(pieces)
    return v
def island(i,j,k):
    return np.stack([i,j,k],-1)
@lru_cache(12)
def swatch(i):
    m,n=(49,83) if i==0 else (21,31)
    # u grows from the hinge to each scallop, z goes from bow to first rib
    u,z=np.meshgrid(np.linspace(.009,1.,n),np.linspace(0.,1.,m))
    a=point(i,u[0]);b=point(i+1,u[0])
    side=np.sin(pi*z)
    cu=np.sin(u*pi)
    t=np.linspace(0.,1.,n)
    ash=(1.-u)*.009
    over=(1.-z)*gauge(i,u)+z*gauge(i+1,u)
    # Shallow scallop on the trailing edge
    sag=-side*(.103+.027*cos(i*2.37))*u**5
    width=.98-.037*i
    arc=(z*width+.008*np.sin(8.*u))*14.0
    line=np.exp(-(z/.042)**2)+np.exp(-((1.-z)/.047)**2)
    y=over-.00234+.025*side*cu-.024*side*u*u+.002*cu*side*np.cos(arc+i)
    rip=.00218*np.sin(35.*u+4.3*z+i)*np.exp(-7.7*side)
    h=.0017*np.sin(77.*u+24.*z+i)*np.exp(-9.7*(1.-u))
    y+=rip+h+.00133*line
    stitch=np.linspace(0.,1.,m)
    uv=np.stack([u*3.71+9.*i,z],-1)
    return a,b,u,z,side,cu,y,sag,uv
def cotton(i,bm,crease=0.,phase=0.):
    a,b,u,z,side,cu,y,sag,uv=swatch(i)
    if i==0:a=pivot(a,bm)
    p=a[None]*(1.-z[:,:,None])+b[None]*z[:,:,None]
    if i==0:
        # The final deep diagonal loses height and walks into the seam.
        c=u-.848+.213*z-.036*phase+.0097*np.cos(z*5.)
        ridge=np.exp(-(c/.031)**2)-.511*np.exp(-((c+.046)/.033)**2)+.133*np.exp(-((c+.117)/.027)**2)
        small=np.sin(9.703*z+4.13*u)*.049*np.sin(u*3.5)
        y=y+side*crease*(.089*ridge+small*.46-.037*cu-.023*u)
    p[:,:,1]+=y
    p[:,:,2]+=sag
    p[:,:,0]-=.16*sag
    cloth=grid(p,COTTON,uv)
    # One doubled hem and two rolled seams. Camera can pass underneath them.
    rollHem=strand(p[:,-1],.0056,COIR,7,Y)
    sleeve=strand(p[1],.0044,TAPE,7,Y,1.233*i)
    return stack([cloth,rollHem,sleeve]),p
def whip(i=0):
    # Loops of waxed flax bite through the shallow recess along the leading rail.
    u=np.linspace(.717,.988,31)
    p=point(i,u)
    t=lance(i,u)
    side=unit(np.cross(t,Y))
    v=[]
    for j,(x,d,l) in enumerate(zip(p,t,side)):
        rad=gauge(i,u[j])
        if abs(u[j]-.816)<.005: continue
        a=np.linspace(-1.743,3.78,13)[:,None]
        arc=(l*np.cos(a)+Y*np.sin(a))*(rad+.002)
        c=x+arc+d*(a*.00026*(j%3+1))
        v.append(strand(c,.00172,TAPE,6,d))
    return stack(v)
def tail():
    # Aft booms, an arched fixed rudder and a swept stabilizer. All parts stay
    # in the deployed group. The aft brace passes through both stabilizer roots.
    q=[]
    for side in (-1.,1.):
        a=np.array([.234*side,.001,1.051])
        b=np.array([.038*side,.173,3.824])
        q.append(strand([a,b],np.array([.032,.025]),WOOD,10))
        r,s=np.meshgrid(np.linspace(.0,1.,23),np.linspace(0.,1.,12))
        p=island(side*(.036+r*1.201),.172+.019*s+.173*r+.038*np.sin(s*pi),2.479+.75*r+s*(1.39-.99*r))
        uv=np.stack([r*1.8+68.,s],-1)
        q.extend([grid(p,COTTON,uv),strand(p[0],.015,WOOD,9,Y),strand(p[-1],.009,WOOD,7,Y),strand(p[:,-1],.014,WOOD,8)])
        for j in range(1,23,5):q.append(strand(p[:,j]-Y*.005,.008,WOOD,8))
        q.append(strand([side*X*.61-Y*.77+Z*.951,b],.0027,STEEL,6,Y))
    u,z=np.meshgrid(np.linspace(0.,1.,25),np.linspace(0.,1.,16))
    fin=island(.0029+0.*z,.154+z*(.766-.187*u),2.35+u*1.49+z*(.801-.718*u))
    q.extend([grid(fin,COTTON,np.stack([u*1.64+77.,z],-1)),strand(fin[-1],.014,WOOD,9),strand(fin[:,0],.015,WOOD,9),strand(fin[:,-1],.013,WOOD,9)])
    # Narrow diagonal fabric binding keeps the two cane tail booms together.
    w,u=np.meshgrid(np.linspace(-1.,1.,6),np.linspace(0.,1.,13))
    binding=island((.169-.094*u)*w,.043+.071*u,1.91+1.102*u)
    q.append(grid(binding,TAPE,np.stack([u*1.41,w],-1)))
    return stack(q)
def common():
    # The covered half is mirrored only about the keel. Pin and suspension
    # lower nodes are built too. They must remain outside the framing.
    parts=[]
    for i in range(1,8):
        parts.append(bone(i))
        if i!=7:parts.append(cotton(i,np.eye(3))[0])
        if i%2 or i==6:
            q=point(i,.719-.04*sin(i*.47))
            parts.append(strand([BRIDLE,q],.00246,STEEL,6,Y))
            parts.append(wrapping(q,lance(i,.719-.04*sin(i*.47)),.0114,.0035,.1*i,3,.00191,n=9))
    for i,u in [(1,.613),(2,.586),(4,.643),(6,.737)]:
        station=point(i,u)
        parts.append(strand([HANG,station],.0113 if i==4 else .00311,WOOD if i==4 else STEEL,7))
    cut=np.array([-.56,-.678,-.451])
    aft=np.array([-.362,.016,1.838])
    parts.extend([strand([PIN,cut,BRIDLE,aft],.018,WOOD,9,X),
        strand([HANG,cut],.015,WOOD,9,Y),strand([HANG,BRIDLE],.014,WOOD,9,X),
        strand([cut,point(2,.538)],.018,WOOD,9),strand([BRIDLE,point(1,.624)],.014,WOOD,9),
        strand([PIN-Y*.066,PIN+Y*.048],.033,BRASS,13,Z),
        ringAt(Y,PIN+.037*Y,.034,.0056,STEEL),ringAt(Y,PIN-.039*Y,.034,.0056,STEEL)])
    return stack(parts)
@lru_cache(1)
def structure():
    assembly=common()
    keel=[]
    for q in (PIN,HANG,BRIDLE):
        keel.append(strand([q,OPP@q],.016,WOOD,8,Y))
    # Stretched upper bridge between the set inner bows. The control
    # station remains below and outside the lens, even at full span.
    u=np.linspace(.009,1.,33);v=np.linspace(0.,1.,9)
    a=point(7,u)
    p=(1.-v[:,None,None])*a[None]+v[:,None,None]*(a@OPP)[None]
    p[:,:,1]+=.0073+.0032*np.sin(v[:,None]*pi)
    uv=np.stack(np.broadcast_arrays(63.+3.71*u[None],v[:,None]),-1)
    keel.append(grid(p,COTTON,uv))
    keel.append(strand(p[:,-1],.0059,COIR,7,Y))
    return stack([assembly,posed(assembly,OPP,O),tail()]+keel)
@lru_cache(1)
def leading():
    return stack([rail(),whip()])
@lru_cache(1)
def nap():
    # A translucent thread stands proud at the lip of the sewn cap.
    q=[]
    for k in range(13):
        j=.795+.0153*k
        u=point(0,j);d=lance(0,j)
        s=unit(np.cross(d,Y))
        p=u+Y*(gauge(0,j)+.002)
        x=np.linspace(.0,1.,9)[:,None]
        thread=p+x*d*.0226+s*.0043*np.sin(3.*x+k)+Y*(.00416*np.sin(x*pi)+.0011*x)
        q.append(strand(thread,.00092,15,4,Y))
    return stack(q)
def link(b):
    return pivot(point(0,.816)-Y*.039,b)
@lru_cache(1)
def wire():
    u=np.linspace(0.,1.,31)[:,None]
    return u,4.*u*(1.-u),np.linalg.norm(link(np.eye(3))-BRIDLE)
def tether(b):
    # Solve a planar hanging line at constant cut length. Near lock, the
    # last fraction of a millimetre goes straight from ferrule to ferrule.
    tip=link(b)
    u,h,length=wire()
    centre=BRIDLE+(tip-BRIDLE)*u
    dx=np.diff(centre,axis=0)
    dh=np.diff(h,axis=0).ravel()
    ll=dx[:,0]**2+dx[:,2]**2
    lo=0.;hi=1.61
    for _ in range(25):
        mid=(lo+hi)*.5
        arc=np.sqrt(ll+(dx[:,1]-mid*dh)**2).sum()
        if arc>length:hi=mid
        else:lo=mid
    p=centre-Y*h*lo
    direction=unit(p[-1]-p[-2])
    ferrule=strand([tip-.081*direction,tip-.079*direction,tip-.028*direction,tip-.027*direction],
        np.array([.00276,.00521,.005,.00297]),BRASS,11,Y)
    clip=wrapping(tip-.016*direction,direction,.00296,.00222,.0,7,.0011,STEEL,7)
    out=stack([strand(p,.00231,STEEL,7,Y),ferrule,clip])
    return out,p,np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def unfold(t,smooth=False):
    a=ang(t)
    b=spin(a)
    roll=posed(leading(),b,PIN-b@PIN)
    veil=posed(nap(),b,PIN-b@PIN)
    moving,path,arclen=tether(b)
    live=1.-ease(1517.,1538.,t)
    crease=0. if smooth else live
    silk,weft=cotton(0,b,crease,1.-live)
    outer=stack([roll,silk,moving])
    whole=stack([structure(),outer,posed(outer,OPP,O)])
    # Three fixed checks on the rail, the terminal, the tautness of the
    # stay, the projected eye of the wrinkle, plus the far tail for layout.
    watch=np.vstack([PIN,edge(0,b,.5),edge(0,b,.816),edge(0,b,1.),
         point(1,1.),path[0],path[15],path[-1],weft[24,60],weft[24,57],weft[24,62],
         weft[34,57],weft[12,65],[-1.237,.366,3.61],[0.,.919,3.21]])
    return whole,veil,watch,np.array([a,crease,arclen,wire()[2],np.linalg.norm(path[-1]-path[0])])
@lru_cache(1)
def flying():
    return unfold(1557.)

