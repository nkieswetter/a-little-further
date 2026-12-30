"""Force arrives along two runs and two countershafts.
Metres. Angles CCW viewed from behind the engine. Frame zero stays zero."""
from brothers import *
# Pull, squeeze, spark. No time before F2694 is spent running.
def angular(t):
    # A single human stroke loses its speed against a stiff cylinder.
    w=.016*ease(2649.,2658.,t)+.079*(ramp(t,2655.5,2661.)-ramp(t,2671.8,2686.))
    w+=.052*ease(2679.,2693.6,t)
    # Finite acceleration in the exposure of the hit, one loping first turn.
    w+=.193*ramp(t,2693.7,2694.97)+.193*ramp(t,2694.13,2699.5)-.122*ramp(t,2699.6,2705.2)
    w+=.881*ramp(t,2705.13,2743.)+.048*ramp(t,2748.,2810.)
    w-=.035*ease(2758.,2778.,t)*sin(.147*t)
    w+=.007*ease(2700.,2740.,t)*sin(.47*t+.317)
    return w
def shafts(t):
    w=angular(t)
    return w-.517,.556-w,-3.*w
def swell(t):
    e=max(0.,t-2693.53)
    return ease(2693.41,2696.4,t)*(1.+1.071*exp(-.106*e)*sin(1.183*e))
def boxes(t):
    # Clock of the first support. One correction once stretched, only
    # .19 degree variation of incidence before release.
    return .019+.00229*sin(.173*t)+.000864*sin(1.224*t)*swell(t)
def drawn(t):
    v=ease(2649.,2666.,t)
    u=ease(2693.6,2695.5,t)
    return .127+.461*v+.412*u
class Train:
    def __init__(self,i):
        # Solve a closed loop for even roller count. Each tangency is
        # continuous in position and direction with the tooth circle.
        self.i=i
        self.c=-1 if i==0 else 1
        self.a=KING-.056*i*Z
        self.b=PROPS[i]*arr([1.,1.,0.])+self.a[2]*Z
        self.d=np.linalg.norm(self.b-self.a)
        self.e=unit(self.b-self.a)
        self.h=np.cross(Z,self.e)
        p=.01905
        self.num=2*round((2.*self.d/p+24.)/2.)
        for j in range(7):
            r=12.*p/TAU
            R=3.*r
            u=(r-self.c*R)/self.d
            half=acos(u)
            ell=sqrt(self.d**2-(r-self.c*R)**2)
            upper=half if self.c==1 else pi-half
            p=(2.*ell+2.*upper*R+(TAU-2.*half)*r)/self.num
        self.total=self.num*p
        self.beg=half
        self.r=r;self.R=R
        self.size=p
        self.ell=ell
        self.high=2.*upper*R
        self.inward=ell+self.high
        self.unit=np.stack([self.e,self.h,Z])
        self.gates=arr([ell,self.inward,self.inward+ell])
        self.side=arr([cos(half),sin(half)])
        self.rim0=atan2(self.e[1],self.e[0])
        self.angle=self.rim0+half-(pi if self.c<0 else .0)
    def path(self,t,w,distances,rest=False):
        # all distances measured on the pitch line of the tensioned belt
        z=(distances+self.R*w)%self.total
        n=len(z);p=np.empty((n,3));p[:,2]=.0
        code=np.searchsorted(self.gates,z)
        for i in (0,2):
            out=code==i;v=z[out]/self.ell
            if i==2:v=1.-(z[out]-self.inward)/self.ell
            side=self.side*([1.,1.] if i==0 else [1.,-1.])
            a=side*self.r
            b=arr([self.d,0.])+self.c*self.R*side
            uv=v[:,None]
            p[out,:2]=a+(b-a)*uv
            lift=np.sin(pi*v)
            if self.c==-1:
                # Lead one run astern, the other ahead of the crossing.
                p[out,2]=(1. if i==0 else -1.)*.0247*lift*(1.17-.7*v)
            if not rest:
                flex=(.0097 if i==0 else .0124)*(1.-.821*drawn(t))
                hum=(.00046+.00063*swell(t))*sin(1.224*t+i)*np.sin(3.*pi*v)
                p[out,1]+=-self.c*(flex*lift+hum*lift)
        out=code==1
        a=self.beg-(pi if self.c<0 else 0.)-self.c*(z[out]-self.ell)/self.R
        p[out,0]=self.d+self.R*np.cos(a)
        p[out,1]=self.R*np.sin(a)
        out=code==3
        a=-self.beg-(z[out]-self.gates[2])/self.r
        p[out,0]=self.r*np.cos(a);p[out,1]=self.r*np.sin(a)
        return p@self.unit+self.a
    def teeth(self,outer):
        count=36 if outer else 12
        R=self.R if outer else self.r
        start=self.angle+self.c*self.ell/R if outer else self.rim0+self.beg
        # Leave a round bottom pocket for each roller. A dull bevel
        # breaks into light after the dark web of each tooth.
        parts=[]
        xx=arr([.0,.127,.214,.324,.39,.61,.676,.786,.873])
        offset=arr([-.00615,-.0059,-.00433,-.00073,.0031,.0031,-.00073,-.00433,-.0059])
        angles=start+(np.arange(count)[:,None]+xx).ravel()*TAU/count
        edge=R+np.tile(offset,count)
        spoke=np.column_stack([np.cos(angles),np.sin(angles),np.zeros_like(angles)])
        z=arr([-.0048,-.00437,-.00354,.00354,.00437,.0048])
        wid=arr([-.0096,-.0031,.0,.0,-.0031,-.0096])
        p=(edge+wid[:,None])[:,:,None]*spoke+z[:,None,None]*Z
        mesh=wrap(p,3,caps=False,facets=True)
        parts.append(mesh)
        if outer:
            parts.extend([spoked(R),
                lathe(O,Z,[[-.023,.057],[.014,.057],[.016,.055],[.017,.039]],3,37),
                ring(.0051*Z,Z,R-.016,.00127,3,78,6)])
            for j in range(8):
                c=arr([cos(TAU*j/8),sin(TAU*j/8),0.])
                parts.append(pin(c*.049+Z*.015,c*.049+Z*.021,.0046,5,7,.00047))
        else:
            parts.append(lathe(O,Z,[[-.017,.017],[-.004,.0305],[.004,.0305],[.018,.016]],3,24))
        return stack(parts)
@lru_cache(1)
def trains():return Train(0),Train(1)

def spoked(R):
    # Eight actual apertures with a worked inner lip. Sector corners
    # belong to adjoining sectors. Every hole sees through to the set.
    pieces=[]
    for j in range(8):
        phi=TAU*j/8
        rim=R-.008
        r=.0729
        b=.01343
        edge=pi/8.
        step=np.linspace(.0,1.,11)[:-1]
        angles=np.r_[-edge+2.*edge*step,step*0.+edge,edge-2.*edge*step,step*0.-edge]
        radius=np.r_[step*0.+rim,rim+(.049-rim)*step,step*0.+.049,.049+(rim-.049)*step]
        end=np.column_stack([np.cos(angles),np.sin(angles),angles*.0])*radius[:,None]
        v=unit(end-X*r)
        loop=X*r+v*b
        path=np.array([end+.00481*Z,loop+.00151*v+.00481*Z,loop+.00041*v+.00438*Z,loop+.0036*Z,loop-.00364*Z,loop+.00093*v-.00431*Z,loop+.00167*v-.00481*Z,end-.00481*Z])
        n=np.array([Z+v*.0,unit(Z-.14*v),unit(.611*Z-v),-v,-v,unit(-.653*Z-v),unit(-Z-.17*v),-Z+v*.0])
        p=path@roll(phi).T
        norm=n@roll(phi).T
        p=np.concatenate([p,p[:,:1]],1)
        norm=np.concatenate([norm,norm[:,:1]],1)
        pieces.append(grid(p,3,p[:,:,:2]+[-56.,.0],norm))
    return stack(pieces)

def set_uv(pair,u,v=.0):
    pts,f=pair;pts[:,6]=u;pts[:,7]=v
    return pts,f
@lru_cache(2)
def roller(detail):
    # Local X is the pitch, centred on pin A. Trunnions show through
    # the dumbbell plates. The alternate plates have their own gauge.
    parts=[]
    rings=14 if detail else 7
    def cylinder(radius,a,b,slot,steps):
        phi=np.linspace(0.,TAU,steps+1)
        d=np.column_stack([np.cos(phi),np.sin(phi),np.zeros_like(phi)])
        depth=np.array([a,(a*.63+b*.37),b]) if detail else np.array([a,b])
        p=d[None]*(radius/.019)+depth[:,None,None]*Z
        uv=np.stack(np.broadcast_arrays(-28.+radius*np.cos(phi)[None],depth[:,None]+radius*np.sin(phi)[None]),2)
        parts.append(grid(p,slot,uv,np.broadcast_to(d,p.shape)))
    cylinder(.00587,-.0058,.0058,3,rings)
    for sign in (1.,-1.):
        if detail:
            l=lathe(O,sign*Z,[[.0044,.00614],[.0052,.00672],[.00566,.00661]],8,11,False)
            l[0][:,:2]/=.019
            parts.append(set_uv(l,-27.7))
        h=.01031*sign
        q=lathe(O,Z*sign,[[.00759,.00356],[.01019,.00354],[.01056,.00258]] if detail else [[.00758,.00331],[.01025,.00331]],3,9 if detail else 5)
        q[0][:,:2]/=.019
        parts.append(set_uv(q,-26.))
        if detail:
            line=arr([[.0,-.00139,h+.00031*sign],[.0,.00139,h+.00026*sign]])
            l=pin(line[0],line[1],.000346,5,4)
            l[0][:,:2]/=.019
            parts.append(set_uv(l,-26.13))
    return stack(parts)
@lru_cache(4)
def cheek(even,detail):
    # A single solid link with relieved shoulders on both sides.
    p=[]
    for side in [-1.,1.]:
        a=.00548+.00209*float(even)
        z1=side*a;z2=side*(a+.00194)
        t=np.array([.0,.52,.94,1.51,2.07,2.63,pi]) if detail else arr([.0,1.18,1.97,pi])
        def edge(r):
            x=r*np.sin(t)/.019
            y=-r*np.cos(t)/.019
            return np.column_stack([np.r_[-x[::-1],.5,1.+x[::-1],.5],np.r_[y[::-1],-.254,-y[::-1],.254]])
        e=edge(.00764)
        profile=np.column_stack([e,np.zeros(len(e))])
        if detail:
            narrow=edge(.00698)
            lo=np.column_stack([narrow,np.zeros(len(e))])
            path=np.stack([lo+Z*z1,profile+Z*(z1+side*.00031),profile+Z*(z2-side*.00053),lo+Z*z2])
        else:
            path=np.stack([profile+Z*z1,profile+Z*z2])
        m=wrap(path,4,True,sign=side)
        m[0][:,6]=m[0][:,0]*.019-21.-float(even)
        m[0][:,7]=m[0][:,1]*.019
        p.append(m)
    return stack(p)
@lru_cache(32)
def inds(n,count,fbytes):
    return (np.frombuffer(fbytes,'i4').reshape(1,-1,3)+np.arange(count,dtype='i4')[:,None,None]*n).reshape(-1,3)
def repeat(mesh,a,d,c):
    # Place every link from its actual adjacent rollers, once per tap.
    u,f=mesh
    X0=np.column_stack([d[:,0],d[:,1],d[:,2]])
    Y0=.019*unit(np.cross(Z,d));Z0=unit(np.cross(d,Y0))
    forward=np.stack([X0,Y0,Z0],1)
    axes=forward.copy();axes[:,:2]=unit(axes[:,:2])
    p=np.empty((len(a),len(u),9),'f4')
    p[:,:,:3]=u[None,:,:3]@forward+a[:,None,:]
    p[:,:,3:6]=u[None,:,3:6]@axes
    p[:,:,6:]=u[None,:,6:]
    p[:,:,7]+=(.000413*c)[:,None]
    return p.reshape(-1,9),inds(len(u),len(a),f.tobytes())
def chain_now(tr,t,detail=False,rest=False):
    w=angular(t)
    ids=np.arange(tr.num)
    points=tr.path(t,w,tr.size*ids,rest)
    step=np.roll(points,-1,axis=0)-points
    # Only the photographed pitch arc and adjacent runs reach the gate.
    # Keep every pitch centre on the closed track. The remote return is
    # still present in depth, light and motion with its complete envelope.
    screen=(tr.size*ids>tr.ell-.363)&(tr.size*ids<tr.inward+.178)
    near=ids[screen]
    mesh=[]
    for par in range(2):
        take=near[near%2==par]
        mesh.append(repeat(cheek(par==0,detail),points[take],step[take],take))
    mesh.append(repeat(roller(detail),points[near],step[near],near))
    p=points[np.r_[near[-1]+1:len(ids),0:near[0]+1]]
    tangent=unit(np.gradient(p,axis=0))
    y=unit(np.cross(Z,tangent));z=unit(np.cross(tangent,y))
    outline=arr([[.0076,-.0091],[.0076,.0091],[.0062,.0095],[-.0062,.0095],[-.0076,.0091],[-.0076,-.0091],[-.0062,-.0095],[.0062,-.0095],[.0076,-.0091]])
    off=y[:,None]*outline[None,:,:1]+z[:,None]*outline[None,:,1:2]
    p=p[:,None,:]+off
    uv=np.stack(np.broadcast_arrays(-48.+.01905*np.arange(len(p))[:,None],np.arange(9)[None,:]*.786),2)
    mesh.append(grid(p,3,uv,unit(off)))
    return stack(mesh),points

def carved(hand):
    # Two hand-shaped blades on one shaft. Geometry twists through the
    # chord. Every tap takes the actual angular position in the shutter.
    def blade(s):
        r=np.array([.044,.135,.217,.395,.582,.706,.837,.918,1.02,1.123,1.213,1.268,1.294,1.301])
        y=r/1.301
        theta=hand*(.223+.943*np.exp(-y*2.19))
        chord=np.array([.109,.127,.132,.156,.193,.226,.237,.246,.236,.201,.15,.085,.045,.009])
        h=.021*(1.-.81*y)+.0055
        b=arr([.0,.016,.109,.387,.713,.94,.9999,.914,.665,.37,.083,.012])
        # Tangential chord vector rolled around the radial axis.
        u=s*(np.cos(theta)[:,None]*Y+np.sin(theta)[:,None]*Z)
        n=s*(-np.sin(theta)[:,None]*Y+np.cos(theta)[:,None]*Z)
        ordinate=arr([0.,.524,.884,1.,.61,.274,-.01,-.246,-.437,-.569,-.397,-.215])
        rise=ordinate[None,:]*h[:,None]+.05*chord[:,None]*(4.*b*(1.-b))
        offset=(.434-b[None,:])*chord[:,None]+.132*y[:,None]**2.37
        path=r[:,None]*s*X
        p=path[:,None]+u[:,None]*offset[:,:,None]+n[:,None]*rise[:,:,None]
        v,f=wrap(p,2)
        v[:,6]=36.+v[:,0]
        v[:,7]=v[:,2]+.573*v[:,1]
        return v,f
    parts=[blade(1.),blade(-1.)]
    # Wood clenched between cupped steel plates. Each turned land
    # has a companion edge, narrow enough to wink only at grazing angles.
    parts.append(lathe(O,Z,[[-.058,.074],[-.056,.086],[-.051,.09],[.052,.09],[.054,.087],[.057,.082]],2,47))
    parts[-1][0][:,6]=36.+parts[-1][0][:,0]
    parts[-1][0][:,7]=parts[-1][0][:,2]+.573*parts[-1][0][:,1]
    for d in (-Z,Z):
        parts.append(lathe(O,d,[[.051,.066],[.055,.073],[.061,.073],[.064,.069],[.0646,.037],[.067,.026]],3,43))
        parts.append(ring(.0642*d,d,.065,.00143,4,39,5))
        parts.append(ring(.0648*d,d,.034,.00072,5,39,5))
        for j in range(6):
            a=arr([.0481*cos(j*pi/3),.0481*sin(j*pi/3),.0])
            parts.append(lathe(a,d,[[.063,.0118],[.0646,.0127],[.066,.0127],[.0669,.011]],3,18))
            parts.append(lathe(a,d,[[.0667,.00908],[.0673,.0099],[.0748,.0099],[.0761,.00865]],3,6,phase=.173*j+.341))
            parts.append(pin(a+.07579*d,a+.07814*d,.00646,5,11,.00058))
    parts.append(lathe(O,Z,[[.042,.018],[.075,.022],[.077,.021],[.083,.019],[.091,.019],[.093,.0176]],5,31))
    parts.append(ring(.079*Z,Z,.0198,.00137,8,24,5))
    parts.append(screw(.0931*Z,.0139,Z,3,.42,True))
    # An off-centre pin and two dark revarnished nicks provide direction.
    parts.append(pin(arr([-.025,.0,.084]),arr([.027,.0,.084]),.0021,3,9,.00054))
    parts.append(ring(arr([.029,.0,.084]),Z,.0048,.0013,3,19,5))
    return stack(parts)

def bracket():
    parts=[]
    # Bearing face, inboard cheesehead studs, thrust washer. The
    # streak along the shaft follows its rotation in the shutter.
    for tr in trains():
        b=tr.b;c=PROPS[tr.i]
        parts.append(lathe(b,Z,[[-.059,.044],[-.051,.047],[-.024,.047],[-.019,.042]],3,18))
        for x in (-1.,1.):
            a=b+X*.038*x-Z*.038
            parts.append(tube(a-.052*Y,a+.039*Y,.015,.042,4,Z))
            parts.append(screw(a+.041*Y,.0087,Y,3,.84,False))
        parts.append(lathe(b,Z,[[.024,.0327],[.028,.041],[.069,.041],[.073,.036]],3,19))
        for h in (.03,.063,.078):
            parts.append(ring(b+h*Z,Z,.0412 if h<.075 else .0321,.00221,5,25,5))
        a=b+.047*Z+Y*.026
        parts.append(lathe(a,Y,[[.0,.006],[.021,.0061],[.025,.012],[.036,.012],[.039,.014],[.043,.013]],5,16))
        parts.append(ring(a+Y*.033,Y,.0118,.00066,3,14,4))
        a=c-.183*Z
        parts.append(ring(a,Z,.0434,.00173,5,24,5))
        parts.append(pin(a+.038*Y,a+.054*Y,.007,4,7))
    return stack(parts)
def far_link(tr,t,w):
    # The turning pitch cylinders, individually tensioned at every
    # tooth. Below five pixels across, use a pair of ruled outer cheeks.
    n=tr.num
    r=np.arange(n)
    p=tr.path(t,w,tr.size*r)
    tangent=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
    y=unit(np.cross(Z,tangent))
    z=unit(np.cross(tangent,y))
    phi=arr([.11,1.07,2.08,3.19,4.11,5.17,.11])
    normal=np.cos(phi)[None,:,None]*y[:,None]+np.sin(phi)[None,:,None]*z[:,None]
    a=p[:,None]+normal*.0091
    uv=np.stack(np.broadcast_arrays(-48.+.01905*np.arange(n+1)[:,None],phi[None,:]),2)
    return grid(np.concatenate([a,a[:1]]),3,uv,np.concatenate([normal,normal[:1]])),p
def mandrel(tr):
    parts=[tr.teeth(True)]
    l=PROPS[tr.i][2]-tr.b[2]
    a=lathe(O,Z,[[-.105,.021],[.017,.025],[.036,.027],[l-.218,.027],[l-.213,.03],[l-.145,.031],[l-.131,.028],[l,.025]],3,22)
    a[0][:,6]-=31.
    parts.append(a)
    for at in [.018,.106,l-.271,l-.119,l-.093]:
        parts.append(ring(Z*at,Z,.0275,.00196,3,24,6))
    parts.append(pin(Z*(l-.111)-.039*X,Z*(l-.111)+.039*X,.0054,5,7,.00039))
    return stack(parts)
@lru_cache(1)
def mechanisms():
    return [(fixed(mandrel(tr),SIZE),fixed(tr.teeth(False),SIZE),fixed(carved(-tr.c),SIZE)) for tr in trains()]
def drive_now(t,detail=False,worn=True,rest=False):
    omega=angular(t)
    bearings=shafts(t)
    entries=[];pins=[]
    for tr,(shaft,pulley,blade) in zip(trains(),mechanisms()):
        s=tr.i;g=roll(-tr.c*omega)
        if detail and s==0:
            chainset,p=chain_now(tr,t,True,rest)
        else:
            chainset,p=far_link(tr,t,omega)
        pins.append(p)
        entries.extend([(fixed(chainset,SIZE),None,O),(shaft,g,tr.b/SIZE),(pulley,roll(bearings[2]),tr.a/SIZE),
            (blade,roll(bearings[s]),PROPS[s]/SIZE)])
    return entries,pins
