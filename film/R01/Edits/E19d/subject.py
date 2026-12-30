"""Departure from the hill. The mounted camera owns independent optics.
Across the cut, scale the physical gate and pupil with the ribs."""
from airkit import *
from hill import S,REFERENCE,KEY,groundY
from sward import ground
from lift import glider,damask
from segel import flying
RAIL=railway([
 [1689,-5.601,-4.892,4.191,0.631,7.993,-1.31,11.884133999999998,0.017,1.96,1.703],
 [1708,-5.671,-4.683,3.857,1.489,7.44,-1.378,10.679210999999999,0.019,0.415,1.911],
 [1717,-4.991,-4.379,3.472,1.996,7.016,-1.813,9.758535,0.019,-1.13,2.024],
 [1727,-4.692,-3.276,2.141,0.471,4.567,-3.338,7.168,0.016,-2.629,1.777],
 [1738,-4.133,-1.499,1.023,-0.318,2.994,-4.474,5.234,0.016,-3.53,1.332],
 [1749,-3.794,-0.839,0.277,-0.732,1.096,-5.189,3.148,0.013,-1.14,1.047],
 [1758,-3.621,-0.651,0.141,-0.329,0.139,-6.355,2.553,0.014,1.127,1],
 [1767,-3.483,-0.655,0.153,-0.246,-0.031,-4.231,2.297,0.013,1.513,1]
],(6,7))
def camera(t,o,b):
    q=RAIL(t)
    c=q[:3];e=c+q[3:6]
    w,ap,angle,k=q[6:]
    up=unit(Y*k+Z*(k-1.))
    return o+b@e,o+b@c,w,ap,angle*D,b@up
@lru_cache(1)
def vessel():
    pair,veil,marks,bay=flying()
    shell,face=flat(pair,S)
    # The flight and the whole ear have fixed indexing. Keep them in the
    # renderer's submission order, turn all normals and positions together.
    wing=np.ascontiguousarray(shell[:,:6].reshape((-1,3)),dtype='f8')
    (fixed,other),_,_,_=awake(1768.)
    form=np.empty((len(shell)+len(fixed),9),dtype='f4')
    form[:len(shell)]=shell
    form[len(shell):]=fixed
    return (wing,form,np.vstack([face,other+len(shell)])),flat(veil,S),marks,bay
def combine(hull,B,centre,bundle):
    wing,form,index=hull
    stem,other=bundle
    n=len(wing)//2
    if n+len(stem)!=len(form):raise ValueError('changed stem layout')
    lifted=(wing@B.T).reshape(n,6)
    lifted[:,:3]+=centre
    out=form.copy()
    out[:n,:6]=lifted
    out[n:]=stem
    return out,index
from setaria import ROOT,awake,shaft
# Real distances from the rooted stalk in metres. Use the rail above
# until the culm comes into focus. Meet the bending joint gently thereafter.
PORTRAIT=railway([
 [1754,-.703,1.265,-2.859,.04,.963,-.15,1.793,.011,-.419,.0],
 [1762,-.364,1.013,-2.237,.04,.98,-.151,1.674,.0081,.892,.0],
 [1769,-.264,.931,-1.779,.072,.98,-.146,1.439,.0071,1.92,.0],
 [1775,-.326,.852,-1.638,.094,.939,-.213,1.55,.0065,2.273,.21],
 [1781,-.823,.776,-1.407,.225,.799,-.342,1.36,.0061,1.892,.36],
 [1786,-1.29,.736,-.859,.374,.612,-.455,1.291,.0057,.471,.39],
 [1793,-1.267,.743,-.377,.147,.826,-.347,1.227,.0051,-1.781,.49],
 [1801,-.986,.861,-.091,.0,.919,-.121,.962,.0041,-2.957,.55],
 [1810,-.848,.943,.121,.006,.913,-.02,.768,.00382,-3.31,.673],
 [1821,-.614,.956,.172,.046,.923,-.174,.582,.00297,-3.865,.803],
 [1831,-.462,.957,.157,.051,.899,-.136,.387,.00214,-3.446,.914],
 [1840,-.343,.934,.134,.052,.855,-.106,.261,.00146,-2.623,.96],
 [1849,-.227,.883,.079,.037,.765,-.079,.153,.000968,-1.347,.936],
 [1855,-.158,.817,.027,.021,.699,-.074,.099,.000682,-.782,.832],
 [1860,-.117,.748,-.013,.014,.644,-.07,.0711,.000517,-.541,.65],
 [1863,-.107,.729,-.023,.014,.633,-.069,.0664,.000487,-.532,.611]
],(6,7))
DOWN=railway([[1759,41.],[1772,42.],[1786,39.594],[1807,41.94],[1822,41.712],[1834,41.724],[1844,38.26],[1856,31.449],[1860,30.41],[1864,30.303]])
def portrait(t,origin,b,points):
    c,target,width,ap,bank,up=camera(min(1767.,t),origin,b)
    if t<1756.:return c,target,width,ap,bank,up
    q=PORTRAIT(t)
    eye=q[:3]+ROOT
    centre=q[3:6]+ROOT
    mark=DOWN(t)[0]
    i=min(int(mark),41)
    hold=points[i]+(points[i+1]-points[i])*(mark-i)
    centre=centre+(hold-centre)*q[-1]
    q[6]*=1.-.073*ease(1758.,1765.,t)*(1.-ease(1767.,1775.,t))
    centre[0]-=.126*ease(1759.,1765.,t)*(1.-ease(1766.,1774.,t))
    centre[1]-=.111*ease(1773.,1781.,t)*(1.-ease(1786.,1798.,t))
    # Let the focus fall onto the sunward crease of the same living stem.
    shift=ease(1833.,1857.,t)
    eye[1]+=(hold[1]+.0119-eye[1])*shift
    eye[2]-=.036*ease(1833.,1861.,t)
    axis=unit(np.cross(Y,eye-hold))
    lead=.036-.0038*(t-1860.)
    centre+=(hold+q[6]*lead*axis-centre)*shift
    r=ease(1756.,1768.,t)
    c=c+(eye-c)*r;target=target+(centre-target)*r
    width=exp(log(width)+(log(q[6])-log(width))*r)
    ap=ap+(q[7]*(1.+.71*ease(1771.,1802.,t)+3.64*ease(1824.,1859.,t))-ap)*r
    bank=bank+(q[8]*D-bank)*r
    return c,target,width,ap,bank,unit((1.-r)*up+r*Y)
def exposure(t,options):
    t,tap=time_at(t,options,1709)
    o,b=glider(t)
    origin=(o-REFERENCE)/S
    culm,beard,points,force=awake(t,options.get('smooth',False))
    c,target,w,ap,bank,h=portrait(t,o,b,shaft(t)[0] if options.get('smooth') else points)
    eye,vp=lens(c-REFERENCE,target-REFERENCE,w,ap,tap,S,bank,.000431,99.,h)
    pair,veil,marks,bay=vessel()
    cloth=posed(veil,b,origin)
    for vs,fs in (culm,beard):
        vs[:,:3]=(vs[:,:3]-REFERENCE)/S
    v,f=combine(pair,b,origin,culm);q,d=stack([cloth,beard])
    pos=marks@b.T+o
    pose=np.r_[t,o,b.ravel(),c,target,w,ap,bank,h,bay,pos.ravel(),force,points.ravel()]
    return v,f,q,d,pose,eye,vp,KEY,t
def annotate(t,j,case,pose,eye,vp,light,window_x,v,f,cloth,cf,view):
    first=pose[0]
    p=pose[1:4];b=pose[4:13].reshape(3,3)
    marks=pose[30:75].reshape(-1,3)
    stalk=pose[76:].reshape(-1,3)
    shaft=stalk[:43]
    delta=np.linalg.norm(np.diff(shaft,axis=0),axis=1)
    if np.max(abs(delta-.917/42.))>1.e-7:raise ValueError("stretched culm")
    q=np.vstack([marks[[0,2,3,4,13]],p,p+b@np.array([3.376,-.327,.636])])
    cs=project_all((q-REFERENCE)/S,vp)
    k=dict(global_t=float(first),centre=np.r_[REFERENCE,S].tolist(),mount=pose[1:25].tolist(),bay=pose[25:30].tolist(),positions=cs.tolist(),clearance=(q[:,1]-groundY(q[:,0],q[:,2])).tolist(),bend=float(pose[75]),clump=stalk[[0,13,24,31,42,44,45,46,47]].tolist(),corn=project_all((stalk[[0,13,24,31,42,44,45,46,47]]-REFERENCE)/S,vp).tolist(),length=float(delta.sum()))
    if first>1849.:
        u=np.arange(25,36)
        radius=(.00241-.00082*(u/42.))*(.969+.031*np.cos(37.*u/42.))
        d=unit(np.gradient(shaft,axis=0)[u])
        look=unit(eye*S+REFERENCE-shaft[u])
        edge=unit(np.cross(d,look))*radius[:,None]
        p=np.vstack([shaft[u]-edge,shaft[u],shaft[u]+edge])
        k.update(wire_guide=project_all((p-REFERENCE)/S,vp).reshape(3,11,2).tolist(),trunk=shaft[u].tolist())
    return k
