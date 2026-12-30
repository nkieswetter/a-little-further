"""True-size work lofting on the face of a single eight by four foot
sheet. Artwork density, pale edge, sanguine constructions and independent
date. All coordinates on the stock are millimetres. First row is low y."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from math import pi,cos,sin
from inscriptionC import date_paths
from inscriptionC import W as letters
import sys
C=1981.2;H=1219.2
T=44.33;M=C/T
K=49.57
BASE=-205.20
U=np.linspace(0.,1.,1083)
def crown(q):
    return (4.*q*(1.-q)*(1.+(.5-q)*.897)-.999)*3.552-.148
def stock(q):
    d=(4.*(1.-2.*q)*(1.+(.5-q)*.897)-4.*q*(1.-q)*.897)*3.552/T
    norm=np.array([-d,np.ones_like(q)]).T/np.sqrt(1.+d*d)[:,None]
    warp=.057*sin(K*.297)*np.sin(pi*q)+.023*sin(K*1.74+.847)*(q-.35)
    return np.stack([C*(q-.5),M*crown(q)],1)+norm*(warp*M)[:,None],norm
def scratch(dest):
    w=4096;h=2048
    scale=h/H
    images=[Image.new('L',(w,h)) for _ in range(4)]
    nib=[ImageDraw.Draw(x) for x in images]
    rng=np.random.default_rng(121403)
    def coord(p):return tuple(np.floor(.5+np.array([w/2,h/2])+scale*p).astype(int).tolist())
    def stroke(q,weight=1.21,tone=187,num=0,shake=.15):
        points=np.asarray(q,dtype=float)
        p=points+rng.normal(size=points.shape)*shake
        a=[coord(x) for x in p]
        nib[num].line(a,fill=tone,width=max(1,round(weight*scale)),joint='curve')
    def segment(x,y,v,u,r=1.18,k=172,n=0):
        stroke([[x,y],[v,u]],r,k,n,.243)
    def ellipse(x,y,a,b,r=1.21,col=194,n=0,start=.0,end=2.*pi):
        t=np.linspace(start,end,121)
        stroke(np.stack([x+a*np.cos(t),y+b*np.sin(t)],1),r,col,n)
    def arrow(x,y,s=1,k=11.42):
        stroke([[x+s*k,y+2.29],[x,y],[x+s*k,y-2.12]],1.02,212)
        segment(x,y,x+s*k*.91,y,1.28,225)
    # Scribed station marks, ticked out with proportional dividers.
    line,normal=stock(U)
    for h1,d1,c1 in [(BASE,1.24,187),(-165.16,.72,112),(37.1,.716,94),(83.1,.581,119)]:
        segment(-1127.,h1,1111.,h1,d1,c1,2 if h1>0. else 0)
    for x,y in [(-1118.,479.),(-1118.,494.),(1118.,421.),(-1118.,-466.)]:
        segment(x,y,-x,y,.66,87)
    for ix,x in enumerate(np.linspace(-990.6,990.6,79)):
        ix0=round(ix*(len(U)-1)/78.)
        v=line[ix0,1]
        y=BASE+6.1+(ix%3==0)*7.3
        if ix%3==0:
            segment(x,BASE-23.5,x,51.+rng.normal()*7.,.717,98 if ix%6 else 151,2 if ix%6 else 0)
            segment(x-4.6,v,x+4.3,v,.917,184)
        else:segment(x,y,x,BASE-4.1,.91,114)
        if ix%6==0:
            segment(x-5.,37.1,x+4.7,37.1,1.1,171)
            segment(x-3.7,BASE-6.4,x+4.3,BASE+6.4,1.17,147)
            if ix!=0:
                arrow(x-1.,-176.,-1)
                arrow(x-151.,-176.,1)
                segment(x-151.,-176.,x,-176.,.725,181)
        if ix in (0,13,26,39,52,65,78):
            segment(x-2.,106.,x-2.,-182.,1.01,158,2)
            ellipse(x,v,3.7,3.7,.65,152,2)
    # Compass arcs and reversible construction. The two spar positions
    # carry the darkest working in the section after the long lip.
    for x in [-844.1,2.47,241.27]:
        a=(x+990.6)/C
        k=round(a*(len(U)-1))
        p,n=line[k],normal[k];t=np.array([n[1],-n[0]])
        for d in [26.8,31.06]:
            corners=np.array([p-d*t-9.*n,p-d*t-61.*n,p+d*t-61.*n,p+d*t-9.*n,p-d*t-9.*n])
            stroke(corners,.81,155,2)
        for i in range(13):
            u=i*4.22-26.5
            stroke([p+u*t-12.1*n,p+max(u-11.6,-26.5)*t-60.3*n],.71,172)
        c=p-35.3*n
        ellipse(*c,8.63,8.63,1.413,209)
        ellipse(*c,12.33,12.33,.723,134)
        segment(*c-17.*t,*c+17.*t,.877,164)
        segment(*c-19.*n,*c+21.*n,.774,153)
    for r in [158.7,151.8]:
        ellipse(-442.,-153.,r,r,.673,121,2,.288,2.54)
    for iy in [-111.,-96.73]:
        for j in range(69):
            u=-901.+25.47*j
            segment(u,iy,u+14.,iy,.727,81)
    # Reversible trial trace and a short erased return at the tail.
    crown0=(4.*U*(1.-U)*(1.+(.5-U)*.217)-1.)*1.032*M-119.
    dots=np.stack([C*(U-.5),crown0],1)
    for j in range(0,len(U)-7,14):stroke(dots[j:j+7],1.12,132,2,.21)
    for j in range(70):
        i=rng.integers(751,1051)
        z=rng.normal()*3.17
        stroke(line[i:i+17]+normal[i:i+17]*(z+13.76),.672,int(rng.integers(42,118)),0,.28)
    # Carry the thickness of the metal as a waterline of chalk over
    # the dark graphite. Diagonal riffling sinks away on the return.
    for i in range(2,len(U)-3,2):
        u=rng.normal()*.36
        stroke([line[i+1]+normal[i+1]*(8.2+u),line[i-1]+normal[i-1]*(-9.2+u)],.77,int(rng.integers(87,158)))
    for d,g,l,t,j in [(11.35,3.113,225,0,.226),(9.61,2.622,249,1,.212),(13.135,.9,104,1,.43),(-3.1,2.173,173,0,.301),(-10.41,2.84,229,0,.271),(-12.,.834,187,0,.412),(-16.8,.842,82,2,.437)]:
        stroke(line+normal*d,g,l,t,j)
    # Fractions, a knurled turn of the compass and an enlarged spar end.
    def letters_at(x,y,text,h=18.7):
        for j,c in enumerate(text):
            for st in letters[c]:
                v=np.array(st)
                pts=np.stack([x+h*(.721*j+v[:,0]-.22*v[:,1]),y-h*v[:,1]+.371*j],axis=1)
                stroke(pts,1.35,224)
    letters['6']=[[[ -a,-b] for a,b in st] for st in letters['9']]
    for x,k in [(-990.6,'0'),(-660.4,'1'),(-330.2,'2'),(.0,'3'),(330.2,'4'),(660.4,'5'),(990.6,'6')]:
        letters_at(x-6.,64.1,k,14.7)
    for y in [84.6,97.1]:
        segment(-992.2,y,-144.,y,.822,143)
        segment(-63.,y,1010.,y,.844,131)
    for x,s in [(-991.,1),(991.,-1)]:arrow(x,97.,s,27.)
    for q,r,h1 in [(-895.,-371.,121.),(-542.,-381.,91.)]:
        for i in [-1,1]:
            segment(q+i*.61*h1,r-.45*h1,q+i*.61*h1,r+.45*h1,.9,171)
            segment(q-.61*h1,r+i*h1*.45,q+.61*h1,r+i*h1*.45,1.3,217)
            ellipse(q,r,h1*.27,h1*.27+i*3.16,.882,193)
        segment(q,r-.7*h1,q,r+.96*h1,.671,151,2)
        segment(q-.81*h1,r,q+.81*h1,r,.892,131,2)
        for j in range(12):
            d=h1*(j+1.)/36.
            segment(q-.61*h1+d,r+.45*h1,q-.61*h1,r+.45*h1-d*1.7,.71,136)
    # Independent inscription. No system glyphs, typeset caption or clock.
    for item in date_paths():
        stroke(item,.77,241,3,.048)
        stroke(item-[.56,.13],.97,223,3,.121)
        stroke(item+[.41,.011],.65,212,3,.111)
    p=Path(dest)/'Sections.png'
    if p.exists() or (p.parent/'project.lock.json').exists():raise ValueError(p)
    Image.merge('RGBA',images).save(p,compress_level=6)
if __name__=='__main__':scratch(sys.argv[1])
