"""Render the project's verified province geometry for the jury presentation."""
import json
from pathlib import Path
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
data = json.loads((root / 'data/tur_provinces.geojson').read_text(encoding='utf-8'))
image = Image.new('RGBA', (1800, 780), (0, 0, 0, 0))
draw = ImageDraw.Draw(image)
def xy(point):
    return ((point[0]-25.4)/19.8*1740+30, (42.4-point[1])/6.8*720+30)
for feature in data['features']:
    geometry=feature['geometry']
    polygons=geometry['coordinates'] if geometry['type']=='MultiPolygon' else [geometry['coordinates']]
    for polygon in polygons:
        draw.polygon([xy(p) for p in polygon[0]], fill='#315D50', outline='#8AC2A2', width=2)
        for hole in polygon[1:]:
            draw.polygon([xy(p) for p in hole], fill=(0,0,0,0))
image.save(root/'presentation/turkiye_81_il.png')
