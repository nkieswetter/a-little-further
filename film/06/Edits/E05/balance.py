"""A small comparison balance on two parallel rockers. All design
dimensions are in millimetres. The opaque channel is the metal, including
the instrument wire. The optical channel carries only frayed silk."""
from turningkit import *
S=120.
LAMP=unit([.93,1.117,.274])
A=np.array([-21.012,31.08,.0]);B=A+np.array([13.339,-57.93,0.])
DIST=np.linalg.norm(B-A)
R=56.32;FRONT=33.12
AXIS=unit(B-A);PERP=unit(np.cross(Z,AXIS))
GATE=B+Z*51.1
PLATE=np.array([59.6,18.41,1.27])
NEEDLE=70.08
def ground():
    # Dark spruce working box, matt blue lining, light entering through
    # the inspection ports. All supporting hardware is in the shadow set.
    p=[]
    for k in range(15):
        t=-124.+25.91*k
        p.append(box([412.*sin(3.11*k)*.428,t,-198.72],[1480.,25.934,11.2],7))
        p.append(box([8.,t+12.816,-198.11],[1390.,.349,10.51],3))
    for x in [-399.,-273.,-134.,129.,248.,391.,533.]:
        p.append(box([x,40.,-186.],[12.27,365.,12.8],7))
        for y in np.arange(-96.,216.,56.73):
            p.append(pin([x,y,-182.],[x,y,-178.72],2.09,3,8,.23))
    for i in range(11):
        p.append(box([.0,-130.76,-194.+37.1*i],[1526.,36.87,17.32],0,pitch(pi*.5)))
    p.append(box([.0,263.9,-94.],[1547.,19.,223.],0))
    p.append(box([.0,263.9,169.],[1547.,19.,106.],0))
    # Cross sill, corner rebates and iron clamping ears of the aperture.
    for y in [-79.6,84.3]:
        p.append(box([0.,y,-187.6],[581.,9.71,10.4],0))
        p.append(box([0.,y+4.34,-180.23],[581.,1.16,4.54],5))
        for x in [-226.,-121.,5.4,101.4,221.]:
            p.append(box([x,y,-181.43],[12.45,13.05,2.28],3))
            p.append(screw([x,y,-180.11],2.18,Z,2,x*.838))
    for x in [-202.,195.]:
        p.append(box([x,56.,-181.37],[26.7,357.,18.43],0))
        p.append(box([x+11.2,50.,-172.84],[4.6,356.,1.21],5))
    for i in range(31):
        c=np.array([-323.1,-115.+12.36*i,-.0])
        p.append(box(c,[101.8,1.308,396.],3))
        c=np.array([-320.1,57.,-187.+12.31*i])
        p.append(box(c,[94.,366.,.953],3))
    for s in [-1.,1.]:
        p.append(box([682.*s,54.,0.],[27.,476.,426.],11))
        p.append(box([s*256.3,61.,-184.6],[11.,348.7,34.3],3,roll(s*.194)))
        p.append(box([s*160.,239.,10.6],[8.4,32.,422.],0))
    return scaleAll(stack(p),S)
def quadrant():
    # Six radial facets and a turned lip carry a separate pale face.
    a,r=np.meshgrid(np.linspace(-37.,37.,137)*D,[42.31,43.2,45.94,55.,70.05,74.2,74.52],indexing='ij')
    q=np.stack([np.sin(a)*r,-np.cos(a)*r,np.zeros_like(a)],2)+GATE
    uv=np.stack([-q[:,:,1]+GATE[1]-57.,q[:,:,0]-GATE[0]],2)
    parts=[grid(q,4,uv,np.broadcast_to(Z,q.shape))]
    parts.append(grid(q-2.46*Z,3,uv))
    for path in [q[0],q[-1],q[:,0],q[:,-1]]:
        wall=np.stack([path-2.46*Z,path-2.21*Z,path],1)
        parts.append(grid(wall,2))
        parts.append(strand(path+.03*Z,.371,2,7,Z))
    for s in [-1.,1.]:
        for radius in [46.25,69.16]:
            axis=roll(s*34.3*D)@(-Y)
            parts.append(screw(GATE+axis*radius,1.37,Z,1,s*.643))
        parts.append(tube(B-4.*Y+Z*47.,GATE+[-s*28.4,-54.3,-4.6],1.93,5.,3,Z))
    # A shallow rolled edge opposite the scored radial face.
    for j in range(-35,36):
        alpha=D*j
        outward=roll(alpha)@(-Y)
        x=GATE+74.785*outward
        parts.append(pin(x-Z*2.19,x+Z*.173,.124 if j%5 else .226,3,5))
    for y in [-1.14,-2.13]:
        theta=np.linspace(-37.,37.,113)*D
        parts.append(strand(GATE+Z*y+np.stack([np.sin(theta),-np.cos(theta),theta*.0],1)*74.566,.143,2,7,Z))
    return parts
def support():
    solid=quadrant()
    # Foot, twin uprights, crown, pivots, knife bearings and counter nuts.
    solid.append(box([-12.,-116.93,-4.],[173.5,9.66,132.6],0))
    solid.append(box([-14.,-110.94,-2.],[184.6,3.41,142.2],3))
    solid.append(box([-4.,-107.287,-31.],[96.1,4.02,39.],2))
    for x in [-84.,54.]:
        for z in [-61.,52.]:
            solid.append(pin([x,-121.,z],[x,-111.,z],3.14,2,18,.46))
            solid.append(screw([x,-109.2,z],3.125,Y,1,cos(x+z)))
    for x in [-38.,16.]:
        base=np.array([x,-105.24,-40.75])
        solid.append(tube(base,A+[.0,.2,-40.75],5.13,6.84,3,Z))
        solid.append(tube(base,B+[.0,.3,-40.75],4.98,7.91,3,Z))
        solid.append(box(base+Y*1.99,[21.25,3.91,14.8],2))
        solid.append(screw(base+[7.,3.88,.0],1.614,Y,1,.399))
    solid.append(tube(A+[0.,4.,-40.75],B-[.0,5.,40.75],7.3,11.22,3,Z))
    for i,c in enumerate([A,B]):
        solid.append(pin(c-48.*Z,c+Z*(44. if i==0 else 57.),1.34,1,19,.07))
        solid.append(lathe(c,Z,[[-47.,5.2],[-46.3,6.24],[-37.,6.19],[-35.,4.14],[-33.,3.743],[-32.72,2.93]],2,24))
        solid.append(pin(c+38.*Z,c+42.7*Z,4.67,2,22,.357))
        solid.append(ring(c+42.04*Z,Z,4.5,.378,1,21,6))
        if i==0:solid.append(screw(c+43.4*Z,2.6))
        else:solid.append(pin(c+43.*Z,c+53.3*Z,3.2,2,21,.28))
    # Restraint on the visible side bridges into the bearing rather than
    # crossing the face of the protractor or masking the pointer.
    solid.append(tube(A+[0.,0.,39.34],B+[0.,0.,39.34],1.537,4.06,5,Z))
    solid.append(tube(B+Z*39.34,[-41.,-106.,39.34],3.16,6.,3,Z))
    solid.append(tube([-41.,-106.,39.34],[-3.,-107.9,39.34],2.92,5.91,2,Z))
    # Helical trim around a fixed bearing.
    u=np.linspace(0.,13.9*TAU,224)
    spring=B+np.stack([3.89*np.cos(u),3.89*np.sin(u),35.14+.0579*u],1)
    solid.append(strand(spring,.131,5,5,Z))
    for x in [-77.,57.]:
        for z in [-21.,21.]:
            centre=[x,-109.317,z]
            solid.append(pin(centre,[x,-107.91,z],8.1,2,19,.419))
            solid.append(pin([x,-108.,z],[x,-104.477,z],4.63,3,6,.41))
            solid.append(screw([x,-104.576,z],2.2,Y,1,.492*z))
        solid.append(box([x,-110.671,.0],[7.27,4.931,81.146],3))
    # Tension adjusting screw and two lock nuts at the foot.
    c=np.array([-23.17,-72.8,39.56])
    solid.append(pin(c-15.777*X,c+X*16.96,1.428,1,16))
    for x in [-11.19,-6.63,7.416]:
        solid.append(pin(c+(x-1.04)*X,c+(x+1.04)*X,3.117,2,6,.32))
    solid.append(lathe(c,X,[[11.6,1.838],[12.9,5.546],[15.13,5.547],[16.53,2.09]],5,27))
    for i in range(25):
        v=roll(i/25.*TAU)@Y
        v=Y*v[1]+Z*v[0]
        solid.append(pin(c+5.554*v+12.94*X,c+5.554*v+15.12*X,.203,1,5))
    return solid
def lever(top):
    bits=[]
    for i,z in enumerate([-26.,30.09]):
        x0,x1=(-78.61,64.32) if top else (-69.46,59.42)
        a=Z*z
        bits.append(tube(a+X*x0,a+X*x1,1.465,2.93,5,Y,.145,[[0.,.793],[.28,1.007],[.534,1.143],[.618,1.077],[1.,.771]]))
        for x in [0.,-50.4,R]:
            bits.append(pin(a+X*x-1.32*Z,a+X*x+1.2*Z,2.716 if x else 4.414,2,16,.245))
        bits.append(pin(a-X*77.,a-X*57.,1.275,1,12,.13))
        if not top:
            bits.append(lathe(a-X*65.2,X,[[-4.53,2.246],[-4.28,3.225],[-3.53,3.83],[2.31,3.83],[3.15,2.626],[3.73,1.94]],2,21))
            for x in [-3.1,-2.34,-1.58,-.82]:
                bits.append(ring(a+X*(x-65.2),X,3.82,.117,3,21,4))
    for x in [-50.4,R]:
        bits.append(pin([x,0.,-29.74],[x,0.,FRONT+1.48],.81,1,11))
        bits.append(screw([x,.0,FRONT+1.39],1.323,Z,2,.31 if top else -.427))
    # Offset end weight and vertically presented resistance surfaces
    if top:
        for i in [-1.,1.]:
            p=np.array([-66.4,0.,i*14.884])
            bits.append(box(p,[.593,20.94,22.21],12,roll(.106)))
            bits.append(pin(p-10.53*Z,p+10.53*Z,.684,1,12))
            for y in [-10.39,10.39]:
                bits.append(pin(p-11.1*Z+Y*y,p+11.1*Z+Y*y,.34,2,8))
        bits.append(pin([-66.4,0.,-26.8],[-66.4,0.,30.84],.923,1,12))
        for z in (-25.91,30.08):
            lo=np.array([PLATE[0],.0,z])
            bits.append(pin(lo,lo+Y*(PLATE[1]-.48),1.033,1,14,.16))
            bits.append(lathe(lo,Y,[[14.67,1.31],[15.7,1.532],[17.43,3.21],[17.93,3.21]],2,21))
        bits.append(pin([R,-.67,-25.89],[PLATE[0],17.8,30.13],.318,5,8))
        bits.append(pin([R,-.67,30.01],[PLATE[0],17.8,-25.94],.318,5,8))
    else:
        c=Z*53.373
        # Bluing steel pointer with split root and a very thin silver spine.
        steps=[[.0,1.],[.081,.722],[.307,.497],[.779,.222],[.938,.182],[1.,.029]]
        bits.append(tube(c+4.3*Y,c-NEEDLE*Y,4.8,.564,3,Z,waist=steps))
        bits.append(tube(c+3.9*Y+Z*.289,c-66.85*Y+Z*.289,.526,.101,1,Z,waist=steps))
        bits.append(pin(c-Z*.9,c+.798*Z,4.687,3,25,.213))
        bits.append(screw(c+.806*Z,3.214,Z,2,.913))
        bits.append(ring(c+.947*Z,Z,3.826,.178,1,23))
        for side in [-1.,1.]:
            u=np.linspace(-.018,pi+.018,13)
            h=c+np.stack((2.337*side*np.sin(u),-10.+6.12*np.cos(u),u*.003),1)
            bits.append(strand(h,.332,3,6,Z))
        bits.append(pin(c+Y*1.2,c+Y*19.1,.724,3,7))
        bits.append(lathe(c+Y*15.43,Y,[[-1.7,2.13],[-1.29,2.68],[.9,2.648],[1.7,1.84]],2,19))
    return stack(bits)
def thimbles():
    # Collar and short turns of bronze strand, solid clamp to each cross pin.
    bits=[]
    for q in [1.,-1.]:
        c=(B-A)*(.5-.5*q)
        bits.append(ring(c,Z,1.284,.347,5,22,8))
        k=q*AXIS
        bits.append(lathe(c,k,[[.926,.619],[1.61,.796],[2.13,.781],[2.39,.571],[4.17,.587],[4.366,.454]],5,14))
        angle=np.linspace(.0,5.552*TAU,113)
        line=c+np.outer(2.64+angle*.044,k)+.657*(np.outer(np.cos(angle),Z)+np.outer(np.sin(angle),PERP))
        bits.append(strand(line,.132,2,5,k))
    for x,z in [(-50.4-R,0.),(-50.4-R,-59.12),(0.,-59.12)]:
        c=np.array([x-(.812 if z<0 else .0),.0,z])
        bits.append(pin(c,c+B-A,.358 if z<0 else .534,1,10))
        for u in [c,c+B-A]:
            bits.append(ring(u,Z,1.084,.423,5,14))
    return stack(bits)

