"""The two faces of a skein. A dye chart for the close yarn and a separate
longitude sheet for a globe. All original dry strokes, no photographic plates.
Exactly one four-channel die. Coverage, then three registers of colour.
"""
import sys,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
def saturate(x):
    return np.clip(x,0.,1.)
def band(a,b,x):
    v=saturate((x-a)/(b-a))
    return v*v*(3.-2.*v)
def value_seed():
    return np.random.default_rng(189680).uniform(-1.,1.,(641,641)).astype(np.float32)
G=value_seed()
def noise(u,v,phase=0):
    i0=np.floor(u);j0=np.floor(v)
    a=u-i0;b=v-j0
    a=a*a*(3.-2.*a);b=b*b*(3.-2.*b)
    i=(i0.astype(np.int32)+phase*11)%640;j=(j0.astype(np.int32)+phase*3)%640
    return (G[i,j]*(1.-a)+G[i+1,j]*a)*(1.-b)+(G[i,j+1]*(1.-a)+G[i+1,j+1]*a)*b
def vapour(x,y,k,seed,n=4,d=.521):
    f=1.;out=0.
    u=x*k;v=y*k
    for q in range(n):
        out=out+f*noise(u,v,seed+7*q)
        u,v=u*1.537+v*1.283+.761,v*1.537-u*1.283+3.115;f*=d
    return out
def weather(x,y):
    """Span 2pi × pi. Y is latitude north. The circulation and coastlines
    are imagined. A broken front, curl and a foil of thin high cloud."""
    base=vapour(x,y,4.,3,4)
    trace=vapour(x+.071*base,y,11.,29,3)
    flow=vapour(x,y+.019*trace,19.,9,4)
    # Advect separate bands before the fine pen. A cold front unwinds from
    # two-thirds of the way round the eye, and then breaks up in the trades.
    b=x+.328+.071*y+.00364*flow
    a=(y-.237)*1.114-.067*b+.0031*base
    rad=np.sqrt(a*a+b*b)
    scale=1.16+1.473*np.exp(-2.16*rad**1.387)
    r=rad*scale
    swirl=5.624*np.exp(-4.116*r)
    q=(b*np.cos(swirl)+a*np.sin(swirl))*scale
    t=(a*np.cos(swirl)-b*np.sin(swirl))*scale
    h=t-.132*np.sin(6.412*q+.467)-.33*q
    cleft=1.341*np.exp(-31.*(r-.192)**2)
    front=np.exp(-69.*h*h)*band(1.37,.033,r)
    spiral=.827*band(.84,.137,r)+.72*np.exp(-47.*(t-.412*q-.12)**2)*band(1.627,.687,r)
    bow=y+.366+.106*np.cos(4.5*x)-.066*trace+.093*np.sin(15.41*x)
    shore=y-.176*np.sin(2.71*x)-.073*trace
    u=q+.019*trace+.013*flow
    v=t+.057*np.sin(4.217*q)+.043*trace+.005*flow
    contours=vapour(u,v,6.21,14,5)
    high=vapour(u+.024*contours,v+.017*flow,29.,8,4)
    foam=vapour(1.27*u+.008*high,1.61*v,111.,57,3)
    cap=band(.861,1.427,abs(y))
    rip=band(-.77,.51,.74*flow+trace)
    west=.178+.307*cap+.163*base+(.391+.173*rip)*np.exp(-39.*bow*bow)+.226*np.exp(-217.*shore*shore)
    west+=.183*np.exp(-221.*(y-.701+.14*np.sin(x*4.211)-.071*trace)**2)
    west+=.139*np.exp(-91.*(b+.474-.116*np.cos(y*7.017)+.063*base)**2)
    w=west+.197*spiral+.17*front+.124*cleft+.071*np.cos((h+q)*37.71-.57*trace)
    # Long light strokes thin out into beadlets that break at high latitudes.
    b1=band(.071,1.49,contours*.581+.61*high+.39*foam+w-.471)
    b2=band(.348,1.213,contours*.576+.235*high+.161*foam+w+.167*front)
    cell=band(.151,.681,noise(71.*u,71.*v,26)+.38*foam+.41*high)
    broken=cell*band(-.141,.614,contours*.3+flow*.46+west-.29)
    corona=np.exp(-((r-.069)/.028)**2)*(.481+.114*foam+.217*high)
    eye=band(.017,.054,r+.0042*flow)
    cirrus=band(.083,1.82,vapour(u*4.173+v,v*1.21,14.,46,5)+.37*trace-.096)
    cloud=saturate(.66*b2+.44*b1+.285*broken+.117*cirrus+corona)*eye
    # A sliver of a low, drier coast and shoals. The subject is water.
    drift=x-.184*np.cos(3.*y)+.136*np.sin(8.97*y)+.149*base+.054*trace+.034*flow-.067*foam+.021*high
    arid=band(.519,.647,drift+.123*high*band(.51,1.28,x))
    shoal=np.exp(-((drift-.514)/.051)**2)
    pigment=saturate(.127+.026*flow+.041*base+.464*arid+.114*shoal+.254*cap)
    return np.stack([cloud,saturate(.463+.229*high+.103*foam+.124*flow),pigment,saturate(.093+.68*cirrus+.179*cell)],-1)
def thread():
    images=[Image.new('L',(1024,1024),color=k) for k in (0,126,121,132)]
    pens=[ImageDraw.Draw(im) for im in images]
    rng=np.random.default_rng(441944)
    # A long comb, full and broken lengths on both sides. Several quiet
    # gaps to reveal the structure inside an otherwise bright bundle.
    for j in range(761):
        x=rng.uniform(-127.,1024.)
        length=31.+1147.*rng.random()**1.3
        t=np.linspace(.0,1.,max(8,int(length*.34)))
        seed=rng.uniform(.0,1024.)
        v=seed+4.47*np.cos(22.211*t+.719*seed)+2.61*np.cos(38.17*t+seed)+.483*np.sin(t*44.763)
        x=x+length*t
        channel=rng.choice([0,1,2,3],p=[.231,.361,.21,.198])
        val=int(rng.uniform(21,176) if channel==0 else rng.uniform(11,246))
        width=int(rng.choice([1,2,3,6],p=[.511,.294,.146,.049]))
        for k in (0,-1024):
            path=[(int(a+k),int(b)) for a,b in zip(x,v)]
            pens[channel].line(path,width=width,fill=val)
    for j in range(3):
        for k in range(231):
            x,y=rng.uniform(1,1022,(2,))
            a=6.+57.*rng.random()**2.7;b=1.+rng.random()**3*5.
            pens[1+j].ellipse([int(x-a),int(y-b),int(x+a),int(y+b)],fill=int(rng.integers(44,207)))
    return np.asarray(Image.merge('RGBA',images))
def paint(out):
    path=Path(out)/'Pressure.png'
    if path.exists() or (path.parent/'project.lock.json').exists():raise ValueError(path)
    result=np.empty((1024,4096,4),np.uint8)
    x=(np.arange(3072,dtype=np.float32)[None,:]+.5-1536.)*(np.pi/1536.)
    for j in range(0,1024,64):
        y=(np.arange(j,j+64,dtype=np.float32)[:,None]+.5-512.)*(np.pi/1024.)
        result[j:j+64,:3072]=(255.*saturate(weather(x,y))+.5).astype(np.uint8)
    result[:,3072:]=thread()
    Image.fromarray(result).save(path,compress_level=4)
if __name__=='__main__':paint(sys.argv[1])

