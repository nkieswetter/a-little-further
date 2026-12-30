"""A paired rest-coordinate chart, macro cotton and the atmosphere."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Pressure.png")) as a:return np.asarray(a).copy()
