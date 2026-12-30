"""The wind arrives from the bow. Grains and crust are measured in metres."""
from dune import *
CLOD=arr([-1.068,.0,-1.763])
def bed(x,z):
    guard=fadev(.17,.73,abs(x))*(1.-fadev(15.,29.,abs(x)))
    return guard*(.0037*combs(x,z)+.0027*np.cos(7.63*x-4.91*z)*np.cos(16.76*z))
def lump(p,r,phase,k=12,coarse=False):
    # Elongated quartz, dark on the buried side. Polar seams have
    # distinct small crowns and a foot below grade.
    step=np.linspace(.0,TAU,16 if coarse else 5)[None,None,:]
    az=step+phase[:,None,None]
    b=(arr([-1.5698,-1.127,-.934,-.637,-.411,-.079,.347,.531,.756,.943,1.08,1.266,1.5698]) if coarse else arr([-1.299,.184,1.328]))[None,:,None]
    normal=np.stack(np.broadcast_arrays(np.cos(az)*np.cos(b),np.sin(b),np.sin(az)*np.cos(b)),3)
    scale=1.+np.sin(3.*az+2.4*b)*.178+.076*np.sin(-4.*az+8.56*b)
    if not coarse:scale=.954+.7*(scale-1.)
    else:scale+=.083*np.cos(5.0*step+3.68*b+.817*phase[:,None,None])*(np.cos(b)**.51)
    xyz=p[:,None,None]+normal*scale[:,:,:,None]*r[:,None,None]
    uv=(normal[:,:,:,[0,1]]*.031+phase[:,None,None,None]*.476)
    if coarse:
        uv=(xyz-p[:,None,None])[:,:,:,[2,1]]+.56*(xyz-p[:,None,None])[:,:,:,[0,2]]+phase[:,None,None,None]*.172+arr([12.,.0])
        n0=unit(np.cross(np.gradient(xyz,axis=1),np.gradient(xyz,axis=2)))
        normal=unit(n0*.521+normal*.479)
    return batch(xyz,normal,uv,k)
def sprays():
    rng=np.random.default_rng(190317)
    n=4681
    x=rng.uniform(-1.819,.53,n);z=rng.uniform(-2.584,-.814,n)
    ripple=(np.cos(17.413*x+14.18*z+.773*np.sin(z*26.64))**8)
    size=(.00021+.00154*rng.random(n)**2.8+.0037*rng.random(n)**18)*(.87+.684*ripple)
    p=np.stack([x,bed(x,z)-size*.134,z],1)
    r=size[:,None]*rng.uniform(.69,1.48,(n,3))*[.88,.713,1.09]
    return lump(p,r,rng.random(n)*TAU)
@lru_cache(1)
def grains():
    rng=np.random.default_rng(12171903)
    # The crust crumbles in three strokes. A small loose edge brushes
    # away first, a higher piece turns over, the last crescent settles.
    n=46
    points=rng.uniform(-1.,1.,(n,3));x,y,z=points.T
    y=np.maximum(.0,1.-.721*x*x-.83*z*z)
    y=y**.61*(.179+.829*rng.random(n)**.453)
    p=CLOD+np.stack([x*.061,.0047+y*.061,z*.069],1)
    radius=rng.uniform(.0097,.0197,(n,1))*rng.uniform(.73,1.36,(n,3))
    p[:6]=CLOD+arr([[.012,.016,.0],[-.012,.017,.021],[-.007,.019,-.025],[-.019,.037,.005],[.014,.043,-.011],[.006,.055,.012]])
    radius[:6]=arr([[.049,.026,.067],[.034,.024,.043],[.036,.028,.038],[.037,.024,.048],[.041,.036,.044],[.032,.022,.041]])
    p[:,1]*=.903;radius[:,1]*=.899
    arr0=2917.-y*25.+rng.normal(0.,3.1,n)-z*8.79
    arr0[:6]=[4000.,4000.,2932.,2914.,2917.,2905.]
    vx=rng.normal(.0,.187,n);vy=rng.uniform(.042,.371,n);vz=rng.uniform(.254,1.147,n)
    vx[2:6]=[-.251,-.224,.163,-.071]
    vy[2:6]=[.043,.077,.051,.038]
    vz[2:6]=[.376,.482,.332,.845]
    k=941
    index=rng.integers(0,n,k)
    idx=rng.uniform(-pi,pi,k)
    y0=rng.uniform(.0,1.1,k)
    direction=np.stack([np.cos(y0)*np.cos(idx),np.sin(y0),np.cos(y0)*np.sin(idx)],1)
    loc=p[index]+direction*radius[index]
    u=np.minimum(2934.,arr0[index])-rng.uniform(.0,3.881,k)
    u[:73]=rng.uniform(2864.,2889.,73)
    u[73:117]=rng.uniform(2937.,2969.,44)
    u=np.minimum(u,arr0[index])
    v=rng.uniform(.026,.738,k);w=rng.uniform(.497,2.924,k)
    scatter=rng.normal(.0,.343,k)
    scale=.00061+.0039*rng.random(k)**3.51
    # An unsteady succession of quicker wind-runners into the frame.
    b=556
    off=rng.uniform(2835.,2997.,b)
    size=.000253+rng.random(b)**2.36*.001686
    return (p,radius,arr0,vx,vy,vz,rng.random(n)*TAU),(loc,scale[:,None]*[.96,.827,1.1],u,scatter,v,w,idx),(off,rng.uniform(-1.397,-.317,b),rng.uniform(1.96,4.43,b),rng.uniform(.033,.716,b),size,rng.random(b)*TAU)
@lru_cache(2)
def parked(stage):
    return bulk(2794. if stage==0 else 3150.)
def crumble(t):
    # The first drifting particles cannot launch before 2835. The last
    # hop and the last finite run term are over well before 3092.
    if t<=2835.:return parked(0)
    if 3092.<=t<3950.:return parked(1)
    return bulk(t)
def bulk(t):
    pieces=[];record=[]
    a,b,c=grains()
    for k,(start,r,begin,vx,vy,vz,angle) in enumerate((a,b)):
        dt=np.maximum(.0,(t-begin)/30.)
        h0=start[:,1]
        floor=.684*r[:,1]
        hit=(vy+np.sqrt(vy**2+19.62*np.maximum(.0,h0-floor)))/9.81
        stay=np.maximum(.0,dt-hit)
        spring=.214*np.sqrt(vy**2+19.62*np.maximum(.0,h0-floor))
        last=2.*spring/9.81
        free=np.minimum(dt,hit)
        hop=np.minimum(stay,last)
        run=1.-np.exp(-np.maximum(.0,stay-last)*13.61)
        age=free+.663*hop+.051*run
        z=start[:,2]+age*vz+.48*age*age
        x=start[:,0]+age*vx+.031*age*age
        first=h0+free*(vy-4.905*free)
        height=first+hop*(spring-4.905*hop)
        level=np.where(dt>.0,np.maximum(floor*.656,height-.17*run*floor),h0)+bed(x,z)
        p=np.stack([x,level,z],1)
        q=angle+age*(vx+vz*3.1)*(.67 if k==0 else 6.12)
        pieces.append(lump(p,r,q,coarse=k==0))
        if k==0:record.extend(p[[0,2,3,4,5]])
        else:record.extend(p[[0,112,315,464]])
    times,x,v,vy,w,az=c
    elapsed=np.clip((t-times)/30.,.0,1.84)
    z=-2.971+elapsed*v
    x=x+.113*elapsed+.021*np.sin(8.173*elapsed)*vy
    h=bed(x,z)+.00034+np.maximum(.0,np.abs(np.sin(elapsed*(18.1+9.3*vy)))*.042*vy**2)
    p=np.stack([x,h,z],1)
    pieces.append(lump(p,w[:,None]*[.941,.747,1.351],az+.763*elapsed))
    return scaleAll(stack(pieces),SIZE,ORIGIN),np.array(record)
