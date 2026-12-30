"""White stork, metres. The primary fan opens about the carpometacarpus.
The flight coordinate points to -Z. Port is the close wing on the approach."""
from airkit import *
from watershed import S
BROW=np.array([.0,.107,-.547])
SHOULDER=np.array([.057,.044,-.089])
ELBOW=np.array([.313,.092,.004])
WRIST=np.array([.584,.132,-.138])
ANKLE=np.array([.041,-.064,.358])
PRIM=np.array([
 [.635,.127,-.145,1.124,.201,-.317,.044,.064,-.012],
 [.648,.125,-.119,1.206,.223,-.179,.051,.066,-.011],
 [.662,.123,-.096,1.243,.231,-.054,.056,.068,-.015],
 [.654,.125,-.077,1.206,.213,.074,.067,.078,-.015],
 [.653,.12,-.061,1.161,.184,.194,.074,.068,-.011],
 [.625,.114,-.049,1.073,.152,.268,.069,.059,-.002],
 [.61,.112,-.027,.988,.127,.296,.066,.045,-.005],
 [.596,.112,.004,.876,.11,.312,.064,.034,-.006],
 [.58,.111,.006,.794,.087,.312,.057,.018,-.006],
 [.535,.11,.012,.708,.079,.306,.053,.018,-.005]])
def hue(a,b,slot):
    return np.stack(np.broadcast_arrays(np.asarray(a)+2.*slot,b),-1)
def along(rows,k,sub=3,sides=28):
    # ring station, midrise, transverse radius, half-height
    r=np.asarray(rows,float)
    knots=railway(np.column_stack([np.arange(len(r)),r]),(2,3))
    vals=np.array([knots(x) for x in np.linspace(0.,len(r)-1,(len(r)-1)*sub+1)])
    z,y,u,v=[a[:,None] for a in vals.T]
    th=np.linspace(-pi,pi,sides+1)[None]
    p=np.stack(np.broadcast_arrays(u*np.cos(th),y+v*np.sin(th),z),2)
    s=(z-z[0])/(z[-1]-z[0])
    return grid(p,5,hue(s,th,k))
def point(c,rad,k,axis=None,lat=12,lon=22):
    a,h=np.meshgrid(np.linspace(-pi,pi,lon+1),np.linspace(-1.543,1.543,lat))
    sphere=np.stack([np.cos(a)*np.cos(h),np.sin(h),np.sin(a)*np.cos(h)],2)
    p=sphere*rad
    n=unit(sphere/rad)
    if axis is not None:p=p@axis.T;n=n@axis.T
    return grid(p+c,5,hue(.5+.5*np.sin(h),a,k),n)
def cord(path,r,k,sides=7,axis=None):
    v,f=strand(path,r,5,sides,axis)
    v[:,6]=v[:,6]/max(.0001,v[:,6].max())+2*k
    return v,f
def feather(a,b,rise,girth,sweep,k,seed,steps=12,slats=7):
    # Genuine vanes with a shallow inverted V, narrowing outer web,
    # a subtly flattened rachis and one or two pulled barbs.
    a=np.asarray(a);b=np.asarray(b)
    u=1.-(1.-np.linspace(.0,1.,steps)[:,None])**1.62;v=np.linspace(-1.,1.,slats)[None,:]
    ex=unit(b-a);ez=unit(np.cross(ex,Y))
    f=np.sin(pi*u)
    w=u*u*(3.-2.*u)
    pitchshift=.038*np.sin(seed*2.4+u*3.4)
    bask=.035 if k in (2,3,7) else .062
    if k==2:
        wrist=.61+.058*sin(seed*5.2)
        notch=1.-.386/(1.+np.exp(-23.*(u-wrist)))
        taper=np.minimum(1.,np.sqrt(np.maximum(.022,1.-np.maximum(.0,(u-.892)/.109)**2)))
        out=(.511+.604*np.sin(pi*(u*.767+.07)))*notch*taper
    else:
        out=(.641+.46*np.sin(pi*u*.92))*np.sqrt(np.maximum(.064,1.-np.maximum(.0,(u-.898)/.107)**2))
    if k==6:
        # Variable round and bevel at the end of the greater coverts.
        # Most of the curl is in the last fifth of the rachis.
        taper0=.749+.026*cos(seed*2.42)
        out=(.589+.521*np.sin(pi*u*.827))*np.sqrt(np.maximum(.005,1.-np.maximum(0.,(u-taper0)/(1.-taper0))**2))
    fold=.963+.126*v+pitchshift
    nick=.185*np.exp(-((u-.789-.043*sin(2.31*seed))/.025)**2)*(v>.82)*(seed%4==1)
    scallop=(1.-.028*np.sin(32.*u+seed)*u*u-nick)
    split=(.119*np.exp(-((u-.83-.09*cos(1.31*seed))/.014)**2)*(v<-.811)+.046*np.sin(71.*u+seed)*u**3*(abs(v)>.813))
    d=girth*out*fold*v*(scallop-split)
    d+=girth*(.08+.093*cos(2.81*seed))*u**2
    z=-.133*girth*(v*v)+.082*girth*v*np.cos(.7+2.*u+seed)
    run=u-((.008 if k==2 else .005)*abs(v)**2.)*w
    if k==6:
        d+=.247*girth*w*np.sin(1.63*seed+u*1.16)
        run=run-.047*(u**4)*v*v+.017*v*w*cos(seed*1.43)
        z-=.0037*w*w+.0021*v*w
    p=a+(b-a)*run[:,:,None]+ez*(d+f*sweep)[:,:,None]+Y*(z+rise*f)[:,:,None]
    uv=hue(u,v,k)
    return grid(p,5,uv)
@lru_cache(1)
def torso():
    parts=[along([
        [-.301,.035,.039,.048],[-.238,.019,.065,.077],[-.17,.007,.098,.117],[-.064,.0,.126,.138],
        [.064,-.004,.128,.121],[.167,.005,.095,.083],[.273,.012,.057,.041],[.311,.021,.022,.013]],0,4,32)]
    # Slightly deeper sternum at the shoulders. The throat runs straight
    # forward, tapering before joining the distinct curve of the head.
    parts.append(along([[-.621,.104,.025,.028],[-.546,.097,.038,.038],[-.472,.088,.034,.035],
        [-.39,.072,.037,.045],[-.326,.054,.046,.062],[-.261,.031,.065,.079],[-.189,.016,.089,.093],
        [-.109,.017,.056,.054]],1,4,24))
    for i in range(15):
        a=TAU*(i+.1)/15.
        x=-.274;z=-.07-.032*sin(5*i)
        start=np.array([cos(a)*.051,.033+sin(a)*.059,x])
        end=np.array([cos(a)*.126,.01+sin(a)*.132,z])
        parts.append(feather(start,end,.001,.015,.001,6,i,8,5))
    for i,x in enumerate(np.linspace(-.149,.149,15)):
        s=abs(x)/.15
        parts.append(feather([.34*x,.044,.116],[x,-.017-.021*s,.439-.059*s**1.48+.0051*sin(i*1.317)],.027,.026,.007*sin(i*2.2),6,i,13,7))
    for i in range(26):
        a=i*2.39
        p=np.array([.079*cos(a),.024+.081*sin(a),.083])
        q=np.array([.095*cos(a),.014+.057*sin(a),.26+.049*sin(a+.2)])
        parts.append(feather(p,q,.022,.022,.011,6,i,7,5))
    return stack(parts)
@lru_cache(1)
def face():
    parts=[along([[-.684,.099,.012,.017],[-.666,.106,.036,.033],[-.64,.112,.045,.049],[-.59,.116,.053,.054],
        [-.554,.109,.045,.049],[-.515,.096,.032,.03]],1,4,30)]
    # The upper and lower mandibles meet along the darker cutting edge.
    parts.append(along([[-.923,.072,.00084,.00077],[-.891,.079,.004,.0024],[-.785,.096,.009,.0076],
        [-.706,.108,.016,.0124],[-.665,.111,.021,.013],[-.634,.108,.026,.0173]],8,3,16))
    parts.append(along([[-.92,.0717,.00065,.00058],[-.809,.081,.006,.0038],[-.713,.088,.013,.0068],
        [-.66,.087,.02,.0083],[-.647,.09,.0215,.005]],9,3,16))
    for i in [-1.,1.]:
        parts.append(cord([[.004*i,.078,-.891],[.009*i,.086,-.789],[.015*i,.094,-.712],[.021*i,.095,-.666],[.028*i,.099,-.643]],.0011,12,5,Y))
        parts.append(point(np.array([.0185*i,.111,-.694]),[.0018,.0015,.0092],12,spin(.067*i),5,10))
        c=np.array([.0468*i,.117,-.622])
        parts.append(point(c+[0.,-.0008,-.001],[.00431,.0115,.0196],12,spin(.34*i),9,17))
        parts.append(cord([[.022*i,.109,-.68],[.0382*i,.113,-.656],[.048*i,.116,-.632],[.0517*i,.118,-.617],[.051*i,.111,-.589]],np.array([.00166,.0037,.0075,.0064,.0013]),12,8,Y))
        parts.append(point(c+[.0038*i,.0,.0],[.0042,.00769,.0081],10,None,10,19))
        parts.append(point(c+[.0062*i,.0,-.00136],[.00304,.00582,.00571],11,None,9,17))
        parts.append(point(c+[.0091*i,.0028,-.002],[.00081,.00115,.00096],13,None,5,9))
    return stack(parts)
@lru_cache(2)
def shank(which):
    p=ANKLE;end=np.array([.044,-.05,.694])
    if which:
        parts=[cord([p,p*.66+end*.34+[.0,-.004,.0],end],np.array([.0107,.0081,.0058]),8,9,Y),
            point(p,[.014,.0138,.0191],9,None,6,12),point(end,[.012,.007,.019],8,None,5,10)]
        for j in range(3):
            a=end+Z*.058+X*((j-1)*.013)
            b=end+Z*(.112-.017*abs(j-1))+X*((j-1)*.016)+Y*(j-2)*.0028
            parts.append(cord([end,a,b],np.array([.0036,.00321,.0021]),9,5,Y))
            parts.append(cord([b,b+Z*.013+Y*.00365],np.array([.0027,.0005]),12,5,X))
    else:
        parts=[cord([[.053,-.069,.083],[.049,-.077,.239],p],np.array([.0191,.0134,.0124]),8,9,X)]
    return stack(parts)
def camber(x):
    return .066+.135*x-.064*x*x
def zed(x):return -.167+.028*np.cos(x*8.64-.9)-.073*x
@lru_cache(4)
def bones(which):
    parts=[]
    lo,hi=[(.054,.344),(.294,.605),(.566,.789)][which]
    if which<2:
        for j,x in enumerate(np.linspace(lo,hi,10)):
            y=camber(x)
            # Blunt, overlapping secondaries. Their trailing arc breaks
            # gently before the darker hand opens into individual beams.
            end=.277+.057*sin(4.1*x)+.0067*sin(29.21*x)+.0061*cos(181.012*x)
            lift=.044-.016*cos(6.2*x)
            parts.append(feather([x,y-.018,-.016],[x+.121*x, y-.067+.011*cos(23*x)+.0027*sin(187.493*x),end],lift,.034,-.012,3,j+which*10,16,7))
    xx=np.linspace(lo-.014,hi+.006,19)
    tip=lambda x:np.clip((x-.662)/.173,.0,1.)
    x,z=np.meshgrid(xx,np.linspace(.0,1.,11))
    y=camber(x)+.033*np.sin(z*pi)-.011*z-.021*tip(x)**2
    zz=zed(x)+z*(.214+.013*x-.117*tip(x)**2)
    p=np.stack([x,y,zz],2)
    parts.append(grid(p,5,hue(z,x,1)))
    sizes=.038-.026*tip(xx)**2
    parts.append(strand(p[0]+Z*.032-Y*.004,sizes,5,13,Y))
    # Little coverts, medians, and a deeper row with pale hems.
    for k in range(3):
        count=13-k
        interval=(hi-lo)/(count-1)
        for j,x in enumerate(np.linspace(lo,hi,count)):
            x+=.0023*sin(j*6.92+5.*x)+interval*.317*(k%2)
            y=camber(x)
            z=zed(x)
            start=z+.023+k*.024
            h=y+.036-.0019*k
            body=np.clip(x/.183,0.,1.)
            e=z+(.103+.087*k+.0128*sin(x*8.81)+.00775*sin(117.1*x+.77*k))*(1.-.557*tip(x)**1.7)
            distal=.069*tip(x)
            a=x+.042*(k+.6)*x+distal
            f=y+.024-.015*k+.006*sin(89.7*x+.7*k)-.022*(k==2)-.016*tip(x)
            parts.append(feather([x,h,start],[a,f,e],.024-.0043*k,.021+.0034*k,-.002,6,j+which*3+k,18,9))
            # A second, broken layer of smaller insertions between the
            # scalloped median and greater coverts. Dark primaries untouched.
            if k and j<count-1 and (j+2*which+3*k)%5!=3:
                x2=x+interval*.495
                drop=.021-.009*k+.0037*cos(j*1.97+which)
                body2=e-.019-.009*cos(67.*x+which+k)
                parts.append(feather([x2,h+.004,start+.014],
                    [a+interval*.51,f+drop+.002,body2],
                    .027-.004*k,.013+.0021*k,.001,6,19+j+which,16,7))
        if k==2:
            # A narrow alula overlies the joint, with a charcoal inner seam.
            if which==2:
                for j in range(3):
                    parts.append(feather([.589,.151,-.222+.019*j],[.784-.012*j,.175,-.169+.027*j],.019,.017,-.016,6,j+3,11,5))
    return stack(parts)
@lru_cache(1)
def fingers():
    groups=[];refs=[]
    for i,a in enumerate(PRIM):
        start,end=a[:3],a[3:6];w=a[6]
        pair=feather(start,end,-.013+.006*sin(i*4.66),w,a[8],2,i,31,9)
        p=pair[0][:,:3].reshape(31,9,3)
        refs.append(p[[0,4,9,15,21,30],4])
        groups.append(pair)
    v,f=stack(groups)
    return v,f,np.array(refs)
@lru_cache(1)
def pattern():
    # Topology, inscriptions and local axes never change. Bake only these.
    # For each group pack xyz then normal for a single rigid matrix product.
    a=[torso(),face()]+[bones(0),bones(1),bones(2),fingers()[:2],shank(0),shank(1)]*2
    v,f=stack(a)
    pts=[]
    for i,(x,_) in enumerate(a):
        q=np.asarray(x[:,:6],dtype=float,order='C').reshape(-1,2,3)
        q[:,0,:]/=S
        pts.append(q.reshape((10,-1,3)) if i in (5,11) else q.reshape(-1,3))
    return v,f,pts
def bird(t,body,att,closed=False):
    v,f,axes=pattern()
    out=v.copy()
    pos=0
    def apply(i,origin,at,m):
        nonlocal pos
        r=att@m
        data=axes[i]@r.T
        n=len(data)//2
        data[::2]+=body+(att@(at-m@origin))/S
        out[pos:pos+n,:6]=data.reshape(-1,6)
        pos+=n
    apply(0,O,O,np.eye(3))
    nod=.015*sin((t-1267)*.051)+.014*fade(1336.,1355.,t)
    apply(1,BROW,BROW,spin(-.044*fade(1341.,1370.,t))@pitch(nod))
    report=[];tips=[]
    for sign in [-1.,1.]:
        side=np.diag([sign,1.,1.])
        lead=(sign<0.)
        load=ease(1268.,1289.,t)-.663*ease(1294.,1324.,t)+.299*ease(1359.,1391.,t)
        adj=(ease(1274.,1288.,t)-.78*ease(1292.,1316.,t)) if lead else .098*load
        arm=side@roll(.016*sin(2.2*sign+t*.061)+.038*adj)
        fore=arm@roll(.041*adj)@spin(-.029*load)
        hand=fore@roll(.137*adj-.0241*cos(t*.057+sign))@pitch(.081*adj+.028*sin(.121*t))
        shoulder=side@SHOULDER
        elbow=shoulder+arm@(ELBOW-SHOULDER)
        wrist=elbow+fore@(WRIST-ELBOW)
        k=2 if lead else 8
        apply(k,SHOULDER,shoulder,arm)
        apply(k+1,ELBOW,elbow,fore)
        apply(k+2,WRIST,wrist,hand)
        r=fingers()[2]
        opening=.019+.947*load if lead else .49+.147*load
        if closed:opening=-.09
        bend=(opening-.71)*np.array([-.483,-.271,-.05,.12,.22,.232,.164,.097,.081,.037])
        phi=np.cos(bend);s=np.sin(bend)
        mats=np.zeros((len(phi),3,3));mats[:,0,0]=phi;mats[:,0,2]=-s;mats[:,1,1]=1.;mats[:,2,0]=s;mats[:,2,2]=phi
        mats=hand@mats
        offset=(PRIM[:,0:3]-WRIST)@hand.T+wrist-np.einsum('kij,kj->ki',mats,PRIM[:,:3])
        data=axes[k+3]@(att@mats).transpose(0,2,1)
        data[:,::2]+=((offset@att.T)/S+body)[:,None]
        n=data.size//6
        out[pos:pos+n,:6]=data.reshape(-1,6)
        pos+=n
        refs=r@mats.transpose(0,2,1)+offset[:,None]
        tips.append(refs)
        ankle=side@ANKLE
        apply(k+4,O,O,side)
        apply(k+5,ANKLE,ankle,side@pitch(.031*sin(.057*t+sign)+.024*sign)@spin(.019*sin(t*.048)))
        report.extend([shoulder,elbow,wrist])
    if pos!=len(v):raise ValueError('incomplete bird')
    return (out,f),np.asarray(report),np.stack(tips)
