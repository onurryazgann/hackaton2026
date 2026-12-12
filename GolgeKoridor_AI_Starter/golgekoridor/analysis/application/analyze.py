import numpy as np
from PIL import Image
from ..domain.labels import summarize
from ..domain.ports import SegmentationModel


def segment_image(image: Image.Image, model: SegmentationModel, tile_size=512):
    """Native-resolution 512px tiles, edge-pad partial tiles; no fabricated output."""
    image=image.convert('RGB')
    if image.width*image.height>4_194_304:
        raise ValueError('Maximum 4,194,304 pixels per analysis; select a smaller region')
    mask=np.empty((image.height,image.width),dtype=np.uint8)
    for y in range(0,image.height,tile_size):
        for x in range(0,image.width,tile_size):
            tile=np.asarray(image.crop((x,y,min(x+tile_size,image.width),min(y+tile_size,image.height))))
            h,w=tile.shape[:2]
            padded=np.pad(tile,((0,tile_size-h),(0,tile_size-w),(0,0)),mode='edge')
            part=model.predict(Image.fromarray(padded))
            if part.shape!=(tile_size,tile_size):
                raise ValueError('Model returned incorrect dimensions')
            summarize(part)
            mask[y:y+h,x:x+w]=part[:h,:w]
    return mask
