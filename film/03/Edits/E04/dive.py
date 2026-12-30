"""03 · carry the closing lens, fly the hem and dive inside its orbit."""
from rocker import *
from folio import LC,LU
from windlass import AT, LIP, EDGE
from carving import station
from studio import camera
# Sample the exact incoming Hermite rail and pupil. World positions of
# landmarks are relative to the actual screw drawing and the top of the paper.
ORIGIN=LC.copy()
ORIGIN[1]=.335
BASE=ORIGIN+LU@AT
B_RAIL=[
[389,-17.11,21.32,175.3,136.,19.72,-32.12,1.53,1.864],
[398,-7.92,27.85,170.74,142.,22.,-36.,1.57,1.8],
[410,11.9,27.93,165.4,150,25.7,-37.9,1.612,1.71],
[426,30,28.31,147.9,164,29.4,-32.67,1.714,1.66],
[440,36.4,30,127,178,31.4,-29,1.854,1.7],
[450,37.4,35.6,117,181,31.7,-25,1.88,1.734],
[455,37,31.7,124,184,34,-21.4,1.834,1.759],
[461,36.69,15.2,139,162,41.47,-16.44,1.727,1.804],
[468,35.02,4.8,149,135,53.91,-10.96,1.633,1.879],
[476,32.98228634,.53,153.29683148,118.41,60.38,-7.16,1.557,1.93],
[485,31.1,.23,155.4,103.,65.88,-4.3,1.52,1.952]]
def dolly(x,y,which):
    # The rail knots describe composition. Share changes of velocity over
    # neighbouring instants, with zero weight at the two registrations
    # and through the locked pressure beat.
    if which==0:
        damp=np.minimum(np.clip((x-151.)/11.,0.,1.),np.clip((320.-x)/17.,0.,1.))
        damp+=np.minimum(np.clip((x-361.)/7.,0.,1.),np.clip((397.-x)/7.,0.,1.))
    else:
        damp=np.minimum(np.clip((x-398.)/8.,0.,1.),np.clip((475.-x)/7.,0.,1.))
    damp=damp*damp*(3.-2.*damp)
    l=y*0.
    reach=1.57 if which==0 else 1.19
    delta=np.arange(-9.,10.)*.51
    fractions=np.exp(-.5*(delta/reach)**2)
    # Use focal length and distance independently.
    v=y.copy()
    v[:,7]=np.log(v[:,3]*v[:,7])
    v[:,3]=np.log(v[:,3])
    for d,k in zip(delta,fractions/fractions.sum()):
        for j in range(v.shape[1]):
            l[:,j]+=np.interp(x+d,x,v[:,j])*k
    l[:,3]=np.exp(l[:,3])
    l[:,7]=np.exp(l[:,7])/l[:,3]
    return x,y+(l-y)*damp[:,None]
@lru_cache(1)
def entry():
    x,y=station(B_RAIL,144)
    return dolly(x,y,1)
# Normalised coordinates on a circular pupil. One per actual time bin centre.
# See Studio/pupil.py and Evidence/Pupil-A48.json, candidate 1.
PUPIL=(
    (0.091541833,0.055286628),
    (-0.741302826,0.567312435),
    (0.177901619,-0.634338425),
    (0.330995662,0.576807098),
    (-0.473689039,-0.092804118),
    (0.677747816,-0.465903366),
    (-0.116718762,0.288631066),
    (-0.073019446,-0.402797842),
    (0.626131367,0.182723306),
    (-0.981379874,-0.101687689),
    (0.622247826,-0.709996246),
    (0.130179479,0.869141548),
    (-0.453979764,-0.421036880),
    (0.300865648,0.034079908),
    (-0.519508746,0.592678217),
    (0.084798778,-0.836429772),
    (0.501851081,0.711301929),
    (-0.643740177,0.034440029),
    (0.802449815,-0.312907024),
    (-0.182547173,0.568244596),
    (-0.422027307,-0.731311023),
    (0.802031719,0.296627051),
    (-0.304793682,0.039259638),
    (0.149720006,-0.281712216),
    (0.104144720,0.301415745),
    (-0.774660033,-0.348314517),
    (0.495440440,-0.313743794),
    (-0.312550623,0.858603045),
    (-0.175565444,-0.658838564),
    (0.577444833,0.459060074),
    (-0.817551375,0.245793267),
    (0.395158899,-0.760691865),
    (0.104225114,0.615187850),
    (-0.121048677,-0.174267624),
    (0.722067841,-0.046160606),
    (-0.364575985,0.303622404),
    (-0.246237199,-0.926275635),
    (0.357234207,0.277984730),
    (-0.802322542,-0.105510697),
    (0.426290236,-0.508664623),
    (-0.057156929,0.832608302),
    (-0.353105834,-0.276757122),
    (0.955481001,0.093290378),
    (-0.647741219,0.438381016),
    (0.075716488,-0.527325041),
    (0.313463144,0.819173702),
    (-0.654163223,-0.569170248),
    (0.444985933,-0.043243677),
)
def carry_in(t):
    xx,values=entry()
    a=np.array([np.interp(t,xx,col) for col in values.T])
    a[:3]=LU.T@(a[:3]-BASE)
    a[5]+=.123/D
    return a
# Relative to mast, field width, rise, bearing relative to drawing,
# aperture radius and distance divided by field width.
ROUTE=[
    [478,*carry_in(478.)],
    [481,-3.73,.11,-19.68,107.1,60.2,1.97,1.54,1.95],
    [485,4.09,.57,-17.61,90.33,53.12,6.2,1.47,2.024],
    [490,16.93,1.671,-16.51,62.11,40.14,15.1,1.267,2.321],
    [494,24.36,2.775,-15.09,42.31,30.41,24.61,1.016,2.648],
    [498,27.36,4.74,-11.54,28.52,22.71,32.46,.821,2.991],
    [502,26.34,7.171,-5.76,21.53,16.34,37.244,.714,3.167],
    [505,23.624,8.697,.437,20.46,12.14,37.12,.724,3.148],
    [509,18.4,11.711,8.94,22.9,6.54,31.66,.756,2.944],
    [513,10.06,14.82,18.56,27.42,1.49,19.78,.871,2.763],
    [517,-3.22,18.23,24.32,31.71,-3.74,3.41,1.01,2.661],
    [521,-16.25,21.33,22.53,37.81,-6.87,-12.52,1.05,2.719],
    [524,-22.36,24.36,15.23,46.32,-7.15,-22.71,1.12,2.698],
    [527,-22.02,26.153,7.04,57.46,-6.015,-27.4,1.32,2.659],
    [531,-16.11,27.73,-.93,72.6,-3.12,-28.6,1.65,2.641],
    [536,-8.72,28.769,-3.18,92.84,.47,-26.2,1.829,2.613],
    [542,-2.52,29.464,-2.38,113.93,3.17,-21.9,1.961,2.63],
    [550,-.79,29.21,.18,127.11,4.87,-15.41,2.212,2.62],
    [557,.216,29.31,1.06,130.01,5.36,-10.56,2.236,2.553],
    [565,1.23,29.566,2.16,130.618,5.76,-5.07,2.211,2.38],
    [575,2.73,29.621,3.12,130.727,6.748,.237,2.198,2.14],
    [581,3.82,29.452,5.12,128.51,7.19,1.362,2.031,1.971],
    [586,4.348,27.714,9.03,118.3,7.764,.798,1.923,1.819],
    [591,3.671,24.972,17.99,95.992,8.59,-2.67,1.731,1.743],
    [596,-2.67,21.81,25.74,66.31,9.83,-9.21,1.443,1.876],
    [600,-11.814,20.15,30.517,43.623,10.456,-16.72,1.241,2.147],
    [603,-18.49,19.69,29.328,30.33,9.112,-23.72,.943,2.468],
    [606,-23.61,19.312,24.58,22.419,6.11,-30.51,.811,2.772],
    [609,-25.411,18.471,18.86,21.797,2.27,-35.849,.886,2.979],
    [612,-22.402,16.883,13.73,25.352,.62,-38.692,1.031,2.713],
    [616,-14.12,14.183,8.69,31.669,.871,-38.231,1.146,2.311],
    [620,-6.58,12.128,6.646,32.91,2.89,-33.623,1.087,2.121],
    [624,-3.461,11.653,5.818,29.143,5.387,-25.472,.947,2.078],
    [629,-3.427,12.312,5.396,22.27,8.917,-13.21,.663,2.152],
    [634,-4.304,13.268,5.927,16.615,11.72,-2.52,.518,2.369],
    [639,-4.54,13.841,6.18,11.799,13.936,2.212,.427,2.671],
    [644,-4.924,14.132,6.147,8.37,15.773,4.31,.371,3.069],
    [647,-5.26,14.239,5.913,6.798,16.71,5.09,.319,3.334],
    [651,-5.714,14.332,5.477,5.23,17.83,6.09,.288,3.721]]
@lru_cache(1)
def arc():
    a,b=station(ROUTE,110)
    t=np.linspace(-3.1,3.1,27)
    weights=np.exp(-.5*(t/1.097)**2)
    q=b.copy()
    q[:,7]=np.log(q[:,7]*q[:,3])
    q[:,3]=np.log(q[:,3])
    avg=np.zeros_like(b)
    for dt,k in zip(t,weights/weights.sum()):
        for j,y in enumerate(q.T):
            avg[:,j]+=k*np.interp(a+dt,a,y)
    avg[:,3]=np.exp(avg[:,3])
    avg[:,7]=np.exp(avg[:,7])/avg[:,3]
    return a,avg
def rail(t):
    if t<=478.:return carry_in(t)
    a,v=arc()
    s=np.array([np.interp(t,a,col) for col in v.T])
    if t<484.:s+=(1.-ease(478.,484.,t))*(carry_in(t)-s)
    return s
def track(t,options,eyelet):
    a=rail(t)
    target=BASE+LU@a[:3]
    width,elev,bearing,radius,ratio=a[3:]
    e,y=elev*D,bearing*D-.123
    d=np.array([sin(y)*cos(e),sin(e),cos(y)*cos(e)])
    xaxis=unit(np.cross(Y,d));yaxis=np.cross(d,xaxis)
    # Let the stitch slip from just left of centre across the focal plane.
    # Dolly onto the real needle hole as it emerges, then leave with the
    # travelling light. The crossing is finite, never a freeze of the model.
    on=ease(488.,495.,t)*(1.-ease(503.,512.,t))
    if on>0.:
        xlead=.078-.111*ease(494.,506.,t)
        ylead=.009-.032*ease(493.,504.,t)
        aim=eyelet+width*(xlead*xaxis+ylead*yaxis)
        target+=.837*on*(aim-target)
        a[:3]=LU.T@(target-BASE)
    span=width*.5;dist=width*ratio
    count=options['samples']
    tap=max(0,min(count-1,int(((t-round(t))/.424+.5)*count)))
    if count==48 and options.get('pupil',True):
        # Camera only. The chart is identical for every frame of the film.
        # External clock and four exposure weights belong to the starter.
        x0,y0=PUPIL[tap]
        dx,dy=radius*x0,radius*y0
    else:
        j=tap*7%count
        ph=j*2.399963229728653+.13071
        r=radius*sqrt((j+.5)/count)
        dx,dy=r*cos(ph),r*sin(ph)
    if 'rotate' in options:
        # For a separate convergence estimate on the same shutter.
        cr=cos(options['rotate']);sr=sin(options['rotate'])
        dx,dy=dx*cr-dy*sr,dx*sr+dy*cr
    delta=dx*xaxis+dy*yaxis
    p=(target+SHIFT+d*dist+delta)/MM
    vp=camera(p,(target+SHIFT+delta)/MM,span/MM,True)
    # Set the view volume for the entire bench, including the wall on the wide.
    near,far=1.25-.75*ease(485.,496.,t),112.
    vp[2]=(far+near)/(far-near)*vp[3]
    vp[2,3]-=2.*far*near/(far-near)
    vp[0]+=dx/span*vp[3]
    vp[1]+=dy/span*(16/9)*vp[3]
    return p,vp,a
