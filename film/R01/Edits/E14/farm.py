"""R01. Hips, mixed ridge tile, local stone, the post and rail approach
and a recessed opening. All dimensions in the existing valley frame."""
from airkit import *
from watershed import land
def homesteads(homes,box_at,limbs):
    r=np.random.default_rng(798);u=r.uniform
    parts=[]
    for index,(x,z,w,d,h,a,seed) in enumerate(homes):
        B=spin(a);base=np.array([x,land(x,z),z])
        # The buildings at the top of the slope have a rubble plinth
        # that descends to the lowest corner, no freestanding blocks.
        def at(p):
            return base+np.asarray(p)@B.T
        def box(c,dims,kind,seed=seed,m=None):
            rot=B if m is None else B@m
            parts.append(box_at(at(c),dims,kind,rot,seed))
        def sheet(p,n,kind,shift=0.,uv=None):
            p=np.asarray(p)
            if uv is None:uv=p[...,[0,2]]+[shift,0.]
            parts.append(grid(at(p),kind,uv,B@unit(n)))
        barn=index in (2,4,7,11,13,15,18)
        slate=index in (0,3,5,7,8,11,13,15,17,18)
        plaster=8 if barn else 10
        pitch0=u(.59,.91) if not barn else u(.42,.69)
        peak=h+pitch0*d*.5
        hip=min(.31*w,1.36) if index in (1,2,6,7,15,17) else 0.
        # Walls recessed behind the plane of the quoin stones and sills.
        box([0.,(.5*h-1.415),0.],[w-.16,h+2.83,d-.419],plaster)
        for sign in [-1.,1.]:
            zf=d*.5*sign
            # Multiple nonidentical bays with proper returns. One broad
            # through opening on a barn or a boarded door on the house.
            bays=int(w/(3.31 if barn else 2.56))
            use_door=int((bays-1)*(.37+.29*sin(index))) if not barn else bays//2
            bay=w/bays
            for j in range(bays):
                cx=-.5*w+bay*(j+.5)
                door=(j==use_door)
                ww=(bay*.682 if barn else 1.146) if door else (.515 if barn else .89)
                sill=-1.31 if door else h-(1.26 if barn else 2.11)
                tall=2.51 if door else h-.61
                for k in [-1,1]:
                    box([cx+k*(bay+ww)*.25,(h-2.84)*.5,zf-.116*sign],[(bay-ww)*.5,h+2.84,.236],plaster)
                box([cx,(h+tall)*.5,zf-.116*sign],[ww,h-tall,.234],plaster)
                box([cx,(sill-2.84)*.5,zf-.113*sign],[ww,sill+2.84,.225],plaster)
                box([cx,(tall+sill)*.5,zf-.167*sign],[ww+.037,tall-sill,.045],11)
                if door:
                    length=ww*(.37 if barn else .92)
                    box([cx-.5*(ww-length),.49,zf-.137*sign],[length,3.96,.045],8)
                    if not barn:
                        for k in range(2):
                            box([cx,.72+1.276*k,zf-.101*sign],[length,.11,.052],11)
                        box([cx+.391,.971,zf-.086*sign],[.093,.093,.108],9)
                else:
                    box([cx,sill-.035,zf+sign*.073],[ww+.24,.14,.29],10)
                    if not barn:
                        for yy,sx,sy in [((sill+tall)*.5,.052,tall-sill),(tall-.73,ww,.065)]:
                            box([cx,yy,zf-.05*sign],[sx,sy,.087],10)
                        if h>4.73:
                            box([cx,1.385,zf+.028*sign],[.84,1.21,.085],11)
                            box([cx,1.385,zf+.09*sign],[.071,1.23,.065],10)
                            box([cx,.778,zf+.085*sign],[1.02,.135,.221],10)
                box([cx,tall+.078,zf+.031*sign],[ww+.296,.16,.177],8 if barn else 10)
            # Eave, hanging lip and a deep dark soffit just beneath.
            box([0,h-.248,zf+.136*sign],[w+.602,.243,.286],8)
            box([0,h-.426,zf+.032*sign],[w+.026,.264,.09],11)
            delta0=.37*pitch0+.036
            box([0,h-delta0,zf+.373*sign],[w+.674,.15,.131],8)
            if index in (3,4,6,11,12):
                for g in np.arange(-w*.48,w*.49,.509):
                    box([g,h-.347,zf+.238*sign],[.103,.153,.437],8)
            # Two independently made pans, interrupted ridge and end hips.
            delta=.37
            xs=np.array([-.5*w-delta,.5*w+delta])
            p=np.array([[[(q+hip*(-1 if q>0 else 1)),peak,0.] for q in xs],
                        [[q,h-delta*pitch0,(d*.5+delta)*sign] for q in xs]])
            sheet(p,[0.,1.,pitch0*sign],9,31. if slate else 6.)
            for edge in (0,1):
                bx=xs[edge];t=p[:,edge,:]
                parts.append(strand(at(t),.094,8,5,Y))
            if hip:
                part=np.array([[sign*(.5*w+delta),h-delta*pitch0,-d*.5-delta],[sign*(.5*w+delta),h-delta*pitch0,d*.5+delta]])
                apex=np.array([sign*(.5*w+delta-hip),peak,.0])
                pts=np.vstack([apex,part])
                parts.append((vertices(at(pts),B@unit([sign*1.,hip/(peak-h),0.]),pts[:,[0,2]]+[31. if slate else 6.,0.],9),np.array([[0,1,2]],'i4')))
            end=sign*w*.5
            box([end-.079*sign,.5*(h-3.),0.],[.168,h+3.,d],plaster)
            # A vertical gable ends at the intersection of all three
            # roof planes. The side and hip pans run past it as an eave.
            if hip:
                top=h+(.37/hip)*(peak-h+.37*pitch0)-.37*pitch0
                halfspan=.5*d-(top-h)/pitch0
                gable=np.array([[[end,h,-.5*d],[end,h,.5*d]],
                                [[end,top,-halfspan],[end,top,halfspan]]])
                sheet(gable,sign*X,plaster,uv=gable[...,[2,1]])
            else:
                points=np.array([[end,h,-d*.5],[end,h,d*.5],[end,peak,0.]])
                parts.append((vertices(at(points),sign*B[:,0],points[:,[2,1]],plaster),np.array([[0,1,2]],'i4')))
                if not barn:
                    box([end+.009*sign,h+.56,.0],[.048,.532,.417],11)
                    for y1 in (h+.226,h+.892):
                        box([end+.052*sign,y1,.0],[.132,.112,.734],10)
                for k in (-1.,1.):
                    edge1=at([end+sign*.193,h-.134,k*.5*d])
                    edge2=at([end+sign*.193,peak-.125,0.])
                    parts.append(strand([edge1,edge2],.162,8,5,X))
            if index in (1,3,4,5,6,8):
                zz=d*.169
                box([end+.01*sign,h-1.49,zz],[.051,1.38,.773],11)
                box([end+.036*sign,h-1.49,zz],[.089,1.38,.074],10)
                box([end+.061*sign,h-1.36,zz],[.053,.061,.799],10)
                for y1 in (h-2.19,h-.789):
                    box([end+.074*sign,y1,zz],[.245,.119,1.069],10)
            # Chimney stack, flashed throat, unequal pots. Several lower
            # outbuildings carry no chimney at all.
            if not barn and (sign>0 or index in (0,6,9,16)):
                cx=sign*(w*.5-hip-1.14)
                zz=(.155 if sign>0 else -.061)*d
                stop=peak+u(.58,1.34)
                box([cx,stop-1.36,zz],[.86,2.76,.679],10 if index%2 else 9,4.)
                box([cx,stop,zz],[1.08,.204,.869],9,3.1)
                for dx in [-.232,.221]:
                    box([cx+dx,stop+.221,zz],[.237,.36+dx*.38,.233],9,2.7)
                    box([cx+dx,stop+.427+dx*.19,zz],[.312,.078,.299],8)
        box([0.,peak+.037,0.],[w+.64-2.*hip,.171,.233],8 if slate else 9,2.5)
        if index in (3,6,11,12,14,16):
            # A small timber porch plugs into the wall, changing the eaves.
            cx=-.5*w+bay*(use_door+.5)
            y1=min(h-.36,2.83)
            z1=d*.5
            sheet([[[cx-1.26,y1,z1-.03],[cx+1.26,y1,z1-.03]],[[cx-1.31,y1-.475,z1+1.312],[cx+1.31,y1-.475,z1+1.312]]],[0.,1.,.369],9,31.)
            for q in [-1.02,.976]:
                box([cx+q,(y1-1.76)*.5,z1+1.181],[.136,y1+.9,.164],8)
            box([cx,y1-.546,z1+1.19],[2.67,.168,.11],8)
    return parts

def farm(box_at,limbs):
    # Hinge post to the west, sagging rails and a worn approach. The
    # returning fence stops where the dray enters the court.
    r=np.random.default_rng(13478)
    parts=[]
    def base(x,z):
        return np.array([x,land(x,z),z])
    def pole(x,z,hh=.98,w=.136):
        a=base(x,z)
        parts.append(box_at(a+Y*(.5*hh-.137),[w,hh+.332,w],8,spin(.331*x)@roll(r.uniform(-.083,.09))))
        return a
    def nail(a,b,r=.053):
        parts.append(strand([a,b],r,8,5,Y))
    def lane(x):return 91.+.094*(x-80.)+7.*sin(.056*x)-2.*cos(.128*x)
    def fence(run):
        last=None
        for x,z in run:
            q=pole(x,z,1.12+r.normal(0,.052))
            if last is not None:
                for height in [.52,1.01]:
                    nail(last+Y*height,q+Y*height,.059)
            last=q
    a=pole(-3.63,lane(-3.63)-5.86,1.32,.24);c=pole(.43,lane(.43)-5.86,1.167,.21)
    b=base(-.59,a[2]-2.147)
    ha=a+Y*1.198
    hb=b+Y*.913
    for h in [.21,.512,.79,1.037]:
        nail(a+h*Y,b+(.83*h)*Y,.058)
    d=unit(b-a)
    nail(a+Y*.21+d*.061,hb-d*.117,.077)
    nail(ha-Y*.16-d*.12,b+Y*.217,.057)
    parts.append(strand([b+Y*.121,hb],.079,8,5,X))
    fence([(x,lane(x)-5.83) for x in np.arange(-21.,-3.7,2.52)])
    fence([(x,lane(x)-5.83) for x in np.arange(.54,17.7,2.47)])
    fence([(14.22+.241*sin(z*.47),z) for z in np.arange(70.9,82.58,1.93)])
    fence([(x,82.8+.18*(x-17.)) for x in np.arange(14.2,29.,2.17)])
    fence([(35.4,z) for z in np.arange(78.7,88.,2.056)])
    fence([(13.61+.12*sin(.78*z),z) for z in np.linspace(57.81,70.9,8)])
    fence([(x,57.86+.053*(x-13.6)) for x in np.linspace(7.8,13.6,4)])
    # Uneven wood stack and a low stepped dry stone boundary.
    for j in range(32):
        h=j//8
        start=base(23.,68.71+.113*(j%8))+.119*Y*(h+1)
        nail(start,start+X*r.uniform(1.63,2.71),.073)
    for j in range(47):
        x=13.57+.683*j
        if 27.22<x<31.78:continue
        z=58.61+1.146*sin(x*.31)
        for k in range(3 if j%11 else 2):
            foot=base(x-.24*(k%2),z)
            parts.append(box_at(foot+Y*(k*.302-.039),[r.uniform(.579,.763),r.uniform(.303,.431),r.uniform(.495,.625)],10,spin(.261*cos(.264*x))@roll(r.uniform(-.087,.09))))
    return parts
