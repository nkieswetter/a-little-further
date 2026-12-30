"""A launch grade in coastal sand. Fixed receivers, sleepers, grit and
bent grasses. All distances in metres, no camera-projected scenery."""
from firstflight import *
GRADE=5.37*D
SKY=arr([.0,cos(GRADE),sin(GRADE)])
SUN=unit([1.143,.746,1.017])
POST=arr([-2.386,.0,-23.94])
STEPZ=1.508
def fadev(a,b,q):
    v=np.clip((q-a)/(b-a),.0,1.)
    return v*v*(3.-2.*v)
def dune(x,z):
    x,z=np.broadcast_arrays(x,z)
    # Carry the launch plane unbroken under first contact. Farther out
    # the land comes back to sea level. Keep the sand and horizon distinct.
    d=np.maximum(abs(x)-9.42,np.maximum(-z-51.5,z-4.91))
    b=fadev(.0,11.1,d)
    q=.71*x-.18*z
    k=.51*z-.64*x
    r=.328*np.sin(.32*k-.174*q)+.189*np.sin(.923+.434*q)
    r+=.151*np.sin(.539*q+.421*k)+.068*np.sin(.711*x+.941*z)+.146*np.sin(.213*q*k/(31.+abs(z)))
    h=.87*np.cos(.141*x-.103*z)+.52*np.sin(.13*q+.165*z)
    h+=.429*np.sin(.047*x+.011*z)
    shoulder=(.068+.317*np.exp(-np.square((x+21.+4.71*np.sin(.16*z))/7.14)))
    h=h*(.69+1.18*fadev(12.,43.,d))
    dry=b*(r+h+.223+shoulder)
    spit=2.21*np.exp(-np.square((x-29.1+.303*z-2.18*np.sin(z*.214))/7.22))
    ridge=1.491*np.exp(-np.square((z+61.-x*.186+2.08*np.cos(.244*x))/4.39))
    draw=-.029*np.maximum(.0,abs(x)-23.)
    shore=fadev(-116.,-87.,z-.16*x+3.41*np.sin(.119*x))
    water=-5.9-z*np.tan(GRADE)
    return (dry+b*(spit+ridge+draw)+np.maximum(.0,-z-53.086)*np.tan(GRADE))*shore+water*(1.-shore)
def plate():
    x=np.unique(np.r_[np.linspace(-46.,48.,209),np.linspace(-159.,-46.,46),np.linspace(48.,196.,76)])
    z=np.unique(np.r_[np.linspace(-101.,-36.,132),np.linspace(-36.,16.,79),np.linspace(16.,52.,30),np.linspace(-268.,-101.,58)])
    a,b=np.meshgrid(x,z,indexing='ij')
    h=dune(a,b)
    p=np.stack([a,h,b],-1)
    return grid(p,0,p[:,:,[0,2]])
def dome():
    ph,lat=np.meshgrid(np.linspace(-pi,pi,57),np.linspace(-.45,1.521,23),indexing='ij')
    u=np.stack([np.cos(ph)*np.cos(lat),np.sin(lat),np.sin(ph)*np.cos(lat)],2)
    return grid(u*375.+ORIGIN,14,np.stack([ph,lat],2),-u)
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
        n=222
        xx=rng.uniform(-26.41,47.4,(n,1))
        zz=rng.uniform(-78.3,3.9,(n,1))
        # Keep release, clearance and the blade path bare.
        bias=xx<.0
        xx=np.where((abs(xx)<10.42)&(zz>-53.),np.where(bias,-1.,1.)*(10.481+np.abs(xx)),xx)
        ct=8
        x=(xx+rng.normal(0.,.127,(n,ct))).ravel()
        z=(zz+rng.normal(0.,.142,(n,ct))).ravel()
        p=np.stack([x,dune(x,z)-.079,z],1)
        v=np.linspace(.0,1.,5)[None,:];k=len(x)
        ph=rng.uniform(-pi,pi,(k,1));s=rng.uniform(.069,.193,(k,1))
        height=.113+rng.random((k,1))**1.65*.353
        a=ph*.61-.776
        b=s*v**1.421
        c=p[:,None]+np.stack([np.sin(a)*b-.04*v*v,height*v-.052*v**4,np.cos(a)*b+.03*v],2)
        r=np.stack([np.cos(a),a*.231,-np.sin(a)],2)
        w=rng.uniform(.0046,.0186,(k,1,1))*(1.-.933*v[:,:,None])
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
    p=np.stack([x,dune(x,z)-.003,z],1)
    a=rng.uniform(.0,TAU,(len(x),1,1))+np.linspace(0.,TAU,6)[None,None,:]
    ph=np.array([-.094,.696,1.518])[None,:,None]
    norm=np.stack(np.broadcast_arrays(np.cos(a)*np.cos(ph),np.sin(ph),np.sin(a)*np.cos(ph)),3)
    size=(.0034+rng.random((len(x),1,1,1))**2*.0231)
    if not m:size*=.713
    q=p[:,None,None]+norm*size*arr([1.17,.53,.817])
    return batch(q,norm,q[:,:,:,[0,2]],12)
def ruin():
    # Two weathered sheds beyond the grade, board-and-batten and a split door.
    g=[]
    for x,z,a in [(35.31,-47.067,.151),(44.26,-38.34,.154)]:
        c=arr([x,dune(x,z)-.841,z]);h=spin(a)
        def at(u,v,w):return c+h@arr([u,v,w])
        g.append(box(at(0.,1.467,.0),[6.32,2.964,4.651],7,h))
        for sign in [-1.,1.]:
            g.append(box(at(.0,3.476,1.241*sign),[6.769,.127,2.912],8,h@pitch(.477*sign)))
            g.append(box(at(.0,2.872,2.494*sign),[6.673,.148,.221],2,h))
            for j in range(23):
                g.append(box(at(-3.111+.282*j,1.413,2.341*sign),[.037,2.812,.082],2,h))
            k=at(sign*3.136,2.831,.0)
            pts=np.array([k+2.259*h[:,2],k+Y*1.273,k-2.259*h[:,2]])
            centre=pts.mean(0)
            g.append(fan(np.vstack([pts,pts[0]]),centre,h[:,0],7))
            g.append(box(at(sign*3.175,1.243,.0),[.093,3.293,3.621],8,h))
            for dx in [-1.,1.]:
                g.append(box(at(sign*3.249,1.51,1.738*dx),[.087,3.073,.085],2,h))
                g.append(box(at(sign*3.232,1.42,dx*(1.197 if z<-41. else .897)),[.041,2.921,1.616],7,h))
                g.append(tube(at(sign*3.295,.291,1.84*dx),at(sign*3.295,2.716,.181*dx),.119,.071,2,h[:,0]))
            for j in range(11):
                v=-2.9+j*.563
                g.append(box(at(v,3.561,1.214*sign),[.041,.061,2.727],7,h@pitch(.477*sign)))
    return stack(g)
def ground():
    return scaleAll(stack([dome(),plate(),tufts(),rock(6812,1),rock(2804,0),track(),ruin()]),SIZE,ORIGIN)
def pennant(t,still=False):
    v,w=np.meshgrid(np.linspace(.0,1.,13),np.linspace(-1.,1.,4),indexing='ij')
    r=v*(.556-.094*w+.029*np.cos(7.5*w))
    f=t-ramp(t,2470.,2493.)
    if still:f=2260.
    a=np.sin(10.62*v-.348*f+1.97*w)
    c=np.cos(7.82*v-.314*f+.641*w)
    h=.631+.091*w*(1.-.31*v)+(.044*c-.082)*v
    p=np.stack([r*.472+.077*v*a,h,.029+r*.923-.042*c*v],2)+POST
    uv=np.stack([v,w],2)
    red=scaleAll(grid(p,9,uv),SIZE,ORIGIN)
    # Pale hairs at the frayed hem are a second, thin optical layer.
    a0=p[-1:]
    fringe=(a0-p[-2:-1])*.412
    tips=np.concatenate([a0+.61*fringe,a0+2.61*fringe],axis=0)
    return scaleAll(grid(tips,15,uv[-2:]),SIZE,ORIGIN),red

