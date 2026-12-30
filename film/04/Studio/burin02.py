"""A graver's chart. Original incisions on one 25.4 mm silver study. X right, Z down.
Channels carry removed silver, slopes and heel pressure. Nothing here is a view."""
import numpy as np
from pathlib import Path
from math import sin,cos,pi
from PIL import Image
import sys
def edge(x):return -7.12+.056*(x-1.45)**2+.00048*(x-1.45)**3
def under(x):return -4.93+.041*(x-1.8)**2+.026*x
def cut(n=4096):
    unit=26/n
    bed=np.zeros((n,n),np.float32)
    chip=np.zeros_like(bed)
    rng=np.random.default_rng(1799)
    def line(q,w=.065,k=1.,shake=.007,tip=.68):
        p=np.array(q,float)
        m=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
        if m[-1]<.01:return
        u=np.linspace(0.,m[-1],max(int(m[-1]*5.6),5))
        rel=u/m[-1]
        x,y=np.array([np.interp(u,m,a) for a in p.T])
        a=rng.uniform(0.,2.*pi)
        sf=shake*(np.sin(u*2.96+a)+.49*np.cos(6.30*u-.35*a)+.61*rng.normal(size=len(u)))
        x+=sf*.72;y+=sf
        width=w*.5/unit*(1.+.123*np.sin(u*2.274+a)+.065*rng.normal(size=len(u)))
        width*=1.-tip*(np.maximum(0.,1.-np.minimum(u,m[-1]-u)/min(1.,.26*m[-1])))**2
        for j in range(1,len(u)):
            l,h=x[j-1:j+1]/unit+n*.5-.5
            t,b=y[j-1:j+1]/unit+n*.5-.5
            a0,a1=width[j-1:j+1]
            margin=max(a0,a1)*1.63+1.5
            ix,iy=max(0,int(min(l,h)-margin)),max(0,int(min(t,b)-margin))
            xx,yy=min(n,int(max(l,h)+margin+1)),min(n,int(max(t,b)+margin+1))
            dy,dx=np.ogrid[iy:yy,ix:xx]
            d1=h-l;d2=b-t
            f=np.clip(((dx-l)*d1+(dy-t)*d2)/(d1*d1+d2*d2+.00001),0.,1.)
            r=np.sqrt((dx-l-d1*f)**2+(dy-t-d2*f)**2)
            s=np.maximum(.52,a0+f*(a1-a0))
            ratio=r/s
            lift=bed[iy:yy,ix:xx]
            np.maximum(lift,np.minimum(1.,k*(1.-np.clip(ratio,0,1)**1.2)),out=lift)
            mark=chip[iy:yy,ix:xx]
            np.maximum(mark,k*np.clip(.72+.37*(s-r),0.,1.),out=mark)
    def sweep(a,b,c,d,w=.068,k=1.0):
        t=np.linspace(0.,1.,97)[:,None]
        p=(1.-t)**3*a+3.*(1.-t)**2*t*b+3.*(1.-t)*t*t*c+t**3*d
        line(p,w,k)
    # Two shoulder lines of a cambered cloth, hooked at the outer horn.
    x=np.linspace(-6.39,9.66,396)
    line(np.c_[x,edge(x)],.147,1.)
    line(np.c_[x+.028,edge(x)+.186+.037*np.sin(.89*x)],.054,.91)
    line(np.c_[x,under(x)],.101,1.)
    line(np.c_[x,under(x)-.149-.033*np.cos(x)],.036,.72)
    for a,b in [(-6.33,-6.75),(9.62,9.86)]:
        sweep((a,edge(a)),(b,edge(a)-.061),(b,under(a)+.26),(a,under(a)),.084)
    # Short strokes bitten into the underside, cuts ending against the belly.
    for i,s in enumerate(np.linspace(-6.24,9.42,82)):
        b=s+.53-.029*s
        end=under(s)
        fraction=.21+.2*abs(s*.106)+.10*cos(s*1.83)+.066*rng.random()
        if (i+1)%9==0:fraction=.93
        t=np.linspace(0.,fraction,23)
        line(np.c_[s+.277*t-.084*t*t,end+(edge(s)-end)*t],.029 if fraction<.9 else .059,.65 if fraction<.9 else .87,.008)
    # One narrow keel. Broken parallel cuts describe the gunwale.
    sweep((-4.25,1.621),(-1.33,1.098),(5.525,1.013),(8.8,.446),.113)
    sweep((-4.25,1.621),(-2.435,3.91),(6.652,4.06),(8.8,.446),.152)
    sweep((-4.11,1.799),(.3,1.631),(6.224,1.029),(8.724,.753),.057)
    sweep((-3.85,2.04),(-1.,3.03),(5.,3.17),(8.695,.665),.061,.93)
    sweep((-3.933,2.16),(-2.524,4.06),(6.48,3.95),(8.035,1.741),.044,.86)
    for j,s in enumerate(np.linspace(-3.1,7.46,57)):
        a=1.526-(s+3)*.069
        b=3.275-.050*(s-1.65)**2-.11*(s-1.65)
        line([(s,a+.221),(s-.251,b-.092)],.036,.6+.22*cos(j*.79),.005)
    # Triangulated support and shrouds.
    for p,w in [([(-6.33,-3.843),(1.81,1.232),(9.625,-2.95)],.066),
                ([(-4.17,1.643),(.646,-4.842),(8.664,.573)],.086),
                ([(.874,1.375),(.461,-4.79)],.119),
                ([(2.55,1.28),(1.113,-4.71)],.059),
                ([(-2.364,-4.16),(6.27,.88)],.037),
                ([(2.42,1.347),(5.21,-4.343)],.054),
                ([(-4.22,1.643),(-8.13,-.441)],.074),
                ([(.75,1.123),(-7.604,-.823)],.103),
                ([(-4.27,1.77),(-7.916,-.276)],.038),
                ([(-.53,.954),(-8.258,-.885)],.043)]:
        line(p,w,.96)
    # Aft fin and the fan of the stabiliser are hatched in different directions.
    outline=[(-6.28,-.35),(-9.88,-3.16),(-11.38,-.481),(-10.97,.514),(-6.28,-.35)]
    line(outline,.099,1.)
    for j in range(23):
        s=(j+.38)/23
        x=-11.22+1.36*s
        y=-.37-2.70*s
        line([(x,y),(x+(1.52+1.9*s)*.53,y+2.41*s+.262)],.049,.98,.004)
    line([(-6.37,-.355),(-10.76,1.845),(-11.069,.43)],.064,.93)
    for j in range(12):
        x=-10.918+j*.318
        line([(x,.432-j*.051),(x+.24,1.794-j*.158)],.031,.77,.004)
    for x,y,r in ((.678,-4.86,.099),(-4.037,1.67,.084),(1.824,1.29,.11),(-6.379,-.367,.071)):
        u=np.linspace(0,2*pi,33);line(np.c_[x+r*np.cos(u),y+r*np.sin(u)],.05)
    # Date, cut by eye. Wobbly open bowls, angled strokes, no typeface.
    baseline=6.869
    def glyph(px,py,sc,pts,w=.066):
        line([(px+sc*(x-.162*y),py+sc*(y-.152*x)) for x,y in pts],w,.97,.008)
    glyph(2.181,baseline,1.17,[(0.,-.93),(.381,-1.31),(.379,-.082),(.474,.03)],.085)
    glyph(2.181,baseline,1.17,[(.07,.09),(.796,-.064)],.056)
    glyph(3.204,6.708,1.12,[(0.,-.99),(.101,-1.291),(.964,-1.231),(.323,-.049),(.283,.164)],.089)
    glyph(3.204,6.708,1.12,[(.032,-1.18),(.892,-1.124)],.034)
    for px,py,sc in [(4.56,6.581,1.093),(5.76,6.34,1.133)]:
        a=np.linspace(.50,5.92,27)
        bowl=[(.433+.384*cos(t),-.931+.414*sin(t)) for t in a]
        glyph(px,py,sc,bowl+[(.819,-.901),(.715,-.523),(.546,-.211),(.374,-.033),(.116,.104)],.098)
        glyph(px,py,sc,[(.188,-1.152),(.162,-.821),(.31,-.633)],.034)
    dz,dx=np.gradient(bed)
    return np.stack([np.rint(255*np.clip(chip,0,1)),np.clip(128-dx*459.,0,255),np.clip(128-dz*459.,0,255),np.rint(255*bed)],axis=-1).astype('u1')
if __name__=='__main__':
    dest=Path(sys.argv[1])
    assert not (dest.parent/'project.lock.json').is_file() and not dest.exists()
    atlas=cut()
    Image.fromarray(atlas).save(dest,compress_level=4)
    print(dest,int((atlas[:,:,0]>0).sum()),dest.stat().st_size)

