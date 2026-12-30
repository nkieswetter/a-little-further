"""Two-foot rule maker's hand. A local-scale engraving for the quadrant,
mm from the lower spindle. The vermilion witness has its own channel."""
from PIL import Image,ImageDraw
from math import sin,cos,pi,radians
from pathlib import Path
import sys,numpy as np
# Each numbered cut is a pen stroke. Preserve the nicked serifs and the
# slight disparity in loops. A list of strokes avoids a system typeface.
letters={
'0':[[(-.16,.37),(-.29,.17),(-.31,-.1),(-.24,-.39),(-.1,-.498),(.094,-.481),(.238,-.31),(.283,.04),(.197,.36),(.071,.49),(-.055,.51),(-.16,.37)]],
'1':[[(-.214,-.347),(.011,-.489),(.032,.472)],[(-.219,.479),(.241,.479)]],
'2':[[(-.281,-.219),(-.218,-.406),(-.064,-.491),(.12,-.464),(.247,-.327),(.223,-.142),(.103,.035),(-.275,.432),(-.286,.486),(.247,.468),(.296,.353)]],
'3':[[(-.271,-.357),(-.207,-.451),(.028,-.506),(.201,-.401),(.213,-.22),(.135,-.114),(-.04,-.011),(.159,.04),(.257,.151),(.22,.352),(.087,.476),(-.104,.493),(-.267,.371)]],
'5':[[(.222,-.539),(.153,-.46),(-.187,-.452),(-.237,-.033),(-.106,-.119),(.063,-.104),(.232,.014),(.256,.194),(.188,.376),(.044,.48),(-.123,.465),(-.27,.378)]]}
def build(dest):
    W=3072;H=1536;scale=W/112.
    images=[Image.new('L',(W,H)) for _ in range(4)]
    pens=[ImageDraw.Draw(k) for k in images]
    rng=np.random.default_rng(1308)
    def pos(q):
        x,y=q
        return round(W*.5+x*scale),round(H*.5+(y-57.)*scale)
    def stroke(k,path,r=.08,c=255):
        a=[pos(q) for q in path]
        pens[k].line(a,width=max(1,round(scale*r)),fill=c,joint='curve')
    def arc(a,b,r,w,c=255,layer=0):
        z=np.radians(np.linspace(a,b,391))
        stroke(layer,list(zip(r*np.sin(z),r*np.cos(z))),w,c)
    def radial(a,x,y):
        a=radians(a)
        return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
    def label(m,text,y,h):
        for j,c in enumerate(text):
            x=(j-.5*(len(text)-1))*.714*h+rng.normal()*.071
            for v in letters[c]:
                pts=[radial(m,x+h*p,y+h*q) for p,q in v]
                stroke(0,pts,.231,235)
                stroke(1,[(x-.126,y+.139) for x,y in pts],.133,166)
    for r,w in [(45.14,.086),(46.05,.16),(51.31,.082),(52.1,.22),(62.48,.083),(63.08,.141),(69.21,.11),(72.13,.36),(72.81,.069)]:
        arc(-36.18,36.18,r,w,219)
    for j in range(-70,71):
        a=j*.5
        heavy=(j%10==0)
        s=63.27 if heavy else 65.03 if j%2==0 else 67.14
        w=.248 if heavy else .122 if j%2==0 else .091
        stroke(0,[radial(a+rng.normal()*.012,0,s),radial(a,0,72.3)],w,242 if heavy else 202)
        if heavy:
            stroke(1,[radial(a,.151,s),radial(a,.151,72.3)],.076,182)
            if abs(j)<=60:
                label(a,str(abs(int(a))),57.73,3.347 if abs(j)<20 else 2.964)
            stroke(0,[radial(a,0,50.94),radial(a,0,48.68)],.156,195)
    # Nicked arc and filing from the same pivot.
    for i in range(235):
        a=rng.uniform(-36.,36.);r=rng.uniform(44.,74.)
        length=rng.uniform(.007,1.31)
        stroke(2,[radial(a,0,r),radial(a+length,0,r+rng.normal()*.074)],rng.uniform(.026,.099),int(rng.integers(41,164)))
    for x,y in [(-.44,73.6),(.324,73.6),(.438,68.5),(.292,67.)]:
        stroke(3,[radial(3.2,x,y),radial(3.2,.022,61.74)],.221,218)
    stroke(3,[radial(3.2,.0,73.54),radial(3.2,.0,61.33)],.417,255)
    for i in range(7):
        u=rng.normal()*.22
        stroke(3,[radial(3.2,u,74.3),radial(3.2,.143*u,62.66)],.092,int(rng.integers(116,221)))
    p=Path(dest)/'Quarter.png'
    if p.exists() or (p.parent/'project.lock.json').exists():raise ValueError(p)
    Image.merge('RGBA',images).save(p,compress_level=7)
if __name__=='__main__':build(sys.argv[1])

