"""One late head of meadow barley. All positions in metres.
The stem is a bent, inextensible spine. Paired fruit, their husks,
a split sheath, beard and individual awns load the nodding crown."""
from airkit import *
from hill import HERO,groundY
ROOT=np.array([HERO[0],groundY(*HERO)-.017,HERO[1]])
N=42;HEIGHT=.917
START=1768.6
def breath(t):
    # A slow displacement and a short wake, then a free, damped oscillation.
    age=t-START
    force=1.04*ease(.0,16.9,age)
    if age>16.9:
        dt=age-16.9
        force=1.04*exp(-.0445*dt)*(cos(.154*dt)+.289*sin(.154*dt))
    return force
def shaft(t,quiet=False):
    u=(np.arange(N)+.5)/N
    f=0. if quiet else breath(t)
    bend=(.093+.276*u**1.64+.019*np.sin(.092*t+u*1.77)+.013*np.sin(.159*t-.82*u))
    az=.127+.147*u+.46*f+.072*np.cos(t*.089+1.9*u)
    a=bend+f*(.079+1.064*np.sin(u*1.516))
    tilt=np.sin(a)
    span=np.stack([tilt*np.sin(az),np.cos(a),-tilt*np.cos(az)],1)
    arm=ROOT+np.vstack([O,np.cumsum(span,0)])*(HEIGHT/N)
    return arm,span,f
def plume(path,w,face,kind,n=7,offset=0.):
    v,f=strand(path,w,kind,n,face)
    v[:,6]=v[:,6]+offset
    return v,f
@lru_cache(1)
def beard():
    # The spike is authored in a convenient +Y frame. Each glume has its
    # own heel, dorsal ridge, two reflected margins and pointed lemma.
    parts=[];strands=[]
    a=np.linspace(.0,1.,15)
    def rachis(x):
        return np.stack([.0071*x*x+.00073*np.sin(x*9.43),.146*x-.02131*x*x,-.061*x**2.22+.0016*np.sin(x*3.24)],-1)
    parts.append(plume(rachis(a),.00187-.001611*a,X,13,10,2.))
    for j,x in enumerate(np.linspace(.005,.978,18)):
        p=rachis(x)
        d=unit(rachis(x+.0003)-p)
        h=unit(np.cross(d,X));e=unit(np.cross(h,d))
        for k in range(2):
            r=2.81*j+k*pi+.482*sin(j*2.29+.28*k)
            side=cos(r)*h+sin(r)*e
            normal=np.cross(side,d)
            size=(.793+.207*sin(.45+2.443*x))*(.96+.102*sin(j*7.24+k))
            direction=unit((1.+.074*k)*d+side*(.412+.236*cos(j*3.36)+.416*(1.-x)))
            origin=p+side*.000742+d*(k-.411)*.00119
            end=origin+direction*.0237*size
            s,v=np.meshgrid(np.linspace(.0,1.,10),np.linspace(-1.,1.,7),indexing='ij')
            spine=origin+(end-origin)*s[:,:,None]
            swell=(.073+np.sin(s*3.109)**.814)*(1.116-.372*s)*size
            w=.00327*v*swell
            petal=spine+normal*w[:,:,None]+side*(.00243*swell*(1.-v*v)+.00091*v*s)[:,:,None]
            uv=np.stack([s*.529+4.+.043*cos(j*4.069),v],-1)
            parts.append(grid(petal,13,uv))
            parts.append(plume(petal[:,3]+side*.000121,.000182*size,normal,13,4,5.))
            u=np.linspace(.0,1.,9)
            z=unit(d+.62*side+.217*normal*sin(j*2.13))
            length=(.047+.018*sin(j*.923+k))*(1.081-.37*x)
            hair=end+z*length*u[:,None]+side*.00731*(u**2)[:,None]+normal*.004*np.sin(pi*u)[:,None]
            parts.append(plume(hair,.000239*(1.-.918*u)*size,normal,13,5,6.))
            if j%3!=1:
                a=hypot(.0024,.013*x)
                pin=petal[4,4]
                tail=pin+z*(.013+a)+normal*.0023
                strands.append(plume([pin,tail],np.array([.00029,.00008]),normal,15,4))
            b=petal[-2,3]
            parts.append(plume([b,b+normal*.0017+direction*.0047,b+normal*.0011+direction*.0079],
                np.array([.00038,.00028,.000057]),normal,13,5,7.))
    return stack(parts),stack(strands),np.vstack([rachis(.21),rachis(.79),rachis(1.),end,hair[-1]])
@lru_cache(1)
def flag():
    u,z=np.meshgrid(np.linspace(0.,1.,28),np.linspace(-1.,1.,7),indexing='ij')
    x=.031*u+.097*u*u
    y=.497*u-.326*u**2-.089*u**3
    q=-.088*u-.156*u**2
    base=np.stack([x,y,q],-1)
    side=unit(np.cross(np.gradient(base,axis=0),Y))
    w=.0082*(1.-.971*u*u)*(.931+.079*np.cos(23.561*u))
    leaf=base+side*(w*z)[:,:,None]+Y*(.00531*(1.-z*z)*np.sin(u*pi))[:,:,None]
    uv=np.stack([8.+u,z],-1)
    return stack([grid(leaf,13,uv),plume(leaf[:,3]+Y*.00018,.000531,X,13,5,10.)])
def local(d):
    z=unit(np.cross(X,d))
    x=np.cross(d,z)
    return np.stack((x,d,z),1)
def awake(t,quiet=False):
    arm,span,load=shaft(t,quiet)
    a=local(span[-1])@pitch(-.136-.124*load-.06*sin(t*.137))
    ear,hair,ends=beard()
    crown=posed(ear,a,arm[-1]);optics=posed(hair,a,arm[-1])
    twig=posed(flag(),local(span[13])@spin(.346+.157*load),arm[13])
    u=np.linspace(.0,1.,len(arm));width=(.00241-.00082*u)*(.969+.031*np.cos(37.*u))
    stem=plume(arm,width,X,13,63)
    parts=[stem,crown,twig]
    for j in (13,24):
        d=span[j];p=arm[j]+d*.00021
        r=width[j]
        node=p+d*np.array([-.0051,-.0032,-.0023,-.0005,.0031,.0051,.0062])[:,None]
        parts.append(plume(node,r*np.array([.991,1.359,1.439,1.503,1.367,1.22,1.017]),X,13,18,11.))
    points=np.vstack([arm,ends@a.T+arm[-1]])
    return stack(parts),optics,points,load

