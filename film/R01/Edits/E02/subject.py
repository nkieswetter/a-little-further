"""04A. The graver. Local units millimetres. +Y sits on the axle, +Z down the drawing.
The circle through the top of the cylindrical wall is the continuation of the lathe."""
from airkit import *
SIZE=12.70
SCALE=SIZE/7.92
BED=-1.273
FACE=.685
FIRST=-.095*(684.5-647.)
NICK=((2.957+5.6315)-FIRST)%TAU
KEY=unit(np.array([-.762,1.114,-1.128]))
def edge(x):return -7.12+.056*(x-1.45)**2+.00048*(x-1.45)**3
def ray(p):return np.array([cos(p),0.,sin(p)])
def turn(t):return FIRST+.095*(t-647.-ramp(t,655.,714.))
def torn(z):
    a=.236*np.sin(z*.411)+.091*np.cos(.781*z-2.75)
    a+=.119*np.sin(1.35*z-.56)*np.sin(.229*z-.46)+.048*np.cos(z*4.06-.75)
    a+=.022*np.sin(13.2*z)+.018*np.sin(34.2*z)+.012*np.sin(83.2*z+1.9)
    a+=.265*np.exp(-((z+.11)/.54)**2)+.128*np.exp(-((z+2.19)/.17)**2)
    return -19.86+a
def laid(x,z):
    # Compacted in the track of the metal. The bow is only 80 microns.
    r=np.hypot(x,z)
    s=np.clip((r-12.18)*1.47,0.,1.);s=s*s*(3.-2.*s)
    buckle=.048+.012*np.sin(x*.923-.47*z)+.011*np.cos(.66*x+1.18*z)
    buckle+=.017*np.sin(.514*x+.24*z)*np.sin(z*.653+.454*x)
    return BED+s*buckle
def deck(x,h,z):
    c=.281
    return np.stack(np.broadcast_arrays(cos(c)*x-sin(c)*z,h,sin(c)*x+cos(c)*z),-1)
def bed():
    x,z=np.meshgrid(np.linspace(-114,114,13),np.linspace(-157,152,20))
    p=np.stack([x,x*0.+BED-.234,z],2)
    rolls=[grid(p,3,p[:,:,[0,2]],Y)]
    # Undulation resolves over the desk. Sub-millimetre bevel gets its
    # own radial tessellation along the exposed ragged edge.
    x,z=np.meshgrid(np.linspace(-18.8,42.,93),np.linspace(-24.6,46.4,105))
    p=deck(x,laid(x,z),z)
    rolls.append(grid(p,2,np.stack([x,z],2),unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))))
    z=np.r_[np.linspace(-24.6,-14.,18,endpoint=False),np.linspace(-14.,21.,1124,endpoint=False),np.linspace(21.,46.4,48)][:,None]
    edge=torn(z)
    x=edge+np.array([[.157,.026,-.031,.0,.069,.210,.48]])+.012*np.cos(45.*z+np.arange(7))
    x=np.c_[x,0.*z-18.8]
    h=laid(x,z)-np.array([[.286,.202,.135,.077,.032,.01,.001,0.]])
    h[:,:7]+=(.015*np.sin(17.73*z)+.023*np.cos(6.42*z))*np.array([.0,1.,1.,1.,.83,.5,.29])
    p=deck(x,h,z)
    rolls.append(grid(p,2,np.stack(np.broadcast_arrays(x,z),-1)))
    # An irregular scattering of steeply curved, sunk and emergent bundles.
    # Local dimensions are mm. Broken highlights, a few dark ends.
    rng=np.random.default_rng(4697)
    count=1310
    u=np.linspace(-.5,.5,10)[None,:]
    def ran(a,b):return rng.uniform(a,b,(count,1))
    a=ran(-18.53,25.);b=ran(-16.4,19.)
    th=ran(-pi,pi);length=.21+1.45*ran(0.,1.)**3
    w=.008+.026*ran(0.,1.)**2
    # A few brushed piles of lighter frayed ends leave the paper contour.
    e=240
    a[:e]=torn(b[:e])+.11
    th[:e]=ran(-1.21,1.197)[:e]
    length[:e]=.13+.94*ran(0.,1.)[:e]**2
    d=(.057*ran(-1.,1.)*np.cos(u*6.+ran(-2.,2.))+.016*np.cos(u*11.+th))*length
    x=a+np.cos(th)*u*length-d*np.sin(th)
    z=b+np.sin(th)*u*length+d*np.cos(th)
    h=laid(x,z)+.002+ran(.002,.012)*np.sin(5.7*u+th)-.004*u**2
    h[:e]-=.023+.066*(.5-u)
    h-=.038*np.clip((12.91-np.hypot(x,z))*2.,0.,1.)
    p=deck(x,h,z)
    side=deck(-np.sin(th),0.,np.cos(th))
    width=w*(1.-3.96*u**2)*(.84+.16*np.sin(u*8.+th))
    bend=(.16*np.sin(th)+.24*np.cos(5.*u+th))[:,:,None]
    n=unit(Y+side*bend)
    across=unit(side-Y*bend)
    q=p[:,:,None]+across[:,:,None]*width[:,:,None,None]*np.array([-1.,1.])[:,None]
    v,f=batch(q,np.broadcast_to(n[:,:,None],q.shape),np.broadcast_to(np.stack(np.broadcast_arrays(ran(0,1),u),-1)[:,:,None],q.shape[:-1]+(2,)),6)
    rolls.append((v,f))
    return stack(rolls)
def ground():return flat(stack([bed(),grid(np.array([[[-189.,-55.,-125.],[189.,-55.,-125.]],[[-189.,155.,-125.],[189.,155.,-125.]]]),3)]),20.)
def ribbon(x):
    u=(x-2.464)/.267
    return np.exp(-abs(u)**2.8)*(1.-.087*u+.029*np.sin(7.9*u))
def lift(x):
    return .0167+.0067*np.sin(15.*x)+.029*np.exp(-((x+1.83)/.57)**2)+.143*ribbon(x)
def peel():
    # Grace note at the top incision. The burr stands proud by a
    # tenth of a millimetre before its rolled lip turns back on itself.
    x=np.r_[np.linspace(-6.265,1.982,149),np.linspace(2.003,2.934,150),np.linspace(3.012,9.483,106)][:,None]
    t=np.linspace(-.062,3.42,27)[None]
    t=t*(1.+.199*ribbon(x)+.028*np.sin(x*16.57))
    h=lift(x)
    px=x+.021*h*np.sin(2.*t)*np.sin(8.*x)
    py=FACE-.006+h*(.5-.5*np.cos(t))+np.sin(t)*.007
    pz=edge(x)-.057+(.014+.522*h)*np.sin(t)+.008*np.sin(9*x)+.006*np.sin(17*x+.77*t)*ribbon(x)
    p=np.stack([px,py,pz],2)
    n=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    back=p+n*.0074
    uv=np.stack([px,0.*px+t],-1)
    hair=[grid(p,4,uv,n),grid(back,4,uv,-n),grid(np.stack([p[:,-1],back[:,-1]]),4)]
    # Low lip on far bank of the cut. The groove is in the face chart.
    fil=np.linspace(-5.97,9.06,246)
    q=np.stack([fil,FACE+.003*np.cos(17.*fil),edge(fil)+.083],1)
    hair.append(strand(q,.0095+.0021*np.cos(fil*10.),4,5,Y))
    return stack(hair)
@lru_cache(1)
def disc():
    stations=np.r_[np.linspace(0.,NICK-.032,476,endpoint=False) if NICK>.033 else np.array([0.]),np.linspace(NICK-.032,NICK+.032,35,endpoint=False),np.linspace(NICK+.032,TAU,46)]
    stations=np.unique(stations[(stations>=0.)&(stations<=TAU)])[None]
    r=np.array([[BED,12.17],[BED+.029,12.36],[BED+.123,12.53],[-.97,12.662],[-.79,12.694],[-.42,12.699],[-.21,12.698],
        [0.,12.70],[.119,12.685],[.234,12.637],[.36,12.55],[.493,12.415],[.605,12.21],[.671,11.97],[FACE,11.664],[FACE,11.486]],float)
    y=r[:,0:1];a=stations
    # Slight deviations under planishing. Keep the witness radius at the match.
    mark=(a-NICK)*SIZE+.16*(y+.395)
    chip=np.exp(-(mark/.107)**2-((y+.349)/.371)**2)
    wobble=.0093*np.sin(a*3.-2.4)+.0041*np.sin(17*a)+.0018*np.sin(31*a-1.8)
    radius=r[:,1:2]+wobble-.092*chip+.021*np.exp(-((mark+.15)/.052)**2-((y+.411)/.263)**2)
    height=y+(.005*np.cos(15*a)+.011*np.sin(7*a))*np.exp(-((y-.138)/.42)**2)
    height[-2:]=FACE
    body=np.stack([radius*np.cos(a),height,radius*np.sin(a)],2)
    n=unit(np.cross(np.gradient(body,axis=0),np.gradient(body,axis=1)))
    n[:,0]=n[:,-1]=unit(n[:,0]+n[:,-1]);n[0]=-Y;n[-1]=Y
    uv=np.stack([height,0.*height+a*SIZE],2)
    parts=[grid(body,0,uv,n),fan(body[-1],[0.,FACE,0.],Y,1),fan(body[0],[0.,BED,0.],-Y,0),peel()]
    return flat(stack(parts),20.)
@lru_cache(1)
def wool():
    # The darker undercloth has a woven selvage. A loose tuft catches
    # the grazed light on the unpapered strip at the edge of the picture.
    strip=[]
    for i in range(6):
        x=np.linspace(-82.,63.,115)
        y=BED-.188+.009*np.sin(x*3.+i)
        z=x*.237+19.19+.178*i
        strip.append(strand(np.stack([x,y,z],1),.072,15,5,Y))
    return flat(stack(strip),20.)
# Actual outgoing lens in the axis frame. Height resolved about the lip plane.
RAIL=railway([
 [645,-5.03357143,-.04025411,6.07962773,7.80428092,16.09067884,4.57691462,.35284199,3.15468451],
 [646,-5.14443806,-.00454996,6.00357478,7.28360826,16.40327556,4.84028601,.33623397,3.2431392],
 [647,-5.25872358,.026441,5.91079326,6.80900439,16.70371809,5.09213607,.32181899,3.33426746],
 [648,-5.37448,.0547,5.8098,6.3771,16.994,5.34,.3096,3.425],
 [651,-5.695,.135,5.49,5.351,17.96,6.3,.284,3.679],
 [656,-5.999,.339,5.087,4.91,20.36,8.18,.237,3.797],
 [662,-5.729,.436,4.639,5.628,24.,10.23,.215,3.64],
 [669,-4.36,.483,3.643,8.55,31.,11.826,.243,3.14],
 [679,-2.19,.38,1.738,15.91,42.7,9.17,.371,2.583],
 [690,-.661,.27,.12,24.83,55.6,5.35,.566,2.237],
 [710,.121,.213,-.085,30.17,68.41,1.5,.687,2.046],
 [731,.254,.217,-.056,30.37,72.4,-1.28,.699,2.086],
 [758,.225,.307,-.233,27.29,72.3,-2.49,.631,2.20],
 [777,.164,.402,-1.047,20.934,66.18,-1.89,.47,2.401],
 [789,-.218,.42,-2.553,13.63,53.81,-2.41,.269,2.601],
 [800,-1.587,.433,-3.355,7.08,43.78,-6.,.192,2.96],
 [808,-1.974,.43,-3.596,4.361,39.31,-9.07,.14,3.37],
 [816,-1.149,.43,-3.987,2.671,32.07,-11.41,.093,3.48],
 [824,.136,.436,-4.289,1.826,26.94,-12.32,.061,3.49],
 [830,.86,.44,-4.422,1.378,22.48,-10.43,.041,3.387],
 [836,1.328,.477,-4.45,.979,17.69,-7.94,.029,3.25],
 [842,1.481,.486,-4.425,.692,14.71,-6.61,.021,3.23],
 [849,1.513,.466,-4.413,.395,8.12,-4.38,.0133,3.29],
 [855,1.53,.461,-4.404,.179,4.21,-3.07,.0087,3.19],
 [859,1.537,.446,-4.417,.151,3.71,-2.32,.0062,3.16]
],(3,6,7))
def exposure(t,options):
    t,tap=time_at(t,options,648)
    a=turn(t);B=spin(a)
    rail=RAIL(t)
    target=rail[:3]*SCALE
    w,el,az,ap,ar=rail[3:];w*=SCALE;ap*=SCALE
    centre=orbit(target,w,el,az,ar)
    eye,vp=lens(centre,target,w,ap,tap,20.,0.,.00094 if t>825 else .0049,22.)
    v,f=posed(disc(),B,O)
    p,c=wool()
    rho=atan2(target[2],target[0])
    points=np.array([O,[0.,FACE,0.],ray(NICK)*SIZE-Y*.398,[2.448,FACE+.160,edge(2.448)-.055],[-6.31,FACE,edge(-6.31)],[9.56,FACE,edge(9.56)],[4.7,FACE,6.1],ray(2.296739509183098-FIRST)*SIZE])@B.T
    arr=np.r_[t,a,rail,points.ravel()]
    # Source crosses the stationary, softly baffled window. The chart
    # does not control the engraved metal's world reflection vector.
    wx=-2.75+.449*ease(657,724,t)-.774*ease(735,824,t)
    if options.get('smooth'):
        v[v[:,8]==1,8]=5
    if options.get('flush'):
        v[v[:,8]==4,1]-=.30/20.
    return v,f,p,c,arr,eye,vp,KEY,wx
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    p=pose[10:].reshape(8,3)
    if abs(np.linalg.norm(p[2,[0,2]])-SIZE)>1e-6 or abs(p[1,1]-FACE)>1e-6:raise ValueError('Disc off the axle')
    return dict(global_t=float(pose[0]),turn_rad=float(pose[1]),form=pose[2:10].tolist(),screen=project_all(p/20.,vp).tolist())
