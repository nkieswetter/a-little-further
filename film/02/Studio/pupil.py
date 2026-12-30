"""The Last Rib. Study edge integration in the shot's own pupil.
One axis of a uniform disc convolved with the four fixed shutter boxes.
A numerical design study only. No scene import or media processing.
"""
import numpy as np
from pathlib import Path
import json,sys,time
from proofread import write,read
def spiral(n,step=7):
    i=np.arange(n)*step%n
    a=i*2.399963229728653+.13071
    return np.sqrt((i+.5)/n)[:,None]*np.stack([np.cos(a),np.sin(a)],1)
def circle(x):
    v=x.clip(-1.,1.)
    y=np.sqrt((1.-v)*(1.+v))
    c=(np.arccos(-v)+v*y)/np.pi
    return c,x*c+2*y*y*y/(3*np.pi)
def reference(speed,res=65536):
    # z is divided by (1+speed), so each motion fills [-1,1].
    # Tabulate the analytic CDF, integrate it once for the absolute error moment.
    s=speed[:,None];u=np.linspace(-1,1,res+1)[None,:]*(1+s)
    table=np.zeros_like(u)
    safe=np.maximum(s,1.e-6)
    x=u+safe
    old=circle(x)[1]
    for k,w in enumerate((.16,.34,.34,.16)):
        y=u+(.5-.5*k)*safe
        c,new=circle(y)
        table+=(old-new)*(w*2/safe);old=new
    table[speed==0]=circle(u[speed==0])[0]
    c=table.clip(0,1)
    h=np.zeros_like(c)
    h[:,1:]=np.cumsum((c[:,1:]+c[:,:-1])/res,axis=1)
    center=np.sum(c*(1-c),axis=1)*2/res
    return c,h,center
class Table:
    def __init__(self,speeds,directions,n=48,spin=.1242,scale=None,res=12288):
        self.n=n
        self.weights=np.repeat(np.array([.16,.34,.34,.16]),n//4)/(n//4)
        self.time=(np.arange(n)+.5)*2/n-1
        self.res=res
        self.m=np.array(speeds)
        c,h,k=reference(self.m,res)
        phase=(np.arange(directions)[None,:]+spin+np.arange(len(self.m))[:,None]*.4841)*2*np.pi/directions
        self.radials=np.stack([np.cos(phase),np.sin(phase)],-1)
        self.x=self.radials/(1+self.m[:,None,None])
        self.u=self.time*self.m[:,None,None]/(1+self.m[:,None,None])
        self.c=c;self.h=h;self.k=k
        self.a=np.arange(len(speeds))[:,None,None]
        self.balance=np.ones_like(self.m) if scale is None else np.array(scale)
        self.balance/=self.balance.sum()
    def sample(self,y,probe=False):
        z=self.x@y.T+self.u
        addr=(z+1.)*(self.res*.5)
        i=np.int32(addr).clip(0,self.res-1)
        f=addr-i
        def lerp(g):
            a=g[self.a,i]
            return a+(g[self.a,i+1]-a)*f
        p=lerp(self.c)
        q=lerp(self.h)
        w=self.weights
        r=np.argsort(z,axis=-1)
        sr=w[r]
        lower=np.cumsum(sr,axis=-1)-sr*.5
        m=np.empty_like(lower)
        np.put_along_axis(m,r,lower,axis=-1)
        # Integral of squared CDF discrepancy. One half of energy distance.
        energy=np.sum((q-z*m)*(2*w),axis=-1)-self.k[:,None]
        if probe:
            rms=np.sqrt(np.maximum(0.,energy/2.))
            peak=abs(p-m)+.5*w
            detail=dict(table_center=(w@y).tolist(),table_area=(w@y**2).tolist(),
                   motion_correlation=((self.time*w)@y).tolist(),
                   average=float(np.sqrt(np.mean(rms**2))),worst=float(np.max(rms)),
                   rms_p95=float(np.quantile(rms,.95)),tails=float(np.max(peak)),
                   step95=float(np.quantile(np.max(peak,axis=-1),.95)),speeds=self.m.tolist(),
                   by_speed=np.sqrt(np.mean(rms**2,axis=1)).tolist())
            return detail
        g=(p-m)*w*2.
        grad=(np.transpose(g,(0,2,1))@self.x)*self.balance[:,None,None]
        return float(self.balance@energy.mean(1)),grad.sum(0)/energy.shape[1]
def test(y,table):
    q=table.sample(y,True)
    print('rms/p95/worst',*[round(q[k],5) for k in ('average','rms_p95','worst')],'step95/worst',round(q['step95'],4),round(q['tails'],4),'centre',np.round(q['table_center'],4),'speed centre',np.round(q['motion_correlation'],4))
    print('by group',np.round(q['by_speed'],4))
    return q
def optimise(y,table,steps):
    # Iteratively minimise the projected, normalised edge error.
    a=b=0.
    for i in range(1,steps+1):
        value,g=table.sample(y)
        a=.84*a+.16*g
        b=.989*b+.011*g**2
        gain=.036*(.04+.96*(1.-(i-1)/steps)**1.26)
        update=-gain*(a/(1.-.84**i))/(np.sqrt(b/(1.-.989**i))+1e-8)
        y=y+update
        y/=np.maximum(1.,np.linalg.norm(y,axis=1,keepdims=True)/.9997)
    return y
def run(n=48):
    t0=time.perf_counter()
    n=int(n)
    w=[0.,.031,.092,.181,.302,.517,.853,1.23,1.735,2.67,3.92,5.82,9.31,16.06,25.13]
    d=[3.,.9,.7,.85,.91,.93,1.34,1.14,1.03,1.03,.91,.87,.76,.48,.27]
    learn=Table(w,29,n,scale=d)
    # Unseen normal directions and speeds for the numerical comparison.
    validate=Table([0.,.057,.131,.244,.383,.64,1.,1.46,2.11,3.16,4.51,7.29,11.92,19.05,32.],131,n,spin=.87731,res=24576)
    prev=spiral(n)
    print('Inherited',n,flush=True)
    original=test(prev,validate)
    out=[]
    rng=np.random.default_rng(380651)
    for j in range(5):
        if j==0:init=prev
        elif j==1:init=spiral(n,1)
        elif j==2:init=spiral(n,n//2-5) if n>16 else spiral(n,n//2-1)
        else:init=prev[rng.permutation(n)]
        seed=optimise(init,learn,226)
        print('Candidate',j,flush=True)
        v=test(seed,validate)
        score=.71*v['average']+.24*v['rms_p95']+.05*v['worst']+.036*v['by_speed'][0]
        out.append(dict(score=score,points=seed.round(9).tolist(),report=v))
    choice=int(np.argmin([e['score'] for e in out]))
    print('Selected for photographic trial',choice,'CPU study elapsed',round(time.perf_counter()-t0,2),'seconds')
    write(dict(samples=n,start=prev.tolist(),baseline=original,design=out,choice=choice,
        scope='Ideal uniform pupil, four exposure weights, constant projected speed, straight edge. Units of speed are edge travel divided by the diameter of the defocused disc. Results inform tests in ASHEN. No adaptive exposure or global change.'),'Pupil-A'+str(n))
if __name__=='__main__':run(*sys.argv[1:])
