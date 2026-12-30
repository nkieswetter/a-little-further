"""Grassy brow and apron. Distances in metres, +Y up, s=-Z downhill."""
import numpy as np
S=12.65
REFERENCE=np.array([-3.231,-3.97,-26.515])
KEY=np.array([1.088,.877,-.478]);KEY/=np.linalg.norm(KEY)
HERO=np.array([-3.671,-69.04])
def fade(a,b,x):
    q=np.clip((x-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)
def groundY(x,z):
    s=-z
    def ramp(q,a,b):
        u=np.clip((q-a)/(b-a),0.,1.)
        return np.maximum(0.,q-b)+(b-a)*u*u*u*(1.-.5*u)
    # A narrow round lip with a steeper section towards its foot.
    v=s+.073*x+.14*np.cos(.634*x+.191*s)
    y=-.218*(ramp(v,2.,9.)-ramp(v,39.,51.))
    y-=.176*(ramp(-v,.5,9.)-ramp(-v,47.,72.))
    y+=.433*fade(52.,69.,s)-.26*fade(72.,84.,s)
    y+=.084*np.sin(.43*x+.23*s)+.057*np.sin(.941*x-.28*s)+.023*np.cos(1.718*x+.91*s)
    y-=.021*x+.0071*x*x
    lateral=fade(4.,62.,abs(x))
    far=fade(19.,129.,abs(s-31.))
    far=1.-(1.-lateral)*(1.-far)
    crag=-11.3+1.71*np.sin(.044*x-.014*s)+3.114*np.cos(.036*s+.051*x)
    crag+=fade(103.,279.,np.hypot(x,s))*(15.1+5.462*np.cos(.021*x-.013*s)+3.811*np.cos(.028*s+.011*x))
    return y*(1.-far)+crag*far
def lair(x,z):
    # Thinner hollow where the roots have been trodden down over the brow.
    line=x+2.316+.553*np.sin(.136*z+.87)+.061*z
    dry=np.exp(-((line+.136)/.556)**2)+.465*np.exp(-((line-1.146)/.286)**2)
    return np.clip(.36+.13*np.sin(x*1.8-z*.89)+.09*np.sin(x*.734+z*1.268)-.438*dry
        +.176*np.cos(.741*x+.346*z)+.103*np.sin(.88*x+z*.189),.02,1.)

