"""One leaf of a field book and an opening Normal-Segelapparat.
X,Z in millimetres on the paper. Local dynamic assembly is authored in metres.
Coordinates are recentered for the light map. The page itself keeps its registration."""
from airkit import *
from segel import unfold
S=100.
SCALE=50.
REFERENCE=np.array([124.,23.,-49.])
HOME=np.array([214.,61.3,-75.9])
KEY=unit(np.array([-.76,1.07,-.479]))
def sheet(w,h,xc,zc,y,num,kind):
    x,z=np.meshgrid(np.linspace(-w,w,num),np.linspace(-h,h,int(num*.807)))
    near=(x/w)**24+(z/h)**22
    if kind==7:
        x+=.276*np.sin(.23*z)+.087*np.sin(.813*z)+.041*np.cos(1.67*z)
        z+=.146*np.cos(.61*x)+.09*np.sin(1.58*x)
        # Register the atlas after cutting the irregular edge.
    x=x+xc;z=z+zc
    r=np.full_like(x,y)
    if kind==7:
        r+=.069*np.sin(.123*x-.067*z)+.028*np.cos(.174*z-.211*x)
        r+=.066*np.sin(.026*x+.071*z)+near*(.433+.241*np.sin(.14*x+.077*z))
        r+=.163*np.exp(-((x-48.-.16*z)/.866)**2)
    p=np.stack((x,r,z),-1)
    uv=np.stack((z,x-12.),-1)
    return grid(p,kind,uv)
def ground():
    desk=sheet(3400.,3600.,0.,0.,-1.19,13,9)
    page=sheet(95.,71.,12.,0.,.0,277,7)
    under=sheet(94.5,71.,8.,-4.,-.722,53,8)
    q=[desk,page,under]
    # A few small shavings and the two pins left from marking the arc.
    for x,z in [(-64.,5.3),(83.,-61.81)]:
        q.extend([strand([[x,-.9,z],[x,3.78,z]],.221,3,10,Z),strand([[x,3.54,z],[x,3.88,z],[x,4.1,z],[x,4.31,z]],[1.79,1.94,1.74,.26],4,22,Z)])
    for j in range(12):
        u=np.linspace(.0,1.,12)
        x=44.+(j%3)*.831-.12*j+u*.571
        z=38.-1.14*j-u*(1.12+.546*sin(2.89*j))
        p=np.stack([x,.194+.253*u*u+.16*np.sin(pi*u),z],-1)
        q.append(strand(p,.119*(1.-.726*u),6,5,X))
    # Tall, recessed bench back, two blind muntins and a bank of spindles.
    # The reflected light is strongest just above the table.
    xx,yy=np.meshgrid(np.linspace(-2200.,2770.,47),np.linspace(-11.,2550.,34))
    q.append(grid(np.stack((xx,yy,np.full_like(xx,599.)),-1),10,np.stack((xx,yy),-1)))
    for j in range(4):
        k=np.array([-647.+j*499.,-7.,557.])
        q.append(strand([k,k+Y*830.],9.2,9,12,X))
    for i in range(4):
        x=-136.+211.*i;z=471.+39.*sin(2.3*i);h=42.+27.*cos(i*1.1)
        v=np.array([0.,.8,9.,13.,h-11.,h-9.,h,h+.1])
        r=12.+6.*sin(i*3.78)
        q.append(strand(np.stack([x+.0*v,v,z+.0*v],1),np.array([r*1.35,r*1.94,r*1.94,r,r,r*1.77,r*1.77,1.8]),9,14,X))
    v,f=stack(q)
    v[:,:3]=(v[:,:3]-REFERENCE)/S
    return v,f
# t, target mm, offset mm, gate, pupil, bank, turn of the vertical reference
DESK=railway([
 [1403,2.88,.0,.871,.0,146.,.0,85.81,.54,.01,.0],
 [1406,0.,.0,.0,.0,144.,.0,84.,.56,.0,.0],
 [1413,-4.06,.0,-1.61,-.63,135.,1.16,79.32,.703,-.51,.0],
 [1424,2.97,.0,-1.042,-3.612,121.,5.43,76.32,.791,-1.318,.076],
 [1435,19.883,.06,-5.73,-2.14,110.,4.93,61.36,.791,-2.317,.065],
 [1446,38.693,2.36,-10.331,-.24,103.4,2.25,41.637,.659,-3.613,.036],
 [1454,55.987,33.681,-19.653,-.96,93.14,1.37,38.078,.698,-4.292,.091],
 [1462,60.462,46.212,-29.558,-4.614,89.443,4.574,56.117,.699,-1.847,.142],
 [1470,69.55,55.2,-42.2,-8.1,144.8,3.95,116.4,0.705,0.867,0.148],
 [1474,73.95,55.8,-44.95,-6.9,163.5,1.45,133.8,0.8,2,0.16]
],(6,7))
# Cut on the brass eye. The second angle discovers the sag below the bow.
BENEATH=railway([
 [1475,75.15,57.15,-26.55,-120.65,11.2,-191.15,131.65,0.9,1,1],
 [1487,74.5,44.65,-30.55,-102.15,-19.1,-170.55,113.7,1.8,1,1],
 [1498,76.9,43.2,-42.8,-83.5,-21.55,-151.65,98.05,2,1,1],
 [1508,73.35,44.9,-55.1,-65.15,-14.8,-144.05,86.1,1.8,2.913,1],
 [1516,72.4,55.4,-56.8,-39.6,25.9,-90.15,65.8,1.1,1.714,1],
 [1525,72.9,60.75,-63.35,-23.05,89.05,-66.15,61.2,0.85,-1.913,1],
 [1537,62.9,59.45,-66.75,-19.3,63.65,-51.7,46.55,0.6,-1.881,1],
 [1556,56.65,56.15,-72.5,-15.8,17.3,-44.65,30.15,0.455,-2.384,1],
 [1559,55.75,54.9,-73.6,-16.25,13.35,-43.7,28.55,0.4,-2.421,1]
],(6,7))
def rail(t):
    r=(DESK if t<1474.5 else BENEATH)(t);c=r[:3];eye=c+r[3:6]
    width,ap,bank,k=r[6:]
    horizon=unit(k*Y-(1.-k)*Z)
    return eye,c,width,ap,bank*D,horizon
def exposure(t,options):
    t,tap=time_at(t,options,1406)
    eye0,target,w,ap,bank,h=rail(t)
    eye,vp=lens(eye0-REFERENCE,target-REFERENCE,w,ap,tap,S,bank,.00113,100.,h)
    obj,cloth,marks,fig=unfold(t,options.get('smooth',False))
    v,f=obj
    q,c=cloth
    v=v.copy();q=q.copy()
    v[:,:3]=(v[:,:3]*SCALE+HOME-REFERENCE)/S
    q[:,:3]=(q[:,:3]*SCALE+HOME-REFERENCE)/S
    pose=np.r_[t,HOME,np.eye(3).ravel(),eye0,target,w,ap,bank,h,fig,marks.ravel()]
    return v,f,q,c,pose,eye,vp,KEY,t
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    e=pose[25:30];m=pose[30:].reshape(-1,3)
    xy=project_all((m*SCALE+HOME-REFERENCE)/S,vp)
    return dict(global_t=float(pose[0]),mount=pose[1:25].tolist(),bay=e.tolist(),knots=m.tolist(),positions=xy.tolist())

