"""Two pieces of stationary stock and one freely curling leaf.
The moving sheet is reconstructed by integrating bends along its own stock, never from a picture."""
from rocker import *
from wright import join,grid_surface,carry,cable,turn
from forms import block
from studio import mesh
from carving import cap
# V lies across the loose sheet. Its far edge sits on the other drawing.
LC=np.array([37.,.469,150.])
LU=space_y(-.123)
LCX=54.
LCZ=41.
FIX=np.array([-80.,0.,32.])
ACT=np.array([-163.,0.,-62.])
def page_edges(p,q,slot,r=.36):
    out=[]
    for s in np.s_[0,:],np.s_[-1,:],np.s_[:,0],np.s_[:,-1]:
        out.append(grid_surface(np.stack([p[s],p[s]-r*Y]),slot,np.stack([q[s],q[s]+[0.,r]])))
    return out
def paper(w,h,to,ang,level,mode,seed):
    u,v=np.meshgrid(np.linspace(-1.,1.,max(2,int(w/1.57))),np.linspace(-1.,1.,max(2,int(h/1.57))))
    x,z=u*w*.5,v*h*.5
    x=x+(u**18)*(.068*np.sin(z*2.+seed)+.041*np.cos(z*4.321)+.29*np.sin(z*.183)+.16*np.sin(z*.072))
    z=z+(v**18)*(.109*np.sin(x*2.28+seed)+.068*np.cos(x*9.03)+.42*np.sin(x*.163+.5))
    y=(u**14+v**14)*(.126+.081*np.sin(x*.156+z*.041)+.043*np.cos(z*.123-x*.056))
    y+=u**10*v**14*(.47+.27*np.sin(x*.086+.62))
    # Taper to flat stock beneath the stand and moving leaf.
    p=on(np.stack([x,y,z],-1),to+Y*level,space_y(ang))
    if mode==1:
        p[:,:,1]*=np.clip((np.linalg.norm(p[:,:,[0,2]]-R[[0,2]],axis=2)-49.)*.1,0.,1.)
        # The second study lies over the foot of the broad sheet.
        p[:,:,1]*=np.clip(np.maximum(-54.-p[:,:,0],5.-p[:,:,2])*.08,0.,1.)
        chart=(p[:,:,[2,0]]-[30.,0.])*.5
    elif mode==2:
        p[:,:,1]=level+np.maximum(0.,p[:,:,1]-level)*np.clip((np.maximum(abs(x)/w,abs(z)/h)-.419)*13.,.0,1.)
        # Lay the bearing and its short apron flat under the landing.
        # The torn outline remains. Only the uncovered sides may curl up.
        roll=np.clip((abs(x)-59.)*.133,0.,1.)
        p[:,:,1]=level+(p[:,:,1]-level)*roll
        # Second sheet. A separate material station, transmitted exactly with its own rest plane.
        chart=np.stack([v*h*.5+740.,u*w*.5],-1)
    else:
        chart=np.stack([v*h*.5-760.,u*w*.5],-1)
    return [grid_surface(p,1,chart),*page_edges(p,chart,1,.32)]
def table():
    bits=[block([0,-8.323,-12.],[1240.,16.,904.],10,3.1),block([0,109.,-391.],[1237.,346.,36.],14,4.01)]
    # Laid stock beneath both the support and working finger.
    bits+=paper(449.,390.,FIX,-.007,0.,1,3.)
    bits+=paper(136.,115.,LC*[1.,0.,1.],-.123,.335,2,4.7)
    return join(bits)
def surroundings():
    bits=[]
    for x,z,w,d,q in [(-220.,-244.,122,76,.118),(363.,-207.,152,59,-.119),(-347.,-120.,62,237,-.069)]:
        for y,h,s in [(4.,8.33,.99),(9.4,3.84,1.),(12.,1.24,.981),(14.27,3.3,1.009)]:
            bits.append(carry(block([0,0,0],[w*s,h,d*s],10 if h!=1.24 else 14,min(h*.3,1.01)),[x,y-.279,z],basis=space_y(q)))
    for x,z,s in [(218.,-227.,.883),(251.,-259.,1.286),(-413.,-161.,1.263),(-399.,-130.,.91)]:
        base=np.array([[-.31,10.7],[.17,11.2],[1.5,11.49],[2.3,11.08],[3.14,8.87],[12.7,8.94],[13.05,9.11],[13.81,11.31],[14.02,11.51],[14.8,11.75],[15.28,10.64],[15.22,3.48]])
        base[0,0]=-.444/s
        for profile,slot in [(base,10),([[10.92,9.21],[12.5,9.378],[13.,9.52]],4)]:
            bits.append(carry(turn(np.array(profile)*s,slot,43),[x,.0,z],pi/2,np.stack([X,-Z,Y],1)))
        # Several dull turns packed on the waist. The small highlight belongs
        # to one turnover of the winding, below the top lip.
        loc=np.array([x,0.,z])
        carrier=np.stack([X,-Z,Y],1)
        profile=[[3.21,9.146],[3.54,9.647],[4.02,9.807],[9.63,9.169],[10.72,9.32]]
        bits.append(carry(turn(np.array(profile)*s,14,51),loc,basis=carrier))
        t=np.linspace(0.,2*pi*11.47,593)
        radius=9.804-.627*t/t[-1]+.049*np.sin(t*4.67)
        path=np.stack([radius*np.cos(t),3.88+6.29*t/t[-1],radius*np.sin(t)],-1)
        bits.append(cable(loc+s*path,.3*s,14,5,axis=Y))
    # Quiet foot of the wainscot behind the bench. A deep setback leaves
    # a narrow band of indirect light. The frame must still read alone.
    for h,deep,breadth,z in [(10.93,21.86,32.,-355.),(24.33,4.79,36.23,-355.),(28.37,4.17,29.,-356.),(30.76,2.77,26.,-358.)]:
        bits.append(block([0,h,z],[1149.,deep,breadth],14,min(1.09,deep*.27)))
    for x,width in [(-396,29),(-234,26.8),(237,29.6)]:
        bits.append(block([x,146.,-361.],[width,286.,24.27],14,2.15))
        bits.append(block([x-7.,149.,-349.],[4.,273.,3.36],14,.874))
        bits.append(block([x,25.4,-351.],[width+9.8,47.22,30.11],14,2.11))
        bits.append(block([x,46.16,-350.],[width+12.4,4.72,34.],14,1.32))
    return join(bits)
from turning import stock,develop
def fray(pos,normal):
    # Small wisps at the loose, mould-formed edge. Register their roots
    # to pairs of actual moving edge stations. No fibre breaks free.
    bank=[]
    u=np.linspace(0.,1.,9)
    for i,(line,inside,n) in enumerate([
          (pos[:,-1],pos[:,-2],normal[:,-1]),
          (pos[0],pos[1],normal[0]),
          (pos[-1],pos[-2],normal[-1])]):
        count=33 if i==0 else 14
        for j in range(count):
            h=(17.13*j+4.2*i)
            d=(j+.51+.312*cos(h))*(len(line)-1)/count
            ix=int(d)
            f=d-ix
            def at(a):return a[ix]+f*(a[ix+1]-a[ix])
            outward=unit(at(line)-at(inside))
            across=unit(line[ix+1]-line[ix])
            up=unit(at(n))
            p=at(line)-outward*.037
            for l in range(2 if j%4==0 else 1):
                extent=.181+.27*(.52+.48*sin(.717*h+3.2*l))
                dx=extent*u
                dy=.052*cos(.88*h)*np.sin((u*1.66+.26*l)*pi)
                dz=.64*extent*(sin(h+1.24*l)*u+.316*cos(h*.836)*u*u)
                root=p+up*.027*l
                path=root+np.outer(dx,outward)+np.outer(dy,up)+np.outer(dz,across)
                t=.024*(1.19-u)*(.94+.112*cos(h))
                bank.append(cable(path,t,12,5,axis=up))
    return join(bank)
def sheet(t,live):
    u,v,a,b=stock()
    h=leaf_clock(t,live)
    local,pitch=develop(h)
    pos=on(local,LC,LU)
    n=unit(np.cross(np.gradient(pos,axis=1),np.gradient(pos,axis=0)))
    chart=np.stack((a+1410.,b),-1)
    high=pos+n*.108
    underside=pos-n*.106
    pieces=[mesh(high,n,chart,1),mesh(underside,-n,chart,1)]
    for s in np.s_[0,:],np.s_[-1,:],np.s_[:,0],np.s_[:,-1]:
        pieces.append(grid_surface(np.stack([high[s],underside[s]]),1,np.stack([chart[s],chart[s]+[.02,.032]])))
    pieces.append(fray(pos,n))
    return join(pieces),pos,h
