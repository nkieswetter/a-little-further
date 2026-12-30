"""Diffuse textile attenuation for the receivers in our studio/1 material.
A ray along the sun has constant coordinates (x - sx*y, z - sz*y).
Integrate signed boundary crossings of the actual panels in those coordinates,
then take a finite source average. Independent of camera, movie size and grade."""
import numpy as np
from functools import lru_cache
from rocker import SUN,spot
from wright import join,grid_surface
S=1.85
EXT=np.array([328.,178.])
SX,SZ=896,896
# Finite light on a folded membrane. Positions in millimetres. Both the
# direct light and this low frequency textile term are evaluated afresh
# at every time sample. The material carries the loss as a normal length.
def sun_frame():
    a=np.array([SUN[1],-SUN[0],0.])
    a/=np.linalg.norm(a)
    return np.stack((a,np.cross(a,SUN)),axis=1)
AXES=sun_frame()
PITCH=1.92
def strips(piece,stride,visits,rho,strength):
    # Consecutive straight strips of submitted cloth. The perimeter and
    # the first derivatives are taken from the moving nodes, including
    # the doubled turn. Partition on the grain. Midpoint quadrature across
    # each narrow strip. Projected area times opacity conserves the flux
    # in the parallel beam as the rib and the folds turn towards the light.
    p=piece[:,:,::stride]
    a=p[:,:-1,:-1];b=p[:,:-1,1:];c=p[:,1:,:-1];d=p[:,1:,1:]
    du=.5*(b+d-a-c)
    dv=.5*(c+d-a-b)
    plane=np.cross(du,dv).reshape(-1,3)
    area=np.linalg.norm(plane,axis=1)
    front=abs(plane@SUN)
    absorbed=-np.expm1(-rho*area/np.maximum(1.e-9,front))
    loss=front*absorbed*(PITCH*PITCH*strength/visits)
    midpoint=.5*(a+b).reshape(-1,3)
    dv=dv.reshape(-1,3)
    depths=midpoint[:,1]+.5*dv[:,1]
    org=(midpoint@AXES)*PITCH
    delta=(dv@AXES)*PITCH
    # Every subdivision of the same strip has the same integrated
    # coefficient and mean receiver height. No change of time or aperture.
    u=((np.arange(visits)+.5)/visits)[:,None]
    x,z=org.T;dx,dz=delta.T
    return ((x+dx*u).ravel(),(z+dz*u).ravel(),np.tile(loss,visits),np.tile(loss*depths,visits))
def soften(values,radius):
    # Two symmetric boxes, linearly averaged between consecutive widths
    # to keep the finite light continuous in both time and space.
    r=int(radius)
    frac=radius-r
    for j in [1,0]:
        for k in range(2):
            s=np.cumsum(values,axis=j)
            a=(np.roll(s,-r,axis=j)-np.roll(s,r+1,axis=j))/(2*r+1.)
            b=(np.roll(s,-r-1,axis=j)-np.roll(s,r+2,axis=j))/(2*r+3.)
            values=a+(b-a)*frac
            if j==0:values[:r+2]=values[-r-1:]=0.
            else:values[:,:r+2]=values[:,-r-1:]=0.
    return values
def veil_flux(tops,turns,rho,return_gain,width,detail=0):
    # Fine quadrature in the long direction without dropping the turn.
    # The return receives light already filtered by one ply. It has a
    # denser weave and a smaller marginal effect on the direct beam.
    step=2 if not detail else 1
    visits=6 if not detail else 12
    parts=[strips(tops,step,visits,rho,1./.784)]
    if return_gain>0.:
        parts.append(strips(turns,step,max(3,visits//2),1.463*rho,return_gain/.784))
    x,y,cover,moment=[np.concatenate(group) for group in zip(*parts)]
    base=np.floor([x.min(),y.min()]).astype(np.int32)-28
    x=x-base[0];y=y-base[1]
    w=int(x.max())+31;h=int(y.max())+31
    ix=x.astype(np.int32);iy=y.astype(np.int32)
    dx=x-ix;dy=y-iy
    at=ix+w*iy
    def table(weight):
        shape=h*w
        data=(np.bincount(at,weight*(1.-dy)*(1.-dx),minlength=shape)+
              np.bincount(at+1,weight*(1.-dy)*dx,minlength=shape)+
              np.bincount(at+w,weight*dy*(1.-dx),minlength=shape)+
              np.bincount(at+w+1,weight*dy*dx,minlength=shape))
        return data.reshape(h,w)
    # The shadow width of a single broad source is matched at the mean
    # intercepted height to the live opaque depth draw. Keep both terms in
    # correspondence. Use the first moment to reject receivers on top of
    # the wing. This is a broad-shadow model, not visibility at every fibre.
    light_dist=moment.sum()/(SUN[1]*cover.sum())
    sd=width*PITCH*(.376+.0325*min(light_dist,76.))*.5
    radius=max(1.51,(np.sqrt(1.+6.*sd*sd)-1.)*.5)
    field=soften(table(cover),radius)
    level=soften(table(moment),radius)/np.maximum(field,1.e-5)
    return base,np.clip(field,0.,1.),level
def on_receivers(p,bundle):
    base,field,level=bundle
    u,w=(p@AXES*PITCH-base).T
    sy,sx=field.shape
    x=np.clip(u.astype(np.int32),0,sx-2)
    y=np.clip(w.astype(np.int32),0,sy-2)
    a=np.clip(u-x,0.,1.)
    b=np.clip(w-y,0.,1.)
    def val(tex):
        return ((1.-a)*tex[y,x]+a*tex[y,x+1])*(1.-b)+((1.-a)*tex[y+1,x]+a*tex[y+1,x+1])*b
    loss=val(field)
    smooth=np.clip((val(level)-p[:,1]+.36)/2.1,0.,1.)
    return loss*smooth*smooth*(3.-2.*smooth)

def incident(pieces):
    # A flat or gently curved membrane has two intercepts per crossing. Include
    # returns where the projected boundary folds. Additional optical depth for oblique plies.
    a=np.concatenate((pieces[:,0],pieces[:,1:,-1],pieces[:,-1,-2::-1],pieces[:,-2:0:-1,0]),1)
    p=(a[:,:,:,[0,2]] if a.ndim==4 else a[:,:,[0,2]])-a[:,:,1:2]*(SUN[[0,2]]/SUN[1])
    span=(p+EXT)*S
    x,z=span.reshape(-1,2).T
    dx,dz=(np.roll(span,-1,axis=1)-span).reshape(-1,2).T
    sign=np.sign(dz)
    # Integrate each signed line segment over the actual share of the
    # receiver row it covers. Split its contribution over two neighbours
    # at the fractional intersection. A crossing can now move a small
    # fraction of a sample without turning a whole column on or off.
    z0=np.minimum(z,z+dz);z1=np.maximum(z,z+dz)
    lo=np.clip(np.floor(z0+.5),0,SZ).astype(int)
    hi=np.clip(np.ceil(z1+.5),0,SZ).astype(int)
    n=np.where(abs(dz)>1.e-11,hi-lo,0)
    stat=np.repeat(np.arange(len(n)),n)
    row=np.arange(len(stat))+np.repeat(lo+n-n.cumsum(),n)
    a0=np.maximum(z0[stat],row-.5)
    a1=np.minimum(z1[stat],row+.5)
    weight=(a1-a0)*sign[stat]
    across=x[stat]+dx[stat]*(.5*(a0+a1)-z[stat])/dz[stat]+.5
    across=np.clip(across,0,SX-1.001)
    col=across.astype(int)
    span=across-col
    # Polygon integral tabulated in the sun plane. Multiple faces with
    # reverse winding still attenuate. Each panel has its own interval sum.
    ids=stat//a.shape[1]
    grid=np.zeros((SZ,SX),np.float32)
    for i,part in enumerate(pieces):
        keep=ids==i
        if not np.any(keep):continue
        cut=slice(row[keep].min(),row[keep].max()+1)
        start=col[keep].min()
        end=min(SX,col[keep].max()+2)
        q=np.zeros((cut.stop-cut.start,end-start),np.float32)
        r=row[keep]-cut.start;c=col[keep]-start
        np.add.at(q,(r,c),weight[keep]*(1.-span[keep]))
        np.add.at(q,(r,c+1),weight[keep]*span[keep])
        q=np.minimum(np.abs(np.cumsum(q,axis=1)),1.0)
        top=part[2,0]
        d=np.cross(part[-1,0]-top,part[-1,-1]-top)
        cos=max(.1,abs(np.dot(SUN,d))/max(1.e-9,np.linalg.norm(d)))
        grid[cut,start:end]+=q*(.552+.148/(.197+cos))
    # Separable tent matching the broad light. Opacity stays below that of a rib.
    field=np.minimum(1.,grid)
    # Fractional width. A moving leaf must not cause the radius of a
    # soft cast edge to jump an entire sampling cell on a single frame.
    width=2.+S*.0178*pieces[...,1].mean()
    r=int(width);mix=np.float32(width-r)
    for i in range(2):
        for j in [0,1]:
            s=np.cumsum(field,axis=j)
            a=(np.roll(s,-r,axis=j)-np.roll(s,r+1,axis=j))/(2*r+1.)
            b=(np.roll(s,-r-1,axis=j)-np.roll(s,r+2,axis=j))/(2*r+3.)
            field=a+(b-a)*mix
            if j==0:field[:r+2]=field[-r-1:]=0.
            else:field[:,:r+2]=field[:,-r-1:]=0.
    return field
def at(p,field):
    q=(p[:,[0,2]]-p[:,1:2]*(SUN[[0,2]]/SUN[1])+EXT)*S
    u,v=q.T
    x=np.clip(u.astype(np.int32),0,SX-2);y=np.clip(v.astype(np.int32),0,SZ-2)
    a=np.clip(u-x,0.,1.);b=np.clip(v-y,0.,1.)
    return (field[y,x]*(1.-a)+field[y,x+1]*a)*(1.-b)+(field[y+1,x]*(1.-a)+field[y+1,x+1]*a)*b
@lru_cache(None)
def deck():
    # Only the directions of the launch normals serve shading. Their
    # magnitude carries one light-space scalar for the custom sun return.
    from folio import paper,FIX,LC
    from setting import pulp
    a=paper(449.,390.,FIX,-.007,0.,1,3.)
    a+=paper(136.,115.,LC*[1.,0.,1.],-.123,.335,2,4.7)
    # The short rag filaments share the incident sunlight of the stock.
    # Left in the static scenery they glitter through the moving shadow.
    a+=pulp()
    # A board of the desk extends beyond both papers.
    x,z=np.meshgrid(np.linspace(-338.,161.,216),np.linspace(-186.,234.,187))
    p=np.stack([x,x*0.-.319,z],-1)
    a.append(grid_surface(p,10,p[:,:,[0,2]]))
    v,f=join(a)
    l=np.linalg.norm(v[:,3:6],axis=1)
    v[:,3:6]/=np.maximum(1.e-8,l[:,None])
    return v,f
def attenuate(receivers,layer):
    v,f=receivers
    k=on_receivers(v[:,:3],layer) if isinstance(layer,tuple) else at(v[:,:3],layer)
    v[:,3:6]*=(1.+k[:,None])
    return k.max()
def paper_light(pieces,on=True,cloth=None,solar=None):
    v,f=deck()
    v=v.copy()
    test=0.;field=None
    if on:
        if solar is None:field=incident(pieces)
        else:
            turns=cloth[0].reshape(6,73,325,-1)[:,65:,:,:3].astype(float)
            field=veil_flux(pieces,turns,*solar)
        test=attenuate((v,f),field)
    return (v,f),field,test
