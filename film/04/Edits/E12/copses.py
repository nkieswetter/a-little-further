"""Walkable contours, limestone and pantile buildings, pollarded willows,
hawthorn and water. Only the ground is cached by the studio. All static."""
from airkit import *
from watershed import S,land,littoral,K,bend,width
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
def village():
    parts=[]
    for x,z,w,d,h,a,t in data('Eaves'):
        b=spin(a);c=np.array([x,land(x,z)-.24,z])
        parts.append(box_at(c+Y*(.5*h-1.42),[w,h+2.84,d],10,b,t*10.))
        m=h+.32*d
        for side in [-1.,1.]:
            for i in range(2,int(round(w/1.85))+1):
                xx=i*1.85-w*.5-1.41
                parts.append(box_at(c+b@np.array([xx,h-.98,side*(.5*d+.014)]),[.77,1.29,.11],11,b,t))
            half=.52*d
            rt=atan2(m-h,d*.5)
            pts=np.array([[[-w*.526,m,0.],[w*.526,m,0.]],[[-w*.526,h-.026*d,side*d*.55],[w*.526,h-.026*d,side*d*.55]]])
            parts.append(grid(c+pts@b.T,9,pts[:,:,[0,2]]+[t*40.,t],b@unit(np.array([0.,1.,.64*side]))))
            end=np.array([[side*w*.5,h,-d*.5],[side*w*.5,h,d*.5],[side*w*.5,m,0.]])
            parts.append(fan(c+end[:2]@b.T,c+b@end[-1],b@(X*side),10))
        parts.append(box_at(c+Y*m+b@X*(w*.33),[.66,2.51,.77],9,b,t*8.))
        parts.append(box_at(c+Y*(m+1.22)+b@X*(w*.33),[.82,.24,.94],10,b,t*8.))
        # Glazing bars, door, lintel, chimney flaunching, rough plinth and eaves.
        for j in [-1,1]:
            zw=j*(.5*d+.045)
            parts.append(box_at(c+b@np.array([0.,.062,zw]),[w+.046,.357,.16],8,b,t))
            parts.append(box_at(c+b@np.array([0.,h-.036,zw]),[w*1.076,.204,.392],8,b,t))
            parts.append(box_at(c+b@np.array([-.31*w,.72,zw]),[1.11,2.63,.167],8,b,t))
            parts.append(box_at(c+b@np.array([-.31*w,2.07,zw]),[1.342,.19,.22],11,b,t))
            for i in range(2,int(round(w/1.85))+1):
                xx=i*1.85-w*.5-1.41
                if abs(xx+.31*w)<.75:continue
                for yy,lx,ly in [(h-.98,.063,1.354),(h-.966,.865,.054),(h-1.654,1.01,.124),(h-.299,1.01,.134)]:
                    parts.append(box_at(c+b@np.array([xx,yy,zw+.049*j]),[lx,ly,.151],10,b,t))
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
def sprigs(rng,location,bulk,hue,levels):
    n=len(location)
    if n==0:return []
    ans=[]
    for j in range(levels):
        count=12 if j==0 else (31 if j==1 else 86)
        d=unit(rng.normal(size=(n*count,3)))
        e=np.repeat(bulk,count,0);loc=np.repeat(location,count,0)
        tone=np.repeat(hue,count,0)
        pos=loc+e*d*rng.uniform(.68,.978,(n*count,1))
        dim=e*(.367/(1+.35*j))*rng.uniform(.67,1.12,(n*count,1))
        coords=tone+np.stack([rng.uniform(-.086,.082,len(e)),.31*d[:,1]+.146],1)
        ans.append(foliage(rng,pos,dim,coords,4 if j>0 else 5,5))
    return ans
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
def orchard():
    rng=np.random.default_rng(917)
    parts=[]
    x,z,h,r,i,v=data('Orchard').T
    keep=~((i==3)&(abs(x+18.6)<11.67))
    x,z,h,r,i,v=[a[keep] for a in (x,z,h,r,i,v)]
    z[i==3]+=5.83
    h[i==3]=np.minimum(h[i==3]*1.083,6.21)
    base=np.stack([x,land(x,z),z],1)
    p=base.copy();p[:,1]+=h*np.where(i==0,.411,.724)
    coords=np.stack([v+i*1.07,np.zeros_like(h)],1)
    size=np.stack([r,h*np.where(i==0,.554,.337),r*(.63+.54*v)],1)
    near=np.hypot(x,(z-105.)*.84)
    far=(i==0)&(near>194.)
    for sel,lat,lon in [(far,5,4),((i==0)&~far,4,6),(i!=0,6,9)]:
        parts.append(foliage(rng,p[sel],size[sel]*.825,coords[sel]-[0.,.112],lat,lon))
    tall=i>0
    trunks=base[tall];crowns=p[tall];ht=h[tall];radius=r[tall];ct=coords[tall];ty=i[tall]
    knot=trunks+np.stack([ht*.092*np.cos(ht*12.2),ht*.36,ht*.065*np.sin(ht*9.7)],1)
    parts.append(limbs(trunks-Y*.85,knot,ht*.031,ht*.022))
    for k in range(6):
        a=2.4*k+3.1*radius
        size0=rng.uniform(.408,.938,len(a))
        pp=crowns+np.stack([radius*np.cos(a)*size0,ht*rng.uniform(-.149,.163,len(a)),radius*np.sin(a)*size0],1)
        parts.append(limbs(knot-Y*(ht[:,None]*.153),pp,ht*.015,ht*.006,5))
        size1=np.stack([radius*.567,ht*np.where(ty==2,.317,.229),radius*.58],1)
        parts.append(foliage(rng,pp,size1*.79,ct+[.03*k,.042],4,6))
    nearby=(near<134.)|(i==3)
    for k in range(4):
        a=2.4*k+7.11*v[nearby];rr=r[nearby];hh=h[nearby]
        pts=p[nearby]+np.stack([rr*np.cos(a)*.76,hh*rng.uniform(-.211,.182,len(a)),rr*np.sin(a)*.825],1)
        parts.append(foliage(rng,pts,size[nearby]*.514,coords[nearby]+[.095*k,.052],4,5))
    # Pollard whips, outer leaves and spurs in front of the eye over the lip.
    close=(((i==2)&(abs(z)<80.))|((i==3)&(abs(x+16.)<11.)))
    u=base[close];h0=h[close];r0=r[close];uv=coords[close]
    for j in range(17):
        a=rng.uniform(-pi,pi,len(u));f=np.stack([np.cos(a),np.zeros(len(u)),np.sin(a)],1)
        high=u+h0[:,None]*Y*rng.uniform(.72,.991,(len(u),1))+r0[:,None]*f*rng.uniform(.44,1.17,(len(u),1))
        foot=u+h0[:,None]*Y*.4+.12*f
        parts.append(limbs(foot,high,h0*.0057,h0*.0011,4))
        parts.append(foliage(rng,high,size[close]*[.057,.049,.062],uv+[.14,.142],4,5))
        parts.append(spray(rng,high,size[close]*[.096,.144,.089],uv+[.124,.187],11,4,.66))
    # Break the contour at three decreasing scales. The closest hawthorn has
    # a grasp of smaller blades. Distant canopies keep their broad contours.
    radial=np.hypot(1.2*(x+5.),.75*(z-110.))
    face=((i>0)&(radial<186.))|((i==0)&(radial<94.))
    fine=((i>0)&(radial<120.))|((i==3)&(abs(x+19.)<14.))
    close=((i>0)&(radial<69.))|((i==3)&(abs(x+19.)<10.))
    parts.extend(sprigs(rng,p[face],size[face],coords[face],1))
    parts.extend(sprigs(rng,p[fine],size[fine]*1.046,coords[fine],2))
    for mask,spr,leaves,m in [(face,61,3,.131),(fine,184,4,.087),(close,537,5,.055)]:
        parts.append(spray(rng,p[mask],size[mask],coords[mask],spr,leaves,m))
    return stack(parts)
def gravel():
    rng=np.random.default_rng(68)
    x=rng.uniform(-23.,17.,4300);z=rng.uniform(12.,46.,4300)
    y=land(x,z)
    sel=(y>-.08)&(y<.824)
    x=x[sel];z=z[sel];y=y[sel];n=len(x)
    radius=rng.uniform(.024,.089,n)*(1.+.28*np.cos(x*1.82+z))
    center=np.stack([x,y-.004,z],1);dim=np.stack([radius,.524*radius,radius*.731],1)
    return foliage(rng,center,dim,rng.uniform(.0,.99,(n,2)),4,6,13)
def world():
    # Fine central gravel spit, coarser floodplain. No screen-aligned cards.
    x=np.r_[np.arange(-1320.,-360.,13.),np.arange(-360.,-85.,4.),np.arange(-85.,-24.,1.24),np.arange(-24.,18.,.43),np.arange(18.,86.,1.21),np.arange(86.,366.,4.),np.arange(366.,1330.,13.)]
    z=np.r_[np.arange(-1290.,-400.,14.),np.arange(-400.,-140.,5.),np.arange(-140.,2.,1.9),np.arange(2.,52.,.39),np.arange(52.,246.,1.61),np.arange(246.,621.,6.)]
    x,z=np.meshgrid(x,z);h=land(x,z)
    p=np.stack([x,h,z],2)
    fields=grid(p,6,np.stack([z+114.,x-192.],2)*.1)
    # The actual waterline is the section of the bed with the water skin.
    x,z=np.meshgrid(np.linspace(-173.,128.,102),np.r_[np.arange(-713.,-54.,9.),np.arange(-54.,72.,.48),np.arange(72.,248.,2.)])
    water=grid(np.stack([x,x*0,z],2),12,np.stack([-land(x,z),littoral(x,z)],2),Y)
    sky=[]
    wall=np.array([[-1410,690],[-1410,-1410],[1410,-1410],[1410,690]])
    for a,b in zip(wall,np.roll(wall,-1,0)):
        q=np.stack([a,b]);q=np.stack([q[:,0],q[:,0]*0.,q[:,1]],1)
        sky.append(grid(np.stack([q-Y*131.,q+Y*840.]),14))
    sky.append(grid(np.stack([wall[:,0],wall[:,0]*0.+839.,wall[:,1]],1)[[0,1,3,2]].reshape(2,2,3),14))
    return flat(stack([crataegus(np.random.default_rng(1954)),orchard(),village(),gravel(),fields,water,*sky]),S)

