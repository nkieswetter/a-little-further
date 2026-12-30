"""Walnut and forged fittings for the bench wing. Geometry is authored in mm."""
from rocker import *
from carving import (join,carry,grid_surface,station,shaft,signed,root,middle,outer,turn,cap,
                     cable,pinhead,pad,whipping,wrap,bench_support,TAU)
from bindings import hitch,gusset,lines,cord,fluff,beard,stud
from tendon import A,G,hanging
from forms import block,ring
UP=np.stack([X,-Z,Y],1)
ACROSS=np.stack([Y,Z,X],1)
BOBBIN=2.081
WINCH=FALL-BOBBIN*radial(AL)
def bearing(origin,direction,r,length,slot=3,flat=False):
    z=unit(np.array(direction))
    x=unit(np.cross(Y if abs(z[1])<.9 else Z,z));y=np.cross(z,x)
    h=length*.5
    profile=[[-h,.85*r],[-h+.053*length,r],[h-.069*length,r],[h,.89*r]]
    return carry(turn(profile,slot,24,.016),origin,basis=np.stack((x,y,z),1))
def spruce(path,ry,rz=None,off=0.,fac=.8,axis=Z,sides=24,bites=(),nick=True,uvw=None):
    """Plane and taper a sweep. Project a single chosen axis into each normal plane."""
    p=np.array(path,float)
    d=unit(np.gradient(p,axis=0));y=unit(np.cross(axis,d));z=np.cross(d,y)
    t=np.linspace(0.,TAU,sides+1)[None]
    c=np.cos(t);s=np.sin(t)
    a=np.broadcast_to(ry,len(p))[:,None]
    b=np.broadcast_to(ry if rz is None else rz,len(p))[:,None]
    l=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    if uvw is not None:l=uvw
    u=(l/l[-1])[:,None]
    hum=(.009*np.cos(7*t+2.2*u+off)+.013*np.sin(3*t+u*4.41+off*.49)+.0034*np.sin(13*t+u*82.))
    if nick:
        k=np.exp(-((t-.82+.177*u)/.172)**2)*np.exp(-((u-.435)/.197)**6)
        end=np.exp(-((t-1.053+.154*u)/.282)**2)*np.exp(-((u-.578)/.0311)**2)
        hum-=.067*k+.038*end
    if off==422.83:
        # The edge turned towards the lens is a short plane where the
        # second cut entered the first. The dull line either side belongs
        # to the depth of the stops, not a light fixed in space.
        mm=(l[-1]-l)[:,None]
        arris=2.052+.013*(mm-16.2)
        plane=np.maximum(.0,1.-((t-arris)/.337)**2)
        length=np.clip((mm-10.83+.12*np.cos(6*t))/.82,0.,1.)*np.clip((22.41-mm+.38*np.sin(5*t))/1.62,0.,1.)
        bruise=np.exp(-((mm-11.42+.49*(t-2.1))/.263)**2)*np.exp(-((t-2.086)/.243)**2)
        hum-=.0831*length*plane+.039*bruise
        # Fine pressure left by binding turns. Both the bore and the
        # broader lashing leave a narrow darker ledge along the wood.
        nip=np.exp(-((mm-3.096)/1.134)**6)
        hum-=.094*nip*(.74+.26*np.cos(mm*15.747+.58*t))
    for v,width,h in bites:hum-=h*np.exp(-((l[:,None]-v)/width)**4)
    h1=a*(1.+hum)*signed(c,fac)
    h2=b*(1.+hum)*signed(s,fac)
    q=p[:,None]+y[:,None]*h1[...,None]+z[:,None]*h2[...,None]
    n=unit(np.cross(np.gradient(q,axis=1),np.gradient(q,axis=0)))
    n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
    uv=np.stack([2400.+l[:,None]+off+.117*h2,h1+.42*h2+.062*np.sin(.416*l[:,None])],-1)
    pieces=[grid_surface(q,0,uv,n)]
    for side,i in [(-1,0),(1,-1)]:
        grain=np.vstack(([0,0],np.stack([h2[i],h1[i]],1)))+[3900.+off*.025,0.]
        pieces.append(cap(q[i],p[i],0,d[i]*side,grain))
    return join(pieces)
def pole(a,b,r0,r1=None,off=0.,sides=24,axis=Z):
    path=np.linspace(a,b,13);r=np.linspace(r0,r0 if r1 is None else r1,len(path))
    r[[0,-1]]*=.909
    return spruce(path,r,r*.96,off,sides=sides,axis=axis)
def sleeve(p,direction,r,slot=8,n=5,tw=.27,axis=Z):
    d=unit(np.array(direction));y=unit(np.cross(axis,d));z=np.cross(d,y)
    a=np.linspace(.16,n*TAU+.16,31*n+1);u=np.linspace(-1.,1.,len(a))
    pos=p+(n*tw*u+.031*np.sin(3*a))[:,None]*d+(r+.69*tw)*(np.cos(a)[:,None]*y+np.sin(a)[:,None]*z)
    return cable(pos,tw*1.039,slot,7,axis=d)
def braided(path,inside,r,lay,slot=6,pitch=1.424):
    # Give the strands of the waxed silk the actual orientation of a winding.
    # The radius of the underlying piece supplies a continuous outside normal
    # even across the rear of the winding.
    d=unit(np.gradient(path,axis=0))
    c=unit(path-inside)
    p=unit(c-(c*d).sum(axis=1)[:,None]*d)
    b=unit(np.cross(p,d))
    arc=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    out=[]
    for j in range(3):
        a=arc*TAU/pitch+j*TAU/3.+lay
        q=path+.451*r*(p*np.cos(a)[:,None]+b*np.sin(a)[:,None])
        v=unit(np.gradient(q,axis=0))
        e=unit(p-v*(p*v).sum(axis=1)[:,None])
        f=np.cross(v,e)
        phases=np.linspace(0.,TAU,7)
        normal=e[:,None]*np.cos(phases)[None,:,None]+f[:,None]*np.sin(phases)[None,:,None]
        pos=q[:,None]+(.567*r*(1.+.033*np.sin(2.34*a)))[:,None,None]*normal
        uv=np.stack(np.broadcast_arrays(arc[:,None],phases[None]),-1)
        out.append(grid_surface(pos,slot,uv,normal))
    return join(out)
def cap_binding(start,rise,wide,shade,lay,tilt):
    # At the end of the leather tab the ordinary elliptical winding goes
    # through the corner. Let the cord bear on the convex envelope of both
    # the rounded tab and walnut. Leave a channel for the short rivet.
    u=np.linspace(0.,1.,878)
    a=TAU*4*u+tilt
    x=start+1.729*u+.024*np.sin(3.875*a+.64)
    y,z=np.cos(a),np.sin(a)
    top=rise+.026*np.sin(u*4.31+.33)
    profile=np.array([[rise,0.],[rise-.069,1.073],[rise-.269,2.12],[rise-.601,2.942],
        [4.591,4.493],[4.301,4.954],[4.17,5.137],[4.02,5.244],
        [3.871,5.303],[3.529,5.323],[1.671,wide-.036],[.0,wide]])
    th=np.arctan2(profile[:,1],profile[:,0])
    nd=np.linalg.norm(profile,axis=1)
    angle=np.arctan2(abs(z),abs(y))
    size=np.interp(angle,th,nd)
    size+=(top-rise)*y**6+.008*np.sin(9.1*a)
    path=np.stack([x,14.846+size*y,size*z],-1)
    return braided(path,np.stack([x,x*0.+14.846,x*0.],-1),.236,lay,shade,1.619)
@lru_cache(None)
def installed():
    # Rigid rested finger. Reproduce every cheek, cut, stud, tuck, bore and outgoing line.
    q,a,b,B,C,H,end,sag,seat,dy=END
    up=shaft([[18,2.86,3.,0],[21,2.25,2.2,.0],[25.,1.5,1.74,.08],[25.81,1.368,1.56,.0]],fac=.83,board=5)
    guide=join([carry(up,[-31,0,0],pi/2),carry(pad(1.93,.78,-.9,.9,-1.92,slot=4),[-31,27.192,0],basis=ACROSS)])
    old=[carry(root(),A),guide,carry(middle(),A,a),carry(outer(),B,b),carry(hitch(seat),B,b),gusset(a,seat)]
    # The seated three plies. Preserve the actual projecting wisps and rim terminations.
    # Only the entry on the inboard side of the guide changes for the working model.
    full,floss=lines(140.,end,sag,dy,True)
    def portion(pair,limit):
        v,f=pair
        keep=(v[:,0]>limit)
        good=f[keep[f].all(axis=1)]
        index=np.unique(good)
        return v[index],np.searchsorted(index,good).astype('i')
    old.append(portion(full,-31.065))
    nap=portion(floss,-31.065)
    return join(old),nap
@lru_cache(None)
def finger():
    piece,nap=installed()
    # A mortise slipped around the former end. A spade takes its own pin.
    yoke=carry(pad(5.2,1.93,-2.,2.,6.11,2,.38,50),P)
    cheeks=[]
    for d in (1,-1):
        cheeks.append(carry(block([-43.21,14.85,d*4.65],[9.5,7.81,.91],5,.424),O))
        cheeks.append(bearing([-43.161,15.35,d*5.576],Z,.624,1.228))
    cheeks.append(cap_binding(-45.831,6.184,5.734,6,.713,.87))
    cheeks.append(cap_binding(-42.193,6.319,5.534,8,1.738,-.66))
    horn=P+TONGUE
    # Curved horn riveted to the near cheek, upper end carrying the new line.
    top=horn-Z*1.877
    socket=horn+[-.631,-11.095,-2.483]
    stem=bend([socket,top+[-.87,-6.88,-.42],top+[-.65,-3.59,0],top+[0,-.75,0]],43)
    u=np.linspace(.0,1.,len(stem))
    collar=np.exp(-((u-.366)/.074)**2)
    foot=spruce(stem,1.076+.64*(1.-u)**1.4+.127*collar,1.047+.317*(1.-u)**1.42,9.32,sides=30)
    tie=sleeve(stem[16],stem[17]-stem[15],1.323,8,3,.184,axis=Z)
    eye=carry(pad(2.24,.764,-1.08,1.08,-1.67,slot=4,bev=.311,sides=37),top)
    heel=carry(pad(1.826,.511,-1.98,1.436,1.182,slot=2,bev=.213,sides=46),socket,pi/2)
    link=carry(turn([[-.86,.462],[1.492,.46],[1.511,.835],[1.589,.876],
        [1.72,.739],[1.84,.411],[1.85,.106]],3,32,.03),socket)
    footpad=join([heel,link,tie])
    # The running hitch bears on a radiused groove in the bronze pin, in front
    # of the drilled wooden cheek. The screw ends just behind the reverse cheek.
    peg=carry(turn([[-3.13,.17],[-3.096,.88],[-2.866,.82],[-2.77,.724],[-.891,.724],
        [-.827,1.41],[-.789,1.643],[-.641,1.799],[-.531,1.701],[-.417,1.423],
        [-.342,1.309],[-.259,1.2],[-.152,1.131],[-.065,1.102],[0.,1.093],
        [.094,1.103],[.16,1.133],[.261,1.201],[.341,1.309],[.424,1.482],
        [.534,1.711],[.651,1.774],[.763,1.738],[.922,1.639],[1.011,1.301],
        [1.055,1.019],[1.046,.857],[.998,.696],[.997,.067]],11,52,.008),horn)
    mark=bearing(horn+[.17,-.21,1.012],Z,.594,.151,3)
    return join([piece,yoke,*cheeks,foot,eye,footpad,peg,mark]),nap
def ferrule(center,axis,profile,slot=11,squareness=1.,rate=.0034):
    # Slip the lathework over each socket. Keep the opening continuous.
    # Each section walks from behind, up the outside and back down the bore.
    count=56
    t=np.linspace(.0,TAU,count+1)[None,:]
    depth,r=np.array([*profile,profile[0]],dtype=float).T[:,:,None]
    rag=rate*(.63*np.cos(6.*t)+.781*np.sin(3.*t)-.271*np.sin(5.*t))
    local=np.stack([(1.+rag)*r*signed(np.cos(t),squareness),
        (1.+rag)*r*signed(np.sin(t),squareness),depth+rag*r*.51],axis=2)
    radial=local[:,:,:2]
    v=np.gradient(local,axis=0)
    v[0]=v[-1]=(v[0]+v[-1])*.5
    n=unit(np.cross(np.gradient(local,axis=1),v))
    n[:,-1]=n[:,0]=unit(n[:,0]+n[:,-1])
    # Put the texture on the work in spindle coordinates.
    return carry(grid_surface(local,slot,radial,n),center,basis=axis)
@lru_cache(None)
def support():
    """A low, weighted foot, four skew stays and an upright mortised through the block."""
    base=R*[1.,0.,1.]
    a=space_y(-.11)
    pieces=[carry(block([0,4.,0.],[66.4,7.96,53.33],0,1.36),base,basis=a)]
    def add(v):
        v[:,6]+=2451.
    add(pieces[0][0])
    pieces.append(carry(block([0,8.97,0],[61.6,2.08,49.4],0,.91),base,basis=a))
    add(pieces[-1][0])
    # A moulding around the base. Two wood lips catch light on either
    # edge of a single narrow band of hammered brass.
    for y,l,d,h,slot in [(6.49,66.68,53.64,.61,0),(6.97,66.65,53.6,.44,11),(7.49,66.58,53.5,.44,0)]:
        band=carry(block([0,y,0],[l,h,d],slot,.13),base,basis=a)
        if slot==0:add(band[0])
        pieces.append(band)
    # Four hand-peened heads. Seat them outboard of the skew stays, in
    # the plane of the plinth. Each washer has a small flattened arris.
    seats=[]
    for i,(x,z) in enumerate([(-26.66,20.76),(26.62,20.78),(26.67,-20.72),(-26.58,-20.68)]):
        c=base+a@[x,10.,z]
        ring=ferrule(c,UP,[(-.22,2.46),(.028,2.549),(.23,2.566),
             (.31,2.47),(.318,2.176),(.277,2.082),(.316,1.98),(.314,1.441),
             (.19,1.38),(-.231,1.36)],11,.916,.014)
        head=carry(turn([[-1.6,1.232],[.268,1.26],[.309,1.398],[.326,1.813],
             [.417,1.867],[.61,1.735],[.842,1.201],[.909,.65],[.933,.281]],3,26,.036),
             c,basis=space_y(.961*i)@UP)
        parts=join([ring,head])
        seat_radius=np.linalg.norm(parts[0][:,[0,2]]-c[[0,2]],axis=1).max()
        if min(30.8-abs(x),24.7-abs(z))-seat_radius<.934:
            raise ValueError('A washer must be fully on the top face')
        seats.append((c,parts[0][:,:3]))
        pieces.append(parts)
    for s in [-1,1]:
        pt=base+[0,0,s*9.8]
        # Ease the post into the back of the cheek. Leave room on the face
        # for a washer under the hot head of the pin.
        heights=np.array([8.,10.,12.,13.,13.91,14.67,17.84,21.56,25.93,
            30.36,35.,39.,41.,42.91,44.1,45.2,47.3,49.1,50.])
        path=pt+heights[:,None]*Y
        a1=np.interp(heights,[8.,14.,21.,35.,41.,45.,50.],[8.11,7.98,6.81,6.53,7.063,6.891,5.09])
        a2=np.interp(heights,[8.,14.,21.,34.,40.,44.,50.],[7.68,7.717,6.147,5.893,5.51,3.88,3.37])
        pieces+=[spruce(path,a1,a2,7.75+s,.826,sides=32,nick=False),
            carry(pad(7.48,2.468,-3.6,3.6,-5.31,slot=2,bev=.68,sides=43),R+[0,0,s*10.24],pi/2)]
        # A low collar. Bed the wide flange against the top of the foot,
        # then come up in two steps to the rolled edge against the timber.
        foot=base+[0,9.99,s*9.8]
        pieces.append(ferrule(foot,UP,[(-.51,9.06),(.067,9.13),(.423,9.04),
            (.602,8.538),(.907,8.351),(1.593,8.341),(1.713,8.224),(1.923,8.218),
            (2.018,8.353),(2.391,8.412),(2.68,8.354),(2.782,8.182),(2.812,7.32),
            (.0,7.19),(-.53,7.13)],11,.837,.0057))
        pieces.append(ferrule(foot,UP,[(.716,8.452),(.795,8.488),(1.516,8.455),
            (1.604,8.391),(1.623,8.07),(.782,8.065)],4,.848,.0031))
        spindle=np.diag([1,s,s])
        pieces.append(ferrule(R,spindle,[(13.649,5.601),(13.924,5.684),
            (14.131,5.571),(14.262,5.231),(14.213,5.12),(14.17,4.935),
            (14.21,4.752),(14.353,4.592),(14.368,4.023),(14.22,3.713),
            (13.717,3.731)],11,1.,.017))
        pieces.append(ferrule(R,spindle,[(13.91,4.952),(14.214,4.99),(14.236,4.842),
            (14.104,4.781),(13.907,4.801)],4,1.,.009))
        for d in (-1,1):
            bot=base+[d*22.8,7.28,s*14.]
            top=base+[0,37.,s*10.]
            stay=pole(bot,top,3.67,2.71,d*17.+s,18)
            # Require a separating plane between each skew brace and each
            # complete fastener, right down to the buried end of the shank.
            xyz=stay[0][:,:3]
            axis=unit(top-bot)
            for c,metal in seats:
                along=unit(c-bot-((c-bot)@axis)*axis)
                gap=np.min(metal@along)-np.max(xyz@along)
                if gap<.32:
                    raise ValueError('Fastener too close to a brace '+str(gap))
            pieces.append(stay)
        pieces.append(carry(turn([[9.,3.12],[13.892,3.28],[14.166,3.76],[14.338,3.984],
            [14.461,3.914],[14.761,3.54],[14.998,2.971],[15.314,1.72],[15.42,.772]],3,51,.031),R,basis=spindle))
    pieces.append(bearing(R,Z,2.43,29.46))
    return join(pieces)
@lru_cache(None)
def backbone():
    # A broad leading beam with a slender tension brace. Pin to pin.
    axis=W-R
    path=bend([R+axis*.035,R+axis*.312+[0.,7.2,-4.1],W-axis*.25+[0.,4.,-3.],W-axis*.037],83)
    u=np.linspace(0,1,len(path))
    h=6.81-2.71*u+1.73*np.cos(5.4*u)-1.*np.sin(5.14*u)
    length=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    pieces=[spruce(path,h,5.1-1.6*u,1.13,.812,sides=28,bites=[(length[16],3.2,.032)]),carry(pad(8.3,2.551,-5.81,5.81,7.97,2,.65,56),R)]
    path2=bend([R+.057*axis,R+axis*.344+[0.,-23.,4.],R+axis*.701+[0,-23.8,5.88],W-.033*axis],64)
    pieces.append(spruce(path2,2.71+.74*np.cos(np.linspace(.24,5.8,64)),2.73,20.15))
    for j in (11,31,53):
        k=round(j*82/63)
        pieces+=[pole(path2[j],path[k],1.43,1.81,k*.3,14)]
    for k in (16,70):
        pieces+=[sleeve(path[k],path[k+1]-path[k-1],h[k]*.813,6,7,.36)]
    pieces.append(carry(turn([[-8.,2.51],[-7.46,4.26],[-6.77,5.31],[6.34,5.11],[7.91,3.79],[8.26,2.61]],3,40,.031),W))
    # The axle passes through a dished cheek. Its peened front just clears the ring.
    pieces.append(carry(turn([[5.72,1.74],[6.71,6.27],[7.38,6.46],[7.79,6.194],
        [7.846,5.88],[7.763,5.51],[7.897,4.26],[8.22,4.01],[8.43,3.418],[8.15,2.76],
        [7.73,2.57],[6.32,2.43]],11,55,.016),W))
    pieces.append(carry(turn([[6.81,2.41],[8.24,2.644],[8.86,2.52],[9.19,2.14],[9.427,1.443],[9.56,.147]],3,47,.034),W))
    return join(pieces)
@lru_cache(None)
def forearm():
    # Branch of the sling. A fixed horn carries the grooved return block.
    curve=bend([W,W+[36.,2.,62.],P+[-49.,9.,-2.6],P+[-6.,0.,0.]],94)
    u=np.linspace(0.,1.,len(curve))
    w=4.57-1.94*np.sin(2.71*u)+.56*np.cos(4.11*u)
    w+=1.123*np.exp(-((u-.78)/.056)**2)
    dist=np.r_[0.,np.linalg.norm(np.diff(curve,axis=0),axis=1).cumsum()]
    pieces=[spruce(curve,1.17*w,w,47.,axis=X*.55+Z,sides=32,bites=[(dist[81],2.18,.038)])]
    for s in (1,-1):
        pieces.append(carry(pad(6.35,1.98,2.17,4.94,-7.41,2,.51,47),P,basis=np.diag([1,s,s])))
    pieces.append(carry(pinhead(4.986,1.696),P))
    pieces.append(carry(turn([[-8.91,5.61],[-5.,8.174],[4.79,8.23],[8.,5.64]],0,44,.022),W))
    g=P+DRUM
    base=curve[73]
    # The toe of the horn is housed in a broader part of the spar.
    # Feed its lower section into the mortise before turning up to the wheel.
    parts=bend([base,base+[-.88,3.78,4.7],g+[-1.43,-10.,-4.4],g+[0.,0.,-2.43]],52)
    r=np.linspace(0.,1.,52)
    foot=(1.-r)**2*(1.-np.exp(-(r/.107)**2))
    pieces.append(spruce(parts,2.1+2.03*foot,1.861+1.49*foot,15.2,sides=36,axis=X))
    # A dark cross pin with a lip of beaten copper on the near cheek.
    x=unit(curve[75]-curve[71])
    y=unit(np.cross(Z,x))
    z=np.cross(x,y)
    seat=np.stack([x,y,z],1)
    p=base+1.643*x-1.814*y
    cheek=turn([[.76,.679],[2.31,.783],[2.88,1.068],[3.427,1.137],
        [3.761,1.106],[3.894,1.038],[3.975,.84],[3.81,.813],
        [3.785,.736],[3.604,.624]],11,49,.016)
    bolt=turn([[-3.952,.146],[-3.79,.74],[3.691,.732],[3.927,.712],
        [4.074,.643],[4.173,.479],[4.216,.163]],3,43,.044)
    pieces.extend([carry(cheek,p,basis=seat),carry(bolt,p,basis=seat)])
    pieces.extend([carry(pad(3.51,.88,-.73,.748,-3.17,2,.21,42),g-Z*2.45,pi/2),bearing(g,Z,.804,6.76)])
    pieces.append(carry(turn([[1.18,1.431],[1.72,1.483],[2.2,1.261],[2.509,.77],[2.514,.36]],3,32,.07),g))
    # The short take-up comes from a single turn on the staff of the block.
    foot=P+WINCH
    pieces.append(pole(curve[62],foot-Z*1.76,2.24,1.34,19.5,19,axis=X))
    pieces.append(bearing(foot-Z*1.21,Z,.711,5.97,4))
    pieces.append(carry(turn([[1.03,.818],[1.17,1.008],[1.43,1.076],[1.654,.859],[1.814,.271]],3,32,.033),foot))
    for k in (23,54):
        pieces.append(sleeve(curve[k],curve[k+1]-curve[k-1],w[k]*1.022,8,n=6,tw=.315,axis=X+Z))
    k=81
    d=unit(curve[k+1]-curve[k-1])
    f=unit(np.cross(X*.55+Z,d));z=np.cross(d,f)
    u=np.linspace(0.,1.,873)
    a=u*TAU*6+.31
    centre=curve[k]+(3.64*(u-.5)+.026*np.cos(3.282*a))[:,None]*d
    path=centre+np.outer(signed(np.cos(a),.82)*(1.17*w[k]+.14),f)+np.outer(signed(np.sin(a),.82)*(w[k]+.18),z)
    pieces.append(braided(path,centre,.321,1.18,pitch=1.683))
    return join(pieces)
@lru_cache(None)
def intake():
    # Outer edge left dark. Only the inner arris has been filed bright.
    return turn([[-1.19,.67],[-1.17,2.134],[-.98,2.41],[-.84,2.52],[-.703,2.478],
        [-.51,2.01],[-.39,1.88],[-.184,1.782],[.0,1.749],[.156,1.786],[.31,1.84],
        [.42,2.11],[.554,2.489],[.773,2.554],[.991,2.491],[1.067,2.21],
        [1.,1.978],[1.163,1.27],[1.174,.61]],11,56,.017)
@lru_cache(None)
def sheave():
    # Two rounded flanges, dark trough, flush bronze stake and oil slot.
    parts=[turn([[-1.44,1.233],[-1.41,3.145],[-1.31,3.44],[-1.13,3.619],[-.844,3.62],[-.62,3.53],[-.397,3.069],[-.261,2.962],[-.149,2.891],[0,2.861],[.148,2.891],[.263,2.961],[.397,3.069],[.62,3.53],[.844,3.62],[1.13,3.619],[1.3,3.462],[1.437,3.236],
        [1.54,3.071],[1.546,2.986],[1.524,2.832],[1.476,2.786],[1.395,2.761],
        [1.369,2.673],[1.429,2.626],[1.486,2.599],[1.445,2.267],[1.44,1.769],
        [1.526,1.601],[1.635,1.526],[1.711,1.363],[1.645,1.116]],11,96,.006)]
    # Three uneven staking dimples. The larger has a wiped brass lip.
    for i in (0.,2.12,4.57):
        c=1.977*np.array([cos(i),sin(i),0])+[0.,0.,1.443]
        if i==0.:
            parts.append(bearing(c,Z,.483,.291,4))
            parts.append(bearing(c+Z*.121,Z,.392,.347,11))
            parts.append(bearing(c+Z*.217,Z,.269,.181,13))
        else:
            parts.append(bearing(c,Z,.342,.174,13))
            parts.append(bearing(c+Z*.051,Z,.268,.244,4))
    return join(parts)


def drive(q,bow,pay):
    length,bow,a,b,h,lug,peg=spool(q,delta_of_bow(bow))
    drum=np.array([DRUM+PITCH*radial(ang) for ang in np.linspace(AL,a,73)])
    entry=np.linspace(FALL,drum[0],121)
    # Spend the draw under the collar of a fixed axle at the intake.
    omega=pay/BOBBIN
    u0=np.linspace(0.,1.,217)
    phi=AL+(1.413+omega)*(1.-u0)
    coilR=BOBBIN-.62*np.exp(-(u0/.061)**2)
    loading=WINCH+coilR[:,None]*np.stack([np.cos(phi),np.sin(phi),np.zeros_like(phi)],1)
    cap=np.array([peg+CAPSTAN*radial(ang) for ang in np.linspace(b,q+HITCH,94)])
    u=np.linspace(0.,1.,337)
    slope=unit(lug-h)
    side=np.cross(slope,Z)
    def hang(u):
        return h+(lug-h)*u[:,None]+side*(4.*u*(1.-u)*bow)[:,None]
    shaft=hang(u)
    arc=np.r_[0.,np.linalg.norm(np.diff(shaft,axis=0),axis=1).cumsum()]
    # Tight return. The buried side takes two and a half turns round the part under load.
    k=np.linspace(0.,1.,191)
    helical=TAU*k*2.84
    f=np.interp(arc[-1]-3.44-2.23*k,arc,u)
    pt=hang(f)
    tangent=unit(-np.gradient(pt,axis=0))
    trans=np.cross(tangent,Z)
    coil=pt+.652*(trans*np.cos(helical[:,None])+Z*np.sin(helical[:,None]))
    t=radial(q+HITCH-pi/2.)
    bridge=bend([cap[-1],cap[-1]+1.437*t,coil[0]+tangent[0]*.731,coil[0]],31)
    knot=bend([coil[-1],coil[-1]+trans[-1]*.603+Z*.27,coil[-1]-.73*tangent[-1]+side*1.25+Z,coil[-1]-1.36*tangent[-1]+side*1.643+Z*.772],28)
    path=np.concatenate([loading[:-1],entry[:-1],drum[:-1],shaft[:-1],cap[:-1],bridge[:-1],coil[:-1],knot])
    thick=np.full(len(path),.337)
    thick[-len(knot):]*=np.linspace(1.,.71,len(knot))
    inlet=float(np.linalg.norm(np.diff(loading,axis=0),axis=1).sum())
    silk=cord(path,thick,1.746,6,pay-inlet)
    silk.append(carry(intake(),WINCH,omega))
    silk.append(carry(sheave(),DRUM,pay/PITCH))
    # A short alizarin tally in the lay, measured from the intake including the changing contact arc.
    u1=np.linspace(.0,1.,83);turns=u1*TAU*3.43
    st=np.interp(16.06-pay+PITCH*(a-ANGLE0)+1.85*u1,arc,u)
    stripe=hang(st)+side*(.391*np.sin(turns))[:,None]+.391*Z*np.cos(turns)[:,None]
    silk.append(cable(stripe,.124,8,7,station_offset=512.,axis=slope))
    # Track the same bundle of silk from the looser state through full draw.
    # Lay a few short bare fibres into the twist instead of lifting the whole edge.
    range_on_run=np.linspace(8.16,37.34,359)-pay+PITCH*(a-ANGLE0)
    if range_on_run[0]<=.0 or range_on_run[-1]>=arc[-1]:
        raise ValueError('Nap crossed the sheave')
    shot=hang(np.interp(range_on_run,arc,u))
    nap=fluff(shot,.322,.391,126,92071,0.,True)
    for i,run,hand,size in [(68,.424,-1.,.021),(116,.383,1.,.018),(161,.643,1.,.025),
            (182,.449,-1.,.031),(226,.573,1.,.019),(296,.479,1.,.021)]:
        silk.append(beard(shot,i,run,hand,6,size))
    # The laid cord divides at the cut. Only a few untwisted ends escape.
    v=unit(knot[-1]-knot[-2])
    t=np.linspace(0.,1.,18)
    wide=unit(np.cross(v,Z))
    for i in range(8):
        a0=i*2.392-.077
        n=wide*cos(a0)+np.cross(wide,v)*sin(a0)
        fray=knot[-1]+np.outer((.476+.183*sin(1.81*i))*t-.206,v)
        fray+=np.outer(.122+.123*t+.132*np.sin(t*3.93+.81*i)*t,n)
        fray+=np.outer(.181*sin(i*4.214)*t*t,wide)
        silk.append(cable(fray,(.053-.008*sin(a0*2.33))*(1.-.791*t),6,6,axis=wide))
    # Expose fixed material points and the length actually put round the two radii.
    contact=np.vstack((drum,cap))
    measured=np.linalg.norm(np.diff(np.vstack([drum[:-1],shaft[:-1],cap]),axis=0),axis=1).sum()
    witness=np.array([length,measured,DHOME-pay,length-(DHOME-pay),a,b])
    return carry(join(silk),P),carry(nap,P),on(np.array([h,shaft[168],lug,stripe[len(stripe)//2]]),P,np.eye(3)),witness
# A rest chart for the inherited timbers. E13 was a planar assembly.
# Its common axle depth was constant. In this model the axle itself
# rolls, so that world Z no longer belongs to the wood. Preserve all the
# old stations, including the transverse one, at the original mesh knots.
@lru_cache(None)
def wood_register():
    oak,nap=finger()
    x=y=height=0
    spare=4
    blocks=[]
    record=[]
    for v0,f in (oak,forearm()):
        v=v0.copy()
        # Group row pairs of the original gridded stock. A cap has its
        # own end-grain chart, outside this address range.
        mat=v[:,8]
        grid=((mat==2)|((mat==0)&(v[:,6]<701.)&(v[:,2]>-15.9)))
        side=(f[:,1]==f[:,0]+1)&(f[:,2]>f[:,0]+2)
        loc=np.flatnonzero(side&grid[f[:,0]])
        starts=f[loc,0]
        stride=f[loc,2]-starts
        adjacent=(np.diff(stride)==0)&(np.diff(starts)>0)&(np.diff(starts)<3)
        owned=np.zeros(len(v),bool)
        for ids in np.split(loc,np.flatnonzero(~adjacent)+1):
            if not len(ids):continue
            start=f[ids[0],0]
            width=int(f[ids[0],2]-start)
            rows=1+len(ids)//(width-1)
            a=np.arange(start,start+width*rows).reshape(rows,width)
            s=a[:-1,:-1].ravel()
            if (len(s)!=len(ids) or not np.array_equal(f[ids],s[:,None]+[0,1,width])
                or not np.array_equal(f[ids+1],s[:,None]+[width,1,width+1])):
                raise ValueError('Unregistered shape in the walnut')
            if not np.all(grid[a]) or np.any(owned[a]):raise ValueError('Grain chart overlaps a cut')
            owned[a]=True
            if x+width+spare*2>512:
                x=0;y+=height;height=0
            if y+rows+spare*2>880:raise ValueError('Walnut chart too long')
            rect=v[a]
            # Integer stock, local U and V, axial station and fibre
            # direction. Keep the old charts at their original pitch.
            cell=np.where(rect[:,:,8]==2.,24.,128.)
            board=np.floor(rect[:,:,6]/cell+.5)
            u=rect[:,:,6]-board*cell
            w=rect[:,:,7]
            z=rect[:,:,2]
            vertical=np.where(rect[:,:,8]==2.,board==3.,(board>2.5)&(board<5.5))
            end=np.abs(np.where(vertical,rect[:,:,4],rect[:,:,3]))
            stations=np.stack([u,w,z],axis=-1)
            quant=np.rint(stations*[640.,2048.,2048.]).astype('i')+32768
            if quant.min()<0 or quant.max()>65535 or board.min()<-64 or board.max()>191:
                raise ValueError('Out of bounds material station')
            coded=np.empty((rows,width,8),'u1')
            coded[:,:,:6:2]=quant//256
            coded[:,:,1:6:2]=quant%256
            coded[:,:,6]=board+64.
            coded[:,:,7]=np.rint(np.clip(end,0.,1.)*255.)
            decoded=(coded[:,:,:6:2].astype('i')*256+coded[:,:,1:6:2]-32768)/[640.,2048.,2048.]
            residual=abs(stations-decoded)
            if np.any(residual.max(axis=(0,1))>[.000782,.000245,.000245]):
                raise ValueError('Changing a material station')
            blocks.append((x,y,np.pad(coded,((spare,spare),(spare,spare),(0,0)),mode='edge')))
            v[a,6]=-128.-x-spare-np.arange(width)[None,:]
            v[a,7]=y+spare+np.arange(rows)[:,None]
            height=max(height,rows+spare*2)
            x+=width+spare*2
        # Any remnant must be the fan of the closed, rounded tip.
        if np.any(grid&(~owned)&(abs(v[:,6]-295.5)>.001)):
            raise ValueError('Unmapped part of the walnut')
        # Turned shell of the wrist at W. A complete local surface.
        lathe=(mat==0)&(v[:,2]<-15.9)&(v[:,6]>-33.)&(v[:,6]<64.)
        v[lathe,6]+=2519.
        if not np.array_equal(v[:,:6],v0[:,:6]):raise ValueError('Changed vertices in the register')
        record.append((v,f))
    return (*record,nap,blocks)
def grain_texture(atlas):
    for x,y,b in wood_register()[3]:
        h,w=b.shape[:2]
        atlas[3216+y:3216+y+h,x*8:(x+w)*8,0]=b.reshape(h,w*8)

@lru_cache(None)
def witness_wood():
    prepared=wood_register()[0][0]
    raw=finger()[0][0]
    ids=[]
    whole=(raw[:,8]==.0)&(prepared[:,6]<-120.)&(raw[:,2]>.0)
    choices=np.flatnonzero(whole)
    # Five knots on the root, middle, point and guide. Keep the original
    # transverse station for comparison to the moving depth in the shop.
    for x,y in ((-24.,1.34),(-37.61,3.1),(139.4,.14),(269.23,.07),(662.59,.43)):
        near=((raw[choices,6:8]-[x,y])**2).sum(axis=1)
        j=choices[np.argmin(near)]
        ids.append(j)
    return np.array(ids)-len(raw),raw[ids][:,[6,7,2]],prepared[ids,6:8]
def build_fore(k):
    w,p,b,arm,lift,foot,q,bow,pay=k
    solid,face,nap,_=wood_register()
    spt,burr,r,ledger=drive(q,bow,pay)
    pieces=[support(),carry(backbone(),R-b@R,basis=b),carry(face,p-arm@P,basis=arm),carry(spt,p-arm@P,basis=arm),carry(solid,foot,basis=lift)]
    wisps=join([carry(nap,foot,basis=lift),carry(burr,p-arm@P,basis=arm)])
    return join(pieces),wisps,on(r,p-arm@P,arm),ledger
