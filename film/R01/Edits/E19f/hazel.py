"""The hazels. Same fork vocabulary as the floodplain. The register of the
ground and first stools comes from the earlier late hill shot."""
from airkit import *
from copses import limbs
def cells(v,tri):
    count,width=v.shape[:2]
    f=(np.arange(count,dtype=np.int32)[:,None,None]*width+np.asarray(tri,dtype=np.int32))
    return v.reshape(-1,9),f.reshape(-1,3)
def whorl(rng,p,size,hue,value,lobes,turns=2):
    # Three curved sprays growing out from the same crotch like cupped
    # hands. Never draw a fan of needles against the sky.
    number=3
    m=len(p)
    n=m*number
    u=rng.uniform
    phi=u(0.,TAU,m).repeat(number)+np.arange(n)*2.39996+u(-.362,.275,n)
    d=unit(np.c_[np.sin(phi)-.246,u(-.714,1.071,n),np.cos(phi)])
    side=unit(np.cross(d,unit(Y+rng.normal(.0,.586,d.shape))))
    up=unit(np.cross(side,d))
    centre=p.repeat(number,axis=0)
    reach=size.repeat(number,axis=0)
    w=u(.389,.807,(n,1))
    h=u(.813,1.183,(n,1))
    # The widest part sits beyond the branch tip. Endpoints are irregular
    # and rounded over. A central ridge holds the shaded reverse.
    if lobes>5:
        points=[(0.,0.),(.163,.66),(.562,.96),(.854,.582),(1.,.054),(.816,-.624),(.43,-1.),(.109,-.531),(.588,-.09)]
    else:points=[(0.,.0),(.36,.78),(.826,.642),(.988,-.113),(.64,-.911),(.206,-.62),(.513,.0)]
    a=np.array(points)
    count=len(a)
    t=h*a[None,:,0]*u(.897,1.129,(n,count))
    r=w*a[None,:,1]*u(.773,1.172,(n,count))
    c=.161*np.sin(pi*t)+.491*t*t*u(-.741,.538,(n,1))-.316*r*r+u(-.117,.117,r.shape)
    c[:,0]=0.;c[:,-1]+=.198
    q=t[:,:,None]*d[:,None]+r[:,:,None]*side[:,None]+c[:,:,None]*up[:,None]
    pos=centre[:,None]+reach[:,None]*q
    norm=unit(up[:,None]+.681*q+.276*Y+rng.normal(.0,.181,q.shape))
    tex=np.stack([hue.repeat(number)[:,None]+.062*q[:,:,0],value.repeat(number)[:,None]+.152*q[:,:,1]+u(-.061,.162,r.shape)],2)
    tex[:,0,1]-=.113
    v=vertices(pos,norm,tex,11)
    idx=[[count-1,i,(i+1)%(count-1)]for i in range(count-1)]
    return cells(v.reshape(n,count,9),idx)
def singles(rng,p,d,w,hue,value,count):
    # Little folded spear leaves on the outrunning tips. A paired topology
    # gives the same light a bright face, a narrow fold and a reverse.
    num=len(p)*count
    base=p.repeat(count,axis=0)
    u=unit(d)
    span=w.repeat(count)
    direction=unit(u.repeat(count,axis=0)+rng.normal(0,.744,(num,3)))
    norm=unit(rng.normal(0.,.64,(num,3))+Y)
    side=unit(np.cross(norm,direction));normal=np.cross(direction,side)
    origin=base+span[:,None]*rng.normal(0.,.144,(num,3))
    end=direction*(span*rng.uniform(.815,1.39,num))[:,None]
    ribs=side*(span*rng.uniform(.273,.533,num))[:,None]
    mid=origin+end*rng.uniform(.31,.67,(num,1))
    pts=np.stack([origin,mid-ribs,mid+normal*span[:,None]*.17,mid+ribs,origin+end],1)
    n=unit(normal[:,None]+side[:,None]*np.array([[0.],[-.69],[0.],[.56],[.14]]))
    tex=np.c_[hue.repeat(count),value.repeat(count)+rng.uniform(-.04,.23,num)]
    v=vertices(pts,n,tex[:,None,:],11)
    return cells(v.reshape(num,5,9),[[0,1,2],[2,1,4],[2,4,3],[3,0,2]])

def preserve(rng,z):
    # Walk the inherited nursery's draws to leave the next row of
    # established roots in exactly their registered places.
    n=len(z)*13
    rng.uniform(.56,1.22,n);rng.normal(size=(n,3));rng.uniform([.04,.59],[1.1,.943],size=(n,2))
    rng.uniform(.826,1.17,(n,6,9,1));rng.uniform(-.203,.203,(n,1,1,3))
    if np.min(z)>-25.:
        n*=4
        rng.normal(size=(n,3));rng.uniform(.258,.561,(n,1))
        rng.uniform(.826,1.17,(n,4,7,1));rng.uniform(-.203,.203,(n,1,1,3))
        n*=12
        rng.normal(size=(n,3));rng.uniform(-.103,.105,n)
        n*=2
        rng.normal(size=(n,3));rng.normal(size=(n,3));rng.random((n,1));rng.uniform(.47,1.15,n)
        rng.normal(size=(n,3));rng.uniform(-.076,.076,n);rng.uniform(.02,.276,n)

def breaklight(rng,parts,foot,tip,rad):
    # Wind and room to spread, thin wet shoots stitched into heavier
    # stools. Vary age and breadth from the actual location of the root.
    n=len(foot)
    def stem(a,b,r0,r1,sides=4):
        # Share the seam of each round stem. The closing ring position
        # at 2*pi is its first vertex, including its natural wood UV.
        v,_=limbs(a,b,np.broadcast_to(r0,len(a)),np.broadcast_to(r1,len(a)),sides,12)
        v=np.ascontiguousarray(v.reshape(len(a),2,sides+1,9)[:,:,:sides])
        u=np.arange(sides,dtype='i4')
        j=(u+1)%sides
        side=np.stack([u,j,sides+u,sides+u,j,sides+j],1).reshape(-1,3)
        parts.append(cells(v.reshape(len(a),2*sides,9),side))
    u=rng.uniform
    size=rad*u(.74,1.21,n)
    neck=foot+.58*(tip-foot)
    mid=foot+.413*(neck-foot)+np.sin(foot[:,2]*4.217)[:,None]*X*rad[:,None]*.029
    stem(foot,mid,rad*.089,rad*.065,7)
    stem(mid,neck,rad*.066,rad*.047,6)
    step=9
    i=np.repeat(np.arange(n),step)
    j=np.tile(np.arange(step),n)
    angle=(foot[i,0]*.69+foot[i,2]*.18)+2.39996*j+u(-.317,.32,len(i))
    d=np.c_[np.cos(angle),angle*0.,np.sin(angle)]
    branch=d*size[i,None]
    w=(.951-.571*np.exp(-.69*j)+.117*np.cos(3.11*angle))*u(.711,1.214,len(i))
    base=neck[i]+(foot-neck)[i]*u(.023,.42,(len(i),1))
    base[j==0]=neck
    c=tip[i]+branch*w[:,None]+size[i,None]*(Y*(.831-.993*w)[:,None]-X*(.189+.132*np.sin(foot[i,2]))[:,None])
    c[:,1]+=u(-.28,.31,len(i))*size[i]
    # A high shoot on the windward face stood alone against the light
    # beside the nodding ear. Lay it into the crown. Its complete fork
    # and all the small sprays move with it. The notch is in world space.
    def exposed(r):
        if n!=37:return np.zeros(len(r))
        windward=(r[:,2]+68.52)-.039*(r[:,0]-17.)
        w0=np.clip((2.46-np.abs(windward))/1.57,0.,1.)
        high=np.clip((r[:,1]+7.58-.056*(r[:,0]-17.))/1.29,0.,1.)
        return w0*w0*(3.-2.*w0)*high*high*(3.-2.*high)
    lift=exposed(c)
    c[:,1]-=lift*(.538+.097*np.cos(3.67*angle))
    c[:,2]-=lift*(.194+.117*np.sin(5.13*angle))
    joint=base+.54*(c-base)+rng.normal(size=base.shape)*.087*size[i,None]
    joint[:,1]=np.maximum(joint[:,1]-.071*size[i],base[:,1]+.081)
    stem(base,joint,rad[i]*.028,rad[i]*.016)
    stem(joint,c,rad[i]*(.022+.014*lift),rad[i]*(.012+.018*lift))
    # Spaced bunches leave holes in the crown when the sun peeps through.
    g=4
    k=np.repeat(np.arange(len(c)),g)
    p=unit(rng.normal(size=(len(k),3))-.49*X+.2*Y)
    reach=rad[i[k],None]*np.array([.531,.589,.498])
    end=c[k]+reach*p*u(.32,1.128,(len(k),1))
    high=exposed(end)
    end[:,1]-=high*(.712+.089*p[:,0])
    end[:,2]-=high*.127
    stem(c[k],end,.041+.017*high,.016+.013*high,3)
    hue=.53+.311*np.sin(1.3*foot[i[k],2])+.106*p[:,0]+u(-.146,.252,len(k))
    level=.531+.28*p[:,1]+u(-.173,.236,len(k))
    vol=reach*u(.461,.832,(len(k),3))
    parts.append(whorl(rng,end,vol*.806,hue,level,7))
    f=np.repeat(np.arange(len(k)),3)
    v=unit(rng.normal(size=(len(f),3))-.39*X+.19*Y)
    bud=end[f]+v*reach[f]*u(.539,1.13,(len(f),1))
    bud[:,1]-=.214*exposed(bud)
    stem(end[f],bud,.023,.0083,3)
    light=level[f]+.18*v[:,1]+.021
    parts.append(whorl(rng,bud,vol[f]*.476,hue[f],light,5))
    parts.append(singles(rng,bud,v,np.clip(.128*size[i[k[f]]],.072,.193),hue[f],light,3))
    if n in (16,26,37):
        # Fingertip twigs reaching beyond the compact sprays. Smaller,
        # more numerous glancing planes break the open margin.
        ii=np.repeat(np.arange(len(f)),2 if n!=37 else 1)
        lean=unit(v[ii]+rng.normal(.0,.931,(len(ii),3))-.326*X)
        twig=bud[ii]+lean*rad[i[k[f[ii]]],None]*u(.081,.237,(len(ii),1))
        stem(bud[ii],twig,.008,.002,3)
        parts.append(singles(rng,twig,lean,u(.061,.131,len(ii)),hue[f[ii]],light[ii]+.06,2 if n==37 else 3))
    if n==37:
        # Cluster the new shoots on exposed leaders of the nearest row
        # instead of duplicating their detail in the shaded understorey.
        aux=np.random.default_rng(3826+n)
        branches=rad[i[k]]
        axis=np.maximum(end[:,1],bud[:,1].reshape(-1,3).max(1))
        which=np.argsort(axis-.00148*(end[:,2]+65.)**2)[-310:]
        group=np.ravel(3*which[:,None]+np.arange(3)[None,:])
        def spears(t,pq,vv,sz,hu,light0,count):
            parts.append(singles(aux,pq[t],vv[t],sz[t],hu[t],light0[t],count))
        a0=c[k]+(end-c[k])*aux.uniform(.255,.71,(len(k),1))
        d0=unit(.62*p+aux.normal(.0,.538,p.shape)+Y*.19-.27*X)
        a1=a0+d0*(branches*aux.uniform(.097,.21,len(k)))[:,None]
        stem(a0[which],a1[which],.025,.0081,4)
        width=branches*aux.uniform(.072,.132,len(k))
        spears(which,a0,p,width,hue,level-.181,4)
        spears(which,a1,d0,width*1.14,hue,level-.029,6)
        shoot=end[f]+(bud-end[f])*aux.uniform(.26,.813,(len(f),1))
        w1=branches[f]*aux.uniform(.047,.117,len(f))
        spears(group,shoot,v,w1,hue[f],light-.046,5)
        side=unit(aux.normal(.0,.828,v.shape)+.227*Y-.441*X)
        fresh=bud+side*w1[:,None]*.87
        stem(bud[group],fresh[group],.012,.004,3)
        spears(group,fresh,side,w1*.834,hue[f],light+.058,4)
