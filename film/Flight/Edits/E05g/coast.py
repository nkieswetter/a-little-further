"""17 December 1903. The same port lens, first on the beam and then in air.
All distances are metres relative to the level field. Source pictures are
exposed at 30. The takeoff and landing boundaries fall between exposures."""
from tow import *
from quarry import *
ARRIVE=3754.50
PATH=36.6
ATTITUDE=railway([
 #       pitch bank yaw  leeway           elevator
 [3298.,.0,.0,.0,.0,1.214],
 [3383.,.0,.0,.0,.0,1.12],
 [3394.5,.0,.0,.0,.0,4.17],
 [3407.,2.84,-.4,.192,.023,5.874],
 [3422.,6.314,-1.547,.593,.093,1.419],
 [3437.,4.121,-1.102,.716,.173,-1.284],
 [3454.,.622,.768,.247,.189,-2.43],
 [3472.,1.811,3.67,-.641,.15,-1.17],
 [3484.,-.671,6.341,-1.479,.087,2.841],
 [3496.,-4.14,9.167,-2.132,-.113,5.471],
 [3500.,-4.73,9.48,-2.224,-.174,5.932],
 [3506.,-4.212,9.264,-2.447,-.231,4.56],
 [3516.,-.481,7.221,-2.116,-.314,3.98],
 [3534.,4.871,3.871,-1.21,-.341,2.471],
 [3551.,3.63,.847,-.377,-.226,-1.846],
 [3576.,-.337,-1.427,1.331,-.091,1.617],
 [3594.,2.883,-1.261,1.731,.108,3.574],
 [3616.,5.938,.563,1.047,.294,-.783],
 [3639.,3.223,1.93,.218,.321,-2.981],
 [3661.,-1.523,2.313,-.391,.234,-1.872],
 [3682.,-2.313,1.478,-.171,.139,1.43],
 [3709.,.053,.111,.39,.069,2.573],
 [3731.,1.673,-.835,.664,.027,1.606],
 [3747.,1.916,-.349,.673,.02,.523],
 [3754.5,1.374,-.061,.631,.019,-.967],
 [3757.1,.342,.204,.573,.03,-2.132],
 [3759.1,-.296,.069,.521,.035,-.294],
 [3762.8,.267,.012,.361,.038,1.391],
 [3767.,.034,-.026,.263,.041,-.511],
 [3771.,-.069,.0,.229,.041,.321],
 [3776.,.0,.0,.221,.04,.034],
 [3782.,.0,.0,.22,.04,-.144],
 [3795.,.0,.0,.22,.04,.063],
 [3824.,.0,.0,.22,.04,.019],
 [3970.,.0,.0,.22,.04,.03]
])
ALTITUDE=railway([
 [3388.,.212],[3394.50,.354],[3401.,.601],[3417.,1.027],[3437.,1.349],
 [3458.,1.298],[3476.,1.135],[3498.,.749],[3508.,.762],[3522.,.958],
 [3542.,1.361],[3561.,1.432],[3581.,1.293],[3594.,1.36],[3619.,1.758],
 [3637.,1.912],[3654.,1.831],[3688.,1.277],[3714.,.929],[3732.,.674],
 [3745.,.341],[3754.5,.0],[3760.,-.146]
])
NEAR=railway([
 [3471.,.977],[3482.,.626],[3491.,.283],[3497.,.111],[3500.,.0791],
 [3504.,.1013],[3512.,.264],[3523.,.618],[3531.,.96],[3554.,1.213]
])
def across(t):
    if t<=LIFT:return on_rail(t)
    # q in seconds. Speed varies under the wind. The simple periodic part
    # has no integral over the flight. The two end speeds are the rail speed.
    q=(min(t,ARRIVE)-LIFT)/360.
    alpha=TAU*q
    s=RUN+PATH*q+(12.*RATE-PATH)*sin(alpha)/TAU
    s+=.317*(1.-cos(alpha))-.141*(1.-cos(2.*alpha))+.061*(1.-cos(4.*alpha))
    rate=(PATH+(12.*RATE-PATH)*cos(alpha)+TAU*(.317*sin(alpha)-.282*sin(2.*alpha)+.244*sin(4.*alpha)))/12.
    if t>ARRIVE:
        e=t-ARRIVE
        s+=RATE*(e-ramp(e,.0,35.311))/30.
        rate=RATE*(1.-ease(.0,35.311,e))
    return s,rate
def approach(t):
    s,v=across(t)
    p,b,h,x,a=ATTITUDE(t)
    # A little torsion, small enough that the end is taken by the shoes.
    u=fade(3394.5,3405.,t)*(1.-fade(3726.,3754.5,t))
    p+=.102*u*sin(.323*t+.671*sin(.116*t))
    h+=.051*u*cos(.233*t)
    m=spin(h*D)@pitch(p*D)@roll(b*D)
    a=a*D+(.00174*sin(.173*t)+.00081*sin(1.224*t))*(1.-.71*fade(3761.,3811.,t))
    return s,v,x,m,a,p,b,h
def stand(t,low,loss=False):
    if t<=LIFT:return CART
    if t>=ARRIVE:return -low
    y=ALTITUDE(t)[0]
    if t>3471. and t<3531.:
        r=fade(3471.,3491.,t)*(1.-fade(3512.,3531.,t))
        gap=NEAR(t)[0]
        if loss:gap+=.309
        y+=r*(gap-low-y)
    if t>3734.:
        e=ARRIVE-t
        gap=.02817*e+.0000387*e*e
        y+=fade(3734.,3749.,t)*(gap-low-y)
    return y
# Common shadow, sunglint and crossing points. Ground stays still.
@lru_cache(1)
def ground():
    # Spend the close mesh along the part swept by the lower wing, chiefly
    # the fifth second and the final run. Distant banks keep broad faces.
    x=np.r_[np.linspace(-343.,-84.,19),np.linspace(-81.,-13.,54),np.linspace(-12.74,-8.031,21),
        np.linspace(-7.96,-4.68,59),np.linspace(-4.61,5.27,64),np.linspace(5.47,38.,84),
        np.linspace(38.69,162.,59),np.linspace(164.,411.,17)]
    z=np.r_[np.linspace(-477.,-94.,43),np.linspace(-93.,-55.,57),
        np.linspace(-54.87,-46.22,131),np.linspace(-46.134,-27.,123),
        np.linspace(-26.922,-20.1,127),np.linspace(-20.,-9.,81),
        np.linspace(-8.81,8.,44),np.linspace(8.31,134.,64),379.]
    x,z=np.meshgrid(x,z)
    h,water=dunes(x,z)
    # The middle of the field is clear of windrows and shells.
    openedge=fadev(1.41,3.781,abs(x))*(1.-fadev(9.67,26.,abs(x)))
    dunelet=.0043*combs(x,z)+.00331*np.cos(7.63*x-4.91*z)*np.cos(16.76*z)
    shoulder=.092*soft((x+7.241+.67*np.cos(.811*z))/1.784)*soft((z+37.641-.356*x)/2.127)
    h+=openedge*(dunelet+shoulder)*fadev(-56.,-51.,z)*(1.-fadev(4.,11.,z))
    # Lift sand at the borders but keep the landing bed at zero.
    h=np.where((abs(x)<1.711)&(z> -54.)&(z<.0),.0,h)
    pos=np.stack([x,h,z],-1)
    base=grid(pos,0,np.stack([np.zeros_like(x),-2.*water],-1))
    rng=np.random.default_rng(17281903)
    n=3761
    # Closed-silhouette quartz and salt. No particle impact under the tip.
    g=rng.uniform(-7.61,-3.14,n)
    f=rng.uniform(-51.,-7.84,n)
    u=rng.random(n)**3.3
    k=(.000414+.0084*u)*(.831+.297*np.cos(31.*g+7.41*f))
    ix=np.searchsorted(x[0],g)-1;iz=np.searchsorted(z[:,0],f)-1
    u1=(g-x[0,ix])/(x[0,ix+1]-x[0,ix])
    u2=(f-z[iz,0])/(z[iz+1,0]-z[iz,0])
    # Ground topology uses a diagonal from (1,0) to (0,1).
    h1=h[iz,ix];h2=h[iz,ix+1];h3=h[iz+1,ix];h4=h[iz+1,ix+1]
    height=h1*np.maximum(1.-u1-u2,.0)+h4*np.maximum(u1+u2-1.,.0)
    height+=h2*np.minimum(u1,1.-u2)+h3*np.minimum(u2,1.-u1)
    grains=lump(np.stack([g,height-.164*k,f],1),k[:,None]*[1.12,.637,.854],TAU*rng.random(n))
    stuff=stack([dome(),base,grains,rock(2973,1),track(),peg(),camp(),tufts()])
    return scaleAll(stuff,SIZE,ORIGIN)
