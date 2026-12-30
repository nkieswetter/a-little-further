"""Workbench geometry in mm. No repeated-edge or seam exceptions."""
import numpy as np
from functools import lru_cache
from math import pi,sin,cos
from studio import pack,unit,mesh
from tendon import rot,A2
from forms import block
TAU=2*pi
def join(parts):return pack(parts)
def carry(pair,o,theta=0.,basis=None):
    v,f=pair
    v=v.copy()
    if theta or basis is not None:
        b=rot(theta) if basis is None else basis
        v[:,:3]=v[:,:3]@b.T
        v[:,3:6]=v[:,3:6]@b.T
    v[:,:3]+=np.array(o)
    return v,f
def grid_surface(p,slot,uv=None,n=None):
    if n is None:n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    if uv is None:uv=p[:,:,:2]
    return mesh(p,n,uv,slot)
def signed(t,a):
    return np.sign(t)*np.power(np.abs(t),a)
def station(knots,sub=4):
    # Shape preserving cubic, zero slope at a change of direction.
    d=np.array(knots,float)
    x=d[:,0];y=d[:,1:];h=np.diff(x)
    slope=np.diff(y,axis=0)/h[:,None]
    a,b=slope[:-1],slope[1:]
    r=(2*h[1:]+h[:-1])[:,None];s=(h[1:]+2*h[:-1])[:,None]
    valid=a*b>0.
    k=np.zeros_like(a)
    k[valid]=((r+s)*a*b)[valid]/(r*b+s*a)[valid]
    dv=np.vstack((slope[0,:],k,slope[-1,:]))
    t=(np.arange(sub)/sub)[None,:,None]
    out=(1-t*t*(3-2*t))*y[:-1,None]+(t*t*(3-2*t))*y[1:,None]+h[:,None,None]*t*(1-t)*((1-t)*dv[:-1,None]-t*dv[1:,None])
    return np.r_[(x[:-1,None]+h[:,None]*t[0,:,0]).ravel(),x[-1]],np.vstack((out.reshape(-1,y.shape[1]),y[-1]))
def cap(ring,centre,slot,normal,uv=None):
    p=np.vstack((centre,ring));n=np.broadcast_to(normal,p.shape)
    v=np.column_stack((p,n,p[:,:2] if uv is None else uv,np.full(len(p),slot)))
    i=np.arange(1,len(p)-1)
    return v,np.stack([i*0,i,i+1],-1)
def wooduv(p):
    x,y,z=p.transpose(2,0,1)
    return np.stack((x+.11*z,y+.24*z+.028*z*z+.16*np.sin(.44*x)+.033*np.cos(1.2*x)),2)
def shaft(knots,sides=40,steps=5,slot=0,tip=False,fac=.81,board=0):
    x,rys=station(knots,steps)
    a=np.linspace(0,TAU,sides+1)
    ht,wd,mid=rys.T
    r=np.cos(a)[None];s=np.sin(a)[None];u=x[:,None]
    power=fac+np.zeros_like(u)
    if tip:power+=np.clip((u-28)/10,0,1)*(1-fac)
    # Hand planing leaves slightly flattened facets. Ease out to true sphere at contact.
    amp=np.clip((ht[:,None]-.5)/1.35,0,1)
    surface=1+amp*(.010*np.sin(u*1.32+2*a)+.005*np.cos(4*a+u*.17)+.007*np.sin(7*a+.1*u)+.006*np.sin(9*a-u*.05)+.0045*np.cos(13.*a+.04*u))
    # The last push of a small skew. It runs out on the shoulder and dies into
    # the long ridge. Two dimples survive where the knife was turned around.
    if not tip and 4.3<x[0]<4.6:
        bevel=np.exp(-((a-1.043)/.106)**2)*np.exp(-((u-9.8)/4.63)**4)
        end=np.exp(-((a-1.188)/.081)**2)*np.exp(-((u-13.11)/.767)**2)
        returncut=np.exp(-((a-1.91-.018*(u-20.))/.069)**2)*np.exp(-((u-16.1)/3.91)**4)
        surface-=.022*bevel+.031*end+.016*returncut
    if board==0 and x[0]<-40.:
        # Skewed, stopped plane cuts across the shoulder of the fixed stock.
        corner=np.exp(-((a-1.022+.017*(u+47.))/.162)**2)
        length=np.clip((-u-36.52)/5.261,0.,1.)
        runout=np.exp(-((a-.708-.044*(u+47.))/.094)**2)
        surface-=.047*corner*length+.018*runout*np.exp(-((u+40.94)/4.81)**4)
        surface-=.014*np.exp(-((u+42.891+.12*r)/.174)**2)
    if tip:
        # The wrapping sits in a shallow waisted bed instead of hovering over it.
        surface-=.021*np.exp(-((u-10.9)/1.074)**4)
    radial_y=signed(r,power)*surface
    radial_z=signed(s,power)*surface
    p=np.stack((u+0.*r,ht[:,None]*radial_y+mid[:,None],wd[:,None]*radial_z),2)
    if board==0 and x[0]<-40.:
        p[:,:,0]+=np.clip((-u-44.)/2.93,0.,1.)*(.128*radial_y-.088*radial_z+.012*np.sin(9*a))
    if tip:
        phi=np.unique(np.r_[np.linspace(0,pi*.5-.06,15)[1:],-A2])
        arc=np.stack([39.+.50*np.sin(phi[:,None])+r*0,.50*np.cos(phi[:,None])*r,.50*np.cos(phi[:,None])*s],-1)
        p=np.concatenate([p,arc],0)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    n[:,-1]=n[:,0]=unit(n[:,0]+n[:,-1])
    if tip:n[-len(phi):]=unit(p[-len(phi):]-[39,0,0])
    endFace=np.vstack([[0.,mid[0]],p[0][:,[2,1]]])
    # A separate 128 mm UV interval per timber. Height and station are
    # local to the cut and the third grain coordinate is the common axle Z.
    stock=p[:,:,:2].copy()
    stock[:,:,0]+=128*board
    endFace[:,0]+=128*(board+6)
    parts=[grid_surface(p,slot,stock,n),cap(p[0],[x[0],mid[0],0],slot,[-1,0,0],endFace)]
    end2=np.vstack([[39.50,0],p[-1][:,[0,1]]]) if tip else np.vstack([[0.,mid[-1]],p[-1][:,[2,1]]])
    end2[:,0]+=128*(board if tip else board+6)
    parts.append(cap(p[-1],[39.50 if tip else x[-1],0 if tip else mid[-1],0],slot,[1,0,0],end2))
    return join(parts)
def pad(r,inside,z0,z1,tail,slot=2,bev=.245,sides=64,grainbias=0.):
    """Boil a curved cheek out of a ring. Drill is continuous, bore to counterface."""
    an=np.linspace(0,TAU,sides+1)
    c,s=np.cos(an),np.sin(an)
    w=min((z1-z0)*.4,bev);b=min(.13,w)
    # z across thickness. Bevel both the outside and inside of the bore.
    sections=[(z0+b,0,0),(z0+.24*b,0,.22*b),(z0,0,b),(z0,.42,0),
       (z0,1,-w),(z0+.077*w,1,-.62*w),(z0+.30*w,1,-.30*w),(z0+.63*w,1,-.077*w),(z0+w,1,0),
       (z1-w,1,0),(z1-.63*w,1,-.077*w),(z1-.30*w,1,-.30*w),(z1-.077*w,1,-.62*w),
       (z1,1,-w),(z1,.70,0),(z1,.36,0),(z1,0,b),(z1-.24*b,0,.22*b),(z1-b,0,0),(z0+b,0,0)]
    z,alpha,rad=np.asarray(sections).T[:,:,None]
    radius=inside*(1-alpha)+r*alpha+rad
    hang=np.maximum(c*np.sign(tail),0)
    # Ease the straight edge into a long tear-drop shoulder.
    x=c*radius+tail*alpha*hang**1.67
    y=s*radius*(1+.16*alpha*hang+.012*alpha*np.sin(3*an))
    # Worn front cheek. Uneven planing is lost by the face of the bearing.
    front=z+0.*c
    if slot==2 and r>3.:
        side=np.where(front>0,1.,-1.)
        fraction=np.clip((radius-2.22*r/4.32)/1.72,0.,1.)
        gouge=.039*np.sin(3.*an+.313*r)+.026*np.cos(8.*an+.217*r)+.021*np.sin(13.*an*r/4.32)
        front+=side*fraction*gouge
        x*=1+fraction*(gouge*.142+.003*np.sin(9.*an))
        y*=1+fraction*(.009*np.cos(5.*an+.713*r)+.004*np.sin(11.*an))
    p=np.stack((x,y,front),2)
    uv=wooduv(p);uv[:,:,1]+=grainbias
    # Keep the bearing centres fixed in the wrist of each cheek.
    if slot==4 and r<2.:
        # Upper guide. Reserve a continuous patch for the ring and its lip.
        uv=p[:,:,:2].copy()
        uv[:,:,0]-=28.
    if slot==2:
        uv=p[:,:,:2].copy()
        uv[:,:,0]+=24.*(1 if r>4. else 2 if 3.2<r<3.5 else 3 if r<1.72 else 4)
        if r<1.72:
            # Carry shoulder grain into the little rolled eye around the bore.
            uv[:,:,0]+=7.25
            uv[:,:,1]=-p[:,:,2]-.04
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1])
    n[0]=n[-1]=unit(n[0]+n[-1])
    return join([grid_surface(p,slot,uv,n)])
def turn(profile,slot,sides=48,irregular=0.):
    # Z axle, fan-capped with a rolled hammered rim.
    t=np.linspace(0,TAU,sides+1)[None,:]
    z,r=np.array(profile,float).T[:,:,None]
    h=irregular*(.56*np.cos(t*5+.4)+.27*np.cos(t*9-1.2)+.41*np.sin(t*3-.3)+.26*np.cos(t*14))
    boss=r*h*.57
    if slot==3 and len(z)>6:
        boss+=irregular*.63*r*np.sin(3.891*r+3.*t)*np.cos(5.*t-.53*r)
        boss+=irregular*.22*r*np.sin(7.77*r+t*6.)
    p=np.stack([r*np.cos(t)*(1.+h),r*np.sin(t)*(1.+h),z+boss],-1)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    n[:,-1]=n[:,0]=unit(n[:,0]+n[:,-1])
    return join([grid_surface(p,slot,n=n),cap(p[0],[0,0,z[0,0]],slot,[0,0,-1]),cap(p[-1],[0,0,z[-1,0]],slot,[0,0,1])])
def pinhead(w=3.24,scale=1):
    s=scale
    parts=[turn([[-w-.08,s*1.03],[w+.08,s*1.03]],3,40)]
    for d in (1,-1):
        basis=np.diag([1,d,d])
        def surface(profile,slot,rough):
            parts.append(carry(turn(np.asarray(profile)*s,slot,64,rough),[0,0,w*d],basis=basis))
        surface([[-.035,1.64],[-.025,1.79],[.018,1.84],[.08,1.83],[.113,1.72],[.113,1.1]],4,.013)
        surface([[.046,1.29],[.074,1.45],[.136,1.567],[.201,1.573],[.238,1.537],[.26,1.507],[.324,1.44],[.367,1.32],[.402,1.142],[.423,1.04],[.439,.88],[.464,.434],[.471,.13]],3,.035 if s>.8 else .048)
        # Counterbore shadow and a narrow, asymmetric burnish on the outer face.
        rim=turn(np.asarray([[-.038,1.72],[-.017,1.966],[.004,1.975],[.026,1.917],[.038,1.73]])*s,13,64,.016)
        parts.append(carry(rim,[0,0,w*d],basis=basis))
        phi=np.linspace(-.89,1.94,55)+(1.621 if scale<.9 else 0.)
        rr=(1.925+.008*np.cos(phi*17.))*s
        ring=np.stack((rr*np.cos(phi),rr*np.sin(phi),s*(.07+.014*np.cos(3*phi))),axis=1)
        parts.append(carry(cable(ring,.024+.03*np.sin(np.linspace(0.,pi,len(phi))),4,7),[0,0,w*d],basis=basis))
    return join(parts)

def cable(path,radius,slot,sides=9,station_offset=0.,phase=0.0,registered=None,axis=None):
    """Round cross section. Texture stations remain measured along the fibres."""
    path=np.asarray(path)
    d=unit(np.gradient(path,axis=0))
    guide=[0,0,1] if np.max(abs(d[:,2]))<.95 else [1,0,0] if np.max(abs(d[:,0]))<.95 else [0,1,0]
    if axis is not None:guide=axis
    a=unit(np.cross(d,guide)); b=np.cross(a,d)
    t=np.linspace(0,TAU,sides+1)[None,:,None]+phase
    n=a[:,None]*np.cos(t)+b[:,None]*np.sin(t)
    r=np.broadcast_to(np.asarray(radius),len(d))
    p=path[:,None]+n*r[:,None,None]
    arc=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    if registered is not None:arc=registered
    uv=np.stack((np.broadcast_to(arc[:,None]+station_offset,n.shape[:2]),np.broadcast_to(t[0,:,0],n.shape[:2])),2)
    return grid_surface(p,slot,uv,n)
def whipping(path,radius,slot=6,pitch=1.42,phase=.0,rest=None):
    """Three laid plies for a lashing around the local +x axis.
    The radial frame turns with the spar. No pole when the thread passes Z."""
    d=unit(np.gradient(path,axis=0))
    v=unit(np.cross([1.,0,0],d));w=np.cross(d,v)
    track=path if rest is None else rest
    arc=np.r_[0.,np.linalg.norm(np.diff(track,axis=0),axis=1).cumsum()]
    r=np.broadcast_to(radius,len(path))
    phase=TAU*arc/pitch+phase+.108*np.sin(.951*arc)+.27*np.sin(.274*arc)
    plies=[]
    for j in range(3):
        theta=phase+TAU*j/3.
        per=v*np.cos(theta[:,None])+w*np.sin(theta[:,None])
        sub=path+per*(r*.459)[:,None]
        plies.append(cable(sub,r*(.571+.024*np.sin(phase*.52+j*3.)),slot,6,j*.71,registered=arc,axis=[1.,0,0]))
    return join(plies)
def root_turns():
    out=[]
    t=np.linspace(0.,TAU*5.406,986)
    u=np.linspace(0.,1.,len(t))
    ang=t+4.135
    x=-18.32+2.55*u+.048*np.sin(t+.6)+.063*np.cos(1.227*t)
    ry=3.68-.345*u-.028*np.cos(t*1.12)
    rz=3.685-.302*u
    yy=-.187-.197*u
    p=np.stack([x,yy+ry*signed(np.cos(ang),.855),rz*signed(np.sin(ang),.855)],-1)
    out.append(whipping(p,.231+.011*np.sin(t*2.2),6,1.31))
    # A locking turn crosses the ordinary lay on the lit side.
    t=np.linspace(-.46,3.79,163)
    u=(t+.46)/4.25
    r=3.562+.42*np.sin(pi*u)**.45
    path=np.stack([-16.26-1.565*u-.46*np.sin(u*pi),-.313+r*signed(np.cos(t),.856),r*signed(np.sin(t),.858)],-1)
    out.append(whipping(path,.147,8,1.079,.33))
    # A small frayed return, touched down between the lower turns.
    for k in [0,1,2,3,4]:
        r=np.linspace(0.,1.,21)
        start=p[112+round(1.3*k)]
        stray=start+np.stack((.12*np.sin(r*3.3)+(.32+.091*k)*r,-.73*r+.131*k*r**2,.41*np.sin(r*2.48)-.141*k*r),-1)
        out.append(cable(stray,.026*(1.-r*.843),6,4))
    return join(out)
def wrap(x0,x1,ry,rz,y0,n=5,r=.173,phase=0.,fac=.88,slot=8):
    t=np.linspace(0,TAU*n,int(44*n+1))
    a=t+phase
    path=np.stack([np.linspace(x0,x1,len(t))+.022*np.sin(3*a+t*.16),y0+ry*signed(np.cos(a),fac),rz*signed(np.sin(a),fac)],1)
    return cable(path,r*(1.+.027*np.sin(t*4.4)),slot,10)
def fork(k):
    s=1.0 if k==0 else .765
    half=3.24*s
    return [pad(4.32*s,1.09*s,lo,hi,-4.93*s,bev=.435*s,grainbias=.1*s) for lo,hi in [(1.31*s,half),(-half,-1.31*s)]]+[pinhead(half,s)]
def tongue(k):
    s=1 if k==0 else .765
    return pad(3.69*s,1.11*s,-1.225*s,1.225*s,4.14*s,bev=.29*s,grainbias=1.68)
@lru_cache(None)
def root():
    body=shaft([[-47.,4.704,4.31,.88],[-46.962,4.86,4.466,.88],[-46.17,5.614,5.208,.88],[-45.97,5.771,5.399,.88],[-45.398,5.913,5.577,.88],[-43.14,5.96,5.48,.83],[-42.894,5.941,5.446,.83],[-42.61,5.965,5.46,.827],[-38,6.19,5.06,.8],[-33,6.01,5.6,1.33],[-29,5.27,5.1,1.12],[-24,4.24,4.13,.38],[-19,3.61,3.61,-.12],[-15,3.05,3.15,-.43],[-11.7,2.78,3.12,-.48],[-8.8,2.95,3.095,-.24],[-6.,3.42,3.082,-.08],[-4.41,3.72,2.997,.03]],fac=.855,steps=8,sides=56)
    return join([body,*fork(0),root_turns()])
@lru_cache(None)
def middle():
    body=shaft([[4.42,2.72,1.27,.07],[4.48,2.97,1.88,.074],[4.66,3.22,2.49,.06],[5.04,3.456,2.83,.08],[5.65,3.555,2.91,.089],[8.,3.16,2.67,.02],[11.4,2.64,2.25,-.085],[16,2.18,2.09,-.14],[20.1,2.03,1.99,-.17],[24.,2.12,2.04,-.13],[27.3,2.35,2.15,-.04],[30.14,2.84,2.328,.02],[30.60,2.86,2.321,.02]],fac=.79,steps=12,sides=70,board=1)
    return join([tongue(0),body,carry(join(fork(1)),[34,0,0])])
@lru_cache(None)
def outer():
    body=shaft([[3.37,1.98,1.05,.02],[3.44,2.21,1.71,.03],[3.59,2.47,1.99,.04],[3.91,2.60,2.18,.06],[4.74,2.63,2.23,.02],[7.3,2.24,1.97,-.06],[10.35,2.04,1.75,-.09],[12.21,1.92,1.60,-.16],[13.23,1.889,1.62,-.18],[18.8,1.61,1.35,-.19],[25,1.247,1.04,-.15],[32,.918,.75,-.106],[37,.636,.606,-.05],[38.65,.528,.52,-.015],[39,.5,.50,0]],tip=True,fac=.815,steps=8,sides=52,board=2)
    # Tapered horn, rounded drilled pad. Local X is the bore axis.
    basis=np.array([[0.,0.,1.],[1.,0.,0.],[0.,1.,0.]])
    base=shaft([[1.64,2.31,1.67,0.],[2.6,1.96,1.42,.0],[3.45,1.43,1.11,-.08],[5.43,1.14,.98,-.12],[6.239,.992,.973,-.04]],steps=4,fac=.72,board=3)
    leg=carry(base,[6.56,0,0],pi/2)
    eye=carry(pad(1.505,.575,-1.01,1.01,-.946,slot=2,bev=.266),[6.6,7.25,0],basis=basis)
    # A short eased tenon and the slight shoulder remaining at the toe.
    seat=shaft([[1.744,2.45,1.765,0.],[1.94,2.35,1.767,.0],[2.246,2.192,1.612,0.],[2.34,2.099,1.527,.0]],steps=3,fac=.816,board=3)
    return join([tongue(1),body,leg,eye,carry(seat,[6.56,0,0],pi/2)])
@lru_cache(None)
def bench_support():
    # Top guide takes the line through an actual small polished bore.
    post=shaft([[.0,5.8,4.32,0.],[1.4,5.09,4.11,.0],[4.3,3.21,3.12,.0],[9.,3.65,4.,-.08],[11.,4.34,4.16,-.11]],board=4)
    upper=shaft([[18,2.86,3.,0],[21,2.25,2.2,.0],[25.,1.5,1.74,.08],[25.81,1.368,1.56,.0]],fac=.83,board=5)
    basis=np.array([[0.,0.,1.],[1.,0.,0.],[0.,1.,0.]])
    return join([carry(post,[-31,0.,0],pi/2),carry(upper,[-31,0,0],pi/2),
            carry(pad(1.93,.78,-.9,.9,-1.92,slot=4),[-31,27.192,0],basis=basis)])
