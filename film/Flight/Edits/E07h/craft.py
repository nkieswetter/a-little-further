"""Common Ingenuity model. All local lengths in mm. Brightest side of
the mast projects above the four outriggers. The lens has a clear path
between the two crowns. Developed insulation coordinates anchor the ink."""
from amulet import *
# A seam and a row of small, rubbed screws set off each honeycomb core.
TOP=428.
BOTTOM=344.
PANEL=487.4
DARK=arr([.014,.024,.037])
def rest(mesh,kind,a,b):
    v,f=mesh
    v[:,6]=np.broadcast_to(a,(len(v),))
    v[:,7]=np.broadcast_to(b,(len(v),))
    v[:,8]=kind
    return v,f
def fuse(s,k,coords):
    v,f=s
    v[:,6:8]=coords
    v[:,8]=k
    return v,f
def inked(s,k,plane=(0,2),shift=(.0,.0),unit0=1.):
    return fuse(s,k,s[0][:,list(plane)]/unit0+shift)
def darkscrew(p,d=Y,r=1.47,head=6,close=True):
    a,b,c=axes(d);bits=[]
    bits.append(lathe(p,d,[[-r*.147,r*.967],[r*.023,r*1.067],[r*.169,r],[r*.231,r*.804]],3,18 if close else 9))
    if close:
        bits.append(lathe(p,d,[[r*.204,r*.621],[r*.237,r*.51],[r*.247,r*.281]],11,head))
        bits.append(ring(p+.0214*r*d,d,1.13*r,.099*r,4,17,6))
    return stack(bits)

def solar(close=True):
    # The edges of the deck expose the honeycomb core. The backs of
    # the cells are much darker and have alternating diagonal bias.
    y=PANEL
    parts=[]
    def carbon(c,d,k=10,plane=(0,2),shift=(.0,.0),cut=.104):
        parts.append(inked(box(c,d,k,cut=cut),k,plane,shift))
    carbon([.0,y,.0],[328.,4.79,172.],cut=.197)
    # Staggered cell lines on each side. The final shower of silicon
    # leaves a tiny gap for connecting bus bars along the long edge.
    for side in (-1,1):
        for a in range(8):
            for k in range(4):
                x=40.24*(a-3.5);z=40.46*(k-1.5)
                carbon([x,y+2.421*side,z],[39.73,.174,39.93],10,(0,2),(.0,317.*side))
                if side<0 and close and k>=2:
                    for j in (-1.,1.):
                        r=Z*j*16.64
                        p=arr([x,y-2.584,z])+r
                        parts.append(inked(tube(p-19.9*X,p+19.9*X,.141,.041,3,Y),3))
        # Edge strip, foil return, holes and four captive fasteners.
        t=Z*side*85.734
        carbon(arr([0.,y,.0])+t,[327.62,4.971,.931],2,(0,1),(.0,317.))
        for x in (-148.,-64.,-11.,17.,83.,131.,156.):
            p=arr([x,y-2.441,82.782*side])
            parts.append(darkscrew(p,-Y,1.019,6,close))
        carbon([side*164.13,y,0.],[.74,4.92,171.731],2,(2,1),(.0,317.))
    for loc in (-54.,.0,54.):
        carbon([loc,y-3.17,.0],[4.47,1.412,168.44],2,(0,2),(.0,317.))
    for j in (-1.,1.):
        p=Z*31.41*j+Y*(y-3.21)
        parts.append(tube(p+X*2.-Y*16.,p+X*86.,.87,3.51,2,Z))
        parts.append(tube(p-X*2.-Y*16.,p-X*86.,.87,3.51,2,Z))
    parts.append(lathe(O,Y,[[456.,7.1],[460.,8.7],[472.,12.4],[476.,13.],[480.54,13.7],[481.01,17.41],[484.83,19.674]],2,31))
    for angle in np.linspace(.0,TAU,9)[:-1]:
        p=16.71*(Z*cos(angle)+X*sin(angle))+Y*481.01
        parts.append(darkscrew(p,-Y,1.823,6,close))
    for s in (-1.,1.):
        parts.append(box([s*118.,483.471,27.],[15.74,2.76,13.681],4))
        for i in (-1.,1.):parts.append(darkscrew([s*118.+i*5.413,482.074,27.],-Y,1.043,6,close))
    return stack(parts)
def spindle(close):
    parts=[]
    for k,a in [(3,[[284.,21.6],[299.,20.19],[303.,18.714],[309.,18.74],[318.,17.44],[321.,11.07],[358.,10.86],[366.,9.13],[405.,9.13],[411.,8.714],[417.,7.13],[446.,7.13],[451.,6.24],[466.,6.24]]),
                (11,[[293.,22.41],[299.,22.51],[302.,21.08]]),
                (2,[[357.,11.09],[362.,12.08],[369.,10.93],[389.,10.93],[395.,10.97],[408.,9.43]])]:
        parts.append(lathe(O,Y,a,k,31))
    for h,r in ((302.1,21.),(309.,18.79),(366.,11.67),(399.,10.19),(397.11,10.27),(452.6,6.7)):
        parts.append(ring(h*Y,Y,r,.837,3,22,6))
    for k in range(4):
        a=TAU*k/4.+.73
        x=cos(a)*X+sin(a)*Z
        parts.extend([tube(17.*x+309.*Y,59.*x+287.*Y,3.21,3.31,2),pin(8.*x+383.*Y,8.*x+455.*Y,1.37,3,8)])
    return stack(parts)

# Two independent composites about Y. The upper rotor advances from +X
# towards +Z. Opposed pitch, equal magnitudes. Hinge not connected to deck.
def blade(hand,close):
    # Double camber on the section. Use the material coordinates before
    # placing the blade in either of the two crowns.
    u=np.r_[np.linspace(.0,.14,12),np.linspace(.151,.879,27),np.linspace(.892,1.,13)]
    if not close:u=np.r_[np.linspace(.0,.167,6),np.linspace(.209,.87,17),np.linspace(.891,1.,9)]
    radius=43.+557.*u
    chord=np.interp(u,[0.,.023,.077,.164,.267,.387,.517,.631,.83,.947,.981,1.],[13.,16.7,28.1,63.,84.,90.,86.1,78.7,66.4,52.7,47.2,27.1])
    twist=hand*D*(4.839+14.87*(1.-u)**1.46-6.4*ridge(u,.0,.082))
    camber=1.614+2.083*np.sin(pi*u)+.217*np.sin(1.641*u)
    climb=3.5*u**1.71
    aft=hand*(-2.6-21.*u+39.*u**3+5.71*np.sin(pi*u))
    t=np.linspace(.0,TAU,29 if close else 17)
    f=.5*(1.-np.cos(t))
    # Charge the rounded leading side toward the direction of turn.
    a=hand*chord[:,None]*(.391-f[None,:])
    b=(.044*chord+.293)[:,None]*np.sin(t)[None,:]*(1.+.542*np.cos(t))
    b+=camber[:,None]*np.sin(pi*f)[None,:]+climb[:,None]
    q=twist[:,None]
    x=np.broadcast_to(radius[:,None],b.shape)
    y=a*np.sin(q)+b*np.cos(q)
    z=a*np.cos(q)-b*np.sin(q)+aft[:,None]
    p=np.stack([x,y,z],2)
    n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    # UV.x is distance past the root, UV.y tracks the leading edge.
    grid0=grid(p,2,uvGrid(radius[:,None]+900.,f[None,:]),n)
    pieces=[grid0]
    for j,dir0 in ((0,-1.),(-1,1.)):
        pts=p[j];c=pts[:-1].mean(0);coor=np.column_stack([np.repeat(900.+radius[j],len(pts)+1),np.r_[.47,f]])
        pieces.append(fan(pts,c,X*dir0,2,coor))
    return stack(pieces)
def crown(hand,close):
    rim=blade(hand,close)
    parts=[]
    for mat0 in (np.eye(3),spin(pi)):
        arm=[rim,
            lathe(O,X,[[10.,4.71],[16.,5.71],[18.,6.61],[20.,7.17],[32.,7.471],[33.,6.1],[43.,6.04],[47.,4.77]],3,19),
            box([37.3,.0,-2.],[16.8,9.1,13.4],2,cut=.223),pin(42.*X+5.*Y,42.*X-5.*Y,2.04,3,9),
            darkscrew(42.*X+Y*4.77,Y,2.17,6,close),darkscrew(42.*X-Y*4.77,-Y,2.17,6,close),
            tube([26.,-2.,-5.],[33.,-4.,-20.4],3.87,3.4,2),
            pin([33.,-4.,-20.4],[21.,-12.,-4.3],1.08,3,11),ring([33.,-4.,-20.4],X,1.84,.73,3,19,7)]
        # A fork and a socket at both ends of each pitch link. They sit
        # on the rotating hub, keeping all four pivots on their bearings.
        toe=arr([21.,-12.,-4.3])
        end=arr([33.,-4.,-20.4])
        arm.extend([tube([10.61,-8.1,-3.4],toe,3.263,2.491,2,Y),
           lathe(toe,Y,[[-2.47,1.776],[-2.19,2.57],[-1.847,2.692],[1.941,2.68],[2.26,2.04]],3,19),
           ring(toe-1.713*Y,Y,2.526,.244,4,19,5),
           darkscrew(toe-2.437*Y,-Y,1.433,6,close),
           darkscrew(toe+2.231*Y,Y,1.497,6,close),
           pin(end-X*3.21,end+X*3.21,1.514,3,11),
           darkscrew(end+X*3.184,X,1.598,6,close),
           darkscrew(end-X*3.184,-X,1.562,6,close)])
        if close:
            leg=unit(end-toe)
            arm.extend([ring(toe+leg*s,leg,1.134,.153,3,13,5) for s in (3.183,3.731,4.241,16.314,16.823)])
            for n in range(3):
                arm.append(ring(X*(32.313+.186*n),X,6.311+.21*(2.-n),.139,4,31,5))
        if close:
            for n in range(4):
                arm.append(ring(X*(18.71+3.113*n),X,6.84,.676,4,23,5))
        parts.append(posed(stack(arm),mat0,O))
    parts.append(lathe(O,Y,[[-14.,9.],[-12.,13.7],[-9.,13.9],[-7.,16.],[-5.,16.18],[6.,16.18],[9.,13.17],[12.,12.7],[13.,11.1]],4,29))
    for i in (-1.,1.):
        parts.append(ring(6.11*i*Y,Y,15.04,.83,3,29,6))
        parts.append(ring(9.71*i*Y,Y,13.51,.817,3,29,6))
        for a in np.linspace(.0,TAU,7)[:-1]:
            c=(X*cos(a)+Z*sin(a))*11.47
            parts.append(darkscrew(c+i*Y*12.067,i*Y,1.417,6,close))
    return stack(parts)
def turn(t):
    if t<4512.5:
        # Quiet accelerations, no reverse rock. The cut at the swell
        # removes the remainder of the rise to flight speed.
        w=t-4435.5
        theta=.0214*ramp(w,.0,13.)+.05137*ramp(w,18.,48.)+.10641*ramp(w,49.,89.)
        return theta,0.
    # Slow governor trim under load. Actual angle at each native shutter.
    dt=t-4512.5
    phi=TAU*2396./1800.
    theta=phi*dt+.84*sin(.041*dt)+.147*sin(.133*dt)+.397*sin(.0164*dt)
    w=phi+.84*.041*cos(.041*dt)+.147*.133*cos(.133*dt)+.397*.0164*cos(.0164*dt)
    return theta,1800.*w/TAU

def pleat(face,w,h,side):
    # A clamped aluminised sheet. Every press line carries a shoulder,
    # softening where the next crease intersects it.
    rng=np.random.default_rng(20210419+face)
    y=201.
    ux=np.r_[-.997,-.986,np.linspace(-.96,.96,58),.982,.997]
    uy=np.r_[-1.,-.976,np.linspace(-.94,.94,57),.969,1.]
    s,t=np.meshgrid(ux,uy,indexing='ij')
    x=s*w;v=t*h
    wrinkle=.77*np.sin(.164*x+.076*v+face*.3)+.51*np.sin(.118*x+.71*np.sin(v*.163))
    wrinkle*=1.-.366*t
    for i in range(32):
        start=rng.uniform(-.87,.87,2)*[w,h]
        a=rng.uniform(-pi,pi)
        if i<10:
            x0=1. if i%2==0 else -1.
            y0=-1. if (i//2)%2==0 else 1.
            start=arr([x0*(w-4.),y0*(h-3.)])
            a=atan2(-y0,-x0)+rng.uniform(-.484,.39)
        along=(x-start[0])*cos(a)+(v-start[1])*sin(a)
        perp=(x-start[0])*sin(a)-(v-start[1])*cos(a)
        reach=rng.uniform(26.,92.)
        spread=rng.uniform(.97,4.09)
        weight=rng.uniform(.681,3.1)
        kink=perp+.019*along+.731*np.sin(along*.133+face)+.734*np.maximum(.0,along*.191-9.)
        line0=ridge(kink,.0,spread)-.81*ridge(kink,spread*1.14,spread*1.609)
        wrinkle+=line0*weight*ridge(along,.31*reach,.504*reach)
    cap=(1.-sc((np.abs(s)-.843)/.136))*(1.-sc((np.abs(t)-.836)/.138))
    z=.27+1.614*cap+.734*wrinkle*(.46+.537*cap)+.147*np.sin(.89*v-1.437*x)
    n=side
    a=unit(np.cross(Y,n))
    c=(67.4 if abs(n[0])>.5 else 96.36)*n+y*Y
    pieces=[]
    p=c+z[:,:,None]*n+x[:,:,None]*a+v[:,:,None]*Y
    pieces.append(grid(p,9,np.stack([x+170.*face,v],2)))
    # A wrapped lip with a peened return and dog-ears.
    for j in (-1,1):
        for row in (True,False):
            f=np.linspace(-1.,1.,57)
            if row:
                line0=p[:,0 if j<0 else -1];q=a
            else:
                line0=p[0 if j<0 else -1];q=Y
            k=np.linspace(.0,pi*.92,5)
            c=.0
            curve=line0[:,None]+(n*np.sin(k)[:,None]+np.cross(q,n)*j*(np.cos(k)[:,None]-.13))*.762
            pieces.append(grid(curve,9,uvGrid(170.*face+np.linspace(-69.,69.,len(line0))[:,None],k[None,:])))
    return stack(pieces)

# Four splayed composites. A low, smooth carbon toe, seated in the fines.
# The diagonal between pin and underside of toe is exactly 384 mm.
PINY=220.76
RHO=sqrt(384.**2-PINY**2)
LEGANGLE=.822
def footing(i,j):
    pt=arr([66.4*i,PINY,86.74*j])
    spread=arr([i*cos(LEGANGLE),.0,j*sin(LEGANGLE)])
    toe=pt+spread*RHO-Y*PINY
    return pt,toe
def leg(i,j,detail=True):
    anchor,zero=footing(i,j)
    axis=unit(zero-anchor);plane=unit(np.cross(Y,axis));up=unit(np.cross(axis,plane))
    k=11 if detail else 6
    q=zero-anchor
    l=sqrt(q@q)
    # A shallow wind of polished twill on the tension side.
    # Frame the last millimetre at the tip, not the middle of the pad.
    s=np.r_[.0,2.54,11.073,16.33,22.14,28.,39.,43.,66.,100.,148.,201.,257.,307.,332.,351.,361.,366.,372.,376.,379.,381.,382.84]
    b=s/l
    a=np.linspace(.0,TAU,27 if detail else 13)
    radius=np.interp(s,[0.,14.,22.,39.,116.,226.,317.,346.,367.,374.,381.,382.84],
        [4.67,5.42,5.74,5.21,4.21,3.72,3.476,3.281,3.273,3.161,2.38,1.263])
    v=1.947*sc((s-107.)/223.)+2.291*sc((s-309.)/52.)
    p=anchor+q*b[:,None]+Y*v[:,None]-.961*np.sin(pi*b[:,None])*up
    h=unit(np.gradient(p,axis=0));u=unit(np.cross(h,plane))
    x=np.cos(a)[None,:]*radius[:,None]
    y=np.sin(a)[None,:]*radius[:,None]
    n=(plane*np.cos(a)[:,None])[None]+u[:,None]*np.sin(a)[None,:,None]
    out=grid(p[:,None]+plane*x[:,:,None]+u[:,None]*y[:,:,None],2,uvGrid(1714.+s[:,None],a[None,:]),n)
    items=[out]
    # Rounded ferrule and faceted foot. The sole is horizontal in contact.
    # The sole is contained by a four-point registration check.
    tangent=unit(np.cross(plane,Y))
    cap=zero+X*.0
    bottom=cap+0.*Y
    heel=np.stack([plane,Y,tangent],1)
    F=arr([[-5.92,.0],[-3.43,.0],[-1.9,.0],[-.33,.0],[.21,.24],[1.31,1.27],[1.93,2.41],[1.54,3.33],[.07,5.63],[-1.4,6.77],[-2.16,7.14],[-4.98,6.1],[-6.29,4.9],[-6.68,2.3]])
    tread=cap+F[:,0:1]*tangent+F[:,1:2]*Y
    section=tread[None]+arr([-2.117,-1.936,1.936,2.117])[:,None,None]*plane
    section[[0,-1]]+=(tread.mean(0)-tread)[None]*.139
    items.append(inked(wrap(section,2,True,facets=False),2,(0,1),(2411.,.0)))
    # A binding, one overlap, the tucked end and a pair of soft gutters.
    for where,w,r in [(28.,9.217,5.923),(307.7,1.47,3.66),(347.16,8.03,3.616),(357.21,1.974,3.56),(377.17,2.26,3.047)]:
        idx=np.array([np.interp(where,s,p[:,j0]) for j0 in range(3)])
        z=lathe(idx,axis,[[-w*.5,.931*r],[-w*.476,r],[w*.437,r],[w*.5,.924*r]],4,k+6)
        items.append(z)
    if detail:
        for start,end,r,t0 in ((349.1,354.3,3.637,7.3),(30.17,32.91,5.991,5.61)):
            w=np.linspace(.0,1.,132)
            pos0=start+(end-start)*w
            centre=np.stack([np.interp(pos0,s,p[:,j0]) for j0 in range(3)],1)
            az=(w*TAU*t0)[:,None]
            items.append(strand(centre+r*(np.cos(az)*plane+np.sin(az)*up),.113,2,5,axis,offset=2.6))
    for sign in (-1.,1.):
        a=anchor+sign*plane*7.1
        items+= [tube(a-14.*axis,a+3.3*axis,16.,3.87,3,plane),pin(a-1.*plane,a+3.*plane,7.7,3,13)]
        items.append(darkscrew(a+plane*sign*2.94,sign*plane,4.137,6,detail))
    items.append(pin(anchor-21.*plane,anchor+21.*plane,3.71,3,17))
    items.append(pin(anchor-11.*axis,anchor+axis*18.,6.141,2,17))
    return stack(items)

def core(close):
    # Carbon sandwich, white grommets, the forward image sensor, four
    # pinned shoulders and an overlapping skirt under the avionics.
    parts=[box([.0,212.,.0],[130.,152.,190.],4)]
    for k,side in enumerate([Z,-X,-Z,X]):
        parts.append(pleat(k,68.1 if k%2==0 else 96.961,66.84,side))
    for i in (-1.,1.):
        for j in (-1.,1.):
            p=arr([i*68.,.0,j*96.67])
            parts.append(tube(p+Y*137.9,p+Y*276.3,3.9,4.11,2,unit(X*i+Z*j)))
            for j0 in range(4):
                c=p+Y*(164.+32.7*j0)
                parts.append(darkscrew(c,unit(X*i+Z*j),1.87,6,False))
            parts.append(leg(i,j,close and i==1 and j==1))
            a=Y*276.33+X*i*57.+Z*j*85.73
            b=Y*295.+X*i*14.1+Z*j*14.71
            parts.append(tube(a,b,5.871,6.41,2))
            parts.append(pin(a+3.7*Y,b+4.*Y,1.34,3,7))
            parts.append(darkscrew(a+Y*3.6,Y,3.48,6,close))
    for sel in [134.19,265.37]:
        parts.append(box([0.,sel,.0],[136.1,4.83,195.47],2,cut=.181))
        parts.append(box([0.,sel+3.313,.0],[134.61,1.827,193.97],3))
    parts.append(box([.0,271.17,.0],[116.,5.81,181.],4))
    for x in [-37.8,-8.21,41.18]:
        c=arr([x,283.01,39.9])
        parts.append(box(c,[24.7,16.571,73.89],4))
        for z in [-28.,-23.,25.41]:
            parts.append(tube(c-10.*X+9.*Y+z*Z,c+10.*X+9.*Y+z*Z,2.151,1.37,3))
    # A square optical head and a recessed, nearly black lens.
    c=arr([-26.,162.76,98.03])
    parts.append(box(c,[34.,26.71,5.716],2,cut=.216))
    parts.append(lathe(c,Z,[[2.94,11.31],[4.78,11.491],[5.03,10.73],[7.36,9.814],[7.97,8.146]],4,26))
    parts.append(lathe(c,Z,[[7.914,7.83],[8.161,7.631],[8.571,6.14]],13,32))
    for s in (-1.,1.):
        for v in (-1.,1.):
            parts.append(darkscrew(c+s*X*13.+v*Y*10.27+3.01*Z,Z,1.36,6,False))
    # Two cable bundles split below the heat shield. Knots and strain relief.
    for i in [-1.,1.]:
        t=np.linspace(.0,1.,64)
        x=i*(12.31+44.31*t+.773*np.sin(t*11.71))
        y=295.71-19.83*t+9.11*np.sin(t*7.42)
        z=14.37+73.41*t+14.71*np.sin(t*6.314)
        for j in range(4):
            r=np.stack([x+1.713*j,y+.977*np.sin(19.21*t+j*1.57),z+1.413*np.cos(9.31*t+1.57*j)],1)
            parts.append(strand(r,1.39 if j==0 else .861,[4,7,5,6][j],6,X))
            if j==0:
                for idx in (7,15,36,39,51):
                    parts.append(ring(r[idx]+X*2.,r[idx+1]-r[idx],3.961,.684,5,11,5))
    parts.append(lathe([.0,135.,10.7],-Y,[[.0,21.71],[2.91,19.4],[3.711,12.81],[5.,9.631]],4,17))
    return stack(parts)

@lru_cache(4)
def rigid(close=True):
    return stack([solar(close),spindle(close),core(close)])
@lru_cache(4)
def fans(close=True):
    return (crown(1.,close),crown(-1.,close))
def phase(t,aligned=False):
    a,rpm=turn(t)
    return arr([.779+a,-.647+(-1. if not aligned else 1.)*a,rpm])
def place(mesh,c):
    v,f=mesh
    p=v.copy()
    p[:,:3]+=c
    return p,f
def spokes(angles,hi,lo):
    return [(hi,spin(angles[0]),TOP*Y),(lo,spin(angles[1]),BOTTOM*Y)]

def press(mesh):
    # Artwork registration. Four displaced charts in developed millimetres.
    # Store them in the two registered channels of the original geometry.
    a,f=mesh
    v=a.copy()
    for mat in (1,6,9,12):
        pick=v[:,8]==mat
        if not pick.any():continue
        s,t=v[pick,6:8].astype('f8').T
        if mat==1:
            h=s-24.;u=t
        elif mat==6:
            h=-8.+.709*np.clip(s,-10.7,10.7)
            u=1.761*np.clip(t,-4.4,4.4)
        elif mat==9:
            h=8.+(s-255.)*.0201;u=t*.103
        else:
            h=24.+s*7.41;u=t*7.41
        v[pick,6]=u
        v[pick,7]=h
    return v,f

