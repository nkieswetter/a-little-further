"""The vale. Coordinates in metres of the imagined scene, +Y up, flight toward -Z."""
import numpy as np
S=22.
K=np.array([.74,.805,.81],float)
K=K/np.linalg.norm(K)
def step(a,b,x):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def bend(z):
    return (-7.+.062*z-27.9*np.exp(-((z-38.)/21.)**2)
       +step(8.,-89.,z)*(32.*np.sin(.036*z)+21.*np.sin(.014*z))
       +step(32.,98.,z)*(-104.+18.*np.sin(z*.058)+.0026*(z-101.)**2)
       +1.34*np.sin(.085*z-1.2)+.71*np.sin(.176*z+.12))
def width(z):
    return (20.13+2.47*np.cos(.0719*z-.634)+.74*np.sin(.1557*z)+.39*np.sin(.498*z+1.7)
       +.12*np.sin(z*1.98)-step(-12.,-103.,z)*9.-step(30.,118.,z)*7.)
def bar(z):
    return 1.72*np.exp(-((z-21.)/10.8)**2)+1.28*np.exp(-((z+38.)/9.2)**2)
def littoral(x,z):
    return width(z)-np.abs(x-bend(z))-5.*bar(z)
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
    shallows=np.minimum(0.,bank)*.132 + .085*np.sin(.51*x+.15*z)+.054*np.sin(z*1.33+x*1.2)
    flood=.097*np.maximum(bank,0.)+.12*np.sin(x*.38-z*.517)+.19*np.sin(z*.26)
    karst=step(-450.,-760.,z)
    old=shallows+flood*(1.-step(2.,43.,bank))+np.maximum(1.1,e)*step(3.,37.,bank)
    return old*(1.-karst)+karst*(e+14.)

