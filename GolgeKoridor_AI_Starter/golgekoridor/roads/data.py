"""Read the locally cached, attributed OSM XML snapshot. No network at inference time."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from shapely.geometry import LineString


WALKABLE = {'footway', 'pedestrian', 'path', 'living_street', 'residential',
            'tertiary', 'secondary', 'primary', 'unclassified', 'service'}
DENIED = {'no', 'private', 'agricultural', 'forestry', 'delivery'}


@dataclass(frozen=True)
class OSMWay:
    osm_id: int
    line: LineString
    tags: dict[str, str]


def is_walkable(tags):
    kind = tags.get('highway')
    if kind not in WALKABLE or tags.get('area') == 'yes':
        return False
    if tags.get('foot') in DENIED or tags.get('access') in DENIED:
        return False
    if tags.get('sidewalk') == 'no' and kind not in {'footway', 'pedestrian', 'path'}:
        return False
    if kind in {'primary', 'secondary', 'tertiary', 'service'} and tags.get('foot') != 'yes':
        # Explicitly mapped sidewalks or a foot access tag are stronger evidence.
        # Tertiary village streets without either remain a low-confidence centerline proxy.
        if kind != 'tertiary' or tags.get('sidewalk') not in {None, 'yes', 'both', 'left', 'right'}:
            return False
    return True


def read_osm(path: Path):
    root = ET.parse(path).getroot()
    nodes = {node.attrib['id']: (float(node.attrib['lon']), float(node.attrib['lat']))
             for node in root.findall('node')}
    ways = []
    for way in root.findall('way'):
        tags = {item.attrib['k']: item.attrib['v'] for item in way.findall('tag')}
        if not is_walkable(tags):
            continue
        coords = [nodes[ref.attrib['ref']] for ref in way.findall('nd') if ref.attrib['ref'] in nodes]
        if len(coords) < 2:
            continue
        line = LineString(coords)
        if line.length:
            ways.append(OSMWay(int(way.attrib['id']), line, tags))
    return ways
