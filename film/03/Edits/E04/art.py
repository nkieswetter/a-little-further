"""New measured penwork for the page. No film frames or concept art."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import math
import numpy as np
from tendon import A,REST_B,REST_C,filing
def drawings():
    rng=np.random.default_rng(4924)
    unit=4096/240
    ss=3
    ink=Image.new('L',(4096*ss,3072*ss))
    nib=ImageDraw.Draw(ink)
    transfer=True
    def mark(points,w=.16,k=185,noise=.018,taper=True):
        pts=np.asarray(points)
        length=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
        if length[-1]<.01:return
        u=np.linspace(0.,1.,int(length[-1]*9)+3)
        x,z=np.array([np.interp(length[-1]*u,length,v) for v in pts.T])
        # Oblique transfer of the real seated profile. The point stays true,
        # with 0.630 of the axis height returned toward the front of the page.
        # Every pen trial after this one has its own construction.
        if transfer:
            z+=.630*np.interp(x,[-49.,A[0],REST_B[0],REST_C[0]],[A[1]+1.,A[1],REST_B[1],0.])
        sway=rng.uniform(-3.,3.)
        count=int(length[-1]*.6)+3
        for a in [x,z]:
            a+=np.interp(u,np.linspace(0.,1.,count),rng.normal(0,noise,count))
        pressure=(1.08+.26*np.cos(13.*u+sway)+.115*np.sin(4.2*u+sway)+rng.normal(0,.146,len(u)))
        if taper:pressure*=np.minimum(1.,np.minimum(u*11+.29,(1-u)*6+.044))
        px=(x+121)*unit*ss;pz=(z+90)*unit*ss
        for i in range(len(u)-1):
            nib.line((px[i],pz[i],px[i+1],pz[i+1]),int(np.clip(k*(.96+.13*pressure[i]+rng.normal(0,.042)),1,255)),width=max(1,round(1.39*w*unit*ss*pressure[i])))
    def ellipse(x,z,a,b=None,w=.16,k=184,from_a=0.,to_a=6.5):
        t=np.linspace(from_a,to_a,84)
        mark(np.stack([x+a*np.cos(t),z+(b or a)*np.sin(t)],-1),w,k,.015)
    def wing(x,z,s=1.,angle=0.,opacity=1.):
        # Lay the side elevation back onto the page, with the real rest radius at the apex.
        def line(p,w=.14,k=186,noise=.042):
            p=np.asarray(p,float)
            p[:,1]+=(p[:,0]-30.)*angle
            mark(p*s+[x,z],w*(.55+.65*s),k*opacity,noise)
        X,Z=REST_B[0],RZ(REST_B[1])
        X1,Z1=REST_C[0],RZ(REST_C[1])
        line([[-30,-16],[-12,-15.1],[0,-14],[X,Z],[X1,Z1],[X1+5,.9]],.084,109)
        for side in (1,-1):
            line([[-41,-15+5*side],[-24,-14+3.1*side],[-17,-14.46+2.52*side],[-8,-14+2.22*side],[-2.1,-14+3.7*side]],.175,206)
            line([[1.7,-14+3.7*side],[7,-13.16+2.85*side],[14,-12.12+1.97*side],[24,-10.66+1.78*side],[30,-9.81+2.2*side],[X-.9,Z+2.78*side]],.193,221)
            line([[X+1.13,Z+2.47*side],[X+7,Z+1.58+2.*side],[X+17,Z+3.93+1.55*side],[X1-4,-1.32+.69*side],[X1,Z1+.47*side],[X1+2.15,.18+.24*side]],.162,203)
            line([[-19,-14+side*3.47],[-6,-14+side*3.25],[0,-14+side*4.1],[15,-11.83+side*2.12],[22,-11.16+side*2.39]],.093,112)
        for cx,cz,r in ((0,-14,4.12),(X,Z,2.98)):
            centre=(cx*s+x,z+s*(cz+(cx-30)*angle))
            for a,b,w,k in [(r,r,.192,225),(r-.67,r-.59,.105,152),(r*.221,r*.237,.215,225)]:
                ellipse(*centre,s*a,s*b,s*w,k*opacity)
            line([[cx-.2,cz-r-2.],[cx+.093,cz+r+.77]],.064,108)
            ellipse(centre[0]-.13*s,centre[1]+.09*s,r*1.063*s,r*1.082*s,.102*s,116*opacity,.97,5.43)
            for i in range(9):
                u=i/9*1.04+.325
                line([[cx-u*r*.76,cz+r*.63],[cx-u*r*.9-.64,cz+r*.9]],.072,152)
        line([[X+4.4,Z-1.5],[X+7.8,Z-5.76],[X+9.25,Z-5.47],[X+8.66,Z]],.18,185)
        line([[-21,-22],[4.35,-17.62],[X+8,Z-5.18]],.136,166)
        line([[X1-6,-1.53],[X1+.4,.003],[X1+4,.678]],.162,215)
        line([[X1+.45,-.95],[X1+.43,.51]],.142,179)
        # Scrape of a second shoulder and the attempted stroke that curled too soon.
        line([[X+1.57,Z-2.89],[X+4.1,Z-1.53],[X+9.25,Z-.31],[X+18.72,Z+2.5],[X+24.17,Z+4.29]],.126,175,.038)
        line([[X+2.21,Z+2.34],[X+5.1,Z+2.84],[X+8.25,Z+3.35],[X+17.88,Z+5.5],[X+25.14,Z+6.661],[X1-3,Z1+.041]],.103,179,.041)
        line([[X+2.33,Z+.69],[X+9.22,Z+1.89],[X+14.73,Z+3.38],[X1-2.812,-.98]],.084,127)
        for j in range(14):
            a=j*.504
            line([[X+3.6+a,Z+1.487+a*.264],[X+2.924+a,Z+3.09+a*.205]],.061,128,.032)
        for j in range(11):
            a=j*.627
            line([[X-11.2+a,Z-1.31+a*.273],[X-12.08+a,Z-.40+a*.24]],.059,133)
        for j in range(4):
            xj=X+11.6+.44*j
            line([[xj,Z+.867],[xj-.67,Z+2.246],[xj-.78,Z+4.63]],.126,168,.033)
        line([[-12,-11.72],[-9.,-8.62],[-8,-6.89],[7.91,-5.31],[8.07,-8.23],[9.44,-10.03]],.097,142,.028)
    def RZ(y):return -float(y)
    wing(0.,0.)
    # Try the thrust again. Pen shading follows the lower edge of the actual
    # carved pieces. Leave the needle clear, catch a little more ink in the hinge.
    rng=np.random.default_rng(21922)
    for x0,x1,z0,z1,amount in ((-26.,-3.,-10.8,-10.75,46),(2.8,29.,-10.56,-7.59,48),(35.77,53.4,-6.13,-2.62,30)):
        for j in range(amount):
            u=(j+rng.uniform(-.22,.22))/amount
            x=x0+(x1-x0)*u
            z=z0+(z1-z0)*u+.377*math.sin(6.1*u+.2)+rng.normal(.0,.102)
            reach=rng.uniform(.92,1.63)*(1.2+.69*math.sin(7.04*u+.93))
            a=reach*rng.uniform(.61,1.29)
            mark([(x,z),(x-.37*a,z+reach*.47),(x-a,z+reach)],rng.uniform(.093,.147),rng.choice([99,181,149,168]),.053)
    mark([(1.1,-10.4),(8.,-10.42),(20.,-8.96),(31.77,-7.19)],.139,190,.068)
    mark([(27.,-11.29),(29.18,-13.67),(32.12,-13.02),(34.46,-12.18)],.126,126,.073)
    mark([(34.03,-6.1),(39.7,-5.12),(47.11,-3.47),(52.11,-3.07)],.135,213,.047)
    mark([(34.06,-11.83),(38.26,-11.58),(40.42,-16.27),(42.27,-15.96),(42.33,-10.1),(53.1,-7.3)],.139,162,.065)
    # Three rests of the nib on the working drawing. The turn holds more
    # ink than the departing stroke. Keep the paper beyond the tip clean.
    keep=rng
    rng=np.random.default_rng(16134)
    def rest(x,z,w,d,angle):
        along=np.array([math.cos(angle),math.sin(angle)])
        right=np.array([-along[1],along[0]])
        def point(a,b):return np.array([x,z])+a*along+b*right
        mark([point(-.61*d,.0),point(-.14*d,.06*w),point(.21*d,-.06*w),point(.9*d,.09*w)],w,245,.024,True)
        mark([point(-.19*d,.18*w),point(.07*d,-.01*w),point(.32*d,.07*w)],w*.64,248,.012,False)
        for j in range(5):
            r=rng.uniform(-.41,.19)*d
            t=(.51+.68*rng.random())*w*(1. if j%2 else -1.)
            mark([point(r,.0),point(r+.052,t*.72),point(r+.099,t)],.043,111,.026)
    rest(.709,-10.006,.319,1.51,-.193)
    rest(REST_B[0]-.693,-REST_B[1]+2.899,.279,1.12,.164)
    rest(REST_C[0]+.172,.008,.197,.724,.31)
    rng=keep
    transfer=False
    # Earlier, unconnected movement studies are drawn individually.
    def quick(x,z,scale,slope,opacity,elbow=1):
        def draw(p,w=.168,k=214):
            out=[]
            for a,b in p:
                out.append((x+a*scale,z+(b+a*slope)*scale))
            mark(out,w*min(1.,scale+.15),k*opacity,.067)
        for j in (0.,1.):
            draw([(-8.,-1.+j*3.),(-3.,-.45+3*j),(0.,-1.+3.21*j),(5.7,-1.53+2.51*j),(12.,-1.21+2.17*j),(17.,-.63+2.*j)],.231-j*.021,209)
            draw([(18.3,-.16+3.03*j),(23.9,1.5+2.02*j),(32.,4.6+1.47*j),(39.97,8.14+j*.58)],.206,221)
        draw([(-.44,.19),(8.,-.28),(18.,.84),(28.17,4.1),(33.56,6.74),(42.1,9.496)],.119,178)
        draw([(1.2,-5.07),(10.37,-4.94),(17.12,-3.3),(23.2,-3.19),(32,3.07),(38.24,7.64)],.18,194)
        draw([(19.82,1.09),(22.49,-4.66),(23.64,-4.05),(24.79,2.077)],.201,198)
        if elbow:
            draw([(-.43,6.719),(-1.24,1.194),(.06,-6.73),(1.85,-6.44),(2.91,2.78),(2.43,6.08)],.203,186)
            draw([(7,.28),(11.65,4.44),(22.89,6.84),(23.72,2.)],.132,162)
            draw([(.89,-5.),(15.,-2.7),(18.,.17),(21.56,-3.45)],.151,178)
        for a,c,r in ((.43,.54,2.18),(18.323,1.,1.71)):
            X=x+a*scale;Z=z+(c+a*slope)*scale
            ellipse(X,Z,r*scale,r*scale*1.121,.192,232*opacity,.07,6.063)
            ellipse(X-.09,Z+.14,r*scale*.37,r*scale*.32,.148,231*opacity)
            ellipse(X+.31,Z-.27,r*scale*1.12,r*scale*1.143,.149,151*opacity,-1.31,2.56)
        for i in range(24 if elbow else 9):
            d=5.33+.388*i+rng.normal(0.,.092)
            reach=rng.uniform(.21,1.44)*1.31
            draw([(d,1.12),(d-.441*reach,1.13+reach)],.121,163)
    quick(77.47,-47.8,.938,-.035,.784)
    quick(.2,40.3,1.028,.058,.78)
    quick(32.53,31.9,.612,-.083,.64,0)
    # Opening stays sparse enough that the real silk reads as one stroke.
    rng=np.random.default_rng(86571)
    # Fragmentary, quick alternatives by the incoming stroke.
    for x,z,s in ((-86.,14.8,1.),(-96.,1.,.7),(-54.,3.45,.91)):
        ellipse(x,z,s*2.26,s*2.28,.128,152,.27,6.49)
        ellipse(x,z,s*.666,s*.692,.099,186)
        ellipse(x+.04,z+.18,s*2.26,s*2.26,.094,108,1.72,5.52)
        for k in (0,1):
            mark([(x+2.07,z+k*1.43),(x+9,z+k*1.71-.66),(x+19.62,z-2+k*.81),(x+27,z-3.4)],.117,155)
        for j in range(12):
            mark([(x+1.6+j*.4,z+1.2-.035*j),(x+1.96+j*.4,z+2.096-.086*j)],.079,108)
    # The lighter alternatives leave the nib's crossing clear.
    mark([(-110,9),(-95,7.65),(-84,6.17),(-74,5.1),(-67,4.2)],.083,84)
    for i in range(2):
        mark([(-108,21.1+.31*i),(-95,17.31+.47*i),(-83,12.1+.55*i),(-74,9.17+.32*i),(-59,4.92)],.119-.062*i,153-52*i)
    mark([(-106.,11.84),(-99.,10.774),(-95.,9.699),(-87.,8.471),(-79.38,7.14)],.062,80)
    # Red chalk, left incomplete. Separate channel so the powder can break in the tooth.
    ink=ink.resize((4096,3072),Image.Resampling.LANCZOS)
    chalk=Image.new('L',(4096*ss,3072*ss));nib=ImageDraw.Draw(chalk)
    for x,z,D,rot in ((-78,4.14,11,-.95),):
        d=np.array([math.cos(rot),math.sin(rot)])*D
        e=np.array([-d[1],d[0]])
        def point(u,v=0.):return [x,z]+d*u+e*(.052*math.sin(u*3.95)+v)
        mark([point(t) for t in np.linspace(-.16,1.03,27)],.254,122,.072)
        for k in (-1,1):
            mark([point(u,.24*k*math.sin(u**.8*math.pi)) for u in np.linspace(.063,.733 if k<0 else .913,21)],.163,117,.093)
            for u in np.linspace(.08,.84,10):
                mark([point(u,0.),point(u+.21*(1-u),k*.205*math.sin(min(1,u+.2)*math.pi))],.109,94,.109)
    return ink, chalk.resize((4096,3072),Image.Resampling.LANCZOS)
def artwork():
    atlas=np.zeros((4096,4096,4),'u1')
    ink,chalk=drawings()
    atlas[:3072,:,0]=np.asarray(ink)
    atlas[:3072,:,1]=np.asarray(chalk)
    from penwork import corkscrew,sheet_of_wings
    atlas[:3072,:,2]=np.asarray(corkscrew())
    atlas[:3072,:,3]=np.asarray(sheet_of_wings())
    sample=Image.open(Path(__file__).with_name('Swatches.png')).convert('RGB')
    for j in range(4):
        x,y=627*(j%2),627*(j//2)
        rgb=np.asarray(sample.crop((x+20,y+20,x+607,y+607)))
        tile=np.pad(rgb,((218,219),(218,219),(0,0)),mode='reflect')
        atlas[3072:,1024*j:1024*(j+1),1:]=tile
    # The unused red channel under the physical swatches is the
    # rest chart of the pinned timbers. Keep the pencil test clear.
    from wright import grain_texture
    grain_texture(atlas)
    # Set to 255 only on a separately sealed, deliberately unprinted proof.
    atlas[3096:3116,14:34,0]=0
    return atlas
