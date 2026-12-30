"""Braided silk, terminating hitch and the sewn cheek below the first axle."""
import numpy as np
from functools import lru_cache
from math import pi
from carving import carry,join,cable,unit,grid_surface,signed,wrap,turn,TAU,whipping
from tendon import leader,hanging,A,G,HOLE,rot,smooth,filing,SAG,state,PORT,D0,SLACK,SEAT
@lru_cache(2)
def register_guide(count):
    # The laid pitch belongs to the station of the material. Follow the
    # shallow press in the early section and join the full twist at the post.
    x=np.linspace(-111.,-31.,count)
    q=leader(x,51.)
    l=np.linalg.norm(np.diff(q,axis=0),axis=1)
    v=np.clip((x+68.)/24.4,0.,1.)
    mix=v*v*(3.-2.*v)
    pitch=.821+(1.355-.821)*mix
    angle=np.r_[0.,(l/((pitch[:-1]+pitch[1:])*.5)).cumsum()]
    angle+=(round(angle[-1])-angle[-1])*mix
    lengths=np.r_[0.,l.cumsum()]
    return lengths,angle,pitch,mix
def cord(path,radius,pitch,slot,offset=0.,ply=3,reference=None):
    d=unit(np.gradient(path,axis=0))
    v=unit(np.cross([0.,0.,1.],d));w=np.cross(d,v)
    arc=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    if reference is not None:arc=np.r_[0.,np.linalg.norm(np.diff(reference,axis=0),axis=1).cumsum()]
    r=np.broadcast_to(radius,len(path))
    phi=TAU*(arc+offset)/pitch
    if slot==7:
        fixed,angle,thick,mix=register_guide(len(path))
        phi=phi*(1.-mix)+mix*TAU*(angle+offset/thick)
        arc=arc*(1.-mix)+fixed*mix
    plies=[]
    for j in range(ply):
        q=phi+TAU*j/ply
        per=v*np.cos(q[:,None])+w*np.sin(q[:,None])
        sub=path+per*(r*.445)[:,None]
        plies.append(cable(sub,.565*r*(1.+.022*np.sin(2.1*phi+j*3.)),slot,7,offset,registered=arc,axis=[0.,0.,1.]))
    return plies
def beard(path,n,h,sign=1.,slot=15,w=.008):
    i=np.linspace(0,1,14)
    start=path[n]
    f=unit(path[n+1]-start)
    lateral=unit(np.cross([0,0,1.],f))
    bend=np.sin(i*2.63+.32)*i
    p=start+f*i[:,None]*h*1.44+lateral*sign*(.074+h*bend)[:,None]
    p[:,2]+=.033+h*.47*i*i
    return cable(p,w*(1.-.83*i),slot,4)
def fluff(path,radius,amount,count,seed,travel=0.,bright=False):
    """Small arcs, not a halo. Roots live inside the twist, tips taper to a hair."""
    rng=np.random.default_rng(seed)
    t=np.linspace(0.,1.,9)[None,:,None]
    idx=rng.integers(3,len(path)-4,count)
    a=path[idx,None]
    direction=unit(path[idx+1,None]-path[idx-1,None])
    a=a-direction*travel
    y=unit(np.cross([0.,0.,1.],direction));z=np.cross(direction,y)
    ph=rng.normal(.00,1.32,(count,1,1))
    curve=rng.normal(.0,.58,(count,1,1))
    u=ph+curve*t
    n=np.cos(u)*y+np.sin(u)*z
    length=rng.uniform(.35,1.19,(count,1,1))*amount
    push=np.broadcast_to(radius,len(path))[idx,None,None]
    w=rng.uniform(.6,1.88,(count,1,1))*rng.choice([-1,1],(count,1,1))
    p=a+direction*(t*w*length)+n*(push*.71+length*np.sin(2.5*t)*(.61+.29*t))
    p[:,:,1]=np.maximum(p[:,:,1],.012)
    width=rng.uniform(.004,.012,(count,1,1))*(1.-.85*t)*(2.06 if bright else 1.)
    e=unit(np.cross(n,direction));q=unit(np.cross(e,np.gradient(p,axis=1)))
    an=np.array([0.,TAU/3.,2.*TAU/3.,TAU])[None,None,:,None]
    normal=e[:,:,None]*np.cos(an)+q[:,:,None]*np.sin(an)
    pts=p[:,:,None]+normal*width[:,:,None]
    coords=np.zeros_like(pts[:,:,:,:2]);coords[:,:,:,0]=t;coords[:,:,:,1]=an[0,0,:,0]
    verts=np.column_stack((pts.reshape(-1,3),normal.reshape(-1,3),coords.reshape(-1,2),np.full(36*count,15.)))
    idx=np.arange(9*4).reshape(9,4)[:-1,:-1].reshape(-1,1)
    face=(idx+np.array([0,1,4,4,1,5])).reshape(-1,3)
    return verts,(np.arange(count)[:,None,None]*36+face).reshape(-1,3)
@lru_cache(2)
def witness_stations(connected):
    relaxed=hanging(np.linspace(0.,1.,691),state(0.,connected)[6],SAG)
    return np.r_[0.,np.linalg.norm(np.diff(relaxed,axis=0),axis=1).cumsum()]
def lines(t,h,bow,take,connected):
    x=np.linspace(-111.,-31,1081)
    incoming=leader(x,t)
    r=.132+.128*np.clip((x+69.)/25.,0.,1.)**1.2
    # Leading thread is tea dyed. The lighter turns start in the upper light.
    u=np.linspace(0.,1.,691)
    outgoing=hanging(u,h,bow)
    # Resting silk has spread into the damp stroke. Let the cross-section
    # rise into the original three-ply round form, retaining every vertex.
    solid=cord(incoming,r,.821,7,take)
    lift=smooth(16.,25.,t)
    def press(groups):
        for pair in groups:
            v=pair[0];h=v[:,1].copy()
            factor=.114+.886*np.maximum(lift,np.clip((v[:,0]+67.)/9.,0.,1.))
            v[:,1]=h*factor
            v[:,4]/=factor
            v[:,3:6]=unit(v[:,3:6])
    press(solid)
    solid+=cord(outgoing,.259,1.355,6,take)
    nap=[beard(incoming,409,.37,1.,15,.012),beard(incoming,413,.21),beard(incoming,393,.15)]
    press(nap)
    # A silk slub unrolls and picks up one pinprick of light before separation.
    a=np.linspace(0.,1.,29)
    active=smooth(1.,14.,t)
    xhair=-81.96+1.688*a+.18*np.sin(pi*a)
    curl=leader(xhair,t)
    curl[:,1]*=.114+.886*lift
    curl[:,1]+=.007+.065*lift+(.014+.216*active)*np.sin(3.01*a)-.006*a
    curl[:,2]+=.016+.085*np.sin(a*4.93)+.087*active*np.sin(a*pi)
    solid.append(cable(curl,.0215*(1.-.47*a),6,7))
    side=curl.copy()
    side[:,2]+=.071*np.sin(1.93*a)
    side[:,1]+=.012*np.sin(3.71*a)+.031*active*a
    solid.append(cable(side,.011*(1.-.83*a),6,5))
    # The caught wisp isn't a sparkle. One loop goes over the lit edge of the
    # same strand. Both ends return to the twist as the cross-section opens.
    for i in range(3):
        u=np.linspace(0.,1.,41)
        xhair=-79.321-i*.157+(1.684+.249*i)*u
        edge=leader(xhair,t)
        arch=np.sin(u*pi)**.919
        openup=smooth(14.1,23.3,t)
        edge[:,1]*=.114+.886*lift
        edge[:,1]+=.004+(.028+openup*(.44+.151*i+.118*np.sin(4.84*u)))*arch
        edge[:,2]+=.028+(.081+.067*i)*np.sin(pi*u*2.)*openup+.027*arch
        solid.append(cable(edge,(.017-.0029*i)*(.72+.27*arch),8 if i==0 else 6,6))
    # Cut ends are tucked inside the drilled bore. On release the whiskers
    # move up the span with the loose tail, without changing object count.
    tangent=unit(outgoing[-1]-outgoing[-2])
    side=unit(np.cross(tangent,[0.,0.,1.]))
    for i in range(5):
        cut=np.linspace(0.,1.,9)
        tip=h+tangent*(-.161+(.295+.024*i)*cut[:,None])
        tip+=side*(.029*(i-2.)+.069*np.sin(4.11*cut+i))[:,None]
        tip[:,2]+=.066*np.cos(4.45*cut-i*.49)
        solid.append(cable(tip,.037*(1.-.767*cut),6,5))
    # A slip in the twist functions as a witness for travel.
    # Follow material distance from the guide. A material station paying in
    # at the eye must not be dragged a second time by the moving end.
    distance=np.r_[0.,np.linalg.norm(np.diff(outgoing,axis=0),axis=1).cumsum()]
    issued=witness_stations(connected)-take
    witness=np.column_stack([np.interp(issued,distance,c) for c in outgoing.T])
    witness+=np.minimum(issued,.0)[:,None]*unit(outgoing[1]-outgoing[0])
    witness+=np.maximum(issued-distance[-1],.0)[:,None]*unit(outgoing[-1]-outgoing[-2])
    solid.append(beard(witness,403,.857,1.,6,.031))
    nap.append(beard(witness,407,.661,1.,15,.026))
    # Loosened fibres on the backlit edge, in two lengths.
    rng=np.random.default_rng(5918)
    for k in rng.integers(342,len(outgoing)-37,21):
        solid.append(beard(witness,k,rng.uniform(.275,.611),1. if k%4 else -1.,6,rng.uniform(.012,.024)))
    nap.append(fluff(incoming,r,.226,207,5242,take))
    press(nap[-1:])
    nap.append(fluff(witness,.259,.455,232,2631,0.,True))
    thread=join(solid)
    return thread,join(nap)
@lru_cache(maxsize=3)
def hitch(load):
    parts=[]
    # Through the eye and down the outer shoulder. The bearing radius is the
    # bevel plus a full ply envelope. Each draw seats the same piece of silk.
    k=.186*load
    def over_rim(bed):
        bearing=HOLE+np.array([.88,-.705,0.])
        r=PORT[1]-bearing[1]
        a0=.286
        entry=np.array([10.16-.186*bed+.044*np.cos(2*a0)+.059*np.sin(a0),
              -.098+(2.22-.062*bed)*signed(np.cos(a0),.819),
              (1.902-.064*bed)*signed(np.sin(a0),.819)])
        dx,dy,dz=entry-bearing
        finish=np.arcsin(r/np.hypot(dx,dy))-np.arctan2(dy,dx)
        a=np.linspace(0.,finish,32)
        bend=bearing+r*np.stack([np.sin(a),np.cos(a),a*0.],-1)
        # Small overlap at the hidden joint. Its phase is the incoming phase.
        under=np.linspace(PORT-[.103,0.,0.],bend[0],36)
        blend=np.linspace(0.,1.,74)
        drop=bend[-1]+blend[:,None]*(entry-bend[-1])
        drop[:,2]=dz*blend*blend*(2.-blend)
        return np.concatenate((under[:-1],bend,drop[1:]))
    path=over_rim(load)
    taper=np.clip((6.5-path[:,1])/3.97,0.,1.)
    parts+=cord(path,.259-(.014+.013*load)*taper,1.355,6,
        D0+SLACK+SEAT*load-.103,reference=over_rim(0.))
    a=np.linspace(.286,TAU*4+3.63,578)
    u=np.linspace(0.,1.,len(a))
    x=10.16-k+(1.98-.128*load)*u+.044*np.cos(2*a)+.059*np.sin(a+3.1*u)
    y=-.098-.057*u+(2.22-.103*u-.062*load)*signed(np.cos(a),.819)
    z=(1.902-.11*u-.064*load)*signed(np.sin(a),.819)
    binder=np.stack([x,y,z],1)
    neutral=np.stack([x+k+.128*load*u,y+.062*load*signed(np.cos(a),.819),z+.064*load*signed(np.sin(a),.819)],1)
    parts.append(whipping(binder,.236-.016*load,6,1.249,rest=neutral))
    # Binding shifts into the notch. A tuck lies on top of the three loaded turns.
    v=np.linspace(0.,1.,116)
    phi=v*4.18-.40
    shift=12.227-.159*load-2.03*v-.153*np.sin(phi)
    crown=.534*np.sin(v*pi)**.71
    tuck=np.stack([shift,-.093+(2.02+crown-.076*load)*signed(np.cos(phi),.84),(1.762+crown-.045*load)*signed(np.sin(phi),.84)],-1)
    at_rest=np.stack([shift+.159*load,-.093+(2.02+crown)*signed(np.cos(phi),.84),(1.762+crown)*signed(np.sin(phi),.84)],-1)
    parts.append(whipping(tuck,.156,8,1.118,.16,at_rest))
    parts.append(cable([[x[-1],y[-1],z[-1]],[12.41,-2.25,-.43],[12.62,-2.48,-.18],[12.65,-2.76,.1],[12.94,-2.89,.27]],[.191,.185,.17,.138,.092],6,9))
    # Unlaid ends outside the tuck. The longest is just half a millimetre.
    for i in range(7):
        u=np.linspace(0.,1.,13)
        p=np.stack([12.79+.36*u+.062*i*u+.09*np.sin(i+u),-2.829-(.198+.054*i)*u+.074*np.cos(4.*u+i),.203+.21*np.sin(2.677*u+i*.831)*u],-1)
        parts.append(cable(p,.0317*(1.-.819*u),6,5))
    return join(parts)
def stud(c):
    # Domed, offset rivet and a dark compressed collar that follows its seat.
    cap=turn([[-1.94,.37],[-.08,.37],[.02,.524],[.114,.653],[.192,.643],[.272,.590],[.377,.394],[.417,.21],[.423,.12]],3,46,.028)
    collar=turn([[-.321,.461],[-.108,.777],[-.024,.823],[.041,.765],[.089,.561]],4,42,.027)
    return carry(join([cap,collar]),c)
@lru_cache(maxsize=3)
def gusset(a,squeeze):
    # The tops are riveted at two different local stations. The profile falls
    # below both cheeks, with a draw crease that flattens under tension.
    l=A+[-10.36,-2.12,3.097]
    r=A+rot(a)@np.array([10.15,-1.94,2.43])
    strain= .38*squeeze+3.3*(a+.13962634)
    def hide(u,v):
        u,v=np.broadcast_arrays(u,v)
        rim=.075*np.sin((v-.146)*pi/.855)*(.75+.25*np.cos(v*4.1))
        w=u+(1.-2*u)*rim
        base=l+(r-l)*w[...,None]
        down=np.clip(np.sin(w*pi),0.,1.)
        # A broad fold compressed between the studs. Its shoulder turns under
        # the strain, then dies away into a shallower crease by the stitching.
        runout=w-.53-.077*v-.016*np.sin(2.87*v)-.019*strain*v
        valley=np.exp(-((runout-.079)/(.052+.014*v))**2)
        fold=np.exp(-(runout/(.053+.015*v+.009*strain))**2)
        wrinkle=np.exp(-((runout+.108+.061*v)/.043)**2)*np.sin(pi*v)
        drawline=np.exp(-((v-.56-.43*(w-.55))/.07)**2)*down**.83
        # Scalloped, slightly uneven knife cut.
        y=1.22-v*8.62-(1.-v)**2*2.49*down**1.5+.62*np.sin(w*pi)*v**2
        y-=.904*down**2.41*(1.-v)**2.05
        y+=.68*np.clip((v-.146)/.854,0.,1.)+.454*strain*v*np.cos(5.31*w)
        y-=(.546-.77*strain)*v*fold-.093*np.sin(10.1*w)*v
        y+=.07*drawline-.12*wrinkle
        y+=.039*np.sin(28.7*u+7.11*v)+.021*np.sin(65.9*u-1.10*v)
        z=.289+1.217*down-1.002*v+.372*np.sin(pi*v)
        z+=(1.71-2.21*strain)*(.436+.564*v)*(fold-.666*valley)
        z+=(.336-.425*strain)*wrinkle+(.17-.21*strain)*drawline
        z+=.112*down*np.sin(20.09*w+2.41*v)*np.sin(pi*v)
        z+=.212*np.exp(-((v-.57-.155*np.sin(w*3.14159))/.12)**2)*np.cos(w*8.42)
        z-=.136*np.exp(-((w+.016-.13*v)/.032)**2)*np.sin(pi*v)
        z+=.045*np.sin(22.*w+v*7.15)+.31*(1.-v)**2*down
        # Pressure underneath the rim of each rivet.
        for cu in (0.,1.):
            rr=((u-cu)*20.5)**2+((v-.146)*8.62)**2
            z-=.117*np.exp(-rr/.41)+.115*np.exp(-rr/1.92)
        # Dressed edge, saddle-stitch groove and puckering at each awl entry.
        row=(v-.90)*8.62
        d=np.minimum(np.abs(u+.024),np.abs(u-1.029))*20.5
        z-=.151*np.exp(-(row/.324)**2)+.139*np.exp(-(d/.297)**2)
        z-=.152*np.exp(-((row/.314)**2))*(.5+.5*np.cos((u+.029)*15.*TAU/1.059))
        z+=.082*np.exp(-((v-.972)/.033)**2)+.051*np.exp(-((v-.045)/.033)**2)
        z+=.021*np.sin(11.*v+u*45.)+.008*np.sin(77.*v-u*124.)
        return base+np.stack([np.zeros_like(y),y,z],-1)
    u,v=np.meshgrid(np.linspace(-.082,1.082,159),np.linspace(0.,1.,65))
    p=hide(u,v)
    uv=np.stack([u*21.,v*8.62],-1)
    parts=[grid_surface(p,5,uv),grid_surface(p-[0,0,.58],5,uv)]
    for j,(edge,q) in enumerate([(p[0],uv[0]),(p[-1],uv[-1]),(p[:,0],uv[:,0]),(p[:,-1],uv[:,-1])]):
        parts.append(grid_surface(np.stack([edge,edge-[0,0,.58]],0),9,np.stack([q,q+[.005,.5]],0)))
        parts.append(cable(edge-[0,0,.065],.091,9,7))
    # Return stitch. Unequal awl exits and occluded turn-ins.
    for u0,u1,v0,v1,n in [(-.029,1.030,.897,.905,15),(-.028,-.023,.301,.895,4),(1.032,1.026,.304,.903,4)]:
        k=np.linspace(0.,1.,n+1)
        row_u=u0+k*(u1-u0)+.0036*np.sin(148.5*k+1.1*v0)
        row_v=v0+k*(v1-v0)+.0081*np.cos(72.9*k+4*u0)
        # A slanting awl leaves a longer mouth at entry and a raised fringe on
        # one side. The compression and the turn-in are mounted on the cut hide.
        punctures=hide(row_u,row_v)
        along=unit(hide(row_u+.0004,row_v)-hide(row_u-.0004,row_v))
        up=unit(hide(row_u,row_v-.001)-hide(row_u,row_v+.001))
        face=unit(np.cross(along,up))
        up=np.cross(face,along)
        angle=np.linspace(0.,TAU,21)[None,:,None]
        radius=np.array([.098,.143,.181,.217,.245])[:,None,None]
        height=np.array([.011,.037,.053,.022,-.075])[:,None,None]
        for j,hit in enumerate(punctures):
            direction=.431+.123*np.sin(11.73*row_u[j]+13.49*row_v[j])+(.0 if n==15 else 1.47)
            long=along[j]*np.cos(direction)+up[j]*np.sin(direction)
            short=up[j]*np.cos(direction)-along[j]*np.sin(direction)
            b=np.stack([long,short,face[j]],-1)
            b[:,1]*=.686
            deep=turn([[-.123,.21],[.025,.166],[.048,.132]],13,15,.062)
            parts.append(carry(deep,hit,basis=b))
            elliptical=np.cos(angle)*long+.706*np.sin(angle)*short
            shoulder=height*(1.+.42*np.sin(angle-.719*j)+.17*np.sin(2.*angle+j))
            cut=hit+radius*elliptical+shoulder*face[j]
            q=np.empty(cut[:,:,:2].shape)
            q[:,:,0]=21.*row_u[j]+.172*np.cos(angle[:,:,0])
            q[:,:,1]=8.62*row_v[j]+.151*np.sin(angle[:,:,0])
            parts.append(grid_surface(cut,9,q))
        for i in range(n):
            b=np.array([0,.04,.083,.16,.31,.50,.74,.88,.946,.99,1.])
            su=row_u[i]+(row_u[i+1]-row_u[i])*b
            sv=row_v[i]+(row_v[i+1]-row_v[i])*b-.0044*np.sin(pi*b)
            path=hide(su,sv)
            path[:,2]+=.133-.331*(np.exp(-b*12.)+np.exp((b-1)*12.))+.033*np.sin(b*pi+i*.881)
            parts.append(cable(path,(.091+.027*np.sin(b*pi))*(1.+.049*np.sin(3.71*i)),8,9))
            if (n==15 and i in (1,9,12)) or (n==4 and i==2):
                a=np.linspace(0.,1.,13)
                p=path[5]+(path[8]-path[5])*a[:,None]
                p+=np.array([.0,.084,.138])*np.sin(a*pi)[:,None]
                p[:,2]+=.049+.033*a
                parts.append(cable(p,.013*(1.-.57*a),8,4))
    parts+=[stud(hide(i,.146)+[0.,0.,.12]) for i in (0.,1.)]
    return join(parts)
