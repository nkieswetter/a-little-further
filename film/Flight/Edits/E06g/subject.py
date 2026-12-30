"""A change in focus carries the opening in the cloth to the night limb.
A moving optical model of the planet lies behind the plane of the weave.
Dimensions in the front frame are in millimetres. Distances to the planet
are ratios for the miniature. There is no physical journey or loose cloth."""
from warp import *
SUN=unit(arr([-.841,.522,-.416]))
# Camera, intercept on z=0, plane width, stop radius, bank, foreground focus.
LOUPE=railway([
 [3963.,-.431,.96,4.781,-.438,.116,4.103,.089,-12.41,.134],
 [3974.,-.418,.711,3.583,-.284,.083,3.079,.083,-11.917,.114],
 [3993.,-.346,.37,2.341,-.073,.094,1.267,.063,-10.31,.111],
 [4008.,-.147,.231,1.372,.007,.031,.537,.0374,-9.163,.097],
 [4026.,-.057,.099,.954,-.013,-.011,.266,.0247,-10.7,.0893],
 [4044.,-.021,.032,.699,-.009,-.013,.157,.0172,-12.8,.0951],
 [4057.,-.003,.011,.574,-.0077,-.009,.112,.0114,-14.9,.0981],
 [4076.,.002,.003,.517,.001,-.003,.091,.0096,-16.8,.098],
 [4097.,.005,.001,.493,.0018,.002,.093,.0069,-16.14,.098],
 [4129.,.001,-.004,.476,-.001,.003,.1114,.0054,-12.3,.098],
 [4169.,-.003,-.003,.453,-.003,.001,.1337,.005,-7.3,.098],
 [4208.,-.003,-.007,.431,-.004,-.001,.123,.0061,-5.3,.098]
],(2,5,6))
# Centre in screen widths, apparent diameter and eastward turn.
BLUE=railway([
 [4057.,.378,-.516,1.237,-.092],
 [4069.,.297,-.457,1.073,-.071],
 [4086.,.184,-.247,.761,-.039],
 [4103.,.088,-.049,.495,-.019],
 [4114.,.047,-.012,.391,.003],
 [4136.,-.008,.015,.241,.043],
 [4157.,-.037,.018,.163,.069],
 [4171.,-.079,.013,.123,.084],
 [4183.,-.206,.039,.089,.096],
 [4196.,-.461,.093,.067,.109],
 [4208.,-.663,.147,.052,.123]
],(2,))
RAD=.561
@lru_cache(1)
def globe():
    # Distinct meridians, leaving a full meridian pitch at the poles.
    # Close the cap on each side with a fan. Split only the texture
    # coordinate of the apex so that no face interpolates across the map.
    nx,ny=287,175
    lamb,lat=np.meshgrid(np.linspace(-pi,pi,nx),np.linspace(-.5*pi,.5*pi,ny+2)[1:-1],indexing='ij')
    n=np.stack([np.cos(lat)*np.sin(lamb),np.sin(lat),np.cos(lat)*np.cos(lamb)],-1)
    uv=np.stack([lat*24./pi,96.*((lamb+pi)/TAU)-64.],-1)
    v,f=grid(n*RAD*1.018,1,uv,n)
    index=np.arange(nx-1,dtype='i4')
    for sign,side in [(-1.,0),(1.,ny-1)]:
        a=index*ny+side
        tips=np.zeros((nx-1,3));tips[:,1]=sign
        pole=vertices(tips*RAD*1.018,tips,np.stack([np.full(nx-1,12.*sign),96.*(index+.5)/(nx-1)-64.],1),1)
        j=len(v)+index
        cap=np.stack([j,a,a+ny]if sign<0 else [a,j,a+ny],1)
        f=np.ascontiguousarray(np.vstack([f,cap]),dtype='i4')
        v=np.ascontiguousarray(np.vstack([v,pole]),dtype='f4')
    return fixed((v,f))
def field(t,p,r,u,b,chip):
    dx,dy,dia,omega=BLUE(max(4057.,t))
    d=max(p[2]+2.67,RAD*sqrt(1.+4./(chip*dia)**2))
    q=p+d*(r*(dx*chip)+u*(dy*chip)-b)
    mat=np.stack([r,u,b],1)@roll(.168)@spin(omega)
    return (globe(),mat,q),q,d,dia,dx,dy,omega
# Absolute angular positions for the four stars used at the next cut.
# Screen space coordinates are reported from the actual projected points.
STARS=arr([[-.187,.091,.00087],[.046,.015,.00134],[.153,-.003,.00094],[.268,-.084,.00059],[-.093,-.127,.00047],[-.268,.162,.00059],[.034,.164,.00041]])
@lru_cache(1)
def sky():
    # A tray at infinity. Each glint has a needle centre and a weak halo.
    # Only small parts of it can be seen through the opening.
    rng=np.random.default_rng(1857)
    n=51
    dust=np.stack([rng.uniform(-.59,.59,n),rng.uniform(-.322,.322,n),.000127+.00027*rng.random(n)**3.4],1)
    a=np.vstack([STARS,dust])
    angle=.278
    marks=arr([-.003,-.007,.431])+74.*(-Z+angle*(a[:,0:1]*X+a[:,1:2]*Y))
    p,q=np.meshgrid(arr([-5.,5.]),arr([-5.,5.]),indexing='ij')
    size=74.*angle*a[:,2,None,None,None]
    light=marks[:,None,None]+size*(X*p[:,:,None]+Y*q[:,:,None])
    uv=np.stack([p,q],2)
    # Index the weaker points separately. Extinguish all but the
    # seven high lights before the transfer.
    lituv=np.broadcast_to(uv,light.shape[:-1]+(2,)).copy()
    lituv[7:,:,:,0]+=32.
    return fixed(batch(light,Z,lituv,12)),marks[:7].copy()
def rays(opt):
    centre=opt[:3]
    point=arr([opt[3],opt[4],.0])
    back=unit(centre-point)
    right=unit(np.cross(Y,back))
    up=np.cross(back,right)
    a=opt[7]*D
    return centre,right*cos(a)+up*sin(a),up*cos(a)-right*sin(a),back,opt[5]/np.linalg.norm(centre-point)
def ground():return woven(False,False)
def exposure(t,options):
    t,tap=time_at(t,options,options.get('start',3964))
    calm=options.get('quiet',False)
    opt=LOUPE(t).copy()
    # Let the viewer perceive the air as the continuation of a thread.
    # Close down at the crossing. Open the pupil as the distant surface
    # comes into focus so the last fibre gently loses definition.
    shut=ease(4024.,4057.,t)
    through=.000114+.00017*ease(4064.,4077.,t)+.00297*ease(4081.,4097.,t)+.00083*ease(4098.,4121.,t)
    opt[6]=opt[6]*(1.-shut)+shut*through
    p,r,u,b,chip=rays(opt)
    globe_rig,q,d,dia,dx,dy,angle=field(t,p,r,u,b,chip)
    f=(p[2]-opt[8])/b[2]
    # Change dioptre setting rather than the angle of view.
    rack=.0 if calm else ease(4063.,4095.,t)
    rho=1./((1.-rack)/f+rack/(d-.31))
    eye,vp=lens(p,p-rho*b,chip*rho,opt[6],tap,1.,opt[7]*D,.014,167.)
    ca,cf=down()
    backed,marks=sky()
    focus=p-rho*b
    loss=options.get('loss',0)
    # No body changes size. The weave stays in front and in one space.
    v,i=stack([woven(options.get('flat',False),True),group([globe_rig,(backed,None,O)])])
    pose=np.r_[t,opt,rho,chip,rack,q,d,dia,dx,dy,angle,r,u,b,marks.ravel()]
    return v,i,ca,cf,pose,eye,vp,SUN,(t+loss*2639.)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    opt=pose[1:10]
    rho,chip,rack=pose[10:13]
    q=pose[13:16]
    d,dia,dx,dy,angle=pose[16:21]
    r,u,b=pose[21:30].reshape(3,3)
    marks=pose[30:].reshape(-1,3)
    probes=np.vstack([O,[-.032,-.013,.098],q,q+r*RAD,q-r*RAD,q+u*RAD,q-u*RAD,marks])
    return dict(global_t=float(pose[0]),lens=opt.tolist(),focus=float(rho),angle=float(chip),rack=float(rack),
        globe_centre=q.tolist(),dimensions=[float(a) for a in [d,dia,dx,dy,angle]],reference_pts=probes.tolist(),landmarks=project_all(probes,vp).tolist())
