"""Hand-divided sector relative to the lower pivot."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Quarter.png")) as a:return np.asarray(a).copy()
