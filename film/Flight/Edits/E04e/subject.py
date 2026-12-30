"""The line is earthbound, the wheels move together. The lens ducks under
the port shoe but stays this side of the running face."""
from tow import *
from quarry import *
def ground():
    a=np.r_[np.linspace(.0,1.687,49),np.linspace(1.74,5.917,40),np.linspace(6.036,33.,65),np.linspace(33.61,91.,77),np.linspace(92.,161.,47),477.]
    x=np.r_[-a[:0:-1],a]
    z=np.r_[np.linspace(-441.,-81.,33),np.linspace(-79.,-19.,79),np.linspace(-18.68,-6.79,60),np.linspace(-6.706,3.654,266),np.linspace(3.81,20.,41),np.linspace(20.61,135.,92),431.]
    g=scaleAll(stack([dome(),patch(*np.meshgrid(x,z)),rock(5278,1),rock(1743,0),track(),camp(),sprays(),peg()]),SIZE,ORIGIN)
    grit,points=crumble(3120.)
    return stack([g,grit])
# The eye pulls through. The travelling lens lets the eye drop away, then
# swings onto the wheels. The supports and their shadows set the tempo.
STARTMARK=railway([
    [3148,-1.237,0.593,1.045,-0.921,0.454,1.181,0.352,0.0057,0.228],
    [3152,-1.249,0.601,1.049,-0.919,0.456,1.181,0.384,0.0059,0.164],
    [3157,-1.293,0.615,1.061,-0.918,0.396,1.208,0.518,0.0073,-0.246],
    [3162,-1.441,0.606,1.117,-0.911,0.191,1.215,0.833,0.0078,-1.281],
    [3169,-1.684,0.483,1.198,-0.851,0.229,1.172,1.086,0.0113,-2.31],
    [3183,-1.999,0.292,1.206,-0.817,0.24,0.814,1.085,0.0118,-2.71],
    [3201,-1.912,0.175,1.114,-0.614,0.186,0.504,1.275,0.0164,-1.07],
    [3224,-1.684,0.133,0.681,-0.083,0.219,0.261,1.553,0.0141,0.101],
    [3253,-1.338,0.118,0.242,-0.071,0.217,0.018,1.306,0.0126,0.17],
    [3283,-1.107,0.112,-0.156,-0.074,0.221,-0.237,1.191,0.0098,-0.064],
    [3302,-1.034,0.109,-0.229,-0.072,0.222,-0.329,1.158,0.0096,-0.07]
],(6,7))
@lru_cache(1)
def translating_platform():
    # The datum x and y remain fixed throughout the run. Keep the z
    # ordinate in working precision until its one trip into the final buffer.
    body=[support_set(False),cradle(),wheels()[0]]
    return [(m,group([(m,None,pt(CART*Y))]),m[0][:,2].copy()) for m in body]
def roll_buffer(items,loose):
    n=sum(len(g[0]) for g,r,c in items)+sum(len(v) for v,f in loose)
    l=sum(len(g[3]) for g,r,c in items)+sum(len(f) for v,f in loose)
    v=np.empty((n,9),'f4');f=np.empty((l,3),'i4')
    keep=translating_platform()
    i=j=0
    for g,r,c in items:
        a,b,uv,idx=g
        dst=v[i:i+len(a)]
        for m,(buff,tri),z in keep:
            if m is g:
                dst[:]=buff
                dst[:,2]=z+c[2]
                break
        else:
            if r is None:
                dst[:,:3]=a+c
                dst[:,3:6]=b
            else:
                dst[:,:3]=a@r.T+c
                dst[:,3:6]=b@r.T
            dst[:,6:]=uv
        np.add(idx,i,out=f[j:j+len(idx)])
        i+=len(a);j+=len(idx)
    for a,b in loose:
        v[i:i+len(a)]=a
        np.add(b,i,out=f[j:j+len(b)])
        i+=len(a);j+=len(b)
    return v,f
def exposure(t,options):
    t,tap=time_at(t,options,3149)
    blocked=options.get('fast',False)
    held=3148.4 if blocked else t
    when=on_rail(held)
    s,speed=when
    x=-s*Z
    o=Y*CART+x
    parts,path,amp=rig(held,np.eye(3),o,boxes(held))
    truck=truckset(held)
    line,marks,eyelet,wirelength=cable(held,blocked)
    (air,tri),flag=pennant(t,False)
    a=STARTMARK(t)
    pin=a[:3]+x
    at=a[3:6]+x
    eye,vp=lens(pin-ORIGIN,at-ORIGIN,a[6],a[7],tap,SIZE,a[8]*D,.00023,104.,Y)
    v,f=roll_buffer(parts+truck,[flag,line])
    pose=np.r_[t,o,a,shafts(held),s,speed,-s/RUNNER,pull(held),wirelength,eyelet,marks.ravel()]
    return v,f,air,tri,pose,eye,vp,SUN,t
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    body=pose[1:4]
    hang=body+PULL
    nozzle=hang+X*(.0571*pose[19]-.0317)
    pins0=np.stack([body+Y*AXLE+i*Z*.394 for i in (-1.,1.)])
    s,v0,omega=pose[16:19]
    floor=(pins0-Y*RUNNER)[:,1]
    up=np.vstack([hang,nozzle,pose[21:24],pose[24:].reshape(-1,3),pins0,body+EYE,STAKE,[-.319,.033,.316-1.508*2]])
    return dict(global_t=float(pose[0]),truck=body.tolist(),lens_mount=pose[4:13].tolist(),rotation=pose[13:16].tolist(),
        distance=float(s),speed=float(v0),wheel_rad=float(omega),wheel_height=floor.tolist(),release=float(pose[19]),cable_m=float(pose[20]),
        sample_points=up.tolist(),landmarks=project_all(pt(up),vp).tolist(),scene_origin=ORIGIN.tolist())
