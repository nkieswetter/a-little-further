"""Graphite, water, scraping and stock. See Studio/federn2.py."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Pressure.png")) as a:return np.asarray(a).copy()
