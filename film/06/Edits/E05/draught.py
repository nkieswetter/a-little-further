"""Lightly planished sheet, machine wire and working balance.
The section is parameterised once and is also the tracing master."""
from balance import *
SPAN=99.14; CHORD=44.33
def rise(s,style):
    # The crown of the deeper section sits forward of centre.
    return (4.*s*(1.-s)*(1.+(.5-s)*(.217+.68*style))-.999)*(1.032+2.52*style)
def face(u,style):
    return rise(u,style)-.148
def curve(u,style,z=SPAN*.5):
    x,y,z=np.broadcast_arrays(CHORD*(u-.5),face(u,style),z)
    return np.stack([x,y,z],-1)+PLATE
def skin(style):
    bits=[]
    r=np.linspace(.0,pi,79)
    q=.5-.5*np.cos(r)
    z=np.linspace(-SPAN*.5,SPAN*.5,11)
    u,k=np.meshgrid(q,z,indexing='ij')
    p=curve(u,style,k)
    normal=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    uv=np.stack([u*CHORD,k],axis=2)
    p=p+normal*(.057*np.sin(k*.297)*np.sin(pi*u)+.023*np.sin(k*1.74+.847)*(u-.35))[:,:,None]
    a=p+normal*.254;b=p-normal*.244
    bits.extend([grid(a,6,uv,normal),grid(b,6,uv,-normal)])
    for side in [0,-1]:
        border=np.stack([a[:,side],p[:,side]+Z*(.161*np.sign(z[side])),b[:,side]],1)
        bits.append(grid(border,1,border[:,:,[0,1]]))
        c=a[side].mean(0)
        bits.append(grid(np.stack([a[side],b[side]],1),6))
        bits.append(strand(p[side],.312 if side==0 else .26,1,10,Y))
    for i in [0,1]:
        f=Z*(30.08 if i else -25.91)
        c=PLATE+f-Z*PLATE[2]+Y*.105
        bits.append(screw(c,1.487,Y,1,.842+.148*i))
        bits.append(ring(c+.096*Y,Y,1.74,.144,5,19))
        # A tiny crescent of solder under each seat.
        bits.append(lathe(c-Y*.882,Y,[[-.58,2.028],[-.11,2.901],[.225,3.117],[.37,2.684]],5,15))
    # Raised nick on the lip, and a short throw of visible burr.
    edge=curve(np.array([.382,.393,.404,.428,.435]),style)
    edge[:,1]+=[.16,.193,.27,.293,.317]
    edge[:,2]+=[.064,.113,.14,.127,.104]
    bits.append(strand(edge,[.013,.032,.057,.063,.023],1,7,Z))
    return stack(bits)
@lru_cache(2)
def engine(which):
    roller=support()
    roller.append(pin([-128.23,-121.32,-6.61],[-128.23,54.543,-6.61],1.343,3,16))
    for z in [34.54,46.342]:
        roller.append(pin([-128.23,z-.669,-6.61],[-128.23,z+.792,-6.61],1.944,2,14,.114))
    roller.append(screw([-128.23,54.36,-6.61],1.79,Y,2))
    p=stack(roller)
    top=stack([lever(True),skin(which)])
    return tuple(fixed(q,S) for q in [p,top,lever(False),thimbles()])
def swing(t,quiet=False):
    x=t-1861.
    # Small first load and recoil. The second starts from that reading.
    # This is authored motion, with the angles shared by both levels.
    if quiet:return -3.23
    one=-3.23+1.209*ease(1862.,1895.,t)+1.434*ease(1901.,1923.,t)+3.767*ease(1951.,1973.,t)
    one+=.204*sin(x*.431+.31)*exp(-.035*abs(x))
    one+=-.147*exp(-((t-1977.5)/2.96)**2)
    two=5.311*ease(2039.,2057.,t)
    two+=.421*sin(.317*(t-2056.3))*ease(2043.,2057.,t)*(1.-ease(2056.,2087.,t))
    return one+two+.012*sin(x*.41)
def load(t):
    h=t-1861.
    s=.314*sin(.376*h+.117)*exp(-.053*abs(h))
    s+=.129*sin(.776*h+.373)*exp(-.084*abs(h))
    s+=.081*sin(.62*h)*ease(1882.,1896.,t)*(1.-ease(1936.,1955.,t))
    s+=.078*sin(.741*h)*ease(2020.,2031.,t)*(1.-ease(2042.,2055.,t))
    return s
N=30
def copper(t,quiet=False):
    u=np.linspace(0.,1.,N+1)
    age=t-1861.
    a=0. if quiet else load(t)
    y=np.sin(pi*u)
    q=B-A
    path=u[:,None]*q+PERP*(y*a)[:,None]+Z*(a*y*.464*np.sin(3.9*u+age*.149))[:,None]
    # Local drawn-wire profile, a tiny flat on one cheek and irregular
    # longitudinal striation. Diameter and all scratches follow the stock.
    radius=.434+.00181*np.sin(63.2*u)+.00064*np.cos(27.06*u)
    pole=strand(path,radius,13,59,Z)
    return pole,path
def tuft(t,quiet=False):
    # Fine winding hairs attached to the silk at the clamping collar.
    u=np.linspace(.0,1.,10);age=t-1861.
    angles=np.arange(8)*2.418
    root=3.61*AXIS+np.sin(angles[:,None])*.688*Z+np.cos(angles[:,None])*.688*PERP
    d=.131 if quiet else .429+.162*cos(.319*age)
    lift=d*np.sin(angles[:,None]+age*.292+u*6.594)
    v=1.87+1.28*np.cos(angles*2.58)
    ends=root[:,None]+v[:,None,None]*u[None,:,None]*(X*.718-AXIS*.461)
    ends+=(lift*u*u)[:,:,None]*PERP
    w=unit(np.cross(np.gradient(ends,axis=1),Z))
    thick=.034*(1.05-u)[None,:,None]
    spine=np.stack([ends-w*thick,ends+w*thick],2)/S
    uv=np.stack(np.broadcast_arrays(angles[:,None,None],u[None,:,None]),-1)
    return batch(spine,np.broadcast_to(Z,spine.shape),uv,15)
def current(t,quiet):
    u=np.linspace(.0,1.,20)
    parts=[]
    for index,height in enumerate([34.54,46.342]):
        root=np.array([-126.84,height,-6.61])
        v=(.23 if quiet else .61+.19*ease(1899.,1920.,t)+.149*ease(1952.,1974.,t))
        arc=-1.318*(1.-v)+.18*u
        a=arc+.197*v*np.sin(6.9*u-.393*t+1.77*index)+.089*np.cos(u*13.42-t*.487)
        phase=6.71*u-.301*t+.737*index
        line=unit(np.stack([np.cos(a),np.sin(a),.26*np.sin(phase)],1))
        path=root+(np.cumsum(line,0)-line[0])*(1.77+.11*index)
        perp=unit(np.cross(Z,line))
        w=np.cos(phase)[:,None]*.437*perp+.243*Z
        w=w*(1.-u*.91)[:,None]
        cloth=np.stack([path-w,path+w],1)
        uv=np.stack(np.broadcast_arrays(u[:,None]*19.,[-1.,1.]),2)
        parts.extend((grid(cloth,10,uv),strand(path,.121*(1.-.881*u),10,4,Z)))
    return fixed(stack(parts),S)
def build(t,variant,quiet=False):
    dial,arm1,arm2,heads=engine(variant)
    a=swing(t,quiet);m=roll(D*a)
    p=A+m[:,0]*R+Z*FRONT
    v,path=copper(t,quiet)
    k=group([(dial,None,O),(arm1,m,A/S),(arm2,m,B/S),(heads,None,p/S),(fixed(v,S),None,p/S),(current(t,quiet),None,O)])
    q=tuft(t,quiet)
    q[0][:,:3]+=p/S
    witness=B+Z*53.373+roll(3.2*D)@(-Y*NEEDLE)
    needle=B+Z*53.373-m[:,1]*NEEDLE
    marks=np.vstack([p,p+B-A,needle,witness,A,B,A-X@ m.T*50.4,B-X@ m.T*50.4])
    section=curve(np.array([0.,.17,.3,.43,.59,.87,1.]),variant)@m.T+A
    return k,q,marks,section,path+p,m

