"""An original flight workshop hand. Pen lines are generated here, in the plane of each leaf."""
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter
class Quill:
    def __init__(self,width=152.,seed=82378):
        self.rng=np.random.default_rng(seed)
        self.image=Image.new('L',(8192,6144))
        self.n=ImageDraw.Draw(self.image)
        self.scale=8192./width
    def curve(self,points,w=.136,depth=203.,tooth=.026,fade=1.,skip=0.):
        rng=self.rng
        pts=np.reshape(points,(-1,2))
        length=np.r_[0.,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
        if length[-1]<.006:return
        u=np.linspace(0.,1.,min(2304,int(length[-1]*6.5)+6))
        x,y=(np.interp(u*length[-1],length,c) for c in pts.T)
        s=rng.uniform(-3.141,3.141)
        dist=u*length[-1]
        for a in (x,y):
            j=int(2+length[-1]*.57)
            a+=np.interp(u,np.linspace(0.,1.,j),rng.normal(0,tooth*1.34,j))+rng.normal(0,tooth*.37,len(a))
        uv=np.stack([x,y],1)*self.scale+np.array([4096.,3072.])
        fat=(.842+.128*np.cos(7.*u+s)+.105*np.sin(dist*1.74+s)+.153*np.cos(4.2*u+s)+.134*rng.normal(size=len(u)))
        fat*=1.-fade*(1.-np.minimum(1.,np.minimum(u*9.+.32,(1.-u)*6.+.074)))
        wide=np.maximum(1.,np.round(w*fat*self.scale)).astype(int)
        ink=np.clip(depth*(.876+.173*fat+rng.normal(0,.069,len(u))),1.,255.).astype(int)
        gaps=rng.random(len(u))
        for i in range(len(u)-1):
            if gaps[i]<skip:continue
            self.n.line((*uv[i],*uv[i+1]),int(ink[i]),width=int(wide[i]))
    def oval(self,p,rx,ry,w=.16,k=187.,a=-.74,b=5.83):
        angles=np.linspace(a,b,126)
        self.curve(p+np.stack((rx*np.cos(angles),ry*np.sin(angles)),1),w,k)
    def out(self):
        return self.image.resize((4096,3072),Image.Resampling.LANCZOS)
def corkscrew():
    pen=Quill()
    line=pen.curve
    oval=pen.oval
    rng=pen.rng
    # A few measured pinpricks and sail trials outside the dark drawing.
    for x,w,op in [(-.41,.095,86),(.81,.076,68),(1.56,.072,78)]:
        line([(x-.81,-38.15),(x,5.),(x+.6,37.11)],w,op,.027,1.,.17)
    for x,z,r,b in [(-.26,-2.06,37.41,9.31),(.5,22.4,23.18,5.41),(.15,-16.94,22.31,5.13)]:
        oval([x,z],r,b,.083,86,-1.47,3.63)
        line([(x-r-5.,z+.7),(x-3.,z),(x+r+6.,z-.311)],.078,90,.067,1.,.32)
    for q in (0.,1.):
        line([(-39.-q,11.87),(-35.3,9.11),(-13.2,-16.57),(2.6,-33.-q)],.094,77,.079,1.,.25)
        line([(36.,8.+q),(23.8,-4.8),(2.,-28.133)],.073,98,.047,1.,.282)
    # A sketched elliptical wood platen. Rim top, spokes below, hand bars above.
    for z,w,d,a,b in [(24.,.282,229,-.93,5.76),(24.3,.12,148,.16,5.08),(25.6,.226,216,-.35,3.72),(26.09,.116,171,.23,2.96)]:
        oval([.211,z],18.01,4.87,w,d,a,b)
    oval([.178,24.02],15.9,4.09,.164,204)
    oval([.51,23.81],4.77,1.32,.191,201)
    for a in np.linspace(.17,6.28,13)[:-1]:
        d=np.array([cos(a),.259*sin(a)])
        c=np.array([.29,24.])
        line([c+4.3*d,c+16.4*d],.192,179)
        line([c+3.76*d+[.11,.44],c+16.21*d+[.4,.42]],.126,166)
    for a in np.linspace(.014,pi-.02,63):
        c=[.22+18.03*cos(a),24.+4.87*sin(a)]
        line([c,[c[0]-.76,c[1]+rng.uniform(1.086,1.923)]],.109,rng.uniform(112,189),.036)
    for side in (-1.,1.):
        line([(.3,13.23),(side*8.9,22.61),(side*8.16,22.78)],.192,197)
        line([(side*.8,12.62),(side*9.47,22.5)],.116,148)
    line([(-14.6,17.36),(-1.5,16.13),(13.97,14.52)],.214,208)
    line([(-14.31,18.03),(.07,16.75),(14.2,15.41)],.193,214)
    line([(-7.91,13.74),(-1.31,16.27),(9.46,18.53)],.155,200)
    line([(-8.1,14.09),(-.71,16.93),(9.21,19.17)],.192,190)
    for sign in (-1,1):
        line([(sign*1.16,-32.29),(sign*1.25+.16,-8.8),(sign*1.613+.29,23.86)],.245,226)
        line([(sign*.76,-31.87),(sign*.928+.22,6.87),(sign*1.08,23.75)],.113,133)
    for j in range(65):
        y=-31.5+.864*j
        line([(-.17,y+.6),(-1.24,y+1.26)],.091,rng.uniform(82.,193.),.021,.61)
    for v in [-31.74,-30.38,10.9,15.45,21.761,22.66,23.31]:
        oval([.11,v],1.924,.477,.211,201)
    # Radius and elevation are developed together from the outer rim.
    # Nib pressure changes as it rolls round the nearer return.
    def helix(u,d=1.):
        phi=.43+1.972*2*pi*u
        radius=35.6*(1.-u*.914)**.917
        return np.array([.15+.62*u+cos(phi)*radius*d,6.02-35.25*u+sin(phi)*radius*.243*d])
    def vane(u,d):
        a=helix(u,.045)
        return a+(helix(u)-a)*d+[0.,-.49*sin(d*pi)*sin(u*pi)]
    for u in np.linspace(.03,1.,36):
        line([vane(u,d) for d in np.linspace(.0,1.,9)],.117 if u<.6 else .091,131 if sin(.43+u*12.39)<0 else 184,.027,.773)
        if u<.49 and sin(.43+u*12.39)>-.14:
            line([vane(u,d)+[.09,.35] for d in (.016,.31,.71,.99)],.105,142,.038)
    for j in range(242):
        u=.002+j*(.989/242.)
        phi=.43+u*12.39
        if sin(phi)<-.23 and j%3:continue
        side=.93+.043*rng.random()
        deep=(.066+.216*max(0.,sin(phi+.72))+.083*max(0.,cos(phi*3.)))*rng.uniform(.43,1.394)
        a=vane(u,side)
        q=vane(u+.0037,side-deep)
        q[0]-=.48
        line([a,(a+q)*.5+[.13,-.072],q],.119 if j%3 else .083,rng.uniform(108.,203.),.029)
    for k in [1.,.965,.914]:
        for j in range(4):
            t=np.linspace(j*.248,min(1.,(j+1)*.254),101)
            front=j%2==0
            thick=(.327 if front else .246) if k==1. else (.203 if k==.965 else .112)
            d=(238 if front else 213) if k==1. else (194 if front else 165)
            line([helix(i,k) for i in t],thick,d,.041)
    for j in range(2):
        u=np.linspace(.0,.229 if j==0 else .168,80)+j*.507
        line([helix(i)+[.153,.763] for i in u],.198,217,.033)
        line([helix(i)+[.27,1.069] for i in u],.121,113,.057)
    # First free edge, sewn border and three turns enveloping the upright.
    p=helix(0.)
    line([p+[1.121,-.37],p,[20.4,8.622],[9.27,7.23],[1.2,6.09]],.227,228)
    line([p+[1.041,.25],p+[0.,.921],[18.7,9.09],[6.71,7.69],[1.37,6.92]],.168,195)
    for k in range(56):
        u=k/55
        x=1.25+u*(p[0]-1.25)
        z=6.2+3.46*u
        line([(x,z+.77),(x-.52,z+1.89)],.097,161)
    for f in [(.003,.131),(.187,.364),(.52,.677)]:
        line([helix(i,1.03)+rng.normal(.0,.044,2) for i in np.linspace(*f,88)],.109,135,.045,1.,.141)
    # Hatching is not a transparency mask. Short runs of pressure and a few
    # doubled strokes describe the sail curving away behind the main spar.
    def scored(p,q,wt,dep,lean=(-.118,.053),breaks=.04):
        p,q=np.array(p),np.array(q)
        line([p,p*.67+q*.33+lean,p*.32+q*.68+np.array(lean)*.71,q],
             wt,dep,.031,.866,breaks)
    def scratch(p,q,phase=1.):
        w=rng.uniform(.067,.137)
        scored(p,q,w,rng.uniform(97.,181.)*phase,(-.066,.021),.038)
    # One raked shadow at the turn, deliberately broken, and a trace on the second turn.
    for start,end,count,lift,stroke in [(.145,.292,91,1.,1.),(.292,.389,32,.73,.628),(.67,.808,44,.72,.89)]:
        for j in range(count):
            f=(j+.12+rng.uniform(-.19,.17))/count
            u=start+(end-start)*f
            v=.923+rng.uniform(-.019,.038)
            run=.055+.33*max(0.,sin(pi*f))**1.75*lift
            toe=vane(u,v)
            root=vane(u-.006,v-run*rng.uniform(.33,1.28))
            scratch(toe,root+[.636,-.171],stroke)
            if .2<f<.78 and j%5==0:
                scratch(toe+[.12,.087],root+[.946,-.041],.66*stroke)
    # The dark side of the shaft and two little collars.
    for j in range(97):
        v=-28.62+j*.527+rng.uniform(-.079,.094)
        if abs(v-9.)<.9 or abs(v+11.)<.7:continue
        a=1.12+.0113*(v+32.)
        scratch([a,v],[a-rng.uniform(.37,1.59),v+.493+rng.uniform(-.14,.15)],1.08)
    for y,r in [(-29.41,2.07),(-12.17,2.17),(14.31,2.48),(22.,3.26)]:
        for lift in [0.,.45,1.26]:
            oval([.13,y+lift],r-lift*.13,.37+.12*lift,.157,201,-.44,4.05)
        for j in range(7):
            u=.21+j*.097
            x=.13+r*cos(pi*u)
            scratch([x,y+.33],[x-.166,y+1.61],.91)
    # A thin rail just under the leading cloth, with exposed ties and a few slack loops.
    for i in range(14):
        x=1.7+i*2.239
        y=6.21+3.39*(x-1.3)/31.
        for h in [0.,.221]:
            scored([x+h,y-.121],[x-.33+h,y+1.087],.129,218.,(.063,-.022))
        if i in [4,9,12]:
            line([[x-.21,y+.64],[x+.036,y+1.52],[x-.691,y+1.73],[x-.55,y+1.234]],.088,152,.026)
    # Shade beneath the wooden shoe and draw the compression on the hub.
    for n in range(53):
        u=.093+2.91*n/52.
        x=.28+18.*cos(u)
        z=26.+4.93*sin(u)
        length=(.96+.73*cos(.8+u))*rng.uniform(.42,1.54)
        scratch([x,z],[x-.97*length,z+.782*length],.707)
    for z in (24.72,25.354,26.53):
        oval([.22,z],4.79-(z-24.72)*.156,1.24,.141,184,-.43,3.46)
    for s in (-1,1):
        for t in (.0,.314):
            scored([1.06*s,13.39+t],[9.26*s,22.17+t],.136,191.)
            scored([1.48*s,15.83+t],[14.11*s,15.71-1.26*s+t],.118,184.)
        oval([9.13*s,22.32],1.07,.383,.156,196)
    # Two partial construction studies at different scales. No script or captions.
    for x,z,r,dep in [(-51.87,3.92,9.42,154.),(54.17,-12.3,6.81,127.)]:
        cur=1. if x<0 else -1.
        for k in (1.,.916,.767,.396,.321):
            oval([x+.213*k,z],r*k,.28*r*k,.14,dep,-.61,5.74)
        for a in ((-1.83,-.64) if x>0 else (1.34,3.73)):
            oval([x-.15,z+1.832],r,.2731*r,.17,dep,a-1.34,a+1.23)
        for m in range(22):
            theta=.11+m*.13
            y=z+r*.28*sin(theta)
            q=x+r*cos(theta)
            scratch([q,y],[q-.56,y+1.413],.75)
        for h in [-1.,1.]:
            scored([x+r*.318*h,z],[x+r*.318*h+.4*cur,z-15.68],.121,dep)
        line([[x-14.,z+.416],[x-6.,z+.197],[x+.7,z],[x+16.2,z-.44]],.091,89,.045,1.,.21)
        line([[x+.047,z-23.6],[x,z-1.63],[x-.35,z+8.22]],.088,92,.032,1.,.29)
    # Let the cut edge gather ink. A blunted first millimetre and a
    # single, much finer split from the two shoulders of the same nib.
    corner=helix(0.)
    line([corner+[-1.83,-.014],corner+[-.62,-.067],corner+[.073,.079],corner+[-.33,.412]],
        .351,246.,.023,.493)
    line([corner+[-.41,.18],corner+[.11,.056],corner+[.746,-.107],corner+[1.963,-.703]],
        .103,182.,.021,.567)
    for p,q in [((.27,-.223),(-.378,.321)),((.65,.041),(-.367,.735))]:
        line([corner+p,corner+q],.144,197.,.018,.84)
    for j in range(11):
        a=(j-.015)*.00524
        b=helix(a)+[.0,.756]
        if j in (3,7):continue
        scored(b+[.012,.032],b+[-.46,.89],.084,133,breaks=.084)
    # A lifted pen runs thin in the next turn. Hatch along the hanging
    # part, leaving the central portion light enough to see the spars.
    for u0,extent,count,tint in [(.002,.11,32,1.),(.291,.164,42,.67),(.517,.112,41,.91)]:
        for j in range(count):
            u=u0+(j+rng.uniform(.026,.971))*extent/count
            v=rng.uniform(.942,.984)
            a=vane(u,v)
            depth=rng.uniform(.05,.17)*sin(pi*(j+.51)/count)**.762
            b=vane(u+.0068,v-depth)
            scored(a+[-.16,.087],b+[-.21,-.121],rng.uniform(.073,.147),
                tint*rng.uniform(137.,207.),(-.131,.154),.122)
        vein=[helix(i,1.015)+[.114,.517+.034*sin(41.*i)] for i in np.linspace(u0,u0+extent,91)]
        line(vein,.128,137*tint,.052,.814,.142)
    for j in range(27):
        u=.063+j*.102
        loc=np.array([.3+16.78*cos(u),24.18+4.16*sin(u)])
        scored(loc,loc+[-.41,.535],.101,139,breaks=.126)
    # Off the left margin of the main drawing a second look at the
    # socket. A measured hole and the two stays in profile.
    x,z=-51.87,3.92
    for j in [0.,.386,1.211,1.41]:
        oval([x+.12*j,z-1.38-j],3.64-.346*j,1.085,.147,138,-.629,5.29)
    for j in range(14):
        a=pi*(j+.73)/14
        p=np.array([x+.03+3.17*cos(a),z-2.97+1.12*sin(a)])
        scored(p,p+[-.306,1.402],.086,rng.uniform(108.,155.),(-.02,.02),.07)
    for side in (-1.,1.):
        toe=np.array([x+side*6.42,z+.221])
        start=np.array([x+side*2.61,z-8.65])
        scored(start,toe,.179,149)
        scored(start+[side*.22,.79],toe+[side*.57,.29],.113,136)
        oval(toe,.841,.273,.135,118,-1.1,4.98)
        if side==1.:
            for j in range(13):
                u=(j+.5)*.078
                p=(1.-u)*start+u*toe
                scratch(p,p+[-.27,.51],.73)
    for j in range(2):
        d=.42*j
        scored((x-12.,z-4.+d),(x+13.7,z-6.67+d),.121,154,(-.024,-.059),.113)
    for j in range(23):
        p=np.array([x-2.814,z-j*.428-1.67])
        scored(p,p+[.771,.46],.066,121.,(.014,-.033),.072)
    oval([x-.02,z+.18],9.913,2.938,.091,104,.236,3.69)
    # Leave a few incomplete gauge strokes. They stop before the print edge.
    for left,top,r in [(-51.87,3.92,7.4),(.371,24.,15.7),(.371,-.4,32.3)]:
        oval([left-.38,top+.15],r*1.139,.323*r,.085,74.,2.46,4.837)
        line([(left-1.52,top-.326),(left,top),(left+2.15,top+.258)],.11,102.,.026,1.,.127)
    return pen.out()
def sheet_of_wings():
    """Different questions in the same ink. Shared paper chart, no lettering."""
    pen=Quill(279.,71243)
    line,oval,rng=pen.curve,pen.oval,pen.rng
    def hand(x,z,scale,angle):
        e=np.array([cos(angle),sin(angle)])
        v=np.array([-sin(angle),cos(angle)])
        def a(h,k):return np.array([x,z])+scale*(e*h+v*k)
        def draw(pts,b=.258,r=180,skip=.0):
            line([a(*p) for p in pts],b,r,.033+.065*b,.928,skip)
        def disk(p,rx,ry,b=.231,r=196,start=-.47,stop=6.19):
            u=np.linspace(start,stop,int(34+rx*5.7))
            draw(np.array(p)+np.stack([rx*np.cos(u),ry*np.sin(u)],1),b,r)
        return draw,disk
    def quad(a,b,c,u):
        return (1.-u)**2*np.array(a)+2.*u*(1.-u)*np.array(b)+u**2*np.array(c)
    def rim(a,b,c):
        return np.array([quad(a,b,c,u) for u in np.linspace(0.,1.,33)])
    def seat(draw,disk,x,z,w=1.):
        for j,(r,wt,val) in enumerate([(3.27,.253,178),(2.81,.149,121),(1.27,.316,201),(.481,.172,197)]):
            disk((x+.063*j,z-.082*j),w*r,w*r*.846,wt,val,-1.18+.83*j,4.433+1.214*j)
        for a in np.arange(.3,2.81,.226):
            root=np.array([x+3.22*w*cos(a),z+2.694*w*sin(a)])
            draw([root,root+[-.716,1.28*w]],.133,137)
        draw([(x-4.71*w,z+.213),(x+3.77*w,z-.02)],.117,121,.13)
        draw([(x-.138,z-4.71*w),(x+.043,z+4.18*w)],.107,113,.19)
    def stripe(draw,p,q,width=1.,n=6):
        p,q=np.array(p),np.array(q)
        d=q-p
        u=d/np.linalg.norm(d)
        v=width*np.array([-u[1],u[0]])
        for j in range(n):
            t=(j+rng.uniform(-.12,.12))/n
            a=p+t*d
            draw([a-v*.72,a+.24*u,a+.71*v+.341*u],.193,rng.uniform(138,217))
    # Top view. Establish the leading bow first and work outwards in pairs.
    draw,disk=hand(-24.,-27.,1.39,-.055)
    draw([(-61.,4.1),(-45.,.96),(1.,-6.01),(72.,8.91)],.141,102,.129)
    draw([(-1.66,-25.),(-.271,-13.),(1.,-6.),(6.16,49.1)],.123,89,.22)
    draw([(-55.,-3.16),(26.1,-9.94),(47.,-10.39)],.172,84,.087)
    hub=(1.,-6.)
    seat(draw,disk,*hub,1.133)
    seat(draw,disk,-46.,.25,.76)
    wrist=np.array([-46.,.25])
    for k in [-1.,1.]:
        x=rim(wrist,(-18.,-6.8),hub)
        draw(x+[0.,1.627*k],.322,199)
        draw(rim(hub,(35.,-7.7),(74.,10.8))+[0.,1.042*k],.274,187)
    draw(rim((-43.,1.3),(-17.,7.47),(-1.8,-4.49)),.21,177)
    draw(rim((.072,-8.2),(31.5,-17.),(71.,8.71)),.29,201)
    draw(rim((3.2,-8.3),(35.,-15.7),(70.62,8.82)),.173,128)
    for s in [.193,.454,.729]:
        p=quad(hub,(35.,-7.7),(74.,10.8),s)
        q=quad((.072,-8.2),(31.5,-17.),(71.,8.71),s-.029)
        draw([p,q],.248,158)
        draw([p+[.46,.17],q+[.55,0.]],.136,105)
    for k in (1.,-1.):
        draw([(52.,3.47+k),(65.,5.7+.749*k),(74.,10.64+.44*k)],.216,156)
        disk((53.,3.58),1.943,.958,.179,157)
    ends=[(71.81,9.87),(49.48,22.61),(32.17,35.7),(5.8,47.47),(-17.47,36.79),(-34.13,25.66),(-46.,.47)]
    def bone(q,h,g):
        x=rim(hub,h,q)
        draw(x,.312,204)
        v=np.array([q[1]+6.,-q[0]+1.])
        v/=np.linalg.norm(v)
        draw(x+np.outer(np.linspace(1.131,.08,len(x)),v),.204,171)
        z=np.array(q)+.402*v
        disk(z,.396,.46,.127,151)
        for i in range(16):
            u=.148+i*.023
            p=quad(hub,h,q,u)
            end=p+np.array([-.819,1.583])*rng.uniform(.3,1.42)
            if i%6:draw([p,end],.152,139)
        stripe(draw,x[5],x[7],1.33,5)
        if g:
            for i in range(20):
                s=.011+.0264*i
                p=quad(hub,h,q,s+.286)
                draw([p,p+np.array([-3.27,5.87])*rng.uniform(.21,.753)],.111,rng.uniform(88,127),.067)
    for j,(q,h) in enumerate(zip(ends[1:-1],[(23.21,2.01),(12.7,10.),(-2.1,13.),(-14.,12.08),(-26.,8.13)])):
        bone(q,h,j in (1,3))
    # A few failed cuts fall short of the hem. The last hook is heavier.
    for j,(p,q) in enumerate(zip(ends,ends[1:])):
        heel=np.array([-.618*(p[0]+q[0])*.5,-.618*(p[1]+q[1])*.5])
        heel*=np.array([.467,.981])
        m=.5*(np.array(p)+q)+.604*heel
        arc=rim(p,m,q)
        draw(arc,.305 if j in (1,3,4) else .211,197)
        draw(arc[4:-2]+[.241,-.732],.166,142,.067)
        for k in range(13+j):
            u=(k+rng.uniform(.35,.89))/(13+j)
            a=quad(p,m,q,u)
            draw([a,a+[-.971,rng.uniform(-2.49,-.72)]],.148,rng.uniform(98.,151.))
        if j==2:draw(rim(p,m+[-.4,-7.68],q)[:24],.142,104,.133)
    # Below. A second silhouette, steeper shoulder, extended finger, cut on the bias.
    draw,disk=hand(41.,61.,.77,-.17)
    seat(draw,disk,1.,-6.,1.21)
    seat(draw,disk,-45.,1.22,.61)
    pts=[(-45.,1.22),(-27.,24.8),(-9.7,29.13),(11.9,46.3),(39.29,41.8),(51.61,25.21),(76.,20.41)]
    foot=[(-41.71,3.57),(-14.,16.28),(6.27,26.31),(24.7,23.81),(37.21,21.07),(57.,15.81)]
    for k in (0.,1.26,2.97):
        draw(rim((-47.,3.27-k),(1.,-12.5-k),(40.,7.19-k)),.287 if k==0 else .148,192)
        draw([(40.,7.19-k),(56.78,11.68-k*.67),(79.,21.24-k*.21)],.228,157)
    draw([(-54.,2.18),(1.,-6.),(76.,20.)],.137,126)
    draw([(-37.,19.3),(-2.,20.19),(32.,20.47),(73.,24.)],.147,86,.111)
    for j,q in enumerate(pts[1:-1]):
        mid=[q[0]*.531-4.67,q[1]*.365-1.76]
        p=rim((1.,-6.),mid,q)
        draw(p,.361,208)
        draw(p[2:]+np.outer(np.linspace(1.53,.126,31),[1.,.37]),.15,174)
        if j in (2,3):
            for i in range(29):
                s=.29+.024*i
                a=quad(hub,mid,q,s)
                end=a+np.array([-.84,1.43])*rng.uniform(.74,1.95)
                draw([a,end],.138,rng.uniform(97.,168.))
    for j,m in enumerate(foot):
        p,q=pts[j:j+2]
        draw(rim(p,m,q),.353,206)
        for i in range(16):
            a=quad(p,m,q,(i+.53)/16.)
            draw([a,a+[rng.uniform(-1.34,-.4),-1.61]],.156,162,.082)
    # A study of the laced root and the path of a loose cord.
    draw,disk=hand(-77.,48.,.73,.111)
    seat(draw,disk,-33.,1.31,1.09)
    seat(draw,disk,1.,-6.,1.62)
    for k in (0.,1.,-1.):
        draw([(-54.,1.76+1.67*k),(-26.,.239+1.67*k),(1.,-6.+2.23*k)],.243,177)
        for q in [(47.,-3.),(54.,7.02),(47.,23.411)]:
            draw(rim((1.,-6.),(.47*q[0],.41*q[1]-3.),q)+[.0,k],.268 if k==0 else .171,173)
    draw(rim((-39.,2.),(-19.,14.72),(.41,-3.14)),.218,202)
    stripe(draw,[-25.,.24],[-19.64,-.95],3.79,10)
    for x,y in [(19.,-5.7),(24.,.1),(18.,3.77)]:
        stripe(draw,[x,y],[x+4.04,y+.51],2.3,8)
    for j in range(24):
        a=quad((1.,-6.),(22.,4.11),(47.,23.411),.077+.033*j)
        draw([a+[.21,.18],a+[-2.43,4.02]],.124,105)
    # Above the fan. A side elevation and the sweep of the outer pin.
    draw,disk=hand(31.,-73.,.566,.196)
    seat(draw,disk,1.,-6.,1.31)
    seat(draw,disk,-28.,3.1,1.12)
    for y in (-1.73,1.73):
        draw([(-53.,3.61+y),(-29.,2.97+y),(-22.,3.56+y),(-5.,-6.11+y),(1.,-6.22+y)],.312,207)
        draw([(1.,-6.+y),(19.,-3.3+y),(47.,2.1+y*.349),(64.,2.81+y*.118)],.279,193)
    draw([(2.,-6.),(11.,-16.2),(15.1,-3.12)],.322,196)
    draw([(-26.,1.3),(-20.,-8.6),(9.,-15.11)],.225,194)
    draw([(2.,-4.11),(17.,1.33),(52.,19.683),(61.21,22.134)],.161,155,.07)
    disk(hub,62.31,57.1,.164,116,-.04,.546)
    stripe(draw,(22.,-3.4),(28.,-2.07),3.26,9)
    return pen.out()
