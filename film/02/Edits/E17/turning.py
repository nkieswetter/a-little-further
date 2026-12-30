"""Measured stock. Developable page turn with material lines across a travelling bend.
Angles are in radians. The skewed rulings converge outside the cut stock."""
import numpy as np
from math import pi,sin,cos
from functools import lru_cache
def span(x,a,b):
    u=max(0.,min(1.,(x-a)/(b-a)))
    return u*u*(3.-2.*u)
def narrow(t):
    # Carrier travels along the twill of the rolled corner and squares to the bearing.
    first=span(t,0.,22.)
    roll=span(t,16.,55.)
    square=span(t,9.,50.)
    direct=span(t,42.,100.)
    a=.617*(1.-square)
    start=(89.-14.2*first)*(1.-roll)
    reach=1.12*first+.337*roll
    return a,start,reach,direct
@lru_cache(None)
def stock():
    u,v=np.meshgrid(np.linspace(0.,1.,107),np.linspace(-1.,1.,105))
    h=82.*u+u**19*(.119*np.cos(56.*v)+.11*np.sin(10.21*v))
    h+=(1.-u)**18*(.04+.026*np.cos(58.78*v)+.013*np.sin(6.731*v))
    h[:,0]*=1.-np.exp(-(v[:,0]/.19)**2)
    b=54.*v+v**21*(.094*np.sin(147.*u)+.039*np.cos(42.56*u))
    return u,v,h,b
def pivot_along(arc,k):
    # H along the page, B across the page and N towards the face.
    # At each step rotate about a ruling B + k H. Normalised tangent
    # to that rotation is (H - k B) / sqrt(1+k^2).
    d=np.diff(arc)
    c=np.cos(d);s=np.sin(d)
    k=.5*(k[1:]+k[:-1])
    f=1./(1.+k*k)
    w=s*np.sqrt(f)
    g=k*(1.-c)*f
    step=np.stack([(c+k*k)*f,g,-w,g,(1.+c*k*k)*f,k*w,w,-k*w,c],-1).reshape(-1,3,3)
    # Exact products on each dyadic interval. No state carries to another frame.
    n=1
    while n<len(step):
        step[n:]=step[:-n]@step[n:]
        n*=2
    return np.concatenate([np.eye(3)[None],step])
def develop(t):
    u,v,h,b=stock()
    phi,edge,amount,fall=narrow(t)
    # Ruling at centre distance s has equation h=s+k(s)b on the flat.
    # Let k be linear so the inverse is analytic. Opposite edges meet
    # the wave at different times but the whole straight heel is planted.
    slope=sin(phi)/cos(phi)
    aim=span(t,12.,42.)*(1.-span(t,70.5,91.5))
    angle=.00889*aim
    s=(h-slope*b)/(1.+angle*b)
    spine=np.arange(-42.,207.1,.25)
    if np.min(s)<spine[0] or np.max(s)>spine[-1]:raise ValueError("Sheet beyond chart")
    station=spine*cos(phi)
    k=slope+angle*spine
    width=10.+34.3*span(t,0.,22.)+27.8*span(t,21.,54.)
    r=np.clip((station-edge)/width,0.,1.)
    r=r*r*(3.-2.*r)
    # A curl at the leading corner is there at rest.
    lift=np.clip((station-83.)/14.,0.,1.)**2*.403
    lift*=1.-span(t,0.,32.)
    lead=amount*r
    ridge=(.396*span(t,.0,24.)*(1.-span(t,32.,61.)))*np.sin(r*4.617)*np.sin(pi*r)
    root=3.1407*span(t,50.5,100.)
    pitch=root+(lift+lead+ridge)*(1.-span(t,60.,93.))
    pitch+=.267*span(t,28.,58.)*(1.-span(t,58.,86.))*np.sin(pi*r)
    pitch+=.091*span(t,30.,48.)*(1.-span(t,51.,79.))*np.sin(5.33*r)
    # The last quarter yields farther than the grounded heel. Tip one corner
    # through first and ease the bias out of it on the downward roll.
    rollTop=span(t,25.,51.)*(1.-span(t,58.,78.))
    pitch+=.283*rollTop*(r**2.11)-.064*rollTop*np.sin(r*pi)
    bias=span(t,29.,58.1)*(1.-span(t,74.,91.4))
    # Let the top corner run over, while its opposite is still rising.
    # The rulings carry the turn past the belly and back into the stock.
    free=np.clip((station-56.)/83.,0.,1.)
    free=free*free*(3.-2.*free)
    pitch+=.753*bias*free
    pitch-=.158*span(t,81.,100.)*np.clip((station-68.)/14.,0.,1.)**3
    pitch=np.clip(pitch,0.,pi-.00021)
    # Tip the local tangent through the 0.316 mm fall between the two
    # lower surfaces. A directed roll follows the step in the stock without
    # changing the length of a material station.
    q=np.clip((station-19.)/28.,0.,1.)
    pitch+=.316*span(t,89.,99.)*6.*q*(1.-q)/28.
    frame0=np.array([[0.,1.,0.],[sin(root),0.,cos(root)],[cos(root),0.,-sin(root)]])
    mat=frame0@pivot_along(pitch,k)
    H,B=mat[:,:,0],mat[:,:,1]
    along=.125*(H[1:]+H[:-1])
    spinePoint=np.vstack((np.zeros(3),along.cumsum(axis=0)))
    spinePoint-=spinePoint[168].copy()
    # F(s) + b(B(s) + k(s)H(s)). The ruling derivative cancels the
    # moving frame's change, so physical dP/dh=H and dP/db=B.
    def look(data):
        return np.stack([np.interp(s,spine,col) for col in data.T],axis=2)
    pose=look(spinePoint)+b[...,None]*look(B+k[:,None]*H)
    pose[:,:,2]-=41.
    return pose,pitch
