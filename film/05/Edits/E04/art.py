"""Field book. Coverage is projected static tree shade, GBA the albedo.
East strip carries a turbulent weave above a relief and colour tile of shingle."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name('TheVale.png')) as a:return np.asarray(a).copy()
