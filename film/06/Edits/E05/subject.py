"""Time, focus and comparison. +Z out of the case towards the lens."""
from draught import *
RAIL=railway([
    [1861,40.21,-1,33.12,0,0,27.61,17.56,0.158,-0.42],
    [1874,40.27,1.241,33.12,-0.06,0.3,30.07,19.31,0.239,-0.6],
    [1886,38.42,9.613,31.8,-10.2,8.74,52.21,38.51,0.493,-1.42],
    [1897,35.82,34.21,25.3,-21.1,19.83,78.7,78.6,0.672,-2.77],
    [1909,24.4,33.1,11.52,-13.3,28.41,146.61,127.3,0.978,-3.13],
    [1923,-3.28,-9.64,3.53,91.84,39.1,281.2,327.8,1.358,-3.31],
    [1933,-13.76,-19.94,9.73,96.2,31.7,334.9,386.62,1.651,-2.11],
    [1945,-15.7,-21.99,19.31,41.81,18.32,318.8,348.51,1.492,-0.73],
    [1953,-10.62,-61.92,35.1,16.33,13.748,157.2,187.16,1.041,0.51],
    [1962,-6.17,-89.06,51.733,6.21,9.1,76.4,75.31,0.48,1.492],
    [1974,-4.52,-91.27,51.96,3.83,7.17,59.84,52.17,0.342,1.82],
    [1984,-2.44,-82.6,51.6,4.137,7.91,65.89,70.68,0.447,1.36],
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
    [2071,0.821,-91.8,51.56,4.74,3.7,57.23,46.96,0.314,0.373]
],(6,7))
def running(t):
    q=RAIL(t)
    target=q[:3]
    eye=target+q[3:6]
    width,ap,bank=q[6:]
    bank=bank*D
    if t<1885.:
        dt=t-1861.
        # Match the ridge of the glint rather than the tube centre.
        shift=.031*sin(.394*dt)*exp(-.061*abs(dt))
        w0=17.605-.711*sin(dt*.174)+.0412*dt*dt
        path=copper(t)[1]
        anchor=A+R*roll(swing(t)*D)[:,0]+Z*FRONT
        mark=path[N//2]+anchor
        hx=atan2(13.339,57.93)-atan2(.238176+.0126*sin(dt*.334),1.)
        side=(960.-901.18-21.41*sin(.471*dt)*exp(-.062*abs(dt)))*w0/1920.
        ctr=mark+side*(X*cos(hx)+Y*sin(hx))
        look=ctr+Z*(27.5+dt*.043+.017*dt*dt)
        blend=ease(1864.,1885.,t)
        eye=look+blend*(eye-look)
        target=ctr+blend*(target-ctr)
        width=w0+blend*(width-w0)
        bank=hx+blend*(bank-hx)
    return eye,target,width,ap,bank
def exposure(t,options):
    t,tap=time_at(t,options,1861)
    which=int(t>2011.5)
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
    return result
