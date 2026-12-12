from typing import Protocol
from PIL import Image
import numpy as np

class SegmentationModel(Protocol):
    def predict(self, image: Image.Image) -> np.ndarray: ...
