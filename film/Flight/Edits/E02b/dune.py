"""Coastal grade. Height, wind transport, compression and tool marks live
in the sand, with a dry, roughly decimetre toe and a firmer block heel."""
from firstflight import *
GRADE=.0
SKY=arr([.0,cos(GRADE),sin(GRADE)])
SUN=unit([1.107,.796,.957])
POST=arr([-2.22,.0,-19.74])
STEPZ=1.508
def fadev(a,b,q):
    v=np.clip((q-a)/(b-a),.0,1.)
    return v*v*(3.-2.*v)
def soft(q):return np.exp(-np.minimum(32.,q*q))
def dunes(x,z):
    x,z=np.broadcast_arrays(x,z)
    # A much lower field. The hill stays behind us in its own light.
    b=.89*x+.456*z
    a=.89*z-.456*x
    u=x+.21*z+3.11*np.sin(.126*z+.031*x)+.78*np.sin(.536*z)
    edge=fadev(8.1,14.62,np.maximum(abs(x),np.maximum(z-1.,-z-52.)))
    y=.132*np.sin(.367*b+.263*a)+.193*np.sin(.186*a-.223*b)+.09*np.sin(.474*a-.063*b)
    y+=.331*np.cos(.159*a+.084*b)+.238*np.sin(.123*b-.102*a)
    l=x-16.7+.118*z+.9*np.sin(.49*z)-4.71*np.cos(.133*z)
    trough=-.317*soft((l+8.)/4.1)
    spur=1.792*soft(l/np.where(l>0.,5.8,2.49))*soft((z+37.)/18.71)
    r=z+81.7+.336*x+3.*np.cos(.186*x)+1.8*np.sin(.39*x)
    bank=soft(r/np.where(r>0.,5.89,12.11))*(1.77+1.02*np.sin(.154*x)+.41*np.cos(.318*x))*(1.-.628*soft((x-15.)/11.7))
    h0=soft((b-21.)/17.61)*soft((a+126.1)/28.)
    hill=soft((z-97.+.121*x)/44.)*soft((x+33.)/37.)*(16.1+.423*np.sin(.23*b))
    west=soft((u+26.)/8.11)*soft((z+22.)/38.12)*(3.12+.64*np.sin(.211*z))
    low=soft((z+23.+.872*x+3.*np.cos(.148*x))/8.74)*(1.916+1.1*np.cos(.146*x))*soft((x-62.)/26.)
    along=.685*x-.728*z+6.7*np.sin(z*.037)
    east=fadev(186.,235.,along)
    parcel=1.-fadev(14.,32.,np.hypot(x-63.,z+118.))
    sea=fadev(216.,227.,along)
    land=edge*(y+trough+spur+bank+h0+hill+west+low)
    land=land*(1.-parcel)+parcel*(.035+.047*np.cos(.49*x-.414*z))
    return land*(1.-east)-east*1.71,sea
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
    # Maintain true grade through rail, a lower bed between the skids.
    shelter=fadev(.17,.73,abs(x))*(1.-fadev(15.,29.,abs(x)))
    ramp=fadev(-54.,-39.,z)*shelter
    guard=1.-fadev(4.,11.,z)
    h+=ramp*guard*(.0037*combs(x,z)+.0027*np.cos(7.63*x-4.91*z)*np.cos(16.76*z))
    p=np.stack([x,h,z],axis=-1)
    uv=np.stack([depth,ridge-water*2.],axis=-1)
    return grid(p,0,uv)
def plate():
    a=np.r_[np.linspace(0.,1.61,62),np.linspace(1.67,10.,93),np.linspace(10.18,33.,93),np.linspace(33.6,94.,86),np.linspace(95.,176.,52),np.linspace(179.,374.,17),600.]
    x=np.r_[-a[:0:-1],a]
    z=np.r_[np.linspace(-577.,-173.,23),np.linspace(-171.,-76.,69),np.linspace(-75.,-20.,87),np.linspace(-19.91,-6.3,101),np.linspace(-6.24,3.46,314),np.linspace(3.61,25.,68),np.linspace(25.61,153.,64),401.]
    return patch(*np.meshgrid(x,z))
def dome():
    ph,lat=np.meshgrid(np.linspace(-pi,pi,57),np.linspace(-.45,1.521,23),indexing='ij')
    u=np.stack([np.cos(ph)*np.cos(lat),np.sin(lat),np.sin(ph)*np.cos(lat)],2)
    return stack([grid(u*917.+ORIGIN,14,np.stack([ph,lat],2),-u),fan(u[:,-1]*917.+ORIGIN,Y*917.+ORIGIN,-Y,14)])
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
        n=117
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
        z=rng.uniform(-2.96,1.73,n)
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
FARM=[(58.,-121.,.301,6.7056,2.4384,2.83,1.273),(73.416,-113.154,.448,3.087,1.98,2.391,1.302)]
def camp():
    bits=[]
    rng=np.random.default_rng(1223)
    def timber(a,b,w,k=7,side=X):
        bits.append(tube(a,b,w,w*.817,k,side,.091))
    for num,(x,z,angle,l,w,e,rise) in enumerate(FARM):
        base=arr([x,.109,z])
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
def outerset():
    # This setup looks through the machinery. Carry the camp and rail and
    # simplify resolution of the distant floor, outside the depth of field.
    x=np.r_[np.linspace(-372.,-98.,16),np.linspace(-94.,94.,103),np.linspace(98.,374.,20)]
    z=np.r_[np.linspace(-347.,-77.,36),np.linspace(-74.,55.,93),np.linspace(58.,381.,19)]
    return scaleAll(stack([dome(),patch(*np.meshgrid(x,z)),track(),camp()]),SIZE,ORIGIN)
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
    y=.175*run+(.061*free+.037*cos(.137*reel))*u**1.11
    z=.019+.967*run-.025*free*u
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
