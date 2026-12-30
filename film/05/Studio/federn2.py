"""A leaf from the field book. Four channels of original artist marks,
not a plate. In mm, registration from the last two in-flight exposures.
Recreate with python -B Studio/federn.py PairFlight Edits/NEW/FieldBook.png.
Requires an editable, unsealed directory. No ASHEN code is run here."""
from proofread import *
import cv2
from math import radians, exp
cv2.setNumThreads(1)
tag=sys.argv[1]; dest=Path(sys.argv[2])
assert not dest.with_name('project.lock.json').exists() and not dest.exists()
head,logs,native,frames,runs=extract(tag)
def measure(i):
    a=[r for r in logs if round(r['global_t'])==i]
    assert len(a)==48
    return np.mean([r["guide"] for r in a],0)
guide=measure(1405)
travel=guide-measure(1404)
field=84.;frame=(guide+travel-[960,540])*field/1920.
report=dict(tag=tag,lock=head['lock'],ports=guide.tolist(),velocity_px_per_frame=travel.tolist(),field_width=field,ink_in_mm=frame.tolist())
write(report,"Fan1405-"+tag)
print('fan extent mm',frame.reshape(-1,2).min(0),frame.reshape(-1,2).max(0),'median speed',np.median(np.linalg.norm(travel,axis=2)))
W,H=4096,3072
mm=W/192.;shift=np.array([W*.5-12*mm,H*.5])
rng=np.random.default_rng(1894)
normal=rng.normal
black,umber,silver,wash=(np.zeros((H,W),np.uint8) for i in range(4))
def pool(q,depth,layer=wash):
    pts=(np.array(q)*mm+shift).round().astype(np.int32)
    cv2.fillPoly(layer,[pts],int(255*depth),cv2.LINE_AA)
def stroke(pts,w=.118,g=.86,layer=black,tooth=.018,weight=.61):
    pts=np.array(pts,dtype=float)
    arc=np.r_[0.,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    length=arc[-1]
    if length<.007:return
    u=np.linspace(0.,length,int(4.2*length)+5)
    p=np.stack([np.interp(u,arc,a) for a in pts.T],-1)
    phase=rng.uniform(-pi,pi)
    p+=tooth*(normal(size=p.shape)*.551+np.stack([np.sin(2.52*u+phase),np.sin(1.73*u-phase)],1))
    track=1.-weight*(1.-np.minimum(1.,np.minimum(u,length-u)/min(2.78,.32*length)))**1.87
    force=(.986+.133*np.sin(1.88*u+phase)+normal(size=len(u))*.086)*track
    p=(16*(p*mm+shift)).round().astype(np.int32)
    for i in range(1,len(p)):
        d=w*force[i]*mm
        den=min(1.,g*(.92+.13*force[i])*min(1.,1.11*d))
        cv2.line(layer,tuple(p[i-1]),tuple(p[i]),round(den*255),max(1,round(d-.42)),cv2.LINE_AA,4)
def bend(a,b,c,d,t=None):
    if t is None:t=np.linspace(0.,1.,70)
    s=np.asarray(t).reshape(-1,1);p=1.-s
    return p*p*p*a+3*p*p*s*b+3*p*s*s*c+s*s*s*d
def curve(a,b,c,d,*args,**kw):stroke(bend(a,b,c,d),*args,**kw)
def ring(x,y,r,z,start=0.,end=2.*pi,*args):
    u=np.linspace(start,end,145)
    stroke(np.c_[x+r*np.cos(u),y+z*np.sin(u)],*args)
# First pin, trial sweeps, scratched-out compass radii and a few laying-off ticks
for r,a,b in [(42.52,2.393,3.71),(43.01,2.849,3.52),(36.,1.86,3.56),(19.2,2.26,3.26),(12.,2.,3.7)]:
    ring(10,-2,r,r,a,b,.063,.34,umber)
for c in frame[::2]:
    q=c[-1]-c[0];stroke([c[0]-.36*q,c[-1]+.18*q],.061,.26,umber,.011)
    az=np.arctan2(-q[0],q[1]);d=np.array([np.cos(az),np.sin(az)])
    for j in range(2):
        q1=c[-1]+q*(.05+.023*j)
        stroke([q1-d*(1.-.39*j),q1+d*.96],.085,.76,umber)
stroke([(-61,29.54),(101,29.54)],.063,.3,umber,.008)
stroke([(29.13,-37.08),(29.13,37.1)],.063,.337,umber,.006)
for x,y in [(10,-2),(29.13,29.54),(46.,-11.),(-37.4,29.54)]:
    ring(x,y,.52,.49,0.,5.9,.122,.71,umber)
    for dx,dy in [(1,0),(0,1)]:stroke([(x-dx*1.6,y-dy*1.6),(x+dx*1.62,y+dy*1.62)],.091,.76)
for i in range(43):
    x=i*2.7-45.
    stroke([(x,29.3),(x,29.67+(.72 if i%5 else 2.6))],.077,.63,umber,.01)
# Flight vanes drawn over the first passes in powder, then drawn again in a
# finer point. The rachis is the exact flight curve. Hatching never touches it.
for i in range(9,-1,-1):
    p=frame[i];s=np.r_[0.,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    sn=s/s[-1]
    poly=np.array([np.polyfit(sn,col,3) for col in p.T])
    def fill(t):return np.stack([np.polyval(a,t) for a in poly],-1)
    u=np.linspace(.008,.999,173)
    shaft=fill(u);d=fill(u+.01)-fill(u)
    ort=np.stack([d[:,1],-d[:,0]],1)/np.linalg.norm(d,axis=1)[:,None]
    w=[3.18,3.73,4.23,4.61,4.81,4.23,4.21,3.91,3.58,3.41][i]
    size=w*(.54+.56*np.sin(pi*(u*.767+.07)))*(1.-.377/(1.+np.exp(-23.*(u-.61-.058*sin(i*5.2)))))
    size*=np.sqrt(np.maximum(.002,1.-np.maximum(0.,(u-.889)/.111)**2))
    size*=1.-.096*np.exp(-((u-.837-.056*cos(i*1.8))/.018)**2)
    # Let the web in front cover the construction of the preceding feather.
    # Harder deposit on its upturned edge, light falling between the barbs.
    for side in (1,-1):
        f=.84 if side<0 else 1.082
        edge=shaft+size[:,None]*f*side*ort
        mask=np.vstack([shaft[30:],edge[30:][::-1]])
        pool(mask,.0,black);pool(mask,.0,umber)
        pool(mask,.176 if side<0 else .37)
        pool(np.vstack([edge[47:],(.69*edge+.31*shaft)[47:][::-1]]),.113 if side<0 else .274)
        for k in range(8):
            span=rng.uniform(.477,.884)
            ii=int(rng.uniform(21,88));end=min(167,ii+int(rng.uniform(14.,83.)))
            q=shaft+ort*(size*side*span)[:,None]
            stroke(q[ii:end],.124,.51 if k%4==0 else .38,silver,.02)
        for j in range(25+i%4,171):
            if rng.random()<.173:continue
            k=j+round((.8+.2*sin(3.7*u[j]))*(9.+rng.uniform(-.9,1.3)))
            if k>172:continue
            a=shaft[j]+ort[j]*side*rng.uniform(.14,.51)
            b=edge[k]-ort[k]*side*rng.uniform(.04,.51)
            offset=.29*d[j]+.02*normal(size=2)
            dens=rng.uniform(.41,.925)*(.81 if side<0 else 1.)*(.57+.43*sin(.106*j+.8*i)**2)
            stroke([a,.5*(a+b)+offset,b],rng.uniform(.06,.16),dens,black,.024)
            if j%6==0:stroke([.42*a+.58*b,b+d[j]*.7],.096,.57,umber,.021)
        stroke(edge[21:],.129 if side>0 else .106,.88,black,.028)
        stroke(edge[133:],.175 if i%3 else .119,.90,black,.018)
        stroke((edge+ort*side*.191)[32:-6],.075,.41,black,.034)
        stroke(edge[-19:],.138,.84,black,.019)
    stroke(shaft+ort*.192,.111,.63)
    stroke(shaft[:139],.261,.57,umber,.014)
    stroke(shaft[14:],.127,.948,black,.011)
    stroke(shaft[2:134]-ort[2:134]*.142,.093,.94,silver,.022)
# A compressed row of coverts, each crown and underside drawn on its own arc.
for j in range(14):
    t=j/13.
    x=20.83+2.49*sin(pi*t*1.322)+19.36*t
    y=-5.28+.71*sin(2.44*j)
    z=20.94+2.142*cos(j*.718)
    p=bend((x,y),(x-2.743,2.21),(x-.214,8.191),(x-10.142+2.93*t,z))
    q=bend((x-.231,y),(x-4.513,1.961),(x-4.284,7.859),(x-13.043+2.93*t,z-.543))
    pool(np.vstack([p,q[::-1]]),.067+.061*sin(j*2.113))
    stroke(p,.106 if j<5 else .085,.853-.36*t)
    stroke(q[19:],.076,.626-.34*t)
    for h in range(24,69):
        if h%5==0:continue
        v=h/69.
        stroke([.26*p[h-4]+.74*q[h-3],p[h]],.081,.54*(1.-t*.44)*v,black,.021)
    curve(p[-1],p[-1]+[-1.5,1.32],q[-1]+[.71,1.33],q[-1],.118,.629-.281*t)
# Displaced rows of overlap from hand to wrist. Bright streaks are scraped,
# and a few silver-point probes give the direction of growth.
for j in range(2,-1,-1):
    for k in range(14,-1,-1):
        c=k/14.
        base=np.array([11.2+.78*k+3.51*j,-11.97+k*1.016+.53*sin(k+.41*j)])
        az=-.271+1.431*c+.067*normal()
        w=np.array([sin(az),cos(az)])
        v=np.array([-cos(az),sin(az)])
        a=base+w*(.632*j)
        tip=a+v*(6.16-1.982*j+.91*sin(k*1.912))
        outer=bend(a-w*1.17,tip-w*1.684,tip+w*2.247,a+w*1.12)
        pool(outer,.0,black);pool(outer,.032+.113*abs(sin(k*.617+j)))
        stroke(outer,.097 if j<1 else .074,.62+.199*sin(k*1.32),black,.018)
        stroke([a,tip-v*1.812],.083,.513)
        stroke([a+w*.17,.67*tip+.33*a+w*.17],.227,.93,silver)
        for m in range(6):
            z=a+(.14+m*.067)*(tip-a)
            stroke([z,z+v*.838+w*(1.01-.032*m)],.066,.524,black,.009)
# Two converging arm bars and the pale leading edge. A steel rule curve is
# tried, corrected in oxblood, left going out towards the actual bow.
curve((8.08,-7.17),(17.89,-15.12),(24.82,1.681),(43.5,-6.65),.221,.92)
curve((8.05,-6.71),(14.868,-12.85),(24.371,3.72),(44.,-6.21),.114,.89)
curve((12.24,-10.546),(22.1,-11.38),(22.38,-.26),(38.,-6.8),.183,.79)
ring(9.8,-5.71,2.12,1.337,.2,5.7,.113,.92)
for j in range(28):
    x=21.+j*.77
    z=-4.751+1.62*sin((x-20)*.178)
    stroke([(x,z),(x+1.19,z+1.-.28*sin(j))],.087,.62)
curve((-1.4,-13.8),(13.671,-22.603),(20.32,-4.43),(38.54,-10.674),.141,.791,black)
curve((0.,-13.265),(15.552,-23.53),(19.55,-2.72),(38.67,-10.06),.092,.72,black)
curve((-8.116,-15.781),(12.437,-6.3),(36.57,-2.57),(57.431,-21.3),.411,.915,umber,.017)
curve((-3.36,-13.863),(14.2,-6.492),(36.757,-3.2),(57.142,-21.2),.116,.873,silver,.015)
curve((9.341,-9.67),(28.562,-4.23),(41.997,-7.693),(57.279,-21.32),.25,.98,black,.017)
curve((28.32,-6.98),(48.,-6.78),(58.4,-22.7),(67.92,-29.36),.14,.89,black,.024)
curve((39.12,-7.603),(51.88,-10.79),(63.74,-24.),(69.62,-36.64),.083,.762,umber,.021)
# An outside margin holds wing sections, a radiating rib study and small
# cross-measures, without lettering or borrowed imagery.
for j in range(4):
    x=-53+j*28.7
    y=44.76+3.*cos(j*2.17)
    curve((x,y),(x-1.51,y-7.-j),(x+12.23,y-6.482),(x+22.1,y-.45),.151,.853)
    curve((x,y),(x+3.77,y-4.11),(x+16.3,y-3.351),(x+22.1,y-.45),.126,.727)
    stroke([(x-2,y+.1),(x+25.,y+.1)],.078,.61,umber)
    for h in range(2,17):stroke([(x+h,y-.221*h),(x+h+.53,y-.361*h)],.076,.58)
for j in range(10):
    a=j*.171
    p=(-46.2+.1*j,-22.41)
    q=(-46.21-18.371*cos(a),-22.41+27.*sin(a))
    curve(p,(-52.84,-19.7),(.8*q[0]-13.,q[1]-5),q,.091,.62,umber)
for j in range(7):
    x=-34.71+5.81*j
    for h in range(6):
        z=-29.91+h*.26
        stroke([(x-1.371,z),(x+1.921,z-.341)],.069,.54,black,.015)
# Wet pigment, dry pigment and scraping interact with the tooth of the stock.
grain0=np.empty((H,W),np.uint8)
cv2.setRNGSeed(172)
cv2.randn(grain0,(127,),(44,))
for k in range(35000):
    x=int(rng.uniform(0,W)); y=int(rng.uniform(0,H));d=rng.uniform(0,pi)
    cv2.line(grain0,(x,y),(x+int(13*cos(d)),y+int(7*sin(d))),int(rng.uniform(18,239)),1,cv2.LINE_AA)
wash=cv2.GaussianBlur(wash,(29,29),5.4)
water=cv2.GaussianBlur(wash[::4,::4],(33,33),6.)
water=cv2.resize(water,(W,H),interpolation=cv2.INTER_LINEAR)
black[:]=np.clip(black.astype('f4')+.721*wash+.476*water,0.,255.)
for m,amount in [(black,.43),(umber,.34),(silver,.273)]:
    # Small islands of sizing repel the pencil. Leave a broken edge.
    soft=cv2.GaussianBlur(m,(13,13),3.)
    m[:]=np.clip(m.astype(np.float32)*(1.+amount*.0029*(grain0.astype(np.float32)-122.))+.203*soft,0.,255.)
chart=cv2.merge((black,umber,silver,grain0))
Image.fromarray(chart).save(dest,compress_level=4)
print(dest,sha(dest))

