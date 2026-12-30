"""Original hand-incised coverage, two gradient components and cut depth."""
import numpy as np
from PIL import Image
from pathlib import Path
def artwork():
    with Image.open(Path(__file__).with_name('Engine1799.png')) as a:return np.asarray(a).copy()
