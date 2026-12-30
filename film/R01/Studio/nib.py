"""Independent date chart, retaining the exact pigment and drawing of E09."""
from inscriptionD import date_paths
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import sys
def new(path):
    dest=Path(path)/'December.png'
    assert not dest.exists() and not (dest.parent/'project.lock.json').exists()
    with Image.open(dest.parent/'Sections.png') as plate:
        rgb=plate.split()[:3]
    rng=np.random.default_rng(14121903)
    full=np.concatenate(list(date_paths()))
    print('physical bounds',full.min(0),full.max(0))
    scale=2048/1219.2
    s=6
    crop=np.array([164.,-335.])
    off=np.floor([2048,1024]+crop*scale).astype(int)
    field=Image.new('L',(601*s,166*s));n=ImageDraw.Draw(field)
    for line in date_paths():
        q=(line*scale+[2048,1024]-off)*s
        v=np.gradient(line,axis=0)
        d=np.sqrt((v*v).sum(1))
        direction=(.81*v[:,1]-.59*v[:,0])/np.maximum(.001,d)
        stroke=1.93+1.117*direction**2+.212*np.sin(line[:,0]*.44)+.09*rng.normal(size=len(q))
        for j in range(len(q)-1):
            a,b=q[j:j+2]
            k=int(rng.integers(215,242))
            n.line((tuple(a),tuple(b)),k,width=round(s*scale*stroke[j]),joint='curve')
            r=stroke[j]*s*scale*.476
            x,y=a
            n.ellipse((x-r,y-r,x+r,y+r),fill=k+5)
    alpha=Image.new('L',(4096,2048))
    alpha.paste(field.resize((601,166),Image.Resampling.LANCZOS),tuple(off))
    print('ink extent',alpha.getbbox())
    Image.merge('RGBA',(*rgb,alpha)).save(dest,compress_level=4)
if __name__=='__main__':new(sys.argv[1])
