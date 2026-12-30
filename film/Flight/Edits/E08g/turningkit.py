"""Cabinet and instrument workshop. Right-handed, Y up. Dimensions are
local to the assembly, circulated unchanged through rigid motion."""
import numpy as np
from airkit import *
def arr(p):return np.asarray(p,dtype=float)
def axes(v,base=None):
    d=unit(v)
    if base is None:base=Y if abs(d[1])<.876 else X
    a=unit(np.cross(base,d))
    if np.linalg.norm(a)<.98:raise ValueError('unstable axe')
    return a,np.cross(d,a),d
def wrap(pts,mat,caps=True,sign=1.,shift=.0,nrm=None,facets=False):
    # A stack of closed cross sections without repeated endpoints.
    n,m=pts.shape[:2]
    u=np.r_[.0,np.linalg.norm(np.diff(pts.mean(1),axis=0),axis=1).cumsum()]
    dp=np.roll(pts,-1,axis=1)-pts
    dx=np.gradient(pts,axis=0)
    if nrm is None:nrm=unit(np.cross(np.roll(dp,1,axis=1)+dp,dx))
    p=np.concatenate([pts,pts[:,:1]],axis=1)
    normals=np.concatenate((nrm,nrm[:,:1]),axis=1)
    z=np.cumsum(np.linalg.norm(dp,axis=2),axis=1)
    uv=np.stack(np.broadcast_arrays(u[:,None]+shift,np.column_stack([np.zeros(n),z])),2)
    if facets:
        nf=unit(np.cross(dp,dx))
        q=np.stack([p[:,:-1],p[:,1:]],2).transpose(1,0,2,3)
        tex=np.stack([uv[:,:-1],uv[:,1:]],2).transpose(1,0,2,3)
        data=batch(q,nf.transpose(1,0,2)[:,:,None,:]*sign,tex,mat)
    else:data=grid(p,mat,uv,normals*sign)
    if not caps:return data
    parts=[data]
    for k,j in [(0,-1.),(-1,1.)]:
        centre=pts[k].mean(0)
        nor=unit(dx[k].mean(0))*j*sign
        a,b,_=axes(nor)
        xyz=np.vstack([centre,p[k]])
        pos=np.stack([xyz@a+shift,xyz@b],1)
        parts.append(fan(p[k],centre,nor,mat,pos))
    return stack(parts)
def lathe(c,d,pairs,mat=1,sides=24,caps=True,phase=.0,base=None):
    a,b,h=axes(d,base);c=arr(c)
    p=arr(pairs)
    theta=np.arange(sides)*TAU/sides+phase
    e=np.cos(theta)[:,None]*a+np.sin(theta)[:,None]*b
    sections=(c+h*p[:,:1])[:,None]+e[None]*p[:,None,1:2]
    norm=unit(np.gradient(p,axis=0))
    nn=e[None]*norm[:,None,0:1]-h*norm[:,None,1:2]
    return wrap(sections,mat,caps,shift=.817*c[0]+1.92*c[2]+.416*c[1],nrm=nn)
def pin(start,end,r,k,sides=15,edge=.0,base=None,phase=0.):
    p=arr(start);d=arr(end)-p
    h=np.linalg.norm(d)
    z=min(r*.41,edge,h*.32)
    sections=[[0.,r],[h,r]] if z<.00001 else [[0.,r-z],[z,r],[h-z,r],[h,r-z]]
    return lathe(p,d,sections,k,sides,True,phase,base)
def tube(p,q,w,d,k=2,guide=Y,cut=.156,waist=None):
    start=arr(p);v=arr(q)-start
    a,b,h=axes(v,guide)
    x=w*.5;y=d*.5
    l=min(w,d)*cut
    r=arr([[x,y-l],[x-l,y],[-x+l,y],[-x,y-l],[-x,-y+l],[-x+l,-y],[x-l,-y],[x,-y+l]])
    side=a*r[:,:1]+b*r[:,1:]
    if waist is None:
        stations=arr([[.0,1.],[1.,1.]])
    else:stations=arr(waist)
    sections=start+v*stations[:,None,:1]+side[None]*stations[:,None,1:2]
    return wrap(sections,k,True,shift=.43*start[0]+.62*start[1]+2.12*start[2],facets=True)
def box(c,d,k,turn=None,cut=.084):
    c=arr(c);r=arr(d)
    v=Z if turn is None else turn[:,2]
    h=Y if turn is None else turn[:,1]
    return tube(c-.5*r[2]*v,c+.5*r[2]*v,r[0],r[1],k,h,cut)
def ring(c,d,r,w,k=2,num=26,sides=7,start=.0,end=TAU):
    c=arr(c);a,b,_=axes(d)
    theta=np.linspace(start,end,num+1)
    return strand(c+r*(np.cos(theta)[:,None]*a+np.sin(theta)[:,None]*b),w,k,sides,d)
def screw(p,r=1.64,d=Z,k=1,theta=.317,detail=True):
    d=unit(d);a,b,h=axes(d)
    v=cos(theta)*a+sin(theta)*b
    t=np.cross(d,v)
    c=arr(p)
    bits=[lathe(c,h,[[0.,r*.941],[.087*r,r],[.29*r,.953*r],[.384*r,.82*r],[.428*r,.284*r]],k,18 if detail else 11)]
    if detail:
        ph=np.linspace(-.784,.784,10)
        z=.405-.147*(abs(ph)**2.1)
        path=c+r*(ph[:,None]*v+z[:,None]*d)
        bits.append(strand(path,.039*r,11,4,t))
        bits.append(strand(path+.053*r*t,.015*r,1,4,t))
        bits.append(ring(c+.082*r*d,d,r*1.04,.078*r,3,17,5))
    return stack(bits)
def fixed(pair,scale=1.):
    v,f=pair
    return np.ascontiguousarray(v[:,:3]/scale,dtype='f8'),np.ascontiguousarray(v[:,3:6],dtype='f8'),np.ascontiguousarray(v[:,6:]),f
def group(entries):
    # Each entry is (prepared mesh, orthonormal matrix or None, translation).
    n=sum(len(k[0]) for k,b,c in entries)
    m=sum(len(k[3]) for k,b,c in entries)
    v=np.empty((n,9),'f4');f=np.empty((m,3),'i4')
    j=0;d=0
    for (pt,nor,uv,idx),b,c in entries:
        l=len(pt)
        if b is not None:
            v[j:j+l,:3]=pt@b.T+c
            v[j:j+l,3:6]=nor@b.T
        else:
            v[j:j+l,:3]=pt+c
            v[j:j+l,3:6]=nor
        v[j:j+l,6:]=uv
        f[d:d+len(idx)]=idx+j
        j+=l;d+=len(idx)
    return v,f
def scaleAll(pair,scale,centre=O):
    p,f=pair
    v=p.copy()
    v[:,:3]=(p[:,:3]-centre)/scale
    return v,f

