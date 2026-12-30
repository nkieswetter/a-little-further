"""The unchanged disc chart occupies the inscribed circle. Keep its mip
guard and recycle the unexposed square corners for two original swatches."""
import numpy as np
from PIL import Image
from pathlib import Path
def artwork():
    with Image.open(Path(__file__).with_name('Engine1799.png')) as a:atlas=np.asarray(a).copy()
    with Image.open(Path(__file__).with_name('Swatches.png')) as swatch:
        for j in (0,1):
            y=j*627
            rgb=np.asarray(swatch.crop((20,y+20,607,y+607)).convert('RGB'))
            dest=atlas[:627,3469*j:3469*j+627,1:]
            dest[:]=np.pad(rgb,((20,20),(20,20),(0,0)),mode='reflect')
    return atlas
