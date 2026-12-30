"""Walkable contours, limestone and pantile buildings, pollarded willows,
hawthorn and water. Only the ground is cached by the studio. All static."""
from airkit import *
from watershed import S,land,littoral,K,bend,width,head
from pathlib import Path
def data(name):return np.load(Path(__file__).with_name(name+'.npy'),allow_pickle=False).astype(float)
def box_at(c,dim,kind,rot,seed=.0):
    h=np.array(dim)*.5
    parts=[]
    for a in range(3):
        for sense in (-1,1):
            n=np.eye(3)[a]*sense
            q,z=np.meshgrid([-1.,1.],[-1.,1.])
            rec=n+q[:,:,None]*np.eye(3)[(a+1)%3]+z[:,:,None]*np.eye(3)[(a+2)%3]
            parts.append(grid(c+(h*rec)@rot.T,kind,np.stack([q*h[(a+1)%3]+seed,z*h[(a+2)%3]],2),rot@n))
    return stack(parts)
def foliage(rng,pos,radii,uv,lat,lon,k=7):
    # Raised knots in the compass of each crown. Imperfect hemispheres
    # share a normal arc, but their bolls reach rather different heights.
    az=np.linspace(0.,TAU,lon+1)[None];el=np.linspace(-1.48,1.49,lat)[:,None]
    b=np.stack(np.broadcast_arrays(np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el)),-1)
    n=len(pos)
    jitter=rng.uniform(.826,1.17,(n,lat,lon+1,1));jitter[:,:,-1]=jitter[:,:,0]
    drift=rng.uniform(-.203,.203,(n,1,1,3))*(b[None,:,:,1:2]+.77)
    c=pos[:,None,None]+radii[:,None,None]*(b*jitter+drift)
    tex=uv[:,None,None]+np.stack([b[:,:,1]*.013,b[:,:,1]*.381],2)
    return batch(c,unit((b*jitter+.63*drift)/radii[:,None,None]),tex,k)
def limbs(a,b,r0,r1,sides=6,k=8):
    e=unit(b-a)
    s=unit(np.cross(e,[.969,.131,.044]));u=np.cross(e,s)
    t=np.linspace(0.,TAU,sides+1)
    n=s[:,None]*np.cos(t)[None,:,None]+u[:,None]*np.sin(t)[None,:,None]
    p=np.stack([a[:,None]+n*r0[:,None,None],b[:,None]+n*r1[:,None,None]],1)
    return batch(p,n[:,None],p[:,:,:,[0,1]],k)
def spray(rng,center,size,tone,count,groups,scale):
    # Each spray has a short leader and a family of lanceolate or
    # broadly ovate leaves. No camera or screen basis in their construction.
    def rep(a,n):return np.repeat(a,n,axis=0)
    centers=rep(center,count)
    sizes=rep(size,count)
    tones=rep(tone,count)
    n=len(centers)
    d=unit(rng.normal(size=(n,3)))
    d[:,1]=d[:,1]*.896+.108
    len0=np.linalg.norm(d,axis=1)
    d=d/len0[:,None]
    bulge=.945+.081*np.sin(6.49*d[:,0]+2.1*tones[:,0])+ .077*np.sin(9.5*d[:,2]-4.87*d[:,1])+rng.uniform(-.103,.105,n)
    goal=centers+sizes*d*bulge[:,None]
    origins=rep(goal,groups);directions=rep(d,groups)
    ss=rep(sizes,groups);tc=rep(tones,groups)
    nn=len(origins);rngvec=rng.normal(size=(nn,3))
    willow=((tc[:,0]>2.125)&(tc[:,0]<3.19)).astype(float)
    tang=unit(rngvec+.391*directions-Y*willow[:,None]*.9)
    sph=unit(np.cross(tang,unit(rng.normal(size=(nn,3)))))
    breadth=(.226+.24*rng.random((nn,1)))*(1.-.47*willow[:,None])
    length=(scale*ss.mean(1)*rng.uniform(.47,1.15,nn))[:,None]
    a=origins+.097*length*tang+rng.normal(size=(nn,3))*.152*length
    aim=tang*length
    b=a+aim*.35
    s=sph*length*breadth
    q=np.stack([a-.14*aim,b-s,b+s,a+.921*aim],1)
    normal=unit(directions+.66*tang+.427*sph)
    tex=tc+np.stack([rng.uniform(-.076,.076,nn),directions[:,1]*.42+rng.uniform(.02,.276,nn)],1)
    v=vertices(q,normal[:,None],tex[:,None],4)
    f=np.arange(nn,dtype='i4')[:,None]*4+np.array([0,1,2,2,1,3],dtype='i4')
    return v,f.reshape(-1,3)
def crataegus(rng):
    # The one hedge we skim. From the knuckle of a laid branch the new
    # leaders form unequal fans. Highlights sit on the actual terminal leaves.
    x,z,h,r,i,v=data('Orchard').T
    idx=(i==3)&(abs(x+18.6)<11.67)
    x=x[idx];z=z[idx]+5.49;h=h[idx];v=v[idx]
    root=np.stack([x,land(x,z)-.41,z],1)
    knot=root+np.stack([.49*np.sin(x*12.),1.62+.436*v,.63*np.cos(41.*x)],1)
    p=[limbs(root,knot,h*.028,h*.017)]
    # Keep the tallest two leaders on the far side of the wing's pass.
    a=np.repeat(knot,15,0)
    rr=np.repeat(root,15,0);n=len(a)
    az=np.arange(n)*2.39996+np.repeat(v,15)*.839
    dist=rng.uniform(.56,1.67,n)
    b=rr+np.stack([np.cos(az)*dist,np.repeat(h,15)*rng.uniform(.651,1.041,n),np.sin(az)*dist],1)
    b[:,1]=np.minimum(46.46,b[:,1]+1.28*np.exp(-((b[:,0]+18.)/2.06)**2))
    c=(a+b)*.5+rng.uniform(-.38,.381,b.shape)
    p.extend([limbs(a,c,np.full(n,.059),np.full(n,.036),5),limbs(c,b,np.full(n,.038),np.full(n,.014),5)])
    d=b-c
    tone=np.stack([rng.uniform(.23,1.34,n),rng.uniform(-.23,.03,n)],1)
    p.append(foliage(rng,c,np.tile([.612,.914,.672],(n,1)),tone,6,8))
    p.append(foliage(rng,b-.21*d,np.tile([.455,.636,.521],(n,1)),tone,6,8))
    a=c.repeat(9,0)+d.repeat(9,0)*rng.uniform(.24,.981,(9*n,1))
    direction=unit(rng.normal(size=a.shape)+np.array([.16,.86,.093]))
    ends=a+direction*rng.uniform(.68,1.19,(len(a),1))
    ends[:,1]=np.minimum(ends[:,1],47.16)+.13*np.sin(ends[:,0]*29.33)
    p.append(limbs(a,ends,np.full(len(a),.0155),np.full(len(a),.0052),4))
    dim=rng.uniform(.127,.276,(len(a),3));dim[:,1]*=1.37
    col=tone.repeat(9,0)+rng.uniform(.0,.311,(len(a),2))
    p.append(foliage(rng,ends,dim,col-[.0,.136],4,5))
    p.append(spray(rng,ends,dim,col,12,3,.461))
    # Bent wood backs, flecked by last year's dark hips
    high=ends[:,1]>45.13
    a=ends[high];arms=(a[:,None]+rng.normal(size=(len(a),4,3))*.196+Y*.136).reshape(-1,3)
    p.append(limbs(a.repeat(4,0),arms,np.full(len(arms),.0065),np.full(len(arms),.0024),4))
    p.append(spray(rng,arms,dim[high].repeat(4,0)*.42,col[high].repeat(4,0)+[.08,.114],9,4,.793))
    return stack(p)
def margin(rng):
    # Detached curtains of roots beneath the cut soil, bare chalk inside,
    # with runners on the beach instead of a continuous gravel border.
    from bough import clouds,singles
    u=rng.uniform
    parts=[]
    for side,low,high in [(-1.,-13.,34.),(1.,-40.,-23.5),(-1.,36.,49.)]:
        z0=u(low,high,67)
        # Work along the actual wetted contour, independently of triangulation.
        x0=bend(z0)+side*width(z0)-(head(z0) if side>0 else 0.)
        samples=x0[:,None]+side*np.linspace(-3.51,3.5,58)
        h=land(samples,z0[:,None])
        j=np.argmax(h>.217,1)
        cut=samples[np.arange(len(j)),j]
        ids=rng.integers(0,len(j),len(j)*6)
        x=cut[ids];z=z0[ids]+rng.normal(0.,.34,len(ids))
        at=x+side*u(.46,1.38,len(x))
        a=np.c_[at,land(at,z)-.03,z]
        elbow=np.c_[x-side*.077,land(at,z)*.81,z+u(-.18,.19,len(x))]
        foot=np.c_[x-side*u(.0,.651,len(x)),u(-.22,.151,len(x)),z+u(-.277,.274,len(x))]
        radius=.009+.051*rng.random(len(x))**1.7
        parts.append(limbs(a,elbow,radius*1.42,radius,5))
        parts.append(limbs(elbow,foot,radius,.13*radius,4))
        right=foot+Z*u(-.38,.38,(len(x),1))+.051*Y
        parts.append(limbs(elbow*.53+foot*.47,right,radius*.43,.006+radius*.021,3))
        higher=a+Y*.146+X*side*.13
        broad=clouds(rng,higher,u(.133,.487,higher.shape),u(.71,1.28,len(x)),u(-.21,.16,len(x)))
        if side<0.:
            parts.append(broad)
        else:
            # Close detail over this lip. The same root positions and
            # extents, but retain light through sprays and their stems.
            from bough import whorl
            r=np.random.default_rng(19147)
            reach=np.ptp(broad[0][:,:3].reshape(len(a),-1,3),axis=1)*.427
            group=np.repeat(np.arange(len(a)),4)
            frond=unit(r.normal(size=(len(group),3))+Y*.41)
            lip=higher[group]+frond*reach[group]
            stem=a[group]-(.11*Y)
            parts.append(limbs(stem,lip,np.full(len(lip),.014),np.full(len(lip),.0051),3))
            shade=r.uniform(-.084,.103,len(lip))
            dye=r.uniform(.61,1.51,len(lip))
            parts.append(whorl(r,lip,.849*reach[group],dye,shade,6))
            parts.append(singles(r,lip,frond,r.uniform(.067,.163,len(lip)),dye,shade,5))
        parts.append(singles(rng,higher,higher-elbow,u(.053,.164,len(x)),u(.61,1.27,len(x)),u(-.24,.157,len(x)),6))
    # Small sedge congregations near retained moisture, split by old runs.
    # Several ancestral hummocks. A chewed edge, a scar of bare stones
    # between them, a few slow rushes on the wet side, ends downwind.
    z0=np.array([8.2,9.45,12.06,12.3,14.6,17.79,17.94,18.64,20.27,23.1,23.34,26.22,26.76,30.5,31.7])
    x0=bend(z0)+width(z0)-head(z0)+np.array([2.02,2.3,2.21,2.64,3.14,3.91,3.47,3.92,3.83,2.88,2.46,1.32,1.1,1.24,1.])
    idx=np.repeat(np.arange(len(x0)),rng.integers(33,89,len(x0)))
    dx=rng.normal(0.,.301,len(idx));dz=rng.normal(0.,.326,len(idx))
    x=x0[idx]+dx;z=z0[idx]+dz-.376*dx
    y=land(x,z)
    sel=(y<.787)&(y>-.037)
    a=np.c_[x[sel],y[sel]-.041,z[sel]]
    h=(.46+.21*np.cos(4.1*idx[sel]))*np.exp(-.386*(dx[sel]**2+dz[sel]**2))
    p=a.repeat(7,0);size=h.repeat(7)*u(.34,1.29,len(p))
    angle=u(.0,TAU,len(p))
    d=np.c_[np.cos(angle),angle*0.,np.sin(angle)]
    out=d*size[:,None]*u(.27,1.04,(len(p),1))
    mid=p+size[:,None]*.667*Y+.341*out
    end=p+size[:,None]*Y+out-X*size[:,None]*.287
    w=np.cross(d,Y)*u(.013,.034,(len(p),1))
    pts=np.stack([p-.741*w,p+.74*w,mid-w,mid+w,end],1)
    n=unit(d[:,None]+rng.normal(0.,.294,pts.shape)+np.array([.039,.022,.36,.39,.82])[None,:,None]*Y)
    uv=np.empty((len(p),5,2),float)
    uv[:,:,0]=u(.267,1.368,(len(p),1));uv[:,:,1]=np.array([-.6,-.6,-.1,.0,.3])+u(-.13,.18,(len(p),1))
    from bough import cells
    parts.append(cells(vertices(pts,n,uv,4).reshape(len(p),5,9),[[0,1,2],[2,1,3],[2,3,4]]))
    # Plume tips emerging from the heart of the oldest clumps.
    sel=(size>.61)&(rng.random(len(p))<.28)
    base=mid[sel];q=base+.316*(end[sel]-base)+Y*size[sel,None]*.573
    parts.append(limbs(base,q,np.full(len(q),.008),np.full(len(q),.005),3))
    parts.append(limbs(q,q+(q-base)*.254,np.full(len(q),.023),np.full(len(q),.013),4))
    # A small reserve of real graded cobbles. Most of the wet beach stays
    # under the water surface. Near sun and splashline chip their top edges.
    x=u(-19.,7.,25850);z=u(12.,34.,len(x));y=land(x,z)
    sel=(y>-.032)&(y<.234)
    x=x[sel];z=z[sel];y=y[sel]
    radius=.023+.103*rng.random(len(x))**2.3
    p=np.c_[x,y-.008,z]
    s=np.c_[radius,.59*radius,radius*u(.52,1.126,len(x))]
    parts.append(clouds(rng,p,s,u(.15,.82,len(x)),u(.04,.7,len(x)),13,6))
    return parts
def world():
    from bough import growth
    from farm import homesteads,farm
    from watershed import head
    # More samples on the exposed spit, lip and landing strip, no second terrain.
    x=np.r_[np.arange(-1320.,-360.,14.),np.arange(-360.,-90.,5.),np.arange(-90.,-48.,1.17),np.arange(-48.,-19.,.388),np.arange(-19.,14.,.267),np.arange(14.,76.,1.126),np.arange(76.,366.,4.8),np.arange(366.,1330.,13.)]
    z=np.r_[np.arange(-1290.,-400.,16.),np.arange(-400.,-140.,6.),np.arange(-140.,-45.,1.76),np.arange(-45.,-19.,.31),np.arange(-19.,11.,.477),np.arange(11.,34.,.243),np.arange(34.,76.,.989),np.arange(76.,246.,1.46),np.arange(246.,621.,6.)]
    x,z=np.meshgrid(x,z);h=land(x,z)
    p=np.stack([x,h,z],2)
    fields=grid(p,6,np.stack([z+114.,x-192.],2)*.1)
    x,z=np.meshgrid(np.r_[np.arange(-191.,-55.,3.25),np.arange(-55.,17.,.524),np.arange(17.,158.,4.)],np.r_[np.arange(-713.,-57.,9.),np.arange(-57.,44.,.44),np.arange(44.,248.,2.)])
    water=grid(np.stack([x,x*0,z],2),12,np.stack([-land(x,z),littoral(x,z)],2),Y)
    sky=[]
    wall=np.array([[-1410,690],[-1410,-1410],[1410,-1410],[1410,690]])
    for a,b in zip(wall,np.roll(wall,-1,0)):
        q=np.stack([a,b]);q=np.stack([q[:,0],q[:,0]*0.,q[:,1]],1)
        sky.append(grid(np.stack([q-Y*131.,q+Y*840.]),14))
    sky.append(grid(np.stack([wall[:,0],wall[:,0]*0.+839.,wall[:,1]],1)[[0,1,3,2]].reshape(2,2,3),14))
    # This camera banks away from the farmland. Keep the full fields,
    # charts, shore, homes and sky and an apron beyond the widest lens.
    # Use the stand locations and ordinal seeds from 04 exactly. This is
    # done once, for this whole shot. No turning off things mid-flight.
    parts=[fields,water,*sky]
    parts.extend(homesteads(data('Yards'),box_at,limbs))
    parts.extend(farm(box_at,limbs))
    for v0,t0 in growth(data('Alder'),limbs,np.random.default_rng(1687)):
        x,y,z=v0[:,:3].T
        need=(x>-97.)&(x<182.)&(z>-286.)&(z<31.25)
        if np.all(need):
            parts.append((v0,t0))
        elif np.any(need):
            pick=t0[need[t0].any(1)]
            use=need.copy();use[pick.ravel()]=True
            if len(pick):parts.append((v0[use],np.cumsum(use,dtype=np.int32)[pick]-1))
    parts.extend(margin(np.random.default_rng(20416)))
    return flat(stack(parts),S)
