"""The vale. Coordinates in metres of the imagined scene, +Y up, flight toward -Z."""
import numpy as np
S=22.
K=np.array([.74,.805,.81],float)
K=K/np.linalg.norm(K)
def step(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def bend(z):
    # Keep the surveyed course, remove the regular little waves on each bank.
    return (-7.+.062*z-27.9*np.exp(-((z-38.)/21.)**2)
       +step(8.,-89.,z)*(32.*np.sin(.036*z)+21.*np.sin(.014*z))
       +step(32.,98.,z)*(-104.+18.*np.sin(z*.058)+.0026*(z-101.)**2)
       +1.26*np.sin(.081*z-1.2)+.62*np.sin(.135*z+.12))
def width(z):
    return (20.32+2.04*np.cos(.059*z-.735)+.59*np.sin(.127*z)
       -step(-12.,-103.,z)*9.-step(30.,118.,z)*7.)
def head(z):
    # A finger of coarse ballast washed into the inner part of the bend.
    return 9.61*np.exp(-((z-18.6)/9.62)**2)+2.04*np.exp(-((z-31.45)/16.)**2)+5.54*np.exp(-((z+38.)/9.57)**2)
def littoral(x,z):
    d=x-bend(z)
    return width(z)-np.abs(d)-step(-6.,5.,d)*head(z)
def shelf(x,z):
    return z+4.8*np.sin(x*.05)+.108*(x+14.)
def land(x,z):
    bank=-littoral(x,z)
    d=shelf(x,z)
    e=(1.6+.0051*x+.0031*z+2.1*np.sin(.021*x-.009*z+.61)+1.4*np.sin(.036*z+.026*x)
       +2.36*np.sin(.0149*z-.0294*x)+.38*np.sin(.014*x-.102*z)+.23*np.sin(.079*x+.06*z))
    lip=step(66.,199.,d)*(41.68+.104*(d-199.)+1.06*np.sin(.044*x))
    e+=lip*(.77+.23*step(-135.,-26.,x))
    e+=step(140.,564.,np.abs(x*.95+54.))*(39.+14.*np.cos(z*.013)+9.*np.sin(.014*x+.018*z))
    e+=step(-140.,-511.,z)*(19.+5.*np.sin(.011*x+.01*z)+6.*np.cos(.012*z)+3.*np.cos(.019*x-.016*z))
    e+=step(-533.,-1042.,z)*(48.+10.*np.sin(.0062*x-.012*z)+7.*np.cos(.009*x+.014*z))
    karst=step(-450.,-760.,z)
    # Depth follows the slope. A torn face and an alluvial apron have
    # different cross-sections all the way to the grass, including under water.
    d=x-bend(z)
    tip=step(.0,10.,d)*np.exp(-((z-18.)/13.72)**2)
    gully=step(-.5,-12.,d)+.64*step(4.,14.,d)*np.exp(-((z+31.)/12.)**2)
    scar=.18*np.sin(z*.833+x*.529)+.116*np.cos(.91*x+1.71*z+.82*np.sin(.61*x))
    scar+=.055*np.cos(3.6*z-.64*x+.424*np.cos(3.*x))+.023*np.sin(8.*x-6.07*z)
    lip=bank+scar*(1.02+.62*gully)+.34*np.sin(.428*z-.229*x+.81)
    bar=lip-.83*np.exp(-((z-16.)/2.7)**2)
    deep=np.maximum(.024,.173-.134*tip)*bar-.278*step(-3.1,-8.85,bar)
    erode=(.137*bar+1.13*step(-1.00,1.25,bar)-.46)*(.76+.19*np.sin(z*.32))
    h=deep+(erode-deep)*gully
    run=.165+.148*bank+.092*np.sin(x*.28-z*.317)+.136*np.sin(z*.26)
    h=h*(1.-step(.54+tip,6.2+tip*3.4,bank))+run*step(.54+tip,6.2+tip*3.4,bank)
    h+=scar*.34*(1.-step(2.1,11.,bank))
    h+=.044*np.sin(.91*x+.321*z)*np.cos(.42*x+1.162*z)*step(4.,19.,bank)
    w=step(4.,37.,bank)
    old=h*(1.-w)+np.maximum(1.1,e)*w
    # A long, half submerged tongue with a hook at its nose.
    # The hand of the current lies along its southern edge.
    run=step(-11.51,-2.36,x)
    course=17.08+.214*(x+7.)-.771*np.sin(.409*(x+5.71))
    d0=np.abs(z-course+.083*scar)
    width0=.942+run*1.43
    arm=.132*run-.033-.204*(d0/width0)**1.6+.091*scar
    mix=step(-11.94,-9.21,x)*step(.22,-3.,x)*step(2.61,.28,d0/width0)
    old+=np.maximum(.0,arm-old)*mix
    return old*(1.-karst)+karst*(e+14.)
