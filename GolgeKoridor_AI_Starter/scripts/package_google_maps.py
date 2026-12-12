"""Package the optional Google display update with the complete private pilot."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
destination = root.parent / 'GolgeKoridor_GoogleMaps_AreaSelection.zip'
ignored_dirs = {'.venv', '.geo_packages', '.cp5_tools', '.pytest_cache', '__pycache__', '.git', 'video_frames'}
ignored_files = {'cp2_server.pid', 'server.pid', 'server_stdout.log', 'server_stderr.log', 'video_check.png'}
with ZipFile(destination, 'w', compression=ZIP_DEFLATED, compresslevel=6) as archive:
    for file in sorted(root.rglob('*')):
        if not file.is_file() or any(part in ignored_dirs for part in file.relative_to(root).parts):
            continue
        if file.name in ignored_files or file.suffix in {'.pyc', '.pid', '.log'}:
            continue
        archive.write(file, Path(root.name) / file.relative_to(root))
with ZipFile(destination) as archive:
    assert archive.testzip() is None
    for required in ('frontend/google_map.js', 'docs/GOOGLE_MAPS.md', 'golgekoridor/api/main.py',
                     'models/satlens/model.safetensors', 'data/imagery/635a64355f1fd800066121f3.tif',
                     'presentation/GolgeKoridor_Pitch_CP5.pptx', 'presentation/GolgeKoridor_55s.mp4'):
        assert any(entry.endswith(required) for entry in archive.namelist()), required
print(f'{destination} ({destination.stat().st_size:,} bytes)')
