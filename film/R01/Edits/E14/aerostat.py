"""The machine on the obverse, imagined at full scale. The suspended
slipper and the leftward fan stay in the light volume even off camera."""
from airkit import *
from watershed import S
W=5.16
RIBS=np.linspace(-W,W,17)
PULL=-3.224
def spar(x):
    x=np.asarray(x)
    return np.stack([x,.954-.0396*x*x,-1.151+.0144*x*x],-1)
def chord(x):return 2.386-.0152*x*x
def crown(x,u):
    x,u=np.broadcast_arrays(x,u)
    # High behind the leading member, scalloping under each of the canes.
    rib=(x+W)/.645
    balloon=np.sin(pi*rib)**2
    y=.247*np.sin((u**.819)*pi)+.042-.106*u
    y+=.0486*balloon*np.sin(u*pi)+.022*np.sin(7.81*x+u*3.)*u**4
    dy=np.sqrt((x-PULL)**2+(.83*u)**2)
    bite=np.exp(-dy/.138)
    y-=bite*(.0165+.0061*np.sin(x*269.-u*93.+1.3*np.sin(u*3.)))+.003*balloon
    y+=.0032*(1.+np.sin(x*9.+u*11.))*np.sin(71.4*x+7.*u)*np.exp(-u*7.5)
    z=u*chord(x)+.019*balloon*u**4
    return spar(x)+np.stack([x*0.,y,z],-1)
def oval(x,a,extra=.0):
    return spar(x)+np.stack(np.broadcast_arrays(0.*x,(.052+extra)*np.sin(a),(.055+extra)*np.cos(a)),axis=-1)
@lru_cache(1)
def frame():
    parts=[];folds=[]
    joined=np.unique(np.r_[np.linspace(-W,W,145),np.linspace(-3.372,-3.059,34),np.linspace(-3.86,-2.79,18)])
    u,t=np.meshgrid(joined,np.linspace(-pi,pi,25))
    edge=oval(u,t)
    uv=np.stack([u,t],2)
    normal=unit(np.stack([.0792*u*np.sin(t)-.0288*u*np.cos(t),np.sin(t),np.cos(t)],2))
    parts.append(grid(edge,0,uv,normal))
    for i in [0,-1]:
        x=joined[i]
        parts.append(fan(edge[:,i],spar(x),X*np.sign(x),0))
    # A thin batten holds down the canvas. Little loops of double-strand linen
    # follow the timber over the hem, then disappear into the cloth again.
    u,v=np.meshgrid(joined,np.r_[np.linspace(.0,.16,10),np.linspace(.18,1.,17)])
    p=crown(u,v)
    parts.append(grid(p,1,np.stack([u,v*chord(u)],2)))
    parts.append(strand(p[-1]-Y*.006,.017,0,7,Y))
    for x in RIBS:
        t=np.r_[np.linspace(0.,.11,7),np.linspace(.15,1.,14)]
        q=crown(0.*t+x,t)
        parts.append(strand(q-Y*.012,.0185-.009*t,0,7,X,offset=2.2+x))
        parts.append(strand(q+Y*.003,.0083-.0033*t,2,5,X))
    for i,x0 in enumerate(np.r_[RIBS[1:-1:2],np.arange(-3.76,-2.549,.067)]):
        for j in range(2 if abs(x0+3.23)<.29 else 1):
            phi=np.linspace(-2.74,1.155,36 if abs(x0+3.23)<.39 else 12)
            x=x0+j*.00324+.00221*phi+.000224*np.cos(17*phi+2.36*j)
            q=oval(x,phi,.000974+.000191*np.cos(17*phi+2.36*j))
            v=np.array([.028,.034,.046,.059,.061])
            x=x[-1]+.0065*np.sin(np.linspace(.0,1.13,5))
            hem=crown(x,v)+np.array([-.0071,-.0032,-.0019,.0019,.0056])[:,None]*Y
            q=np.vstack([q,hem])
            parts.append(strand(q,.00196 if j==0 else .00143,2,6,X))
    # The projecting wick and its softer exposed ply. This lower tail is
    # the stroke that continues the sail hatch at the edit.
    a=np.linspace(.0,1.849*TAU,51)
    parts.append(strand(oval(PULL+.00461*np.cos(a)+.00126*np.sin(2.*a),-.516+.082*np.sin(a)+.0168*a,.00243+.0034*(.5+.5*np.sin(2.*a))),.00212,2,7,Z))
    q=oval(PULL,-.493,.0056)
    s=np.linspace(0.,1.,21)
    line=q+.014*s[:,None]*Z-.068*s[:,None]*Y-.004*np.sin(s[:,None]*3.21)*X
    parts.append(strand(line,.00245-.00114*s,2,7,X))
    for i in range(5):
        w=s[:,None]
        path=line+np.cos(w*31.+i)*X*.00123+np.sin(w*31.+i)*Z*.00117+w**5*.0067*(X*cos(i*2.)+Z*sin(i*2.))
        folds.append(strand(path,.00038,15,4,Z))
    for x in [-W,W]:
        t=np.linspace(.0,1.,16)
        a=crown(t*0.+x,t)
        b=a-Y*(.017+.026*np.sin(pi*t[:,None]))
        folds.append(grid(np.stack([a,b]),15))
    # Old box of wire stays. Support to fan, hull and arched shoulder.
    anchor=np.array([0.,-1.25,-.169])
    for x in [-4.72,-3.225,-1.79,1.79,3.225,4.72]:
        for aft in [.0,.971]:
            q=(spar(x)-Y*.017) if aft==0. else crown(x,aft)-Y*.003
            foot=anchor+Z*(-.706 if aft==0 else .928)+X*(.215*np.sign(x))
            parts.append(strand([q,foot],.0069,3))
            parts.append(strand([q,q*.943+foot*.057],.0104,2,8))
            for start in [.021,.054]:
                parts.append(strand([q+(foot-q)*start,q+(foot-q)*(start+.0032)],.0119,3,9))
    parts.append(strand([anchor,spar(0.)+Z*.97+Y*.28],.034,0))
    # narrow keel in the engraved profile
    z,t=np.meshgrid(np.linspace(-1.,1.,38),np.linspace(-pi,pi,19))
    breadth=(1.-z*z)**.687*.368+.002
    p=np.stack([breadth*np.sin(t),-1.272+.082*z*z+.864*breadth*np.cos(t),2.159*z+.129],2)
    parts.append(grid(p,0,np.stack([z*1.97,t],2)))
    for side in [-1.,1.]:
        a=side*.37
        parts.append(strand([anchor+X*a,[-a*.29,-.063,4.18]],.037,0))
        x,u=np.meshgrid(np.linspace(0.,1.,11),np.linspace(0.,1.,10))
        p=np.stack([side*(x*1.427+.002),.061-.162*u+.213*x,3.088+u*(.084+1.33*x)+.78*x],2)
        parts.append(grid(p,1,p[:,:,[0,2]]))
        for q in (p[0],p[-1],p[:,-1]):parts.append(strand(q,.027,0))
    # Unite the aft rail, fan socket and lower stretcher for a single loaded shadow.
    parts.append(strand([[0.,-1.22,1.42],[0.,-.872,2.086],[0.,-.41,2.74],[0.,.02,3.121],[0.,.042,3.99],[0.,.01,4.81]],[.122,.117,.109,.101,.075,.051],0,9,X))
    sail=np.array([[[0.,-.042,3.41],[0.,-.042,4.948]],[[0.,.124,3.43],[0.,.82,5.02]]])
    parts.append(grid(sail,1))
    return flat(stack(parts),S),flat(stack(folds),S)

