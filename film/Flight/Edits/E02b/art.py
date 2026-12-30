"""Tapes, seams, needlework and reinforcement patches on rest coordinates."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Cotton.png")) as a:return np.asarray(a).copy()
