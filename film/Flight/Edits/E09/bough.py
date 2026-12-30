"""Interrupted crowns. A recurring fork topology, in trunk local coordinates.
Build the arrays only for the static world. No camera cards. The wide oak,
the willows, ash and the hedge do not share a silhouette or the same habit."""
from airkit import *
from watershed import land,K,step
from pathlib import Path
def cells(v,tri):
    count,width=v.shape[:2]
    f=(np.arange(count,dtype=np.int32)[:,None,None]*width+np.asarray(tri,dtype=np.int32))
    return v.reshape(-1,9),f.reshape(-1,3)
def clouds(rng,p,size,hue,value,k=7,steps=7):
    # A broken, tilted umbrella. A little dark underneath, raised among
    # the new leaves, low over the void between two tributary branches.
    count=len(p)
    start=rng.uniform(0.,TAU,(count,1))
    a=start+TAU*(np.arange(steps)[None]+rng.uniform(-.259,.249,(count,steps)))/steps
    rad=rng.uniform(.622,1.253,(count,steps))
    plate=np.stack([np.cos(a)*rad,rng.uniform(-.457,.359,a.shape),np.sin(a)*rad],2)
    q=np.empty((count,steps+2,3),float);q[:,1:-1]=plate
    q[:,(0,-1),:]=rng.uniform(-.37,.37,(count,2,3))
    q[:,0,1]=rng.uniform(.733,1.19,count)
    q[:,-1,1]=rng.uniform(-.89,-.39,count)
    reach=size[:,None]
    normals=unit((q+np.array([.0,.184,.0]))/np.maximum(.034,reach))
    local=p[:,None]+q*reach
    tex=np.empty((count,steps+2,2),np.float32)
    tex[:,:,0]=hue[:,None]+q[:,:,0]*.012
    tex[:,:,1]=value[:,None]+q[:,:,1]*.25
    v=vertices(local,normals,tex,k).reshape(count,steps+2,9)
    ts=[]
    for i in range(steps):
        j=1+(i+1)%steps
        ts.extend([[i+1,0,j],[j,steps+1,i+1]])
    return cells(v,ts)
def whorl(rng,p,size,hue,value,lobes,turns=2):
    # The woody end remains common. Each fan curls around it on an
    # independent axis. Fold every lobe into a little valley of its own.
    m=len(p);n=m*turns;steps=2*lobes
    up=unit(rng.normal(0.,.82,(n,3))+Y*.68)
    e=unit(np.cross(up,[.395,.557,.84]));f=np.cross(up,e)
    start=rng.uniform(0.,TAU,(n,1))
    a=start+TAU*(np.arange(steps)[None]+rng.uniform(-.318,.311,(n,steps)))/steps
    shaft=np.cos(a)[:,:,None]*e[:,None]+np.sin(a)[:,:,None]*f[:,None]
    reach=rng.uniform(.71,1.27,a.shape)
    reach[:,1::2]*=rng.uniform(.29,.668,(n,lobes))
    rise=rng.uniform(-.638,.678,a.shape)
    rise[:,1::2]*=.471
    offset=(shaft*reach[:,:,None]+rise[:,:,None]*up[:,None])
    q=np.zeros((m,1+turns*steps,3));q[:,1:]=offset.reshape(m,turns*steps,3)
    normal=unit(q+rng.normal(0.,.256,q.shape)+Y*.397)
    tex=np.empty((m,1+turns*steps,2),np.float32)
    tex[:,:,0]=hue[:,None]+.063*q[:,:,0]
    tex[:,:,1]=value[:,None]+.214*q[:,:,1]+rng.uniform(-.046,.167,tex.shape[:2])
    tex[:,0,1]-=.171
    v=vertices(p[:,None]+q*size[:,None],normal,tex,7)
    ts=[]
    for j in range(turns):
        s=j*steps+1
        for i in range(steps): ts.append([0,s+i,s+(i+1)%steps])
    return cells(v.reshape(m,1+turns*steps,9),ts)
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
    end=direction*(span*rng.uniform(.73,1.84,num))[:,None]
    ribs=side*(span*rng.uniform(.17,.517,num))[:,None]
    mid=origin+end*rng.uniform(.31,.67,(num,1))
    pts=np.stack([origin,mid-ribs,mid+normal*span[:,None]*.17,mid+ribs,origin+end],1)
    n=unit(normal[:,None]+side[:,None]*np.array([[0.],[-.69],[0.],[.56],[.14]]))
    tex=np.c_[hue.repeat(count),value.repeat(count)+rng.uniform(-.04,.23,num)]
    v=vertices(pts,n,tex[:,None,:],4)
    return cells(v.reshape(num,5,9),[[0,1,2],[2,1,4],[2,4,3],[3,0,2]])
def growth(stock,limbs,rng):
    x,z,h,r,kind,seed=stock.T
    floor=land(x,z)
    pos=np.stack([x,floor,z],1)
    address=np.hypot((x+5.)*1.18,(z-98.)*.86)
    bend=(abs(x+14.)<38.)&(z<38.)&(z>-67.)
    near=((address<82.)&(z<137.)&(abs(x)<53.))|bend|((x>27.)&(x<37.)&(z>-11.)&(z<18.))
    middle=(address<186.)|(bend&(z<-67.))
    tall=(kind!=0.)&(kind!=3.)
    hedge=(kind==0.)
    parts=[]
    def unit_stem(p,q,w,n,sides=4):
        parts.append(limbs(p,q,np.broadcast_to(w,len(p)),np.broadcast_to(n,len(p)),sides))
    def broad(face,arms,leaders,grade):
        # Reuse three crooked pieces per trunk. Attitude is biased inland
        # on the pasture trees and over water on the shaved willow heads.
        u=pos[face];hh=h[face];rr=r[face];g=kind[face];v=seed[face]
        n=len(hh)
        if not n:return
        willow=g==2;oak=g==4
        b=np.where(willow,.344+.081*v,np.where(oak,.263,.242+.167*v))
        fall=np.where(u[:,0]<-23.,1.,-1.)
        lee=unit(np.stack([np.where(willow,fall,np.sin(9.*v)*.92-.32),0.*v,.48*np.cos(21.*v)+.083],1))
        drift=lee*hh[:,None]*np.where(willow,.168,np.where(oak,.056,.11))[:,None]
        start=u-.442*Y
        neck=u+hh[:,None]*b[:,None]*Y+drift*.737
        mid=u+.48*(neck-u)+rng.uniform(-.029,.029,(n,3))*hh[:,None]
        trunk=hh*np.where(willow,.057,np.where(oak,.054,.027))
        unit_stem(start,mid,trunk*1.38,trunk,4+grade)
        unit_stem(mid,neck,trunk,trunk*np.where(willow,1.32,.78),4+grade)
        if grade==2:
            feet=u.repeat(5,0)
            a=np.arange(len(feet))*2.39996+rng.uniform(-.59,.47,len(feet))
            roots=feet+np.stack([np.cos(a),0.*a,np.sin(a)],1)*(trunk.repeat(5)*rng.uniform(1.26,3.05,len(feet)))[:,None]
            roots[:,1]=land(roots[:,0],roots[:,2])-rng.uniform(.059,.267,len(feet))
            unit_stem(.23*mid.repeat(5,0)+.77*feet,roots,.48*trunk.repeat(5),.021)
        # Branching scaffolds. Give some trees two separate crowns,
        # leave the leeward side threadbare, keep exposed dead wood.
        which=np.repeat(np.arange(n),arms)
        j=np.tile(np.arange(arms),n)
        c=len(j);ang=2.40*j+seed[face][which]*31.+rng.uniform(-.34,.34,c)
        a=np.stack([np.cos(ang),0.*ang,np.sin(ang)],1)
        reach=(.849+.263*np.cos(ang-1.)+.17*np.sin(7.*ang))*(.477+.537*np.sqrt((j+1.)/arms))
        height=np.where(willow[which],.92,.979)-np.where(willow[which],.217,.37)*reach
        height+=rng.uniform(-.108,.11,c)
        # Each tree retains a leader, with an occasional snapped tip.
        height[j==0]=rng.uniform(.82,.994,n)
        reach[j==0]*=.322
        # Centuries-old, asymmetric inland oak. One long grazing limb
        # with broken wood at its heel. A hollow sky pocket between forks.
        hero=(np.abs(u[which,0]+12.67)<.16)&oak[which]
        if np.any(hero):
            design=np.array([[ .03,.94,-.12],[-.35,.86,.32],[.548,.768,.51],
                [-.84,.64,.04],[.12,.799,-.491],[.481,.65,-.54],
                [-1.09,.48,.15],[.89,.572,.052],[.26,.67,.91],[-.84,.68,-.606],
                [-.32,.59,.84],[1.12,.50,.384]])
            ax,ay,az=design[j[hero]].T
            a[hero]=unit(np.c_[ax,np.zeros_like(ax),az])
            reach[hero]=np.hypot(ax,az)
            height[hero]=ay
        height=np.maximum(height,b[which]+.146)
        hh0=hh[which];rr0=rr[which];g0=g[which]
        root=neck[which]+rng.uniform(.018,.287,(c,1))*(mid-neck)[which]
        root[j==0]=neck
        crown=u[which]+Y*(hh0*height)[:,None]+rr0[:,None]*reach[:,None]*a+drift[which]
        crown+=Y*hh0[:,None]*.114*(j==1)[:,None]
        crown-=X*hh0[:,None]*(.047+.063*seed[face][which,None])
        crinkle=rng.normal(0.,.031,(c,3))*hh0[:,None]
        elbow=root+.537*(crown-root)+crinkle
        elbow-=Y*(.018*hh0*(1.+oak[which]*1.9))[:,None]
        elbow[:,1]=np.maximum(elbow[:,1],root[:,1]+.068*hh0)
        w0=.473*trunk[which]*rng.uniform(.54,1.13,c)
        if grade:
            unit_stem(root,elbow,w0,.531*w0)
            unit_stem(elbow,crown,.571*w0,.105*w0)
        else:unit_stem(root,crown,w0,.157*w0,3)
        # A stretcher of bare heartwood, particularly clear on old oak.
        if grade==2:
            j0=elbow;tip=j0+(crown-elbow)*.527+a*.243*rr0[:,None]
            unit_stem(j0,tip,w0*.216,.017)
            x1=tip+unit(a+.52*Y)*rng.uniform(.23,.86,(c,1))
            unit_stem(tip,x1,.022,.007)
        typ=np.where(g0==2,2.29+v[which]*.477,np.where(g0==4,.719,1.267+.55*v[which]))
        tone=rng.uniform(-.147,.077,c)+.24*(height-.78)
        dense=.627 if grade==0 else .441 if grade==1 else .415
        radii=np.stack([rr0,hh0*np.where(g0==2,.468,.324),rr0*.926],1)*dense
        size=radii*rng.uniform(.839,1.206,(c,3))
        size[hero]*=[.87,.826,.916]
        # Only on distant silhouettes is the end fork a single span.
        if grade==0:
            parts.append(whorl(rng,crown,size,typ,tone,6))
        else:
            parts.append(whorl(rng,crown,size*(.443 if grade==2 else .619),typ,tone-.04,8,3))
        if not leaders:return
        ind=np.repeat(np.arange(c),leaders)
        count=len(ind)
        ang=2.39996*np.arange(count)+ang[ind]*1.16
        v1=np.stack([np.cos(ang),rng.uniform(-.69,.88,count),np.sin(ang)],1)
        def spread(x):return x[ind]
        root1=spread(elbow)+spread(crown-elbow)*rng.uniform(.24,.911,(count,1))
        end=spread(crown)+(v1+Y*.131)*spread(size)*rng.uniform(.42,1.43,(count,1))
        end-=spread(a)*.11
        value=spread(tone)+rng.uniform(-.026,.159,count)+v1[:,1]*.155
        hue=spread(typ)+rng.uniform(-.06,.071,count)
        span=spread(size)*rng.uniform(.392,.616,(count,3))
        if grade:
            unit_stem(root1,end,spread(w0)*.208,.014)
        parts.append(whorl(rng,end,span*(.624 if grade==2 else .785),hue,value,5 if not grade else 8))
        if grade<1:return
        # Fan tips. Bud stems and secondary leaflets instead of a hard
        # skin. Each repeated local fork gets a distinct lift and scale.
        amount=5 if grade==2 else 3
        f=np.repeat(np.arange(count),amount)
        arc=unit(rng.normal(0.,1.,(len(f),3))-.11*X+.14*Y)
        tip=end[f]+arc*span[f]*rng.uniform(.64,1.78,(len(f),1))
        tip0=tip.copy()
        unit_stem(end[f],tip,.018,.006,3)
        parts.append(whorl(rng,tip,span[f]*rng.uniform(.31,.559,(len(f),3)),hue[f],value[f]+arc[:,1]*.16,6))
        if grade==2:
            singlesize=np.clip(np.linalg.norm(span[f],axis=1)*.189,.067,.231)
            parts.append(singles(rng,tip,arc,singlesize,hue[f],value[f],5))
            # Long shoots of the foreground oak and ash. Put two smaller
            # forks through each fan where a wrist meets the branch.
            sel=(abs(u[which[ind[f]],0])<38.)&(u[which[ind[f]],2]>30.)&(u[which[ind[f]],2]<118.)
            if np.any(sel):
                b=tip[sel]
                q=end[f[sel]]
                p=.41*b+.59*q
                ax=arc[sel]
                for t in (-1.,1.):
                    aim=unit(ax+t*unit(np.cross(ax,Z))+.421*rng.normal(size=p.shape))
                    c1=p+aim*span[f[sel]]*.932
                    unit_stem(p,c1,.013,.004,3)
                    parts.append(singles(rng,c1,aim,singlesize[sel]*1.037,hue[f[sel]],value[f[sel]]+.017,5))
                # Lighter spurs throw sprays between the whorls. Scatter
                # several small groups rather than cap a branch with a blob.
                old=(g0[ind[f[sel]]]==4)
                if np.any(old):
                    for k in [.237,.562,.817]:
                        aim=unit(rng.normal(size=b[old].shape)-X*.601+Y*.11)
                        start=p[old]*(1.-k)+b[old]*k
                        c1=start+aim*span[f[sel][old]]*rng.uniform(.34,.96,(len(start),1))
                        unit_stem(start,c1,.012,.003,3)
                        parts.append(singles(rng,c1,aim,singlesize[sel][old]*.873,hue[f[sel]][old],value[f[sel]][old]+.047,6))
            # Late whips trailing down the outside of the aged willows.
            sel=(g0[ind[f]]==2)&(arc[:,1]<-.084)
            if np.any(sel):
                q=tip0[sel]
                dr=q-Y*rng.uniform(.24,1.08,(len(q),1))-X*rng.uniform(0.,.18,(len(q),1))
                unit_stem(q,dr,.013,.004,3)
                for k in [.37,.74,.96]:
                    parts.append(singles(rng,q+(dr-q)*k,dr-q,np.full(len(q),.117),hue[f][sel],value[f][sel]-.06,4))
    broad(tall&~middle&~near,6,1,0)
    broad(tall&middle&~near,8,3,1)
    broad(tall&near,11,6,2)

    def thorn(face,count,quality):
        p=pos[face];w=r[face];height=h[face];hue=seed[face]
        times=len(p)
        if not times:return
        # Coppiced stools throw several leaders. Never cap the whole row.
        f=np.repeat(np.arange(times),count);m=len(f)
        phi=f*3.26+np.arange(m)*2.39996
        span=(rng.uniform(.27,.93,m)*w[f])[:,None]
        h1=(rng.uniform(.379,.989,m)*height[f])[:,None]
        shoot=np.stack([np.cos(phi),0.*phi,np.sin(phi)],1)
        crown=p[f]+Y*h1+span*shoot
        size=np.c_[w[f]*.789,height[f]*.412,w[f]*.753]*rng.uniform(.57,1.18,(m,3))
        color=hue[f]*.774+.137
        parts.append(whorl(rng,crown,size,color,.153*hue[f]-.108,4 if not quality else 6))
        if quality:
            origin=p[f]-.234*Y
            crook=origin+.59*(crown-origin)+rng.normal(0,.092,(m,3))
            unit_stem(origin,crook,.039,.021,3);unit_stem(crook,crown,.023,.008,3)
            side=crown+.47*Y*size[:,1:2]+.77*size*shoot
            parts.append(whorl(rng,side,.645*size,color+.158,hue[f]*.176-.033,5))
            if quality==2:
                dark=rng.uniform(-.133,.149,m)
                for a in [.23,2.26,4.34]:
                    twig=crown+np.c_[np.sin(phi+a),rng.uniform(-.41,1.29,m),np.cos(phi+a)]*size
                    unit_stem(crook,twig,.021,.006,3)
                    parts.append(whorl(rng,twig,.512*size,color+.13,dark+.142,5))
                    parts.append(singles(rng,twig,twig-crook,.106*size[:,1]+.073,color,dark,4))
    thorn(hedge&~middle,2,0)
    thorn(hedge&middle&~near,3,1)
    thorn(hedge&near,5,2)
    # The earliest foreground hedge is already a successful performance
    # with projecting hips and leaves. Keep that one where the wing scrapes by.
    thorn((kind==3)&(abs(x+18.6)>=11.67),7,2)
    return parts
