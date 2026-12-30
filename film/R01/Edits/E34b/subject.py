"""Port skid • the passing load and the quiet afterwards."""
from scar import *
LOOK=railway([
    [2469.95,-0.022,-0.103,-0.022,-1.143,0.491,0.29,0.659352,0.012675,2.06],
    [2471,-0.021,-0.054,-0.014,-1.151,0.471,0.29,0.664317,0.012324,1.18],
    [2472,-0.017,0.009,-0.01,-1.137,0.466,0.29,0.671268,0.013455,-0.14],
    [2473.7,-0.021,0.02277,-0.01506,-1.16553,0.46101,0.30617,0.699469,0.014625,-0.86],
    [2477,-0.0462,0.021,-0.0528,-1.2786,0.4486,0.40392,0.795441,0.014859,-0.67],
    [2483,-0.1286,0.0448,-0.1688,-1.608,0.4892,0.5024,1.20564,0.016575,-0.316],
    [2490,-0.159,0.052,-0.224,-1.707,0.584,0.49,1.282342,0.015015,0.156],
    [2498,-0.153,0.045,-0.216,-1.703,0.567,0.49,1.26132,0.015093,0],
    [2508,-0.152,0.044,-0.212,-1.699,0.565,0.49,1.254922,0.015054,0],
    [2543,-0.152,0.044,-0.212,-1.699,0.565,0.49,1.254922,0.015054,0]
],(6,7))
def view_at(t,o,m):
    p=LOOK(t)
    a=ANCHOR+p[:3]
    at=o+m@a
    pin=at+m@p[3:6]
    return pin,at,p[6],p[7],p[8]*D,Y,np.r_[a+p[3:6],a,p[6:]]
def exposure(t,options):
    t,tap=time_at(t,options,2471)
    loss=options.get('smooth',False)
    (v,f),o,m,wire,cart,clock,shard,rotation=carry(t,not options.get('whole',False),options.get('rest',False))
    u,r,w,ap,b,up,base=view_at(t,o,m)
    eye,vp=lens(u-ORIGIN,r-ORIGIN,w,ap,tap,SIZE,b,.00047,104.,up)
    (air,tri),flag=pennant(t,False)
    # Exclude the wagon from lowest-aircraft measurement.
    cnt=len(fieldkit()[5][0])
    lowest=int(np.argmin(v[:-cnt,1]))
    low=v[lowest,:3].astype('f8')*SIZE+ORIGIN
    broken=not options.get('whole',False)
    detail=loose(t,o,m,shard,rotation,broken)
    pieces=[(v,f),flag,furrow(t if broken else 2470.,o,m,shard,rotation),detail]
    if not options.get('calm',False):pieces.append(sand(t))
    v,f=stack(pieces)
    pose=np.r_[t,o,m.ravel(),base,clock,cart,shard,rotation.ravel(),low,wire.ravel()]
    return v,f,air,tri,pose,eye,vp,SUN,(-t if loss else (t if broken else 2471.))
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    when=pose[0];o=pose[1:4];m=pose[4:13].reshape(3,3)
    optics=pose[13:22]
    values=pose[22:38];cart=pose[38:41]
    shaft=pose[41:53];lowest=pose[53:56]
    wire=pose[56:].reshape(-1,3)
    if abs(np.linalg.det(m)-1.)>1.e-9:raise ValueError("basis")
    loc=(lowest-o)@m
    s=POST+Y*.621
    check=np.vstack([s,POST,BOW@m.T+o,cart,lowest,wire[0],wire[12],wire[-1],shaft[:3],o+PROPS[0]@m.T,o+PROPS[1]@m.T])
    data=dict(global_t=float(when),hull=pose[1:13].tolist(),lens_mount=optics.tolist(),drive=values.tolist(),
        truck=cart.tolist(),breakaway=shaft.tolist(),lowest_point=lowest.tolist(),lowest_local=loc.tolist(),
        tie=wire[12].tolist(),landmarks=project_all(pt(check),vp).tolist())
    if when<2199.:
        a,b=np.meshgrid(np.linspace(-1.72,1.72,7)+optics[5],[.0,.03797,-.03797])
        q=np.stack([b,np.full_like(b,RAIL),a],2).reshape(-1,3)
        data.update(rail_face=project_all(pt(q),vp).tolist(),rail_metres=q.tolist())
    cut=shaft[:3];rotate=shaft[3:].reshape(3,3)
    body=np.stack([EYE,ANCHOR,TANG,FRONTCLIP,STAY])@m.T+o
    toe=np.stack([ANCHOR,FRONTCLIP])@rotate.T+cut
    scene=np.vstack([body,toe])
    data.update(scene_origin=ORIGIN.tolist(),shoe_world=scene.tolist(),shoe_px=project_all(pt(scene),vp).tolist())
    return data
