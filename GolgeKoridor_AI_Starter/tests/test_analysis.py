import numpy as np
from PIL import Image
import pytest
from golgekoridor.analysis.application.analyze import segment_image
from golgekoridor.analysis.domain.labels import summarize,colorize

class FakeModel:
    def predict(self,image):
        return np.full((image.height,image.width),5,dtype=np.uint8)

def test_tiling_preserves_original_shape():
    mask=segment_image(Image.new('RGB',(700,530)),FakeModel())
    assert mask.shape==(530,700)
    assert summarize(mask)['Tree']['percent']==100
    assert colorize(mask).shape==(530,700,3)

def test_background_reported_not_tree():
    assert summarize(np.array([[0,5]],dtype=np.uint8))['Tree']['percent']==50

def test_invalid_class_rejected():
    with pytest.raises(ValueError): summarize(np.array([[9]]))

def test_size_limit():
    with pytest.raises(ValueError): segment_image(Image.new('RGB',(2049,2049)),FakeModel())
