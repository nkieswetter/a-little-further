"""Fixed plants and the sloping field. Blades are ruled, individually
tapered surfaces with their own roots, margins and bent spines. Neither
seed heads nor their leaves have a camera axis."""
from airkit import *
from hill import S,KEY,REFERENCE,groundY,lair,HERO,fade as spread
from pathlib import Path
def terrain():
    x=np.r_[-601.,-410.,np.linspace(-320.,-23.,83),np.linspace(-22.62,13.,287),np.linspace(13.6,336.,71),519.]
    z=np.r_[-540.,np.linspace(-365.,-80.,97),np.linspace(-79.713,18.,673),np.linspace(19.,369.,92),514.]
    x,z=np.meshgrid(x,z)
    h=groundY(x,z)
    p=np.stack([x,h,z],-1)
    floor=grid(p,7,np.stack([z+34.,x+4.],-1))
    a,e=np.meshgrid(np.linspace(0.,TAU,55),np.linspace(-.269,1.568,27))
    sphere=np.stack([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)],-1)
    return [floor,grid(sphere*830.,14,sphere[:,:,:2],-sphere)]
def seedbed(row):
    x,z,h,theta,shade,wind,k=row.T
    return np.stack([x,groundY(x,z)-.024,z],1)
def fanLeaves(rng,row,m):
    nrow=len(row)
    roots=seedbed(row)
    g=np.repeat(row,m,0)
    q=np.repeat(roots,m,0)
    n=len(q)
    x,z,h,theta,shade,wind,k=g.T
    angle=theta+np.tile(np.arange(m),nrow)*2.3996+rng.uniform(-.47,.47,n)
    stalk=unit(np.stack([np.cos(angle),angle*.0,np.sin(angle)],1))
    hook=np.clip(rng.normal(.41,.297,n),-.23,1.75)
    height=h*rng.uniform(.67,1.37,n)
    start=q+stalk*rng.uniform(.0,.083,(n,1))
    end=stalk*(height*hook)[:,None]
    sway=np.stack([height*(.135+.54*wind),height, height*(-.061+.09*wind)],1)
    # Four stations, two edges and normals from the local fold.
    u=np.array([0.,.416,.778,1.])[None,:,None]
    p=start[:,None]+sway[:,None]*u+end[:,None]*u**2
    p[:,:,1]-=u[:,:,0]**3*(hook*height*.521)[:,None]
    lap=.528*rng.uniform(-1.,1.,size=(n,1))+.487
    angle=angle[:,None]+lap*u[:,:,0]+.237*np.sin(2.64*theta[:,None]+u[:,:,0]*3.)
    side=np.stack([np.sin(angle),u[:,:,0]*.107*np.sin(angle*.8),-np.cos(angle)],-1)
    up=unit(np.gradient(p,axis=1))
    nor=unit(np.cross(side,up))
    waist=rng.uniform(.0031,.0118,n)*(1.06+.286*(k<1))
    span=waist[:,None,None]*np.array([.531,1.,.681,.026])[None,:,None]
    strip=np.stack([p-side*span,p+side*span],2)
    normals=unit(np.stack([nor-.37*side,nor+.37*side],2)+Y*.175)
    # Each blade has a natural green/ochre value, a height and a signed margin.
    value=shade+.13*np.sin(theta*3.14+1.6*angle[:,0])+.12*wind
    umap=value[:,None,None]+np.array([-2.,2.])[None,None,:]*.0
    uv=np.stack(np.broadcast_arrays(umap,u+.0*umap),-1)
    return batch(strip,normals,uv,8)
def tubeBatch(q,seed,r,slot,count=4):
    direct=unit(np.gradient(q,axis=1))
    side=unit(np.cross(direct,[.821,.013,.427]))
    other=np.cross(direct,side)
    a=np.linspace(.0,TAU,count+1)[None,None,:,None]
    norm=np.cos(a)*side[:,:,None]+np.sin(a)*other[:,:,None]
    stalk=q[:,:,None]+r[:,:,None,None]*norm
    u=np.linspace(.0,1.,len(direct[0]))
    uv=np.stack(np.broadcast_arrays(seed[:,None,None],u[None,:,None]+a[0,:,:,0]*.0001),-1)
    return batch(stalk,norm,uv,slot)
def tops(rng,rows,p):
    x,z,h,theta,tone,wind,k=rows.T
    n=len(rows)
    # Jointed culms, awns, full seed and side branch. Compact near the apex.
    height=h*rng.uniform(1.37,2.17,n)+.163
    crown=np.exp(-((x+3.89)/.89)**2-((z+6.91)/4.41)**2)
    height+=crown*rng.uniform(.074,.417,n)
    height=np.minimum(1.087,height)
    height*=.36+.64*spread(.17,1.733,np.hypot(x-HERO[0],z-HERO[1]))
    t=np.array([.0,.289,.637,.817,.921,1.])[None,:,None]
    a=np.stack([.226*np.cos(theta)+.411*wind+ .044,np.ones(n),.136*np.sin(theta)],1)*height[:,None]
    bend=np.stack([.133*np.cos(theta)+.148*wind,.097*np.sin(theta),-.046+.083*np.sin(1.17*theta)],1)
    stalk=seedbed(rows)[:,None]+a[:,None]*t+bend[:,None]*t**3
    width=rng.uniform(.00119,.00278,(n,1))
    p.append(tubeBatch(stalk,tone,width*(1.-.562*t[:,:,0]),9,4))
    head=rng.uniform(.049,.143,n)
    tangent=unit(a+3.*bend)
    tip=stalk[:,-1]
    e=unit(np.cross(tangent,X))
    b=np.cross(e,tangent)
    # Upright and nodding grains grow from the rachis in opposed pairs.
    q=11
    axis=np.linspace(.0,.932,q)[None,:,None]
    angle=theta[:,None,None]+np.arange(q)[None,:,None]*2.88
    side=np.sin(angle)*b[:,None]+np.cos(angle)*e[:,None]
    wide=np.cross(tangent[:,None],side)
    start=tip[:,None]+head[:,None,None]*(axis-.963)*tangent[:,None]
    out=side*(1.-.612*axis)*rng.uniform(.0067,.0216,(n,1,1))
    dt=tangent[:,None]*head[:,None,None]*.296
    a1=out+dt
    peak=start+a1
    w=wide*rng.uniform(.0023,.00513,(n,1,1))
    norm=unit(np.cross(wide,a1))
    seed=np.stack([np.stack([start-.137*w,start+.167*w],2),np.stack([start+.527*a1-w,start+.527*a1+w],2),
        np.stack([peak-.026*w,peak+.031*w],2)],2).reshape(-1,3,2,3)
    uv=np.stack(np.broadcast_arrays(np.repeat(tone,q)[:,None,None],np.array([.005,.54,1.])[None,:,None]),-1)
    p.append(batch(seed,norm.reshape(-1,1,1,3),uv,10))
    # A handful are crowned by longer, hairlike awns.
    sel=np.where((x<-2.93)&(abs(z+6.)<9.))[0]
    if len(sel):
        a2=peak[sel];w=w[sel]*.061
        hairEnd=a2+out[sel]*.352+dt[sel]*1.78
        hair=np.stack([np.stack([a2-w,a2+w],2),np.stack([hairEnd-w*.167,hairEnd+w*.167],2)],2).reshape(-1,2,2,3)
        p.append(batch(hair,norm[sel].reshape(-1,1,1,3),uv.reshape(n,q,3,1,2)[sel,:,:2].reshape(-1,2,1,2),10))
def coppice(rng,parts):
    from copses import foliage,limbs,spray
    # Cultivated hazels on the crest. A lower patch at the foot gives
    # scale to the last, downward turn of the lens.
    for a,b,c,d,n in [(-36.,11.,-22.,45.,16),(15.,-77.,26.,14.,37),(-61.,-131.,95.,-101.,47),(-28.,32.,54.,51.,26)]:
        t=rng.uniform(.0,1.,n)
        x=a+(c-a)*t+rng.normal(size=n)*2.39
        z=b+(d-b)*t+rng.normal(size=n)*1.93
        rad=rng.uniform(1.073,2.881,n)
        tall=np.where(z>8.,.741,1.)
        rad*=tall
        foot=np.stack([x,groundY(x,z)-.207,z],1)
        tip=foot+(Y+.13*rng.normal(size=(n,3)))*rad[:,None]*1.574
        parts.append(limbs(foot,tip,rad*.062,rad*.028,7,12))
        m=13
        cen=np.repeat(tip,m,0)
        size=np.repeat(rad,m)*rng.uniform(.56,1.22,n*m)
        rand=unit(rng.normal(size=cen.shape))
        clump=cen+rand*size[:,None]*.732
        roots=np.repeat(.66*tip+.34*foot,m,0)
        parts.append(limbs(roots,clump,size*.021,size*.007,4,12))
        uv=rng.uniform([.04,.59],[1.1,.943],size=(len(cen),2))
        dims=size[:,None]*[.617,.514,.563]
        parts.append(foliage(rng,clump,dims,uv,6,8,11))
        if np.min(z)>-25.:
            # Break up the outline through several orders of drooping leaves.
            bud=np.repeat(clump,4,0)+unit(rng.normal(size=(len(clump)*4,3)))*np.repeat(dims,4,0)*.87
            d2=np.repeat(dims,4,0)*rng.uniform(.258,.561,(len(bud),1))
            u2=np.repeat(uv,4,0)*[1.04,1.047]
            parts.append(foliage(rng,bud,d2,u2,4,6,11))
            v,f=spray(rng,bud,d2,u2,12,2,.731)
            v[:,8]=11
            parts.append((v,f))
        else:
            # Downstream grove. Split the blocky distant crowns into
            # clusters and separate sprays without moving the original roots.
            cascade=np.random.default_rng(357+n)
            under=foot+(tip-foot)*.363+Y*.214
            pith=np.repeat(under,5,0)
            slip=np.repeat(rad,5)[:,None]
            tips=pith+unit(cascade.normal(size=pith.shape))*slip*[.579,.35,.597]+Y*slip*.287
            parts.append(limbs(pith,tips,slip[:,0]*.034,slip[:,0]*.013,5,12))
            mass=slip*cascade.uniform(.34,.646,(len(tips),1))*[.921,.853,.734]
            inks=cascade.uniform([.04,.52],[1.04,1.02],(len(tips),2))
            parts.append(foliage(cascade,tips,mass,inks,5,7,11))
            u0,f0=spray(cascade,tips,mass,inks,11,2,.645)
            u0[:,8]=11
            parts.append((u0,f0))
            bud=np.repeat(clump,4,0)+unit(cascade.normal(size=(len(clump)*4,3)))*np.repeat(dims,4,0)*.94
            d2=np.repeat(dims,4,0)*cascade.uniform(.215,.47,(len(bud),1))
            u2=np.repeat(uv,4,0)*[1.058,1.087]
            parts.append(foliage(cascade,bud,d2,u2,4,6,11))
            v,f=spray(cascade,bud,d2,u2,9,2,.793)
            v[:,8]=11
            parts.append((v,f))
def stars(rng,row,parts):
    # Clusters of wild carrot and a few ragged knapweeds on the tramline.
    # The pale dots are loose umbels, not a mottled layer over the ground.
    x,z,h,angle,shade,wind,g=row.T
    n=len(x)
    t=np.array([.0,.431,.859,1.])[None,:,None]
    a=np.stack([np.cos(angle)*.176,.261+.632*h,np.sin(angle)*.137],1)
    b=np.stack([wind+.061,.037*np.sin(angle),-.043+.06*wind],1)
    stem=seedbed(row)[:,None]+t*a[:,None]+b[:,None]*t*t
    parts.append(tubeBatch(stem,shade,.0015*(1.-.476*t[:,:,0]+0.*x[:,None]),9))
    count=9
    m=np.arange(count)
    phase=m[None]*2.4+angle[:,None]
    u=np.cos(phase);v=np.sin(phase)
    ray=np.stack([u,np.full_like(v,.6),v],2)
    axis=np.stack([-v,.0*u,u],2)
    tip=stem[:,-1]
    val=np.sqrt((m+.1)/count)*.034
    cyan=np.where(np.cos(3.119*x+.63*z)>-.63,2.42,3.78)
    apex=tip[:,None]+ray*val[None,:,None]
    flower=apex+Y*(.029-.53*val[None,:,None])+ray*.003
    origins=np.broadcast_to(tip[:,None],apex.shape)
    k=np.stack([origins-.0004*axis,origins+.0004*axis,flower-.00034*axis,flower+.00034*axis],2).reshape(-1,2,2,3)
    hue=np.repeat(cyan,count)
    uv=np.stack((hue,np.ones_like(hue)),1)
    parts.append(batch(k,unit(ray).reshape(-1,1,1,3),uv[:,None,None,:],10))
    # Five little lobes at the end of each ray.
    for i in range(4):
        phi=TAU*i/4.+.34
        a0=(ray*cos(phi)+axis*sin(phi))
        side=(axis*cos(phi)-ray*sin(phi))
        q=flower+a0*.0043
        petal=np.stack([flower-.0015*side,flower+.0015*side,q+.002*Y-.0041*side,q+.002*Y+.0041*side],2)
        parts.append(batch(petal.reshape(-1,2,2,3),unit(Y-.43*a0).reshape(-1,1,1,3),uv[:,None,None,:],10))
def ground():
    rng=np.random.default_rng(412)
    p=terrain()
    row=np.load(Path(__file__).with_name('Bindweed.npy'),allow_pickle=False).astype(float)
    for group,m in enumerate((9,12,11,11)):
        r=row[row[:,-1]==group]
        for i in range(0,len(r),1431):
            p.append(fanLeaves(rng,r[i:i+1431],m))
    prob=rng.uniform(.0,1.,len(row))
    prominent=(np.abs(row[:,0]+3.8)<2.07)&(row[:,1]<1.)&(row[:,1]>-16.6)
    selected=row[prob<np.array([.093,.143,.087,.074])[row[:,-1].astype(int)]+.286*prominent]
    tops(rng,selected,p)
    cap=(np.sin(row[:,0]*1.72+row[:,1]*.829)>.462)&(np.cos(row[:,1]*.911)>.198)&(row[:,1]>-59.)
    pick=row[cap & (rng.random(len(row))<.188)]
    stars(rng,pick[:523],p)
    coppice(rng,p)
    v,f=stack(p)
    v[:,:3]=(v[:,:3]-REFERENCE)/S
    return v,f

