"""Coastal grade. Height, wind transport, compression and tool marks live
in the sand, with a dry, roughly decimetre toe and a firmer block heel."""
from firstflight import *
GRADE=5.37*D
SKY=arr([.0,cos(GRADE),sin(GRADE)])
SUN=unit([1.143,.746,1.017])
POST=arr([-2.386,.0,-23.94])
STEPZ=1.508
def fadev(a,b,q):
    v=np.clip((q-a)/(b-a),.0,1.)
    return v*v*(3.-2.*v)
def soft(q):return np.exp(-np.minimum(32.,q*q))
def printground(x,z,height,soil,pile):
    rng=np.random.default_rng(19031214)
    def portion(a,b,d=.261):
        i=np.searchsorted(z[:,0],[b-d,b+d])
        j=np.searchsorted(x[0,:],[a-d,a+d])
        return np.s_[i[0]:i[1],j[0]:j[1]]
    def tread(a,b,angle,hand,fatigue,size):
        ss=portion(a,b)
        xx=x[ss]-a;zz=z[ss]-b
        u=(xx*cos(angle)+zz*sin(angle))*hand/size
        v=(xx*sin(angle)-zz*cos(angle))/size
        shift=.005*np.sin(25.*v+.21)-.0032*soft((v+.021)/.032)
        u+=shift
        tat=.063*np.sin(102.*u+87.*v+79.*b)+.033*np.cos(296.*v-139.*u+46.*b)
        toe=((abs((v-.055)/.095)**2.43)+(abs(u/(.053+.007*np.sin(28.*v)))**2.31))**.427+tat
        heel=(abs((v+.103)/.044)**3.71+abs((u-.002)/.047)**3.19)**.299+tat*.541
        arch=np.hypot((v+.049)/.067,(u+.022)/.028)
        rng0=rng.uniform(.0,TAU)
        sink=.69+.317*rng.random()
        sole=1.-fadev(.736,1.26,toe)
        back=1.-fadev(.849,1.152,heel)
        instep=1.-fadev(.68,1.41,arch)
        r=np.minimum(toe,heel)
        q=np.maximum(np.maximum(sole,back),.414*instep)
        noise=np.cos(97.*v+32.*u+rng0)*np.sin(74.*u+67.*v-rng0)
        push=soft((r-1.246)/.227)*(1.-q)*(.816+.247*noise-.153*np.sin(v*53.+rng0))
        drag=soft((v+.15)/.061)*soft((u-.005)/.062)
        comp=np.maximum(sink*sole*(.78+.17*np.sin(16.*v)+.109*noise),1.07*back)
        lip=soft((v-.151)/.023)*soft((u+.011)/.069)
        # Pressure reduces the height of preceding marks. The worn edge
        # of the later heel cuts back through the older toe.
        relief=-.0267*comp-.0081*instep+.0123*push-.0047*drag+.0113*lip
        height[ss]=height[ss]*(1.-q*fatigue*.817)+relief*fatigue
        soil[ss]=np.maximum(soil[ss]*(1.-q*.611),fatigue*(comp+.267*instep+.113*noise*q))
        pile[ss]=pile[ss]*(1.-q)+fatigue*(push+.803*lip+.31*drag)
    # Two runners came this way on different days. They were put down
    # and lifted again. On the right a corner of one snagged.
    for side in [-1.,1.]:
        u=x-side*(1.239+.052*np.sin(1.381*z+.433*side)+.029*(z+11.))
        if side>0.:u+=.176*soft((z+13.192)/.683)+.207
        line=u-.0074*np.cos(18.7*z)-.0026*np.cos(67.*z)
        tail=fadev(-17.3-.46*side,-13.6-.47*side,z)*(1.-fadev(-10.04,-5.671+.983*side,z))
        tail*=np.clip(.773+.241*np.sin(4.7*z+.167*side)+.148*np.sin(11.3*z)-.653*soft((z+11.94+side)/.42),0.,1.)
        trench=soft(line/.035)*tail
        score=soft((line-.013)/.009)*tail
        push=soft((line+.051)/.027)*tail
        height+=-.0197*trench+.012*push-.0023*score
        soil+=.738*trench+.283*score
        pile+=.861*push
    for i in range(19):
        side=1 if i%2 else -1
        a=.667+.105*side+.024*np.sin(i*.61)
        b=-17.991+i*.581+.056*rng.normal()
        tread(a,b,pi-.143*side+.092*rng.normal(),side,.436+.12*rng.random(),1.021)
    for i in range(10):
        side=1 if i%2 else -1
        a=-1.64+.194*i+.11*side
        if abs(a)<.237:continue
        b=-9.628-.527*i+.051*side
        tread(a,b,.33+.11*side+.067*rng.normal(),side,.612+.13*rng.random(),.951)
    for sign in [-1.,1.]:
        z0=-4.536 if sign<0. else -10.87
        for i in range(24 if sign<0. else 12):
            foot=1 if i%2 else -1
            a=sign*(.706+.027*np.sin(.74*i)+.073*np.cos(.363*i))+.106*foot+.047*rng.normal()
            b=z0-i*.617+.041*rng.normal()
            tired=.873+.161*rng.random()-.341*(i%5==1)
            tired*=1.-float(fadev(16.18,19.33,-b))*.832
            var=.178*foot+.132*rng.normal()+sign*.036
            tread(a,b,var,foot,tired,1.+.036*sign)
    # Slide towards the third sleeper, then a small change of mind.
    tread(.653,-12.23,-.476,-1.,.863,1.018)
    tread(-.702,-13.619,.543,1.,.984,1.046)
    tread(-.514,-13.3,.769,-1.,.956,1.046)
    for i in range(13):
        for side in [-1.,1.]:
            a=.39*side+.031*sin(1.64*i)
            b=.316-i*STEPZ
            ss=portion(a,b,.338)
            xx=x[ss]-a;zz=z[ss]-b
            wind=.031*np.sin(19.*xx+24.*zz)+.017*np.sin(47.*xx-13.*zz)
            h=soft((xx-.029*side)/.154)*soft((zz+.025+wind)/.137)
            size=.031+.017*sin(4.73*i+1.57*side)
            if i==8 and side<0.:size=.069
            height[ss]+=size*h
            pile[ss]+=h*.581
    return height,soil,pile
# Worn grade levels off below the shoulder. Neither the new lip nor the
# scours reach the actual tip and skid trajectories.
def dunes(x,z):
    x,z=np.broadcast_arrays(x,z)
    s=.853*x+.522*z
    w=-.522*x+.853*z
    edge=np.maximum(abs(x)-9.44,np.maximum(-z-51.7,z-4.93))
    beyond=fadev(.0,12.31,edge)
    shelf=-16.7-np.tan(GRADE)*z
    # End on a low foreshore, leaving the level camp far below the grade.
    # The broken line of the coast is nearer perpendicular to camera here.
    coast=.586*x-.81*z-5.1*np.sin(.051*z)-3.14*np.cos(.019*x+.058*z)
    plane=fadev(53.,153.,-z)
    end=fadev(42.,137.,abs(x))
    h=1.-(1.-end)*(1.-plane)
    a=.8*x+.60*z+7.13
    b=.60*x-.80*z+3.42
    bank=-.164+(.103*np.sin(.93*s+.32*w)+.068*np.cos(.17*s-.844*w)+.047*np.cos(.403*w+.151*s))
    swell=.93*np.cos(.115*s-.033*w)+.746*np.cos(.171*s+.106*w)+.42*np.cos(.284*w+.156*s)
    hollow=-.76*soft((x-27.+.457*z+3.11*np.sin(.127*z))/8.15)*soft((z+31.)/16.5)
    # Wind has taken a hollow on the left of the edge. Steeper on the lee
    # side. Separate tongues overlap, one side cut back at the foot.
    arc=x-15.6+1.482*np.sin(.237*z)+.19*z+.447*np.cos(.448*z)
    lip=soft(arc/np.where(arc<0.,4.59,1.979))*(1.91+.571*np.sin(.264*z)+.22*np.cos(.455*z))*soft((z+38.)/17.32)
    scour=-.591*soft((arc-3.252)/2.813)*soft((z+35.)/21.42)
    ridge=z+63.7-.144*x+.672*np.sin(.274*x)+.883*np.cos(.381*x)
    edgecap=soft(ridge/np.where(ridge<0.,8.4,4.391))*(1.33+.626*np.cos(.192*x)+.317*np.sin(.343*x))
    wall=2.47*soft((x-12.-.14*z)/12.9)*soft((z+79.8)/21.4)+2.11*soft((x-67.+.406*z)/23.)*soft((z+23.6)/17.)
    # Two unequal eroded sides of the downhill view. The hollow leads
    # to a pocket of lighter sand between the hangar and rail.
    g=b-72.12-6.3*np.sin(a*.074)+1.21*np.sin(.341*a)+2.62*np.sin(.161*a)
    cap=soft(g/np.where(g>.0,16.7,6.18))
    notch=1.-.783*soft((a-2.71)/11.3)
    ridge2=cap*(2.27+.693*np.sin(.191*a)+.778*np.cos(.095*a))*notch
    far=.17+.37*np.cos(.0281*z-.017*x)+.312*np.sin(.042*x+.037*z)
    grass=.059*np.sin(.541*x-.42*z)+.029*np.cos(.861*z+.29*x)
    hm=(1.-h)*(.802*swell+bank-.14)+h*(shelf+far+.337*swell+grass)
    around=1.-fadev(16.,45.,np.hypot(x-178.,z+225.))
    shoulder=3.19*soft((a+23.)/13.22)*soft((b-61.4)/13.44)+2.21*soft((a-38.17)/19.6)*soft((b-75.4)/22.14)
    shoulder+=2.69*soft((a-13.-.083*b)/15.2)*soft((b-48.3)/11.3)
    dune0=hm+lip+scour+edgecap+hollow+wall+ridge2+shoulder
    wash=soft((a-.037*b+1.6*np.sin(.193*b))/(5.32+.03*np.maximum(b,0.)))
    dip=fadev(13.,41.,b)*(1.-fadev(70.,145.,b))
    delta=np.maximum(.0,dune0-.127)
    scoop=1.681*dip*wash
    upland=beyond*(dune0-delta*wash*dip*.998-scoop)
    hm=upland*(1.-around)+around*(shelf+.092+.073*np.sin(.76*x+.861*z)+.049*np.cos(.77*z-.166*x))
    sea=fadev(314.,328.,coast)
    return hm*(1.-sea)+(shelf-1.711)*sea,sea
def dune(x,z):return dunes(x,z)[0]
def combs(x,z):
    # Nearest ribs: the near-vertical face breaks over a more gradual
    # windward side. Leave broad untouched lengths and three hollows.
    a=.853*x+.522*z
    b=-.522*x+.853*z
    lean=.386*np.sin(1.58*a+.957*b)+.136*np.sin(4.1*a-1.81*b)
    q=5.31*b+.859*np.sin(2.453*b+.48*a)+.78*lean+.116*np.sin(1.92*x+3.21*z)
    f=np.cos(TAU*q)-.343*np.sin(2.*TAU*q)+.12*np.sin(3.*TAU*q)
    spread=fadev(-.288,.617,np.sin(1.091*a-.242*b)+np.sin(1.166*b+.342*a)-.23)
    return f*spread
def patch(x,z,close=False):
    h,water=dunes(x,z)
    depth=np.zeros_like(x)
    ridge=np.zeros_like(x)
    if close:
        h0,depth,ridge=printground(x,z,h.copy(),depth,ridge)
        guard=fadev(.0,.481,np.minimum(2.217-abs(x),np.minimum(2.13-z,21.138+z)))
        h=h+(h0-h)*guard
        ridge*=guard
        depth*=guard
        ripple=combs(x,z)
        h+=ripple*.00493*guard*(1.-np.clip(.843*depth+ridge,.0,1.))*fadev(.133,.91,abs(x))
        h+=.0021*guard*np.sin(11.*x-7.59*z)*np.sin(21.*x+19.*z)
    else:
        # Gradual, irregular ridges away from the footpath.
        b=-.522*x+.853*z
        a=.853*x+.522*z
        ramp=fadev(2.217,3.803,abs(x))*(1.-fadev(16.,23.,abs(x)))*(1.-fadev(23.,34.,-z))
        mound=np.clip(.42+.238*np.sin(2.24*a+1.561*b)+.381*np.cos(1.2*a-.31*b),0.,1.)
        phase=TAU*(2.38*b+.339*np.sin(.622*b+.719*a)+.047*np.sin(3.41*x+3.611*z))
        h+=ramp*mound*(.009*np.sin(phase)-.0031*np.sin(2.*phase+.033))
    p=np.stack([x,h,z],axis=-1)
    uv=np.stack([depth,ridge-water*2.],axis=-1)
    return grid(p,0,uv)
def mesh(x,z,close=False):
    a,b=np.meshgrid(x,z)
    return patch(a,b,close)
def plate():
    # Tile boundaries have a common coarser edge. The bed is never
    # doubled. Resolution follows the distance to visible work.
    x=np.linspace(-2.217,2.217,449)
    z=np.linspace(-21.138,2.13,1927)
    near=np.linspace(-21.138,2.13,359)
    side=np.r_[np.linspace(2.217,12.412,139),np.linspace(12.51,24.41,72),np.linspace(24.6,49.,91),np.linspace(49.6,101.,49),np.linspace(103.,367.,82),[503.,616.]]
    far=np.r_[-side[:0:-1],np.linspace(-2.217,2.217,71),side[1:]]
    land=mesh(x,z,True)
    edge=np.r_[np.linspace(-562.,-283.,30,endpoint=False),np.linspace(-283.,-189.,111,endpoint=False),np.linspace(-189.,-83.,65,endpoint=False),np.linspace(-83.,-46.,114,endpoint=False),np.linspace(-46.,-21.138,99)]
    return stack([land,mesh(side,near),mesh(-side[::-1],near),mesh(far,edge),mesh(far,np.r_[np.linspace(2.13,18.071,69),np.linspace(18.41,41.,48),np.linspace(42.,123.,52)])])
def dome():
    ph,lat=np.meshgrid(np.linspace(-pi,pi,57),np.linspace(-.45,1.521,23),indexing='ij')
    u=np.stack([np.cos(ph)*np.cos(lat),np.sin(lat),np.sin(ph)*np.cos(lat)],2)
    return grid(u*917.+ORIGIN,14,np.stack([ph,lat],2),-u)
def track():
    g=[]
    # Four carried lengths of timber with a narrow, blued running surface.
    t=np.linspace(-18.006,.898,5)
    for i in range(4):
        z1=t[i]+.004;z2=t[i+1]-.004
        g.append(tube([.0,.087,z1],[.0,.087,z2],.124,.103,7,Y,.043))
        g.append(tube([.0,.139,z1],[.0,.139,z2],.07594,.016,6,Y,.078))
        for s in [-1.,1.]:
            k=arr([s*.063,.103,z2])
            if i!=3:
                g.append(box(k,[.017,.052,.287],3))
                for dv in [-.117,-.046,.063,.123]:
                    g.append(screw(k+.009*s*X+dv*Z,.0115,s*X,3,1.17,False))
        for z in np.arange(z1+.153,z2,.245):
            g.append(pin([.0,.145,z],[.0,.1474,z],.0073,3,6))
    for i in range(13):
        z=.316-i*STEPZ
        theta=.022*sin(17.31*i)
        c=arr([.031*sin(i*1.64),.0146,z])
        g.append(box(c,[.868+.123*sin(i*4.6),.046,.124],7,spin(theta)))
        for s in [-1.,1.]:
            x=s*(.37+.031*cos(i*4.25))
            p=c+x*X+.012*Y
            g.append(pin(p-.019*Y,p+.041*Y,.021,2,6))
            g.append(pin(p+Y*.031,p+Y*.046,.0163,8,6))
            g.append(box(c+.081*s*X+Y*.042,[.043,.058,.051],3))
    for z in [-17.641,-12.36,-6.1,-3.021]:
        for k in [-1.,1.]:
            # Scrubbed witness on the ground beside the blade.
            g.append(box([k*.32,.013,z],[.317,.03,.089],7,spin(.112*k)))
            g.append(box([k*.347,.028,z],[.038,.004,.087],10,spin(.112*k)))
    x=POST
    g.append(batten(x-.111*Y,x+.702*Y,.021,7,9))
    g.append(pin(x+.552*Y,x+.606*Y,.0236,10,10))
    g.append(pin(x+.624*Y,x+.664*Y,.022,9,9))
    return stack(g)
def tufts():
    rng=np.random.default_rng(4947);bits=[]
    for ix in range(8):
        n=276
        xx=rng.uniform(-27.51,45.7,(n,1))
        zz=rng.uniform(-78.3,3.9,(n,1))
        if ix in (0,1,2,7):
            zz=rng.uniform(-57.7,-20.54,(n,1))
            xx=14.1-1.482*np.sin(.237*zz)-.19*zz-.447*np.cos(.448*zz)
            xx+=rng.normal(.0,.7,(n,1))+.811*np.cos(zz)
            if ix==0:xx+=1.934
        if ix in (3,6):
            zz=rng.normal(-61.7,1.47,(n,1))
            xx=rng.uniform(-5.,34.7,(n,1))
            zz=zz+.144*xx-.672*np.sin(.274*xx)-.883*np.cos(.381*xx)
        # Keep release, clearance and the blade path bare.
        bias=xx<.0
        xx=np.where((abs(xx)<10.42)&(zz>-53.),np.where(bias,-1.,1.)*(10.481+np.abs(xx)),xx)
        ct=8
        x=(xx+rng.normal(0.,.127,(n,ct))).ravel()
        z=(zz+rng.normal(0.,.142,(n,ct))).ravel()
        p=np.stack([x,dune(x,z)-.079,z],1)
        v=np.linspace(.0,1.,5)[None,:];k=len(x)
        ph=rng.uniform(-pi,pi,(k,1));s=rng.uniform(.069,.193,(k,1))
        height=.148+rng.random((k,1))**1.65*.478
        a=ph*.61-.776
        b=s*v**1.421
        c=p[:,None]+np.stack([np.sin(a)*b-.04*v*v,height*v-.052*v**4,np.cos(a)*b+.03*v],2)
        r=np.stack([np.cos(a),a*.231,-np.sin(a)],2)
        w=rng.uniform(.0076,.0226,(k,1,1))*(1.-.933*v[:,:,None])
        q=np.stack([c-w*r,c+w*r],2)
        uv=np.stack(np.broadcast_arrays(rng.uniform(.0,1.,(k,1,1)),v[:,:,None],[-1.,1.])[:2],axis=3)
        bits.append(batch(q,unit(np.cross(np.gradient(c,axis=1),r))[:,:,None],uv,13))
    return stack(bits)
def rock(n,m):
    rng=np.random.default_rng(14+n)
    x=rng.uniform(-9.8,9.8,n)
    z=rng.uniform(-53.,1.746,n)
    if m==0:
        x=rng.uniform(-1.517,1.649,n)
        z=rng.uniform(-13.91,-5.96,n)
    ok=(np.abs(x)>.0739)|(z<-18.151)
    ok&=~((x>-8.64)&(x<7.68)&(z<-37.14))
    x=x[ok];z=z[ok]
    p=np.stack([x,dune(x,z)-.0061,z],1)
    a=rng.uniform(.0,TAU,(len(x),1,1))+np.linspace(0.,TAU,6)[None,None,:]
    ph=np.array([-.094,.696,1.518])[None,:,None]
    norm=np.stack(np.broadcast_arrays(np.cos(a)*np.cos(ph),np.sin(ph),np.sin(a)*np.cos(ph)),3)
    size=(.0021+rng.random((len(x),1,1,1))**3.42*.0181)
    if not m:size*=.713
    q=p[:,None,None]+norm*size*arr([1.17,.53,.817])
    return batch(q,norm,q[:,:,:,[0,2]],12)
# 44 by 16 ft. These are stage positions in the same orientation as the
# rail, not surveyed locations. The smaller quarters stand a little above.
FARM=[(175.,-225.,.301,6.7056,2.4384,2.83,1.273),(190.416,-217.154,.448,3.087,1.98,2.391,1.302)]
def camp():
    bits=[]
    rng=np.random.default_rng(1223)
    def timber(a,b,w,k=7,side=X):
        bits.append(tube(a,b,w,w*.817,k,side,.091))
    for num,(x,z,angle,l,w,e,rise) in enumerate(FARM):
        base=arr([x,-16.7-z*tan(GRADE)+.131,z])
        # The buildings sit on level earth. The launch camera is on a grade.
        long=arr([cos(angle),-sin(GRADE)*sin(angle),cos(GRADE)*sin(angle)])
        frame=np.column_stack([long,SKY,np.cross(long,SKY)])
        A,B,C=frame.T
        def at(a,b,c):return base+a*A+b*B+c*C
        def plank(a,b,c,s,t,u,k=7):
            bits.append(box(at(a,b,c),[s,t,u],k,frame))
        def board_edge(limit,q):
            m=round(2*limit/q)
            widths=rng.uniform(.764,1.26,m)
            edges=-limit+np.r_[.0,np.cumsum(widths)]*2.*limit/sum(widths)
            return zip(.5*(edges[1:]+edges[:-1]),np.diff(edges))
        for side in (-1.,1.):
            # Silver board ends under gables, the braces in front turned
            # to the wind, one slightly deeper than its neighbour.
            for u,width in board_edge(w,.204):
                height=e+rise*(1.-abs(u)/w)
                plank(side*(l+rng.uniform(-.026,.021)),.5*height-.134,u,.061,height+.27,width*.978,2 if rng.random()<.117 else 7)
            for t in (-1.,1.):
                off=side*(l+.075)
                timber(at(off,.027,t*(w-.038)),at(off,e-.067,t*.143),.103,7,A)
                timber(at(off,e-.074,t*w),at(off,e+rise,.0),.116,2,A)
                plank(side*l,e*.471,t*w,.154,e*1.118,.151,2)
            plank(side*(l+.064),e,.0,.114,.149,2*w+.211,3)
        # Backboard, door cheeks and a little window with a deep return.
        plank(.0,e/2.,-w+.163,l*2.,e+.364,.107,8)
        for sign in [-1.,1.]:
            for u,width in board_edge(l,.213):
                if not num and sign>0. and abs(u)<l-.297:continue
                if num and sign>0. and (abs(u+.78)<.52 or (.821<u<1.81)):continue
                plank(u,.5*e-.167,sign*w+rng.uniform(-.017,.022),width*.978,e+.339,.074,2 if rng.random()<.17 else 7)
            plank(.0,e,sign*(w+.067),2.*l+.48,.194,.138,2)
            # Roof plane and exposed, unequal battens.
            for u,width in board_edge(l+.237,.317):
                a=at(u,e-.116,sign*(w+.222))
                b=at(u,e+rise+.054,-sign*.047)
                bits.append(tube(a,b,width*.994,.093,8 if rng.random()<.886 else 3,B,.03))
            for u in np.linspace(-l-.199,l+.221,14 if not num else 9):
                timber(at(u,e-.221,sign*(w+.252)),at(u,e+rise-.039,.0),.092,7,A)
            plank(.0,e-.155,sign*(w+.254),l*2.+.587,.163,.123,7)
        plank(.0,e+rise+.058,0.,l*2.+.612,.124,.204,7)
        for u in np.linspace(-l+.029,l-.011,8 if num else 13):
            plank(u,e-.097,.0,.094,.133,2.*w+.343,7)
            for sign in [-1.,1.]:
                timber(at(u,e,sign*(w-.143)),at(u,e+rise-.217,.0),.093,2,A)
                if sign>0.:timber(at(u,.17,-w),at(u,e-.143,-w),.108,3,A)
        if num:
            plank(.0,e/2.,w-.213,l*2.,e+.283,.081,8)
            plank(-.78,2.204,w,1.31,.52,.083,7)
            plank(1.31,.418,w,1.366,1.22,.091,7)
            plank(1.31,2.141,w,1.366,.764,.091,7)
            for u in (-1.29,-.261,.827,1.35,1.823):
                plank(u,1.09,w+.027,.082,2.451,.104,2)
            plank(-2.017,e+rise,.26,.217,1.73,.211,3)
            plank(-2.017,e+rise+.839,.26,.431,.13,.389,8)
            timber(at(-2.016,e+rise+.061,.26),at(-2.72,e,.0),.086,7,C)
        else:
            # No front wall in the opening. Four leaves hinged above the
            # lintel. A dark interior and rafters, stays in the sand.
            for j in range(4):
                tip=e-.388+.18*cos(j*2.32)
                lo=-l+.24+(2*l-.48)*j/4.
                hi=-l+.24+(2*l-.48)*(j+1)/4.
                for v,s in board_edge((hi-lo)/2.,.207):
                    u=v+(lo+hi)/2.
                    bits.append(tube(at(u,e-.078,w+.085),at(u,tip,w+2.592),s*.971,.041,7 if rng.random()<.916 else 2,B,.061))
                for u in (lo+.081,hi-.081):
                    timber(at(u,e-.134,w+.081),at(u,tip-.083,w+2.596),.071,3,A)
                timber(at(lo+.023,tip-.047,w+2.592),at(hi-.012,tip-.047,w+2.592),.087,2,C)
                u=lo+.083
                timber(at(u,tip,w+2.471),at(u-.57,.014,w+3.042),.127,7,C)
                if j==3:timber(at(hi-.027,tip,w+2.561),at(hi+.481,-.012,w+2.888),.112,7,C)
            for side in (-1.,1.):
                plank(side*(l-.317),.5*e,w,.181,e+.41,.209,2)
                timber(at(side*(l-.116),e-.061,w),at(side*(l+1.592),-.261,w+1.766),.153,7,C)
                timber(at(side*(l-.072),e-.4,-w),at(side*(l+1.114),-.116,-w+1.291),.118,2,C)
                timber(at(side*(l-.178),e+.024,w),at(side*(l-2.193),.301,-w),.124,2,C)
            for u in [-4.1,-3.491,2.1,3.22]:
                plank(u,.6,-w+.433,.261,1.13,.392,3)
    return stack(bits)
def ground():
    return scaleAll(stack([dome(),plate(),tufts(),rock(7621,1),rock(4129,0),track(),camp()]),SIZE,ORIGIN)
def pennant(t,still=False):
    # Both sewn edges reach the tack. The breeze is crossing the grade
    # and quartering astern, before the stronger wind of the next attempt.
    u,w=np.meshgrid(np.linspace(.0,1.,25),np.linspace(-1.,1.,13),indexing='ij')
    reel=2251. if still else t
    puff=.806+.149*sin(.0763*reel)+.049*cos(.198*reel)
    run=.54*u*(1.-.016*w+.047*np.cos(7.912*w)*u**4)*(1.-.106*u*u)
    a=11.78*u-.247*reel+.977*w
    b=5.17*u-.138*reel+.717*w
    free=np.sin(a)+.36*np.cos(b+.472*w)+.233*np.cos(1.763*a-2.165*w)
    wink=.031*np.sin(2.31*w+7.73*u-.334*reel)
    h=.626+.094*w*(1.-.19*u)+(.061*np.cos(b)-.164+.106*puff+wink)*u**1.47
    y=.492*run+(.061*free+.037*cos(.137*reel))*u**1.11
    z=.019+.875*run-.025*free*u
    p=np.stack([y,h,z],2)+POST
    tex=np.stack([u,w],2)
    cloth=grid(p,9,tex)
    pieces=[cloth]
    for path in (p[:,0],p[:,-1],p[-1]):
        pieces.append(strand(path,.00259,9,5,None,.127))
    for i in (1,11):
        a=p[0,i]
        pieces.append(ring(a-.018*Z,Y,.023,.0038,10,17,5))
        pieces.append(pin(a-.008*X,a+.008*X,.0071,5,8))
    # Only loose threads transmit. Each starts in the sewn edge.
    v=np.linspace(.0,1.,4)[None,:,None]
    path=p[-1]
    fringe=path-p[-2]
    length=(.161+1.387*np.sin(32.42*w[-1])**4)[:,None]
    base=path[:,None,:]+fringe[:,None,:]*v*length[:,None,:]
    base+=(X*.011+Y*.005)*v*v*np.cos(w[-1,:,None,None]*8.+.481*reel)
    loose=np.stack([base-Y*.00057,base+Y*.00057],2)
    skin=unit(np.cross(np.gradient(base,axis=1),Y))
    transparent=batch(loose,skin[:,:,None],loose[:,:,:,:2],15)
    return scaleAll(transparent,SIZE,ORIGIN),scaleAll(stack(pieces),SIZE,ORIGIN)
