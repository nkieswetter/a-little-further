"""From the metal edge to the ruled rail. Optical centre and stock share
one dimensional path. Z points up from the drawing. Units in mm."""
from drafting import *
RAIL=railway([
    [2120,-135.894442,-54.129308,0,0,0,3317.493255,1465.006452,9.65349,-0.093987],
    [2121,-141.238761,-55.019701,0,0,0,3283.879242,1425.960194,9.158671,0.030197],
    [2122,-145.96255,-56.391471,0,0,0,3248.471244,1391.844099,8.670502,0.137642],
    [2123,-150.340317,-58.010421,0,0,0,3212.038112,1360.718389,8.198246,0.236151],
    [2127,-156.382,-61.53,0,8.45,-1.33,3069.71,1298.46,8.144,0.478],
    [2134,-101,-66.14,0.4,134,-11.4,2897,1717.1,8.944,1.237],
    [2144,-12.9,-83,0.9,206,-119.3,2644.7,2504.2,11.08,1.641],
    [2150,29.23,-91.11,0.4,148.2,-133.8,2586.22,2475.5,11.731,0.863],
    [2157,268.1,-149,0.1,-25,-155.29,1882.41,1588.73,10.12,-0.324],
    [2164,430.4,-201.8,0.23,-199.8,-186,1388,1086.7,8.26,-2.515],
    [2171,501.6,-215,0,-281.6,-147,1104.6,857.34,6.87,-6.26],
    [2177,612.3,-223.2,0,-342.6,-88,766.6,604.28,5.278,-16.22],
    [2184,690.12,-208.7,0.12,-338.4,-44.1,315,308,3.117,-49.27],
    [2190,720.48,-205.2,0.07,-219.72,-37.63,115.26,171.66,1.131,-83.21],
    [2193,746.7,-205.2,0.07,-191,-36,84,146,0.891,-90],
    [2197,806,-205.2,0.07,-171,-34.3,69.8,129,0.692,-95.39]
],(6,7))
def exposure(t,options):
    t,tap=time_at(t,options,2122)
    q=RAIL(t)
    target=q[:3];u=target+q[3:6]
    w,ap,g=q[6:];g*=D
    eye,vp=lens(u,target,w,ap,tap,S,g,.0007,74.)
    (v,f),(thin,h)=tools()
    pose=np.r_[t,u,target,w,ap,g]
    control=-t if options.get('smooth',False) else t
    return v,f,thin,h,pose,eye,vp,LAMP,control
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    k=float(pose[0]);x=pose[4]
    e=np.column_stack([x+np.linspace(-85.,85.,7),np.full(7,BASE),np.zeros(7)])
    e[:,2]=surface(e[:,0],e[:,1])+.221
    r=np.vstack([e,e-1.855*Y,e+1.855*Y])
    date=np.array([[227.,-284.,0.],[445.,-284.,0.],[445.,-311.,0.],[227.,-311.,0.]])
    date[:,2]=surface(date[:,0],date[:,1])
    d=dict(global_t=k,glass=pose[1:].tolist(),rule=project_all(r/S,vp).tolist(),
        ruled=r.tolist(),written=project_all(date/S,vp).tolist(),date_on=bool(window_x>.0))
    if k<2128.:
        rim=source(.5-.5*np.cos(np.linspace(0.,pi,79)))
        d.update(front=project_all(rim/S,vp).tolist())
    return d
