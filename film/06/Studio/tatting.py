"""Plain weave panel work. Registration, paired stitching, pale tape
and oil marks, on the developed chord and true span, in metres."""
from PIL import Image, ImageDraw
from pathlib import Path
import numpy as np
import sys
def panel(outer):
    w=4096;h=1024
    images=[Image.new('L',(w,h)) for j in range(4)]
    pens=[ImageDraw.Draw(a) for a in images]
    rng=np.random.default_rng(771)
    step=(5.992+6.301)/42.
    def p(x,y):return round(x*320.+w*.5),round(h*.5+20./24.*h*(y-.5))
    def line(path,thick=1,val=218,k=0):
        pens[k].line([p(x,y) for x,y in path],width=thick,fill=val,joint='curve')
    def stroke(x,z,b,d,w=1,q=184,c=0):line([(x,z),(b,d)],w,q,c)
    for j in range(43):
        x=-5.992+j*step
        # A strip over each rib. Under-stitch, two independent returns
        # and a tiny bridge across the seam every thumb's breadth.
        t=np.linspace(-.018,1.018,120)
        v=x+.00154*np.sin(16.7*t+.713*j)+.00077*np.cos(39.18*t+.789*j)
        path=list(zip(v,t))
        line(path,12,63,0)
        line(path,10,187,2)
        line(path,4,231,2)
        for s in [-1.,1.]:
            line(list(zip(v+s*.0133,t)),1,128,0)
            for k in range(47):
                y=(k+.291*j%1.)/47.
                a=x+.011*s+rng.normal(0.,.001)
                stroke(a,y,a,y+.0079,1,198,1)
                stroke(a-.001,y,a-.001,y+.0016,1,207)
                if k%4==1:stroke(x-.013,y,x+.013,y+.002,2,203,1)
        for k in range(3):
            y=rng.uniform(.0,1.)
            v0=x+rng.normal(0.,.041)
            stroke(v0,y,v0+.0043,y+.039,1,54,3)
    for y in [.01,.047,.078,.661,.695,.969,.994]:
        stroke(-6.37,y,6.38,y,2,121)
        stroke(-6.37,y+.004,6.38,y+.004,3,148,2)
    for x in [-5.517,-3.976,-2.371,-.804,.796,2.508,4.184,5.831]:
        for y in [.047,.681]:
            poly=[(x-.08,y-.043),(x+.078,y-.041),(x+.056,y+.057),(x-.049,y+.064),(x-.08,y-.043)]
            pens[3].polygon([p(*a) for a in poly],fill=115)
            line(poly,2,211)
            for k in range(24):
                x0=x+.057*rng.standard_normal();y0=y+.03*rng.standard_normal()
                u,v=p(x0,y0);r=int(.5+abs(rng.standard_normal())*2)
                pens[3].ellipse([u-r,v-r,u+r,v+r],fill=int(rng.integers(57,166)))
            for s in [-1.,1.]:
                for d in [-1.,1.]:
                    line([(x+.012*s,y+.003*d),(x+.063*s,y+.028*d),(x+.136*s,y+.095*d)],1,83)
    q=Path(outer,'Cotton.png')
    if q.exists() or (q.parent/'project.lock.json').exists():raise ValueError(q)
    Image.merge('RGBA',images).save(q,compress_level=6)
if __name__=='__main__':panel(sys.argv[1])
