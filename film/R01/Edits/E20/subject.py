"""From the metal edge to the ruled rail. Optical centre and stock share
one dimensional path. Z points up from the drawing. Units in mm."""
from drafting import *
RAIL=railway([
    [2120,-135.894442,-54.129308,0,0,0,3317.493255,1465.006452,9.65349,-0.093987],
    [2121,-141.238761,-55.019701,0,0,0,3283.879242,1425.960194,9.158671,0.030197],
    [2122,-145.96255,-56.391471,0,0,0,3248.471244,1391.844099,8.670502,0.137642],
    [2123,-150.340317,-58.010421,0,0,0,3212.038112,1360.718389,8.198246,0.236151],
    [2127,-156.382,-61.53,0,8.45,-1.33,3069.71,1298.46,8.144,0.478],
    [2134,-85,-69.14,0.4,134,-11.4,2897,1655.1,8.944,1.237],
    [2142,46.9,-103.8,0.9,206,-119.3,2644.7,2134.2,11.08,1.641],
    [2147,126.23,-114.11,0.4,148.2,-133.8,2586.22,2098.5,11.731,1.073],
    [2153,267.1,-142,0.1,34,-150.29,2105.41,1558.73,10.12,.136],
    [2158,324.8,-177.2,0.03,-41.8,-149,1736,1205.7,8.91,-.618],
    [2163,353.9,-193.8,0.23,-145.8,-153,1488,1106.7,8.26,-1.91],
    [2167,380.1,-206.3,0.11,-206.8,-155,1287,1062.37,7.45,-3.151],
    [2172,491.6,-219,0,-281.6,-134,1014.6,837.34,6.5,-7.12],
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
    date=np.array([[185.,-271.,0.],[469.,-271.,0.],[469.,-307.,0.],[185.,-307.,0.]])
    date[:,2]=surface(date[:,0],date[:,1])
    d=dict(global_t=k,glass=pose[1:].tolist(),rule=project_all(r/S,vp).tolist(),
        ruled=r.tolist(),written=project_all(date/S,vp).tolist(),date_on=bool(window_x>.0))
    if k<2128.:
        rim=source(.5-.5*np.cos(np.linspace(0.,pi,79)))
        d.update(front=project_all(rim/S,vp).tolist())
    return d
