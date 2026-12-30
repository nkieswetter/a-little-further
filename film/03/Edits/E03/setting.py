"""Objects outside the focal wedge. Every edge is in the set."""
import numpy as np
from math import sin,cos,pi
from studio import pack
from forms import block
from carving import turn,carry,cable,grid_surface,unit,TAU
def distance():
    bits=[]
    def yaw(a):return np.array([[cos(a),0.,sin(a)],[0.,1.,0.],[-sin(a),0.,cos(a)]])
    upright=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
    # A pair of horizontal workbench battens and an out-of-focus brass ferrule.
    for x,z,w,d,a in ((88.,-168,127,37,-.236),(-121.,-201,114,91,.083)):
        bits.append(carry(block([0,0,0],[w,11.5,d],10,1.2),[x,5.34,z],basis=yaw(a)))
        bits.append(carry(block([0,0,0],[w+.65,3.3,d+3],10,.86),[x-.36,12.55,z],basis=yaw(a)))
        bits.append(carry(block([0,0,0],[w-1.3,.63,d-.09],14,.23),[x,11.14,z],basis=yaw(a)))
    for x,z,s in [(-11.,-155.,.86),(-59.,-189.,1.47)]:
        shape=[[-.52,11.9],[.6,12.2],[2.4,11.94],[3.1,11.08],[3.97,10.42],[10.27,10.37],[10.75,10.98],[11.64,11.63],[12.47,11.56],[13.12,11.02],[13.56,10.31],[13.4,6.48],[13.,5.02],[12.8,3.1]]
        bits.append(carry(turn(np.array(shape)*s,10,74),[x,0,z],basis=upright))
        bits.append(carry(turn(np.array([[10.46,10.72],[10.83,10.91],[11.12,10.98],[11.31,10.82]])*s,11),[x,0,z],basis=upright))
    # A half-seen polished handle on the batten. Dark workbench, broad edge light.
    handle=turn([[-51.,2.34],[-49.7,2.61],[-13.12,2.79],[-6.6,3.03],[-1.,3.26],[.0,3.66],[1.6,3.67],[7.2,3.49],[9.4,3.67],[11.,3.46],[12.41,2.71],[14.,1.74]],10,48,.022)
    bits.append(carry(handle,[71.,17.96,-166.],basis=yaw(-1.35)))
    for x,y,z,w in [(-111,19,-235,8.),(32,18,-219,7.),(102,37,-246,31.),(141,25,-206,17.)]:
        bits.append(block([x,y,z],[w,y*2,21.],14,2.33))
    return bits

def pulp():
    """Individual spindles lifting out of the rag. Mostly invisible outside the near field."""
    rng=np.random.default_rng(75213)
    parts=[]
    for x0,x1,z0,z1,n in [(-102.,-45.,-2.,21.,2071),(-25.,104.,-27.,32.,4051)]:
        x=rng.uniform(x0,x1,(n,1));z=rng.uniform(z0,z1,(n,1))
        a=rng.uniform(0.,TAU,(n,1));u=np.array([0.,.27,.55,.8,1.])[None]
        l=rng.gamma(1.8,.184,(n,1)).clip(.14,1.33)
        arc=np.sin(pi*u)
        curl=l*arc*rng.normal(0.,.105,(n,1))
        h=rng.uniform(.012,.065,(n,1))*np.clip(l/.53,.36,1.1)
        h*=np.clip((abs(z)-.3)*2+np.clip(65-x,0,1),0,1)
        p=np.stack((x+l*u*np.cos(a)-np.sin(a)*curl,-.007+arc*h,z+l*u*np.sin(a)+np.cos(a)*curl),-1)
        tangent=unit(np.gradient(p,axis=1));right=unit(np.cross(tangent,[0,1.,0]))
        radius=(.003+.009*rng.random((n,1)))*(.14+.86*arc)
        w=right*radius[...,None]
        points=np.stack((p-w,p+w),axis=2)
        normal=unit(np.cross(right,tangent))
        normals=unit(normal[:,:,None,:]+np.array([-1,1])[None,None,:,None]*right[:,:,None]*.73)
        v=np.column_stack([points.reshape(-1,3),normals.reshape(-1,3),points.reshape(-1,3)[:,[0,2]],np.full(n*10,12.)])
        f=(np.arange(n)[:,None,None]*10+np.arange(4)[None,:,None]*2+np.array([0,1,2,2,1,3])).reshape(-1,3)
        parts.append((v,f))
    return parts
