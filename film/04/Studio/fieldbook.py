"""The field book. Paint property lines in their own coordinates. Plot shade
from the foot, crown and sun of every plant. The stations also build the solids."""
from pathlib import Path
import numpy as np, cv2
from watershed import land,bend,width,littoral,K
from math import pi,cos,sin,hypot
from PIL import Image
import sys
out=Path(sys.argv[1])
if not (out/'project.json').exists() or (out/'project.lock.json').exists():raise ValueError('Open revision only')
r=np.random.default_rng(1799);un=r.uniform
dim=2048;sc=dim/768.
def pix(x,z):return (round((x+384)*sc-.5),round((z+498)*sc-.5))
def path(x,z):return np.array([pix(a,b) for a,b in zip(x,z)],np.int32)
def noise(size,n,bicubic=True):
    small=r.normal(size=(n,n)).astype('f4')
    return cv2.resize(small,(size,size),interpolation=cv2.INTER_CUBIC if bicubic else 1)
# The arable beyond the ridge warms in strips. The near fields are grazing.
chart=np.full((dim,dim,3),[120,129,60],np.uint8);shade=np.zeros((dim,dim),np.uint8)
palette=np.array([[131,144,61],[184,160,83],[169,142,76],[167,166,91],[106,122,66],[114,135,65],[141,145,60],[120,121,74],[135,141,70],[188,174,91],[136,109,65],[103,118,51],[140,140,73],[125,145,65],[89,115,62],[166,152,79]])
def weft(x,z):
    return (x+.215*z+5.*np.sin(.041*z+.006*x)+2.1*np.cos(.115*z+.018*x)+2.3*np.cos(.045*x-.048*z),z-.19*x+5.1*np.sin(.044*x-.003*z)+1.8*np.cos(.043*z+.082*x))
def move(x,z):return x+1.*np.sin(.226*z+.048*x)+.53*np.sin(.11*z),z+.85*np.sin(.133*x-.009*z)+.31*np.cos(.26*x)
def wall(a,b,n=33):
    return np.stack(move(*weft(*np.linspace(a,b,n).T)),1)
h,v=np.meshgrid(np.arange(-9,11),np.arange(-15,11))
joints=np.stack([63*h+un(-14.,14.,h.shape),49.*v+un(-11.,11.,h.shape)],2)
rows=[]
for j in range(len(h)-1):
    for k in range(h.shape[1]-1):
        a,b,c,d=joints[j,k],joints[j,k+1],joints[j+1,k+1],joints[j+1,k]
        sides=[wall(p,q) for p,q in [(a,b),(b,c),(c,d),(d,a)]]
        contour=np.vstack(sides)
        if np.min(abs(contour[:,0]))>405 or np.min(contour[:,1])>280 or np.max(contour[:,1])< -510:continue
        color=palette[r.integers(len(palette))]
        poly=path(*contour.T);cv2.fillPoly(chart,[poly],tuple(map(int,color)))
        cv2.polylines(chart,[poly],True,tuple(map(int,color*.83)),r.integers(2,9).item(),cv2.LINE_AA)
        if un()<.46:
            # A cut field. Deviations in the swaths are particular to the plot.
            aa=np.linspace(a,b,23);bb=np.linspace(d,c,23)
            for i in range(1,22):
                cc=color*un(.886,1.09)
                cv2.polylines(chart,[path(*wall(aa[i],bb[i],11).T)],False,tuple(map(int,cc)),r.integers(1,4).item(),cv2.LINE_AA)
        for n in [0,3]:
            if un()>.19:rows.append(sides[n])
# cart track by cottages, a second hollow way to the water
def scratch(x,z):
    p=path(x,z)
    cv2.polylines(chart,[p],False,(106,104,64),17,cv2.LINE_AA)
    cv2.polylines(chart,[p],False,(177,153,100),10,cv2.LINE_AA)
    cv2.polylines(chart,[p],False,(163,144,98),3,cv2.LINE_AA)
zz=np.linspace(-425.,271.,700);road=lambda z:72.+23.*np.sin(.0231*z+.63)+12.*np.cos(z*.016)+3.*np.sin(z*.089)
scratch(road(zz),zz)
xx=np.linspace(-269.,75.,400);scratch(xx,91.+.094*(xx-80.)+7*np.sin(xx*.056)-2.*np.cos(xx*.128))
trees=[];homes=[]
def spot(x,z,rad,color,ax=.81,tilt=22.):
    cv2.ellipse(shade,pix(x,z),(max(round(rad*sc),1),max(round(rad*sc*ax),1)),tilt,0.,360.,int(color),-1,cv2.LINE_AA)
def upright(x,z,h,rad,kind):
    trees.append([x,z,h,rad,kind,un()])
    # A little ground occlusion as well as the stretched canopy shadow.
    ax,bz=K[0]/K[1],K[2]/K[1]
    spot(x,z,rad*1.24,126)
    if kind:
        cv2.line(shade,pix(x,z),pix(x-ax*h*.79,z-bz*h*.79),131,max(1,int(h*.22)),cv2.LINE_AA)
    spot(x-ax*h*.696,z-bz*h*.696,rad*1.48,188,.69,49.)
    for j in range(3):
        a,b=un(-.52,.52,2)*rad
        spot(x-ax*h*.808+a,z-bz*h*.808+b,rad*un(.36,.79),r.integers(148,217))
def clear(x,z):
    return littoral(x,z)<-2.1 and abs(x-road(z))>3.2 and abs(z-(91.+.094*(x-80.)+7*np.sin(x*.056)-2.*np.cos(x*.128)))>3.6 and not (17<x<83 and 44<z<119) and not (x>-58 and x<32 and z>178) and not (-23<x<35 and -30<z<56)
for row in rows:
    d=np.r_[0.,np.linalg.norm(np.diff(row,axis=0),axis=1).cumsum()]
    s=un(0.,3.4);gap=un(5.,d[-1]-7.);one=un()
    while s<d[-1]:
        x,z=[np.interp(s,d,a) for a in row.T]
        far=hypot(x-4.,(z-80.)*.76)
        rad=un(.96,1.74)*(1.27 if far>150. else 1.)
        tall=un()<.054
        if clear(x,z) and abs(s-gap)>3.4 and abs(x)<390. and -509.<z<270.:
            if tall:upright(x,z,un(6.,13.),un(2.38,5.),1)
            elif un()<.978:upright(x+un(-.28,.28),z+un(-.26,.26),rad*un(1.05,1.69),rad,0)
        s+=rad*un(1.04,1.58)
# Hand-placed stand along the returning bend. Gap over wide water.
for a,b,side in [(-186,-135,-1),(-111,-74,1),(-68,-39,-1),(-41,-19,1),(-10,14,-1),(38,77,-1),(67,109,1),(117,143,-1),(2,13,1)]:
    t=a+1.
    while t<b:
        z=t+un(-1.1,1.1);x=bend(z)+side*(width(z)+un(.66,3.03))
        if x< -18 or x>15 or z< -31:upright(x,z,un(6.,11.),un(2.1,4.1),2)
        t+=un(3.8,8.9)
for x,z in [(-84,83),(-93,109),(-66,145),(-39,169),(-45,167),(-41,179),(-49,158),(25,145),(50,136),(62,116),(33,120),(47,57),(88,65),(37,52),(57,50),(112,101),(118,105),(32,33),(20,88),(-16,110),(-18,106)]:
    upright(x,z,un(8.2,14.5),un(3.5,5.4),1)
for x in np.arange(-58.,38.,1.48):
    if -35.<x< -30.:continue
    z=201.34+1.8*sin(x*.105)+.141*(x+14)+un(-.33,.33)
    high=un(3.51,5.45)+.49*sin(x*.59)
    upright(x,z,high,un(1.4,2.1),3)
for j in range(31):
    x=un(28.,61.);z=un(63.,108.)
    if abs(z-(91.+.094*(x-80.)+7*np.sin(x*.056)-2.*np.cos(x*.128)))<7:continue
    if any(hypot(x-q[0],z-q[1])<12.1 for q in homes):continue
    homes.append([x,z,un(8.,11.6),un(5.1,6.7),un(3.1,5.),un(-.45,.36)+(1.53 if j%4==2 else 0.),un()])
homes.extend([[24.,78.,13.,5.8,5.6,.19,.56],[79.,112.,18.,7.2,3.93,-.321,.71],[99.,39.,14.,6.4,4.1,.073,.37],[131.,-56.,9.,6.,4.,.3,.51],[154.,-64.,9.,6.,4.,1.35,.53]])
for x,z,w,l,y,a,t in homes:
    spot(x-3.,z-3.,w*.61,183,.79,a*57.)
    for dx in [-w*.8,w*.9]:
        if un()>.26:upright(x+dx,z+un(-4.,4.),un(3.,7.6),un(1.7,2.84),1)
print(len(trees),'plants and',len(homes),'buildings',flush=True)
np.save(out/'Orchard.npy',np.asarray(trees,dtype='f4'));np.save(out/'Eaves.npy',np.asarray(homes,dtype='f4'))
shade=cv2.GaussianBlur(shade,(7,7),1.23)
m=1.+.05*noise(dim,79)+.039*noise(dim,196)+.047*noise(dim,517)+.046*noise(dim,1024)+.052*noise(dim,2048)
chart=(chart*m[:,:,None]).clip(1,248).astype('u1')
atlas=np.empty((2048,3072,4),dtype='u1');atlas[:,:2048,0]=shade;atlas[:,:2048,1:]=chart
# Seamless turbulence for leaves, water and woven selvage, sampled at multiple scales
def tile(n):
    q=r.normal(size=(n,n)).astype('f4')
    xx,yy=np.meshgrid(np.arange(1024,dtype='f4')*(n/1024.),np.arange(1024,dtype='f4')*(n/1024.))
    return cv2.remap(q,xx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
for j in range(4):
    val=tile([23,41,122,198][j])+.6*tile([65,79,158,273][j])+.55*tile([138,184,326,420][j])+.313*tile(492)+.32*tile(1024)
    atlas[:1024,2048:,j]=np.clip(128.+38.*val,0,255)
# Flint, greywacke, quartz and chips of brick across a two-metre gravel tile.
silt=np.full((1024,1024,3),[121,101,76],'u1')
hmap=np.full((1024,1024),18,'u1')
for i in range(5900):
    ax=un(0.,1.)**3*16.+2.4 if i<3300 else un(1.,5.8)
    bz=ax*un(.47,.98);x,z=r.integers(1024,size=2);a=un(-pi,pi)
    j=int(ax*1.4+1.);xx,zz=np.meshgrid(np.arange(-j,j+1),np.arange(-j,j+1))
    u=(xx*cos(a)+zz*sin(a))/ax;v=(zz*cos(a)-xx*sin(a))/bz
    e=u*u+v*v+.13*np.sin(7*u+3*v+2.*i)*np.cos(v*3.-u*2.)
    sel=e<1.;d=np.sqrt(1.-e[sel]);tx=(xx[sel]+x)%1024;tz=(zz[sel]+z)%1024
    hmap[tz,tx]=np.clip(68.+ax*3.36+82*d,0,255)
    col=np.array([[165,140,107],[129,95,60],[65,61,55],[138,123,100],[185,172,147],[113,102,89],[141,115,82],[103,78,61],[125,131,132],[170,149,122],[106,106,94],[90,78,68]])[r.integers(12)]*un(.73,1.23)
    grade=.73+.31*d+.16*(u[sel]+v[sel])
    if i%9==1:grade+=.37*np.exp(-((u[sel]-.286*v[sel]-.38)*14.)**2)
    silt[tz,tx]=(col*grade[:,None]).clip(0,255)
s=tile(33)*.076+tile(294)*.053+tile(1024)*.1+1.
atlas[1024:,2048:,1:]=(silt*s[:,:,None]).clip(1,254)
atlas[1024:,2048:,0]=hmap
Image.fromarray(atlas).save(out/'TheVale.png',compress_level=2)

