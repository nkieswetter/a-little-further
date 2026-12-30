"""Root shade and the original local colours under the pasture."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Common.png")) as a:return np.asarray(a).copy()
