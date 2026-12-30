"""Full size section and dated note on kraft stock."""
from PIL import Image
from pathlib import Path
import numpy as np
def artwork():
    with Image.open(Path(__file__).with_name("Sections.png")) as a:return np.asarray(a).copy()
