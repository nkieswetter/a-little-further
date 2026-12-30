"""Four illustrated leaves at 1,024 lines. Developed cloth, packing tape,
gold insulation, a basalt fracture. Original work on the production atlas.
Real dimensions stay attached to the photographed object."""
import sys
from pathlib import Path
from compass import *
# Join the image of the cell at zero to the other edge of the array.
G[640,:]=G[0,:]
G[:,640]=G[:,0]
def satin(x,y):
    # Plain weave and the flat spots of warp sizing. One frayed edge is
    # visible deep in the overlap. It stays inside the film at all times.
    s=(x-.5)*16.;v=(y-.5)*16.
    a=(s+.84+.00431*np.sin(7.183*v)+.00161*np.cos(11.71*v))/.2816
    b=(v-.257+.00431*np.sin(7.183*s)+.00161*np.cos(11.71*s))/.2938
    odd=(np.floor(a)+np.floor(b))%2
    i=np.abs(np.mod(a,1.)-.5)
    j=np.abs(np.mod(b,1.)-.5)
    u=np.minimum(1.,i/.461)
    w=np.minimum(1.,j/.473)
    warp=np.sqrt(1.-u*u)
    weft=np.sqrt(1.-w*w)
    cross=warp*weft
    k=warp*(.37+.63*odd)+weft*(1.-.63*odd)-.37*cross
    core=band(.33,.66,odd+1.67*(warp-weft))
    nr=vapour(a,b,.381,13,4)
    seed=noise(16.37*a,16.31*b,16)
    short=noise(6.41*a,6.17*b,5)
    grain=np.sin(17.317*a+6.413*b+1.341*nr)*core+np.sin(6.481*a-19.061*b-.767*nr)*(1.-core)
    flat=(1.-np.maximum(warp,weft))*.6+.491-.123*grain+.169*nr+.116*seed
    fill=.391+.16*short+.261*k+.169*nr-.261*cross
    tint=.143+.146*grain+.217*seed+.427*ridge0(v,.019*s+.461,1.2)+.317*nr
    return np.stack([k,flat,fill,tint],-1)
def ridge0(x,a,w):return np.exp(-np.minimum(160.,((x-a)/w)**2))
def bond(x,y):
    # A curl of air in the cement, parallel comb marks, pale wet islands.
    s=(x-.5)*16./.709
    a=(y-.5)*16./1.761
    glint=0.
    slip=vapour(s,a,1.981,12,3)
    grain=vapour(.37*s,4.31*a,8.11,6,4)
    sheet=band(.116,.231,slip+.319*grain-.041*np.sin(s*1.101))
    fold=1.3*a+.471*s+.117*np.sin(1.42*s)+.067*slip
    tooth=np.cos(86.1*fold+.7*grain+.141*s)
    scar=band(.113,.87,noise(13.3*s,113.4*a,55)+.141*tooth)
    for j in range(9):
        g=1.317*np.sin(12.31*j)+.417
        glint+=ridge0(fold+g,(.367*j-1.31)*s+.41*np.cos(s*.13+j),.041+.027*abs(np.sin(j*1.47)))
    gum=.317+.376*sheet+.211*grain+.077*tooth+.29*glint
    copper=.423+.171*grain+.159*slip+.144*scar
    return np.stack([gum,copper,.16+.36*scar+.46*sheet,.21+.347*slip+.276*glint+.171*grain],-1)
def foil(x,y):
    # Clean planar kinks with rough inner breaks on the polymer backing.
    a=x*41.;b=y*31.
    base=vapour(a,b,.428,1,5)
    ed=vapour(a*1.3,b*.6,.971,11,4)
    angular=np.abs(a-.527*b+1.318*np.sin(11.*base*.091)+.071*ed)
    lam=np.sin(7.51*angular)*np.cos(2.37*b+.4*np.sin(a*1.431))
    vein=band(.213,.751,vapour(a+.31*base,b,1.38,7,3)+.184*ed)
    strip=.371+.167*base+.213*lam+.109*ed
    fold=.067+.831*band(.169,.211,base-.171*ed+.171*lam)
    grit=.469+.207*vapour(a,b,4.179,2,3)+.141*ed
    return np.stack([strip,fold,grit,vein+.103*ed],-1)
def olivine(x,y):
    # A dark rind across the old fracture, short wet-looking mineral
    # flecks and a windward pocket with a trace of iron-rich powder.
    u=(x-.5)*4.;v=(y-.5)*3.
    k=vapour(u,v,3.713,1,6)
    w=vapour(2.*u,v,9.31,5,5)
    m=vapour(3.96*u,v,13.1,18,4)
    n=vapour(u,v,91.2,13,3)
    q=v+.731*u+.081*k+.461*np.sin(.94*u)+.019*w
    vein=ridge0(q,.41,.046)+.51*ridge0(q,.284,.014)
    rind=band(.231,.541,k+.214*w-.213*m+.181*n)
    chipped=band(.9,1.22,w+.441*n)
    red=band(.13,.51,w-.571*n-.471*vein)
    return np.stack([.277+.141*m+.179*n+.331*rind,.431+.211*k+.184*w+.196*vein,
        .123+.563*chipped+.591*red+.141*n,.139+.514*rind+.614*vein],-1)
def leaves(root):
    p=Path(root)/'Press.png'
    assert not p.exists() and not (p.parent/'project.lock.json').exists()
    a=np.empty((1024,4096,4),np.uint8)
    x0=(np.arange(1024,dtype=np.float32)+.5)/1024.
    for i in range(0,1024,128):
        x,y=np.meshgrid(x0,x0[i:i+128])
        for j,fn in enumerate((satin,bond,foil,olivine)):
            a[i:i+128,j*1024:j*1024+1024]=(saturate(fn(x,y))*255.+.5).astype(np.uint8)
    Image.fromarray(a).save(p,compress_level=4)
if __name__=='__main__':leaves(sys.argv[1])

