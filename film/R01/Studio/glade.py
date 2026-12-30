"""R01. Keep the measured property lines and cast the new plantings onto
the contour chart. Same 768 m register, four original channels. Retain the
old field book separate. Stand heights in metres, never projected pixels."""
import numpy as np
from pathlib import Path
from PIL import Image
import cv2, sys
from eyot import *
cv2.setNumThreads(1)
out=Path(sys.argv[1])
assert not (out/'project.lock.json').exists() and not (out/'Alder.npy').exists()
dim=2048;sc=dim/768.
def pix(x,z):return (round((x+384)*sc-.5),round((z+498)*sc-.5))
def path(x,z):return np.array([pix(a,b) for a,b in zip(x,z)],np.int32)
r=np.random.default_rng(1743);un=r.uniform
with Image.open(out/'TheVale.png') as old:atlas=np.asarray(old).copy()
chart=atlas[:,:2048,1:].copy();shade=np.zeros((2048,2048),'u1')
plants=np.load(out/'Orchard.npy').astype(float);homes=np.load(out/'Eaves.npy').astype(float)
# The downhill court. Rotate the wagon shed across the lane and leave room
# for its yard. The low bakehouse is attached to the return side.
homes[0,5]=.317;homes[1,5]=-.32
homes[3,:]=[44.2,80.54,11.5,6.7,3.66,-.445,.932]
homes[4,:]=[29.,65.59,9.16,5.31,3.35,-.021,.392]
homes[6,:]=[23.8,78.1,13.4,6.05,5.14,.162,.42]
homes=np.vstack([homes,[34.9,73.5,9.05,5.33,3.1,1.48,.93],[20.4,71.19,5.4,3.65,2.72,1.508,.053],
                 [69.61,-33.76,11.,6.75,4.05,.211,.23],[57.43,-29.12,8.2,5.712,3.49,1.63,.59],
                 [65.57,-23.44,8.7,5.27,2.82,.03,.68],
                 [-95.,58.,15.,5.61,4.04,-.42,.38],[-88.,51.1,7.4,5.95,3.21,.524,.66],
                 [-109.,57.,8.37,5.94,3.73,.16,.8],[138.,-55.,7.9,4.7,3.1,-1.3,.84]])
def lane(x):
    return 91.+.094*(x-80.)+7.*np.sin(.056*x)-2.*np.cos(.128*x)
def stroke(x,z,w,hue):
    cv2.polylines(chart,[path(x,z)],False,tuple(map(int,hue)),max(1,int(w*sc)),cv2.LINE_AA)
def oval(x,z,s,b,deg,clr):
    cv2.ellipse(chart,pix(x,z),(max(round(s*sc),1),max(round(b*sc),1)),deg,0.,360.,tuple(map(int,clr)),-1,cv2.LINE_AA)
def spot(x,z,radius,color,ax=.81,tilt=22.):
    cv2.ellipse(shade,pix(x,z),(max(round(radius*sc),1),max(round(radius*sc*ax),1)),tilt,0.,360.,int(color),-1,cv2.LINE_AA)
# Let the road meet swept dirt. A greener middle in the ruts where
# wheels miss it. Save a field gate at x = -1.4.
track=np.linspace(-65.,90.,230)
for dz in (-.91,.84):
    stroke(track,lane(track)+dz+.143*np.sin(.37*track),.452,[189,159,107])
for x,z,dx,b,angle in [(27.1,72.14,7.5,5.47,12.),(62.1,-28,6.4,5.,13.),(-96.,52.,7.8,4.64,-13.)]:
    for k in range(200):
        a=un(-np.pi,np.pi);l=un(.0,.855);d=un(.28,1.)
        oval(x+np.cos(a)*l*dx,z+np.sin(a)*l*b,d*2.3,d*1.59,angle,np.array([166,143,100])*un(.827,1.12))
def walk(q,size):
    t=np.linspace(0.,1.,40)
    x,z=np.stack([np.interp(t,np.linspace(0,1,len(q)),v) for v in np.array(q).T])
    stroke(x,z,3.*size,[128,115,73]);stroke(x,z,2.25*size,[151,131,88])
    for s in [-1.,1.]:
        stroke(x+s*.64*size,z,.634*size,[186,159,106])
walk([(-1.46,lane(-1.46)),(-1.33,75.),(-.13,72.3),(4.7,67.8),(6.1,64.)],1.07)
walk([(31.,lane(31)),(31.2,80.5),(31.8,75.),(27.2,72.)],1.09)
walk([(73.,lane(73)),(72.,84.),(67.,79.),(58.,73.)],.838)
walk([(67.,-27.),(74.,-28.2),(82.,-31.),(83.,-33.)],.873)
# Hay swaths follow the slope. Uneven ends beside the turn at the hedge.
rows=[]
for j in range(23):
    x0=-22.5+j*1.69;z=np.linspace(46.+un(-1.4,.7),75.+un(-1.73,.91),36)
    x=x0+2.7*np.sin(.119*z+.011*x0)-.016*(z-64.)**2+.091*np.sin(.52*z+j*.18)
    good=(land(x,z)>2.78)&(x<14.4)&(x>-15.)&(z<lane(x)-6.6)
    if sum(good)<3:continue
    q=path(x[good],z[good])
    for i in range(len(q)-1):
        a,b=q[i];t=np.mean(chart[b-1:b+2,a-1:a+2],(0,1))
        if t[0]>144:
            cv2.line(chart,tuple(q[i]),tuple(q[i+1]),tuple(map(int,t*un(.875,.941))),1,cv2.LINE_AA)
# Closely cropped pasture towards the bar and the salt of dried grass.
for k in range(700):
    x=un(-14.,37.);z=un(19.,49.)
    if land(x,z)<.34:continue
    a,b=pix(x,z);t=np.mean(chart[b-1:b+2,a-1:a+2],(0,1))
    v=un(.847,1.105);s=un(.09,1.07)
    oval(x,z,1.46*s,.48*s,un(-50,30),t*v)

# Break the old planting cadence. Retain the land ownership pattern, but
# vary setbacks, age and management. Crown type 4 is the open-grown oak.
stands=[]
def set_tree(x,z,h,w,k,seed=None):
    stands.append([x,z,h,w,k,un() if seed is None else seed])
for j,(x,z,h,w,k,v) in enumerate(plants):
    k=int(k)
    if k==3:
        z+=5.49
        if abs(x+18.6)<11.67:w*=.68
        h=min(h*1.047,6.13)
    elif k==0:
        if (abs(x)<23 and 59<z<96) or (-59<x<52 and 28<z<47) or (abs(x+8.)<17 and -56<z<-26):continue
        if un()<.187:continue
        x+=un(-.73,.73);z+=un(-.72,.72)
        h*=un(.48,1.17)
        w*=un(.83,1.46)
        if un()<.22:h*=.51;w*=1.25
    elif k==1:
        if j in [5364,5367,5372,6845,6846,6847,6910,6913,6914,6915,6916,6917,6918,6840,6844]:continue
        if k and x<-22 and z<-140 and un()<.11:continue
        w*=un(.76,1.41)
    elif k==2:
        if -55.<z<84.:continue
        d=np.sign(x-bend(z))
        x=bend(z)+d*(width(z)+un(1.24,3.5)-(head(z) if d>0. else 0.))
    if (-159.<z<200. and abs(x)<175.) and (littoral(x,z)>-.81 or np.any(np.linalg.norm(homes[:,:2]-[x,z],axis=1)<5.46)):continue
    set_tree(x,z,h,w,k,v)
# Pollards on the cut bank, stiff when young, older heads shaken over the
# stream. A low dark alder grazes one side of the shadow track at the exit.
for x,z,h,w in [(-32.8,-5.7,6.8,2.61),(-32.9,-1.2,4.36,2.36),(-34.3,7.,8.6,3.62),(-39.8,15.6,6.7,2.42),
    (-43.6,20.5,8.16,3.1),(-52.7,30.7,7.1,3.22),(-58.1,42.5,4.1,1.76),(-70.6,57.4,8.6,3.01),(-78.,60.,6.4,2.68),
    (4.36,-22.4,4.7,1.7),(-13.48,-37.61,5.32,2.13),(1.34,-33.49,6.82,2.636),(-2.217,-30.9,3.71,1.64)]:
    set_tree(x,z,h,w,2)
for q in [(-12.67,108.2,13.7,6.82,4),(-19.3,105.46,9.4,3.21,1),(9.76,104.41,9.15,3.73,1),
  (15.1,88.1,6.91,3.02,1),(35.39,53.15,12.77,6.3,4),(39.,51.7,7.36,3.45,1),(29.,35.3,10.8,4.03,1),
  (20.8,63.7,6.24,2.87,1),(1.87,79.27,3.39,1.58,1),(38.,85.,4.87,2.41,1),
  (48.,109.,6.23,2.36,1),(60.,-35.,9.97,4.42,4),(32.,-2.3,10.1,3.61,1),
  (27.,-4.,6.83,2.,1),(-85.,54.8,7.86,3.42,4),(-83.,52.,6.14,2.21,1),(-38.,-17.,10.71,5.74,4)]:
    set_tree(*q)
# Broken thorn across the top of the hay. Creeping shoots either side
# of a fallen panel. Leave the hot part of the field open to the glider.
for j in range(64):
    x=-53.+j*1.11+un(-.27,.27)
    z=lane(x)-5.88+un(-.33,.33)
    if -4.4<x<1.35 or -16.<x<-13.1 or x>16. or un()<.139:continue
    h=1.+.461*np.sin(1.049*x)+.27*np.cos(.31*x)+un(.0,.6)
    set_tree(x,z,h,un(.74,1.21),0)
for j in range(27):
    z=46.+j*1.14;x=17.6-2.6*np.cos(z*.061)+un(-.24,.24)
    if 58.<z<63. or z>67.:continue
    set_tree(x,z,un(.7,1.54),un(.67,1.402),0)
# A few scrawny suckers in the low fence and sheep track.
for x,z,h,w in [(7.72,57.63,.61,.97),(12.2,57.34,1.03,1.17),(14.2,58.17,1.56,1.74),(13.58,60.56,.88,1.31),
   (13.7,62.4,.73,1.16),(13.1,64.4,.76,.95),(13.91,66.82,.87,1.26),(13.6,68.2,.52,.67),(13.5,69.1,.48,.72),
   (-3.5,74.2,.81,.61),(-3.9,73.3,.37,.58),(-3.84,75.,.85,.51)]:
    set_tree(x,z,h,w,0)
# River roots. Alder shoots below the tall new head.
for x,z,h,w in [(-3.3,-31.,1.39,.81),(-13.87,-38.2,1.41,.793),(-.139,-30.63,1.61,1.356),
   (-14.67,-39.23,.94,.91),(5.53,-23.1,1.47,.82),(5.12,-22.48,1.01,1.22),
   (4.05,-22.54,1.07,.686),(-32.92,-.741,2.3,1.57),(-33.36,-3.7,1.19,1.76)]:
    set_tree(x,z,h,w,0)
# Cast a single registered shadow family per plant. No second set of
# detached shadows when a crown moves. Keep cuts in the woody silhouettes.
for x,z,h,w,k,v in stands:
    spot(x,z,w*.79,137)
    ax,bz=K[0]/K[1],K[2]/K[1]
    if k:
        cv2.line(shade,pix(x,z),pix(x-ax*h*.79,z-bz*h*.79),147,max(1,int(h*.206)),cv2.LINE_AA)
    m=5 if k else 2
    for j in range(m):
        a,b=np.cos(2.39996*j+v*4.),np.sin(2.39996*j+v*4.)
        hh=h*un(.534,.916)
        spot(x-ax*hh+.53*w*a,z-bz*hh+.53*w*b,w*un(.572,.962),r.integers(126,202),un(.57,.91),un(30,63))
for x,z,w,d,h,a,t in homes:
    c=np.cos(a);s=np.sin(a)
    corners=np.array([[-1,-1],[-1,1],[1,1],[1,-1]])*[w*.518,d*.526]@np.array([[c,s],[-s,c]])
    pts=np.vstack([corners+[x,z],corners+[x,z]-K[[0,2]]/K[1]*(h+.13*d)])
    cv2.fillConvexPoly(shade,cv2.convexHull(path(*pts.T)),187,cv2.LINE_AA)
    cv2.fillConvexPoly(shade,path(*(corners*1.071+[x,z]).T),223,cv2.LINE_AA)
atlas[:,:2048,0]=cv2.GaussianBlur(shade,(5,5),.783)
atlas[:,:2048,1:]=chart
# Wrap a guard width of 32 pixels around both periodic material tiles.
# Compute mip footprints in unwrapped coordinates in the surface.
for z in (0,1024):
    q=cv2.resize(atlas[z:z+1024,2048:],(960,960),interpolation=cv2.INTER_AREA)
    atlas[z:z+1024,2048:]=np.pad(q,((32,32),(32,32),(0,0)),mode='wrap')
np.save(out/'Alder.npy',np.array(stands,dtype='f4'))
assert np.array_equal(np.load(out/'Yards.npy'),np.array(homes,dtype='f4'))
Image.fromarray(atlas).save(out/'Mead.png',compress_level=3)
print(len(stands),'plants',len(homes),'buildings')
print('waterside',[(x,z,round(land(x,z),2)) for x,z,h,w,k,v in stands if k and land(x,z)<.0 and abs(z)<132.])
