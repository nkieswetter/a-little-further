"""Time, focus and comparison. +Z out of the case towards the lens."""
from draught import *
RAIL=railway([
    [1992,16.111,-8.13,35.11,23.66,19.34,180.3,198.51,1.07,0.39],
    [2001,36.618,47.24,32.1,9.4,28.87,94.27,103.67,0.746,-1.32],
    [2008,37.48,51.45,40.9,-3.91,8.682,74.51,76.75,0.52,-1.017],
    [2011,37.72,52.03,45.21,-4.07,3.1,72.88,71.33,0.469,-0.521],
    [2015,37.936,52.15,45.76,-4.122,1.97,72.58,71.19,0.469,-0.486],
    [2021,38.136,51.78,44.83,-4.43,2.47,76.19,73.88,0.498,-0.71],
    [2027,33.42,37.81,14.477,-9.2,22.06,139.9,145.46,0.931,-1.612],
    [2034,-2.91,-26.46,6.12,-14.2,21.7,309.81,334.6,1.452,0.476],
    [2043,-3.99,-87.16,51.71,-3.26,8.26,83.17,85.22,0.597,0.877],
    [2051,-1.01,-91.63,51.9,-1.1,4.33,63.51,57.31,0.332,1.336],
    [2064,0.68,-92.78,52,3.89,3.51,54.6,46.5,0.297,0.411],
    [2071,0.821,-91.8,51.56,4.74,3.7,57.23,46.96,0.314,0.373],
    [2076,5.1,-73.44,43.93,13.13,11.5,91.75,92.84,0.54,-0.44],
    [2084,21.83,1.5,22.7,64.17,22.64,182.76,211.6,1.241,-2.913],
    [2094,29.41,51.131,34.71,40.58,9.61,106.77,124.74,0.794,0.784],
    [2102,34.42,56.181,40.86,19.41,3.31,88.11,69.17,0.487,3.33],
    [2110,34.31,56.63,49.92,2.04,0.321,80.76,48.443,0.346,6.31],
    [2120,32.391,56.435,50.84,0,0,74.23,32.78,0.216,8.39],
    [2125,31.891,56.222,50.84,0,0,70.24,29.1,0.164,8.94]
],(6,7))
def running(t):
    q=RAIL(t)
    target=q[:3]
    eye=target+q[3:6]
    width,ap,bank=q[6:]
    bank=bank*D
    return eye,target,width,ap,bank
def exposure(t,options):
    t,tap=time_at(t,options,2012)
    which=int(not options.get('smooth',False))
    x,y,w,ap,g=running(t)
    eye,vp=lens(x,y,w,ap,tap,S,g,.0011,38.)
    (v,f),(u,r),marks,section,wire,m=build(t,which,options.get('smooth',False))
    pose=np.r_[t,which,x,y,w,ap,g,m.ravel(),marks.ravel(),section.ravel(),wire.ravel()]
    control=-t if options.get('noChart',False) else t
    return v,f,u,r,pose,eye,vp,LAMP,control
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    time=float(pose[0]);m=pose[11:20].reshape(3,3)
    marks=pose[20:44].reshape(8,3);sec=pose[44:65].reshape(7,3)
    wire=pose[65:].reshape(-1,3)
    if abs(np.linalg.det(m)-1.)>1.e-9:raise ValueError("rotor pose")
    wup=np.gradient(wire,axis=0)
    side=unit(np.cross(wup,eye*S-wire))*.434
    u=np.arange(9,22)
    edge=np.concatenate([wire[u]-side[u],wire[u],wire[u]+side[u]],axis=0)
    proj=project_all(edge/S,vp)
    result=dict(global_t=time,variant=float(pose[1]),glass=pose[2:11].tolist(),angle=float(atan2(m[1,0],m[0,0])/D),pins=marks.tolist(),link_screen=project_all(marks/S,vp).tolist(),foil=sec.tolist(),line_screen=project_all(sec/S,vp).tolist(),bow=float(np.linalg.norm(wire[N//2]-.5*(marks[0]+marks[1]))),wire_length=float(np.linalg.norm(np.diff(wire,axis=0),axis=1).sum()))
    if time<1872.:result.update(wire_guide=proj.reshape(3,len(u),2).tolist())
    if time>2108.:
        # 79 real front vertices. The centre of the seam is also the master.
        u=(1.-np.cos(np.linspace(0.,pi,79)))*.5
        g=curve(u,int(pose[1]))
        tangent=unit(np.gradient(g,axis=0))
        norm=unit(np.cross(Z,tangent))
        k=SPAN*.5
        offset=.057*sin(k*.297)*np.sin(pi*u)+.023*sin(k*1.74+.847)*(u-.35)
        front=(g+norm*offset[:,None])@m.T+A
        result.update(front=project_all(front/S,vp).tolist())
    return result
