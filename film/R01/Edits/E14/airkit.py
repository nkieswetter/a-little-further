"""Flight desk. Dimensional geometry and a perspective camera with an independent sampled pupil."""
import numpy as np
from math import sin,cos,pi,atan2,sqrt,hypot,exp,log,tan,acos
from functools import lru_cache
D=pi/180.
TAU=2.*pi
X,Y,Z=np.eye(3);O=np.zeros(3)
def unit(v):
    a=np.asarray(v,dtype=float)
    return a/np.maximum(1.e-16,np.sqrt((a*a).sum(-1,keepdims=True)))
def spin(a):
    c,s=cos(a),sin(a)
    return np.array([[c,0.,-s],[0.,1.,0.],[s,0.,c]])
def roll(a):
    c,s=cos(a),sin(a)
    return np.array([[c,-s,0.],[s,c,0.],[0.,0.,1.]])
def pitch(a):
    c,s=cos(a),sin(a)
    return np.array([[1.,0.,0.],[0.,c,-s],[0.,s,c]])
def sat(x):return min(1.,max(0.,x))
def fade(a,b,t):
    u=sat((t-a)/(b-a));return u*u*(3.-2.*u)
def ease(a,b,t):
    u=sat((t-a)/(b-a));return u*u*u*(10.+u*(-15.+6.*u))
def ramp(t,a,b):
    if t<=a:return 0.
    if t>=b:return t-.5*(a+b)
    u=(t-a)/(b-a)
    return (b-a)*u**4*(2.5-3.*u+u*u)
def railway(keys,logs=()):
    # C1 piecewise Hermite with monotone extrema. Distances may interpolate as ratios.
    table=np.array(keys,float);x=table[:,0];y=table[:,1:].copy()
    for j in logs:y[:,j]=np.log(y[:,j])
    h=np.diff(x)[:,None];d=np.diff(y,axis=0)/h
    a,b=d[:-1],d[1:];ok=a*b>0.
    s=2.*h[1:]+h[:-1];z=h[1:]+2.*h[:-1]
    m=np.zeros_like(a);m[ok]=((s+z)*a*b)[ok]/(s*b+z*a)[ok]
    slope=np.vstack([d[0],m,d[-1]])
    def read(t):
        i=min(len(x)-2,max(0,int(np.searchsorted(x,t))-1))
        step=h[i,0];u=(t-x[i])/step
        q=y[i]+(y[i+1]-y[i])*(u*u*(3.-2.*u))+step*u*(1.-u)*((1.-u)*slope[i]-u*slope[i+1])
        for j in logs:q[j]=exp(q[j])
        return q
    return read
PUPIL=(
    (0.091541833,0.055286628),
    (-0.741302826,0.567312435),
    (0.177901619,-0.634338425),
    (0.330995662,0.576807098),
    (-0.473689039,-0.092804118),
    (0.677747816,-0.465903366),
    (-0.116718762,0.288631066),
    (-0.073019446,-0.402797842),
    (0.626131367,0.182723306),
    (-0.981379874,-0.101687689),
    (0.622247826,-0.709996246),
    (0.130179479,0.869141548),
    (-0.453979764,-0.421036880),
    (0.300865648,0.034079908),
    (-0.519508746,0.592678217),
    (0.084798778,-0.836429772),
    (0.501851081,0.711301929),
    (-0.643740177,0.034440029),
    (0.802449815,-0.312907024),
    (-0.182547173,0.568244596),
    (-0.422027307,-0.731311023),
    (0.802031719,0.296627051),
    (-0.304793682,0.039259638),
    (0.149720006,-0.281712216),
    (0.104144720,0.301415745),
    (-0.774660033,-0.348314517),
    (0.495440440,-0.313743794),
    (-0.312550623,0.858603045),
    (-0.175565444,-0.658838564),
    (0.577444833,0.459060074),
    (-0.817551375,0.245793267),
    (0.395158899,-0.760691865),
    (0.104225114,0.615187850),
    (-0.121048677,-0.174267624),
    (0.722067841,-0.046160606),
    (-0.364575985,0.303622404),
    (-0.246237199,-0.926275635),
    (0.357234207,0.277984730),
    (-0.802322542,-0.105510697),
    (0.426290236,-0.508664623),
    (-0.057156929,0.832608302),
    (-0.353105834,-0.276757122),
    (0.955481001,0.093290378),
    (-0.647741219,0.438381016),
    (0.075716488,-0.527325041),
    (0.313463144,0.819173702),
    (-0.654163223,-0.569170248),
    (0.444985933,-0.043243677),
)
@lru_cache(14)
def pupil(n):
    if n==48:return PUPIL
    # Stratify area across the four common shutter bins.
    return tuple((sqrt((k+.5)/n)*cos(k*2.399963229728653+.13071),sqrt((k+.5)/n)*sin(k*2.399963229728653+.13071)) for k in [((7*j)%n) for j in range(n)])
def time_at(t,opt,start):
    n=opt['samples'];r=t-round(t)
    g=opt['study'][round(t)] if 'study' in opt else start+round(t)
    tap=max(0,min(n-1,int((r/.424+.5)*n)))
    return g+r,pupil(n)[tap]
def lens(centre,target,width,ap,tap,mm=1.,bank=0.,near=.001,far=110.,horizon=None):
    # width and focus are independent. The point of focus projects to
    # the same pixel for every ray in the MTF pupil.
    w=centre-target
    d=sqrt(w@w);b=w/d
    right=unit(np.cross(Y if horizon is None else horizon,b))
    up=np.cross(b,right)
    right,up=right*cos(bank)+up*sin(bank),up*cos(bank)-right*sin(bank)
    dx,dy=tap[0]*ap,tap[1]*ap
    cam=(centre+dx*right+dy*up)/mm
    foc=2.*d/width
    rows=np.array([right*foc-b*(2.*dx/width),(up*foc-b*(2.*dy/width))*(16./9.),-b*((far+near)/(far-near)),-b])
    vp=np.empty((4,4),float);vp[:,:3]=rows;vp[:,3]=-rows@cam
    vp[2,3]-=2.*near*far/(far-near)
    return cam,vp
def orbit(target,width,el,az,ratio):
    e=el*D;y=az*D
    return target+width*ratio*np.array([sin(y)*cos(e),sin(e),cos(y)*cos(e)])
def project_all(p,vp):
    q=p@vp[:,:3].T+vp[:,3];w=q[:,3:4]
    return q[:,:2]/np.where(abs(w)<1e-10,1e-10,w)*[960.,-540.]+[960.,540.]
@lru_cache(256)
def faces(n,m):
    q=np.arange(n*m,dtype='i4').reshape(n,m)[:-1,:-1].reshape(-1,1)
    return (q+np.array([0,1,m,m,1,m+1],np.int32)).reshape(-1,3)
def vertices(p,n,uv,kind):
    buf=np.empty((*p.shape[:-1],9),np.float32)
    buf[...,:3]=p;buf[...,3:6]=n;buf[...,6:8]=uv;buf[...,8]=kind
    return buf.reshape(-1,9)
def grid(p,kind,uv=None,n=None):
    if uv is None:uv=p[...,:2]
    if n is None:n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    return vertices(p,n,uv,kind),faces(*p.shape[:2])
def batch(p,n,uv,kind):
    count,a,b=p.shape[:3]
    f=faces(a,b)
    return vertices(p,n,uv,kind),(np.arange(count,dtype='i4')[:,None,None]*(a*b)+f).reshape(-1,3)
def stack(q):
    vs,fs=[],[];j=0
    for v,f in q:
        vs.append(v);fs.append(f+j);j+=len(v)
    return np.ascontiguousarray(np.vstack(vs),dtype='f4'),np.ascontiguousarray(np.vstack(fs),dtype='i4')
def fan(a,c,n,k,uv=None):
    p=np.vstack([c,a])
    if uv is None:uv=p[:,[2,0]]
    i=np.arange(1,len(a),dtype='i4')
    return vertices(p,n,uv,k),np.stack([0*i,i,i+1],1)
def strand(path,r,k,sides=7,axis=None,offset=0.):
    u=np.asarray(path,dtype=float)
    w=unit(np.gradient(u,axis=0))
    if axis is None:axis=np.eye(3)[np.argmin(np.max(abs(w),axis=0))]
    x=unit(np.cross(w,axis));y=np.cross(w,x)
    phi=np.linspace(0.,TAU,sides+1)
    n=x[:,None]*np.cos(phi)[None,:,None]+y[:,None]*np.sin(phi)[None,:,None]
    ran=np.r_[0.,np.linalg.norm(np.diff(u,axis=0),axis=1).cumsum()]+offset
    uv=np.stack(np.broadcast_arrays(ran[:,None],phi[None,:]),2)
    return grid(u[:,None]+np.broadcast_to(r,len(u))[:,None,None]*n,k,uv,n)
def posed(pair,b,centre):
    v,f=pair
    a=v.copy()
    a[:,:3]=v[:,:3]@b.T+centre
    a[:,3:6]=v[:,3:6]@b.T
    return a,f
def flat(pair,scale):
    v,f=pair
    v=v.copy();v[:,:3]/=scale
    return v,f

