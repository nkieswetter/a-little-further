"""03 / The Turn · lathe, bearing, and the little pull cord. All stations in mm."""
from rocker import np,pi,sin,cos,sqrt,atan2,hypot,X,Y,Z,O,unit,ease,lru_cache,space_y
from carving import join,grid_surface,cap,carry,cable,turn,station,TAU
from wright import spruce,pole,bearing,sleeve
UP=np.stack([X,-Z,Y],1)
AT=np.array([.15,0.,25.60])
LIP=7.92
EDGE=14.21
DRUM=4.343
PITCH=.689
WRAP=DRUM+.285
THREAD=.288
def ray(phi):
    return X*cos(phi)+Z*sin(phi)
def tangent(phi):
    return Z*cos(phi)-X*sin(phi)
def base(phi,alt=0.):
    return np.stack([ray(phi),Y,tangent(phi)],1)
def ramp(t,a,b):
    # Integral of a quintic ease. No sign change and no reset on a restart.
    if t<=a:return 0.
    if t>=b:return t-.5*(a+b)
    q=(t-a)/(b-a)
    return (b-a)*q**4*(2.5-3.*q+q*q)
def angle(t):
    return .073*ramp(t,556.,603.)+.022*ramp(t,602.,628.)
def rate(t):
    return .073*ease(556.,603.,t)+.022*ease(602.,628.,t)
def rim(profile,slot=0,n=96,grain=0.,centre=O,hand=0.):
    """Bored turning. Draw the outside upwards, across the crown and down the bore."""
    r=np.array(profile,dtype=float)
    if any(r[-1]!=r[0]):r=np.vstack([r,r[0]])
    y,r0=r.T[:,:,None]
    a=np.linspace(0.,TAU,n+1)[None]
    # Slightly out of round in the handwork, always on axis at running surfaces.
    r=r0*(1.+hand*(.41*np.cos(3.*a-.83)+.29*np.sin(8.*a+1.1)+.14*np.sin(21.*a)))
    x=r*np.cos(a); z=r*np.sin(a);h=y+0.*r
    p=np.stack([x,h,z],2)
    normal=unit(np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1)))
    normal[:,0]=normal[:,-1]=unit(normal[:,0]+normal[:,-1])
    normal[0]=normal[-1]=unit(normal[0]+normal[-1])
    tex=np.stack([x+(5000.+grain if slot==0 else 0.),z],2)
    return grid_surface(p+centre,slot,tex,normal)
def ringstock(y0,y1,r0,r1,bead,slot=0,n=96,grain=0.,centre=O,hand=0.):
    b=bead
    return rim([(y0+b,r1),(y1-b,r1),(y1-b*.43,r1-.12*b),(y1-.12*b,r1-.43*b),
        (y1,r1-b),(y1,r0+b),(y1-.26*b,r0+.29*b),(y1-b,r0),(y0+b,r0),
        (y0+.26*b,r0+.29*b),(y0,r0+b),(y0,r1-b),(y0+.12*b,r1-.43*b),(y0+.43*b,r1-.12*b)],slot,n,grain,centre,hand)
def stud(p,ax=Y,r=.36,s=3,n=18):
    q=np.asarray(p)
    w=unit(ax)
    a=unit(np.cross(w,X if abs(w[0])<.89 else Y))
    b=np.cross(w,a)
    return carry(turn(r*np.array([[-.61,.752],[-.13,.946],[.061,1.],[.213,.81],[.313,.46],[.326,.16]]),s,n,.013),q,basis=np.stack((a,b,w),1))
def nail(p,r=.371,slot=3,phi=0.):
    # Upset shank, shadowed counterbore and a small resisting punch.
    p=np.asarray(p)
    return join([stud(p,Y,1.32*r,13),stud(p+.049*Y,Y,r,slot),
                stud(p+.393*r*Y+.21*r*ray(phi),Y,.177*r,4,9)])
def inlay(r,du,y,slot=4,p=O,n=96):
    return ringstock(y-.021,y+.013,r-du,r+du,min(.008,du*.22),slot,n,centre=p)
@lru_cache(1)
def plinth():
    # A single flat annular sole actually seats the wheel on the paper.
    bits=[rim([(0.,17.73),(.045,17.903),(.168,18.01),(.249,18.01),(.337,17.935),
              (.482,17.935),(.544,17.977),(1.23,17.977),(1.399,17.91),(1.521,17.781),
              (1.576,17.49),(1.602,16.68),(1.569,16.311),(1.49,16.046),(1.36,15.906),
              (.27,15.906),(.095,16.09),(0.,16.33)],0,192,80.,hand=.0014),
          inlay(17.51,.053,1.581,4,n=192),inlay(16.48,.039,1.588,13,n=192),
          ringstock(.346,.485,17.87,17.948,.017,4,192),
          ringstock(.0,2.166,1.921,4.78,.292,0,96,80.),
          ringstock(.243,2.27,1.377,2.258,.092,4,72),
          ringstock(2.129,2.246,2.589,3.74,.024,3,96),
          ringstock(2.23,5.96,1.317,3.04,.215,0,96,80.),
          ringstock(5.04,6.294,1.322,3.864,.134,0,104,80.),
          ringstock(5.88,6.47,1.28,3.933,.069,4,120),
          ringstock(6.476,6.71,1.244,3.657,.058,3,120),
          ringstock(6.30,7.43,1.229,2.631,.052,11,96)]
    for i in range(12):
        phi=.17+i*TAU/12.
        d=ray(phi)
        x=np.linspace(4.59,16.23,9)
        w=np.array([.83,.653,.449,.39,.365,.39,.467,.498,.518])
        path=x[:,None]*d+(.92-.014*(x-4.59))[:,None]*Y
        bits.append(spruce(path,w,.434,30.*i+79.,fac=.617,axis=Y,sides=10))
        # Peg right through every mortise. An ochre wedge picks out one foot.
        bits.append(stud(16.92*d+1.601*Y,Y,.267 if i%3 else .352,4 if i%3 else 3,12))
        if i%3:continue
        foot=12.02*d+1.273*Y
        crown=3.32*d+5.61*Y
        trace=np.linspace(foot-.38*Y,crown,9)
        rr=np.array([.56,.661,.54,.426,.41,.438,.49,.572,.619])
        bits.append(spruce(trace,rr,rr*.895,49.+i*17.,fac=.7,axis=Y,sides=13))
        bits.append(bearing(foot,d,.757,1.23,4))
        bits.append(nail(foot+.712*Y,.277,3,phi))
        bits.append(stud(3.928*d+5.467*Y,d,.399,3))
    # An offset split key marks the base at the right-hand pinprick of the drawing.
    p=17.94*X+.917*Y
    bits.append(bearing(p,X,.385,.19,4))
    bits.append(stud(p+.102*X,X,.246,3))
    return join(bits)
def drive():
    bits=[]
    # Two cheeks, true running bore and the dark shoulder over the fixed shoe.
    bits.extend([carry(turn([[.94,1.176],[6.63,1.176],[6.946,1.739],[15.2,1.739]],11,64),O,basis=UP),
           ringstock(6.848,7.182,1.696,3.435,.071,3,128),
           ringstock(7.16,8.305,1.70,5.658,.16,0,160),
           inlay(5.124,.037,8.308,4,n=128),
           ringstock(8.081,13.61,1.71,DRUM,.108,0,144),
           ringstock(7.791,7.942,5.631,5.67,.012,4,168)])
    # Turned crown. The lip between the incisions is continuous wood.
    profile=[(12.661,6.96),(12.77,7.089),(12.956,7.226),(13.044,7.427),
       (13.171,7.683),(13.232,7.749),(13.285,7.75),(13.329,7.688),(13.373,7.665),
       (13.41,7.684),(13.444,7.79),(13.531,7.862),(13.702,7.908),
       (13.944,7.92),(14.21,7.92),(14.273,7.913),(14.331,7.887),(14.414,7.831),
       (14.521,7.716),(14.602,7.51),(14.63,7.29),(14.64,7.164),(14.625,7.121),
       (14.557,7.087),(14.53,7.043),(14.55,6.99),(14.625,6.946),(14.64,6.861),
       (14.648,6.639),(14.669,5.386),(14.696,4.917),(14.741,4.72),
       (14.807,4.626),(14.927,4.527),(15.069,4.426),(15.117,4.316),
       (15.138,3.951),(15.147,2.001),(15.04,1.68),(13.615,1.68),(13.597,4.354),
       (12.714,4.354),(12.661,4.58)]
    bits.append(rim(profile,0,264))
    bits.append(ringstock(13.314,13.382,7.642,7.698,.011,13,224))
    bits.append(inlay(7.047,.049,14.573,13,n=224))
    bits.append(inlay(5.17,.028,14.683,4,n=168))
    bits.extend([ringstock(15.113,15.447,1.547,3.944,.061,11,112),
                 ringstock(15.435,15.75,1.5,3.206,.107,3,112),
                 ringstock(15.719,16.255,1.427,2.49,.103,0,96),
                 ringstock(16.202,16.39,1.467,2.15,.044,4,84)])
    for k,a in enumerate([-.17,1.907,4.045]):
        v=ray(a)
        bits.append(nail(5.722*v+14.665*Y,.347,3,a))
        if k==0:
            # A split radial peg and a short chisel mark either side of it.
            bits.append(stud(7.903*v+13.912*Y,v,.208,4))
            bits.append(stud(7.942*v+13.923*Y,v,.127,3))
    # The last turn gets one unequal fastening. The maker tapped an old
    # brass pin into a black collar, then struck off-centre. It passes
    # the lens only once as the bevel catches the glancing light.
    v=ray(2.957)
    a=tangent(2.957)
    p=v*7.909+13.957*Y
    bits.extend([stud(p,v,.243,4,32),stud(p+.034*v,v,.191,11,36),
                 stud(p+.093*v-.046*a+.029*Y,v,.048,4,19)])
    return bits
# The end is hitched into the lower cheek. The freed end follows the tangent
# of the last wrap and has the pitch of the helical groove.
RUN=4.91*TAU
LEAD=PITCH/TAU
PER=hypot(WRAP,LEAD)
HITCH=8.651
LEAVE=.5*pi
def paid(t):
    return PER*angle(t)
def coordinates(s,t,flick):
    theta=angle(t)
    phi=LEAVE-RUN+theta+s/PER
    ph=np.minimum(LEAVE,phi)
    free=np.maximum(0.,s-PER*(RUN-theta))
    dr=WRAP*free/PER
    z=WRAP*np.sin(ph)
    y=HITCH+LEAD*s/PER
    # The last fraction of play is taken up before the bearing moves.
    b=np.minimum(dr/79.,1.)
    flex=(1.-ease(548.,559.,t))
    y-=flex*2.34*(np.sin(pi*b))**2
    return np.stack([WRAP*np.cos(ph)-dr,y,z],-1)
def cord(t):
    # Fixed material stations, with a tight pitch over the turn and a longer
    # lay where the cord leaves frame. Torsion advances with the paying line.
    s=np.r_[np.linspace(0.,PER*RUN+41,1241),np.linspace(PER*RUN+41.25,PER*RUN+137.,379)]
    d=coordinates(s,t,0.)
    forward=unit(np.gradient(d,axis=0))
    upright=unit(np.cross(forward,Y))
    side=unit(np.cross(upright,forward))
    phase=s*(TAU/2.19)+.092*np.sin(2.297*s)
    bits=[]
    for j in range(3):
        a=phase+j*TAU/3.
        v=side*np.cos(a)[:,None]+upright*np.sin(a)[:,None]
        bits.append(cable(d+.151*v,.159+.006*np.cos(.39*s+j),6 if j!=2 else 8,6,j*.117,registered=s,axis=Y))
    for i,(along,n) in enumerate([(3.51,5),(5.14,2),(5.88,1),(26.1,4)]):
        a=np.linspace(0,n*TAU,19*n+1)+.47*i
        arc=PER*RUN+along+.181*a/TAU
        b=coordinates(arc,t,0.)
        q=unit(np.gradient(b,axis=0))
        h=unit(np.cross(q,Z))
        radial=Z*np.cos(a)[:,None]+h*np.sin(a)[:,None]
        bits.append(cable(b+.336*radial,.097,8 if i!=2 else 6,6,611. if i!=2 else 0.,axis=X))
    return join(bits)
