"""Registration of the last few stars on the facets of a folded edge.
Their centres belong to the sheet. The view moves independently of it."""
from craft import *
# Limits of the last camera. These are angular positions for the curved
# glints. Inspect the projected marks against Day at F4207.
DUST=arr([[-.187,.091,.00087],[.046,.015,.00134],[.153,-.003,.00094],[.268,-.084,.00059],[-.093,-.127,.00047],[-.268,.162,.00059],[.034,.164,.00041]])
def basis(vec,bank):
    b=unit(vec)
    r=unit(np.cross(Y,b))
    u=np.cross(b,r)
    return r*cos(bank)+u*sin(bank),u*cos(bank)-r*sin(bank),b
def stars():
    r,u,b=basis(arr([.001,-.00592,.4314]),-5.33*D)
    z=-Z+.278*(DUST[:,0:1]*X+DUST[:,1:2]*Y)
    k=-z@b
    prop=.12343/.43147
    return np.stack([(z@r)/(k*prop),(z@u)/(k*prop),DUST[:,2]/(k*prop)*.278],1)
def first():
    s=-4.179
    a=-.9173
    c=cover(s,a,.104)
    ahead,h,u,b=holder(s)
    z=unit(np.cos(a)*b+np.sin(a)*u+h*.089)
    return c+z*9.341,c,2.271,.00261,-6.891
def brow(p):
    # Narrow islands pressed into the lower seam. Approximate the local
    # thickness of tape, film and bond by sampling their unrolled position.
    x,a=p
    c=x/8.971
    h=.026*np.cos(x*4.19+.961)+.021*np.cos(x*8.71)*np.sin(4.*x)
    cut=-.571-.036*x+.113*np.sin(x*.473)+.141*np.sin(x*.791+.314)-.391*sc((x-.14)*.683)+h*.26
    w=(a-cut)/(-pi-.132-cut)
    off=.027+.0063*np.cos(6.*x-2.1*w)+.013+.039*exp(-137.*w)+.021*exp(-33.*w)+.026
    return cover(x,a,off+.027)
@lru_cache(1)
def faceted():
    c,f,width,ap,rot=first()
    r,u,b=basis(c-f,rot*D)
    scale=np.linalg.norm(c-f)/width
    loc=stars()
    def project(xa):
        q=brow(xa)-c
        return -scale*arr([q@r,q@u])/(q@b)
    vertices0=[];track=[]
    for j,target in enumerate(loc):
        x=-4.179+width*target[0]
        a=-.9173+width*target[1]/FILM
        xa=arr([x,a])
        for i in range(13):
            eps=np.eye(2)*.000023
            v=project(xa)
            err=target[:2]-v
            der=np.stack([project(xa+e)-v for e in eps],1)/.000023
            x1=np.linalg.solve(der,err)
            xa+=np.clip(x1,-.148,.148)
        # One bright fracture of the glossy surface with its own read.
        p=brow(xa)
        track.append(p)
        sx=unit(brow(xa+[.00013,.0])-p);sy=unit(brow(xa+[.0,.000032])-p)
        normal=unit(np.cross(sx,sy))
        sy=unit(np.cross(normal,sx))
        w=target[2]*width
        h=np.linspace(-5.,5.,7)
        x,y=np.meshgrid(h,h,indexing='ij')
        disc=p+w*(sx*x[:,:,None]+sy*y[:,:,None])+normal*.0037*np.exp(-.219*(x*x+y*y))[:,:,None]
        vertices0.append(grid(disc,13,uvGrid(x+55.+j*12.,y)))
    return stack(vertices0),arr(track)

def through(s,a,oz,reach,w,ap,ang,up=0.):
    c=cover(s,a,oz)
    centre,x,y,z=holder(s)
    view=unit(z*cos(a)+y*sin(a)+up*x)
    return np.r_[c+view*reach,c,w,ap,ang]
def stop0(k,marks=None):
    if marks is None:marks=first()
    return np.r_[float(k),np.concatenate([np.atleast_1d(x)for x in marks])]
MOVE=railway([
    stop0(4207.1),
    stop0(4218.7,through(-4.1772,-.917461,.104,9.355,2.2724,.00276,-6.877,.08907)),
    stop0(4239.,through(-4.067,-.911,.091,9.54,2.338,.0171,-6.01,.091)),
    stop0(4258.,through(-3.761,-.881,.071,10.61,2.714,.041,-3.71,.123)),
    stop0(4273.,through(-3.024,-.927,.071,12.017,4.131,.061,-.21,.333)),
    stop0(4296.,through(-1.136,-1.042,.113,13.957,6.231,.094,2.31,.391)),
    stop0(4317.,through(-.617,-.716,.149,11.97,4.491,.071,.68,.267)),
    stop0(4335.,through(-.941,-.393,.023,9.371,3.171,.097,-1.43,.149)),
    stop0(4341.,through(-1.029,-.198,-.404,9.017,2.837,.123,-1.871,.13)),
    stop0(4361.,through(-1.147,.057,-.391,10.14,3.978,.097,-2.371,.083)),
    stop0(4378.,through(-.211,-.079,-.391,12.061,6.124,.11,-4.2,.081)),
    stop0(4397.,through(2.966,-.256,.193,18.763,10.371,.13,-8.21,.17)),
    stop0(4410.,through(4.207,-.326,.679,23.614,13.411,.183,-6.47,.218)),
    stop0(4427.,through(1.374,-.314,.213,41.731,32.761,.383,-2.84,-.033)),
    stop0(4437.,through(.343,-.274,.131,58.631,47.761,.474,-1.67,-.13))
],(6,7))
# Travel down the cable, never past the head. A brief cut to the coaxial
# stack happens in the shade. The sky is held back until the next picture.
BELLS=railway([
    [4435.,51.,396.,91.,14.,428.,14.,94.1,.941,-3.71],
    [4447.,53.,397.,93.,17.,426.,13.,103.4,1.21,-4.11],
    [4466.,61.,392.,102.,13.,412.,9.,132.1,1.61,-6.71],
    [4483.,68.,381.,127.,6.,382.,6.,171.14,2.19,-8.47],
    [4501.,72.,378.,143.,4.,388.,2.,196.3,2.06,-8.861],
    [4513.,74.,373.,151.,1.,399.,1.,208.41,1.831,-8.43]
],(6,7))
# Return to the same installation, biased up within the frame to leave
# its lower edge free to carry two lines of lettering.
RECALL=railway([
    [4777.,-1.41,-8.09,28.,1.141,-2.01,3.01,19.37,.237,-4.36],
    [4804.,-3.66,-8.87,30.761,.63,-2.04,2.931,21.914,.27,-2.87],
    [4827.,-6.731,-12.41,41.14,-.114,-2.97,2.66,31.17,.316,-1.947],
    [4851.,-12.46,-20.71,58.71,-.31,-4.26,2.47,48.4,.483,-1.144]
],(6,7))

