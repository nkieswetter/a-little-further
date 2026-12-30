"""The first millimetre / 01. A single camera journey. Twenty millimetres per ASHEN unit."""
from functools import lru_cache
from math import pi,cos,sin,sqrt,radians
import numpy as np
from studio import camera
from forms import block,project
from tendon import A,G,leader,state,smooth,filing,rot,REST_C,REST_B,PORT
from carving import join,grid_surface,carry,unit,station,root,middle,outer,bench_support,turn
from bindings import lines,beard,hitch,gusset
MM=20.
SUN=unit(np.array([-.62,1.11,-1.23]))
def card_deck():
    # Sit the contact and peel on flat stock. A deckled far edge picks up other light.
    x,z=np.meshgrid(np.linspace(-221.,212.,282),np.linspace(-121.,115.,189))
    z=z+np.clip((-z-106.)/15.,0.,1.)*(x*.061+np.sin(x*1.72)*.14+.11*np.cos(x*3.91)+.32*np.sin(x*.19))
    y=(.070*np.sin(x*.173+z*.046)+.16*np.cos(z*.185)+.056*np.cos(z*.11+x*.21))*np.clip((np.abs(z-3.)-12.)/24.,0.,1.)
    xyz=np.stack([x,y,z],-1)
    return grid_surface(xyz,1,np.stack(((z-30.)*.5,x*.5),-1))
def ground():
    bits=[card_deck(),block([0.,-4.51,-26.],[770.,8.19,580.],10,1.8),block([0.,95.,-271.],[762.,230.,30.],14,1.5)]
    from setting import distance,pulp
    bits+=distance()
    bits+=pulp()
    v,f=join(bits);v[:,:3]/=MM
    return v,f
@lru_cache(maxsize=4)
def assembly(q,a,b,bx,by,squeeze):
    B=np.array([bx,by,0.])
    return join([carry(root(),A),bench_support(),carry(middle(),A,a),carry(outer(),B,b),carry(hitch(squeeze),B,b),gusset(a,squeeze)])
@lru_cache(maxsize=4)
def scene(t,connected):
    q,a,b,B,C,H,end,sag,seat,dy=state(t,connected)
    piece=assembly(q,a,b,B[0],B[1],seat)
    thread,floss=lines(t,end,sag,dy,connected)
    v,f=join([piece,thread]);v[:,:3]/=MM
    s,g=floss;s[:,:3]/=MM
    # Measure what will be submitted, independently of the inferred rotation.
    # No geometric tests use an external animation clock.
    pos=v[:,:3]*MM
    distal=pos[(v[:,8]==0)&(pos[:,0]>50.)]
    low=distal[np.argmin(distal[:,1])]
    wood=pos[(v[:,8]==0)|(v[:,8]==2)]
    lowest=wood[:,1].min()
    yarn=pos[(v[:,8]==6)|(v[:,8]==7)]
    local=(yarn[(yarn[:,0]>H[0]-1.91)&(yarn[:,0]<H[0]+1.91)]-H)@rot(b)
    bore=local[np.abs(local[:,0])<=1.01001]
    # Interpolate the same .13 mm countersink sections as the turned ring.
    allowed=np.interp(abs(bore[:,0]),[0.,.88,.9788,1.01],[.575,.575,.6036,.705])
    radial=(allowed-np.linalg.norm(bore[:,1:],axis=1)).min()
    guide=yarn[np.abs(yarn[:,0]-G[0])<=.9]-G-[0.,.192,0.]
    inlet=.78-np.linalg.norm(guide[:,1:],axis=1).max()
    flat=yarn[(yarn[:,0]>-90.)&(yarn[:,0]<-71.),1].min()
    # Actual running ply at a material cross-section near the nib.
    peel=yarn[(yarn[:,0]>-81.18)&(yarn[:,0]<-80.82),1].min()
    active=yarn[np.abs(yarn[:,0])<4.49]
    throat=np.linalg.norm(active[:,:2]-A[:2],axis=1).min()-4.32
    # Signed vertical distance above every root vertex, plus the whole guide post.
    arm_limit=14.+root()[0][:,1].max()
    over_root=yarn[(yarn[:,0]>=-47.29)&(yarn[:,0]<=-29.),1].min()-arm_limit
    over_post=yarn[(yarn[:,0]>=-32.87)&(yarn[:,0]<=-29.),1].min()-25.81
    if min(over_root,over_post)<.04:raise ValueError(('SILL',t,over_root,over_post))
    if min(radial,inlet,throat,flat,lowest,peel)<-.0002:
        raise ValueError(('RESEAT',t,radial,inlet,throat,flat,lowest,peel))
    if abs(low[1]-C[1]+.5)>.00092 or (t<=95.212 and abs(low[1])>.00002):
        raise ValueError(('TIP_TANGENCY',t,low,C))
    lead=pos[v[:,8]==7]
    wick=lead[(lead[:,0]>-81.15)&(lead[:,0]<-80.85)].mean(axis=0)
    data=np.r_[q,a,b,B,C,H,end,sag,seat,dy,low,wick,lowest,radial,inlet,flat,peel,throat,over_root,over_post]
    return v,f,s,g,data
# Frame, target x, eye line after peel, field width, elevation, azimuth, iris radius.
RAIL=[[0,-82.,.016,22.8,46.,-17.,.81],[14,-80.31,.016,23.5,41.,-18.6,.72],
      [25,-77.36,.85,25.2,34.92,-20.6,.54],[30,-71.51,2.66,29.57,30.32,-20.65,.538],
      [34,-62.84,5.87,36.53,25.61,-21.32,.588],[38,-51.63,13.94,46.73,22.32,-21.54,.706],
      [41.70,-41.48,19.71,54.63,20.12,-20.506,.792],[44,-37.87,20.986,58.81,19.05,-18.911,.862],
      [46.82,-35.14,21.146,61.38,18.03,-16.85,.937],[49,-29.81,20.22,64.73,17.39,-14.482,1.04],
      [53,-15.30,18.53,70.41,16.665,-9.21,1.238],[58,4.72,14.912,79.52,15.974,-4.18,1.484],
      [62,20.51,12.137,92.20,15.76,-.12,1.658],[65,26.72,10.87,99.56,15.531,2.22,1.763],
      [70,33.38,8.77,111.54,15.22,5.11,1.93],
      [77.664,36.91,8.123,115.45,15.17,6.35,2.026],[151,36.91,8.123,115.45,15.17,6.35,2.026]]
@lru_cache(None)
def rail():
    return station([[-3,-82.19,.0,22.76,46.48,-16.8,.81]]+RAIL,sub=180)
def track(t,options):
    xx,values=rail();x,h,width,elev,yaw,radius=(np.interp(t,xx,col) for col in values.T)
    early=leader(np.array([x]),t)[0]
    # glide from the moving strand to the first knuckle, then between the axles.
    g=smooth(30.,39.75,t)
    lift=.114+.886*smooth(16.,25.,t)
    target=np.array([x,(1.-g)*early[1]*lift+g*h,early[2]*(1.-smooth(36.,51.,t))])
    if 'detail' in options:
        target,width,elev,yaw,radius=options['detail'];target=np.array(target,float)
    e,y=radians(elev),radians(yaw+options.get('turn',0.))
    d=np.array([sin(y)*cos(e),sin(e),cos(y)*cos(e)])
    xaxis=unit(np.cross([0.,1.,0.],d));yaxis=np.cross(d,xaxis)
    span=width*.5;dist=width*1.878
    # A stationary aperture, sampled over the ASHEN shutter schedule. Parallel
    # displaced rays coincide exactly at the chosen focal plane.
    count=options.get('samples',8)
    for f,l,n in options.get('iris',[]):
        if f<=round(t)<=l:count=n
    j=max(0,min(count-1,int(((t-round(t))/.424+.5)*count)))
    # Interleave radial strata across time. Chosen sample counts are coprime with 7.
    j=j*7%count
    theta=(j*2.399963229728653+.13071)
    r=radius*sqrt((j+.5)/count)*(1.-.42*smooth(49.,73.,t) if options.get("turn") else 1.)
    dx,dy=r*cos(theta),r*sin(theta)
    delta=dx*xaxis+dy*yaxis
    p=(target+d*dist+delta)/MM
    vp=camera(p,(target+delta)/MM,span/MM,True)
    vp[0]+=dx/span*vp[3]
    vp[1]+=dy/span*(16/9)*vp[3]
    return p,vp
def exposure(t,options):
    frozen=0. if t<=1. else 51. if 49.<=t<=65. else min(t,129.25)
    g=scene(float(frozen),options.get('connected',True))
    p,vp=track(t,options)
    return (*g,p,vp,SUN,-2.75)
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    m=pose
    return dict(travel=float(m[17]),load=float(m[0]),flex=float(m[16]),slack_sag=float(m[15]),
        wood_floor=float(m[24]),bore_margin=float(m[25]),guide_margin=float(m[26]),
        leader_floor=float(m[27]),peel_mm=float(m[28]),throat_mm=float(m[29]),
        root_mm=float(m[30]),post_mm=float(m[31]),
        entry=(m[3:6]+rot(float(m[2]))@PORT).tolist(),angle=m[1:3].tolist(),hinge=m[3:6].tolist(),nose=m[6:9].tolist(),lug=m[9:12].tolist(),silk_end=m[12:15].tolist(),
        gap_mm=float(m[19]),bottom=m[18:21].tolist(),tip_px=project(m[18:21]/MM,vp),
        trace_px=project((REST_C-[0,.5,0])/MM,vp),lug_px=project(m[9:12]/MM,vp),
        fibre_px=project(m[21:24]/MM,vp),paper_px=project(np.array([-81.,0.,filing(-81.)])/MM,vp),
        cast_px=project((m[21:24]-light*m[22]/light[1])/MM,vp),
        guide_px=project(G/MM,vp),end_px=project(m[12:15]/MM,vp),pivot_px=project(A/MM,vp),
        witness=m[21:24].tolist())
