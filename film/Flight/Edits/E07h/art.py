"""A plate for cotton, amber adhesive, thermal insulation and basalt."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Press.png")) as a:return np.asarray(a).copy()
