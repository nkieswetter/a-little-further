"""Grassy brow and apron. Distances in metres, +Y up, s=-Z downhill."""
import numpy as np
S=12.65
REFERENCE=np.array([-3.231,-3.97,-34.515])
KEY=np.array([1.088,.877,-.478]);KEY/=np.linalg.norm(KEY)
HERO=np.array([-3.671,-69.04])
def fade(a,b,x):
    q=np.clip((x-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)
def groundY(x,z):
    s=-z
    def ramp(q,a,b):
        u=np.clip((q-a)/(b-a),0.,1.)
        return np.maximum(0.,q-b)+(b-a)*u*u*u*(1.-.5*u)
    # A narrow round lip with a steeper section towards its foot.
    v=s+.073*x+.14*np.cos(.634*x+.191*s)
    y=-.218*(ramp(v,2.,9.)-ramp(v,39.,51.))
    y-=.176*(ramp(-v,.5,9.)-ramp(-v,47.,72.))
    y+=.433*fade(52.,69.,s)-.26*fade(72.,84.,s)
    y+=.084*np.sin(.43*x+.23*s)+.057*np.sin(.941*x-.28*s)+.023*np.cos(1.718*x+.91*s)
    y-=.021*x+.0071*x*x
    lateral=fade(4.,62.,abs(x))
    far=fade(19.,129.,abs(s-31.))
    far=1.-(1.-lateral)*(1.-far)
    crag=-11.3+1.71*np.sin(.044*x-.014*s)+3.114*np.cos(.036*s+.051*x)
    crag+=fade(103.,279.,np.hypot(x,s))*(15.1+5.462*np.cos(.021*x-.013*s)+3.811*np.cos(.028*s+.011*x))
    return y*(1.-far)+crag*far
def lair(x,z):
    # Thinner hollow where the roots have been trodden down over the brow.
    line=x+2.316+.553*np.sin(.136*z+.87)+.061*z
    dry=np.exp(-((line+.136)/.556)**2)+.465*np.exp(-((line-1.146)/.286)**2)
    return np.clip(.36+.13*np.sin(x*1.8-z*.89)+.09*np.sin(x*.734+z*1.268)-.438*dry
        +.176*np.cos(.741*x+.346*z)+.103*np.sin(.88*x+z*.189),.02,1.)

"""Hand laid ground and registered clumps, original colour and ambient chart.
Independent landscape source. Writes into an unsealed edit only."""
import numpy as np
import cv2
import sys,hashlib
from pathlib import Path
from PIL import Image
cv2.setNumThreads(1)
DIR=Path(sys.argv[1])
assert not (DIR/'project.lock.json').exists()
rng=np.random.default_rng(18109)
def square(roots,width,zlo,zhi,xlo,xhi):
    x=rng.uniform(xlo,xhi,roots)
    z=rng.uniform(zlo,zhi,roots)
    for i in range(2):
        x+=rng.normal(size=roots)*width
        z+=rng.normal(size=roots)*width
    return x,z
layers=[]
for i,(count,zlo,zhi,xlo,xhi) in enumerate([(21800,-82.,9.,-14.4,4.1),(7790,-19.,3.,-8.43,-1.71),(6420,-75.,-53.,-9.1,-.87),(2540,-71.3,-65.5,-6.01,-1.89)]):
    x,z=square(count,.131,zlo,zhi,xlo,xhi)
    light=lair(x,z)
    weight=(.279+.734*light)+.077*np.sin(x*9.+z*.76)
    keep=(rng.random(count)<weight+.13)
    # Leave the sightline to the panicle open as the long lens finds it.
    head=np.sqrt((x-HERO[0])**2+(z-HERO[1])**2)
    keep&=(head>.127)
    x=x[keep];z=z[keep];height=rng.uniform(.093,.436,len(x))*(.569+.71*light[keep])
    phi=rng.uniform(-np.pi,np.pi,len(x))
    wind=.099*np.sin(.91*z+.621*x)+.071*np.sin(4.12*x+.217*z)
    seed=rng.uniform(.054,.91,len(x))
    layers.append(np.column_stack((x,z,height,phi,seed,wind,x*0.+i)))
roots=np.vstack(layers).astype('f4')
for name in ['Bindweed.npy','Common.png']:assert not (DIR/name).exists()
np.save(DIR/'Bindweed.npy',roots,allow_pickle=False)
print('roots',len(roots),np.bincount(roots[:,-1].astype(int)))
W=2048;H=4096
# 44 m from left to right and 100 m along the hill.
xx=(np.arange(W,dtype='f4')[None]+.5)*(44./W)-26.
zz=(np.arange(H,dtype='f4')[:,None]+.5)*(100./H)-84.
def cloud(r,t):
    a=rng.uniform(-.52,.52,(int(t),int(r))).astype('f4')
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
seed=lair(xx,zz)
shadow=np.zeros((H,W),np.uint8)
scrape=np.zeros_like(shadow)
for x,z,h,a,r,j,i in roots:
    x0=int((x+26)*W/44);z0=int((z+84)*H/100)
    x1=int((x+26-h*1.16+.08*j)*W/44);z1=int((z+84+h*.51)*H/100)
    cv2.line(shadow,(x0,z0),(x1,z1),int(96+r*81),max(2,int(13*h)),cv2.LINE_AA)
    cv2.circle(shadow,(x0,z0),max(1,int(19*h)),187,-1,cv2.LINE_AA)
for _ in range(107000):
    x=int(rng.uniform(6,W-8));y=int(rng.uniform(4,H-7))
    a=1.41+.71*np.sin(.016*x+y*.027)+rng.normal()*.45
    cv2.line(scrape,(x,y),(int(x+7*np.cos(a)),int(y+5*np.sin(a))),int(rng.uniform(33,251)),1,cv2.LINE_AA)
mote=scrape.astype('f4')/255.
soil=np.clip(.254+seed*.711+.314*cloud(62,124)+.132*cloud(158,446)+.174*cloud(431,728),.0,1.)
marks=.728+.438*cloud(22,46)+.263*cloud(71,170)+.338*cloud(256,503)+.318*cloud(683,1711)+.221*cloud(1750,3796)+mote*.214
light=.67+.13*cloud(8,28)+.098*cloud(21,86)
amber=.49+.364*cloud(89,85)+.126*cloud(112,198)
a=np.zeros((H,W,4),np.uint8)
a[:,:,0]=np.clip(.554*cv2.GaussianBlur(shadow,(13,13),1.9)+.377*cv2.GaussianBlur(shadow,(45,45),11.)+.29*shadow,0.,255.)
for i,(lo,hi) in enumerate([(211,128),(161,154),(83,61)]):
    grain=((lo+(hi-lo)*soil)*(.93+.183*amber)+mote*(18+i*3))*np.sqrt(np.clip(marks*(.84+.197*light),.126,1.33))
    a[:,:,1+i]=np.clip(grain,0.,255.)
Image.fromarray(a).save(DIR/'Common.png',compress_level=3)
for name in ['Bindweed.npy','Common.png']:print(name,hashlib.sha256((DIR/name).read_bytes()).hexdigest())

