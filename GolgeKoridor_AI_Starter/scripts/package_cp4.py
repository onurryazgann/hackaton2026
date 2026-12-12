"""Build the private, self-contained CP4 handoff archive."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


root = Path(__file__).resolve().parents[1]
destination = root.parent / 'GolgeKoridor_CP4_verified.zip'
ignored_dirs = {'.venv', '.geo_packages', '.pytest_cache', '__pycache__', '.git'}
ignored_files = {'cp2_server.pid', 'server.pid', 'server_stdout.log', 'server_stderr.log'}
with ZipFile(destination, 'w', compression=ZIP_DEFLATED, compresslevel=6) as archive:
    for file in sorted(root.rglob('*')):
        if not file.is_file() or any(part in ignored_dirs for part in file.relative_to(root).parts):
            continue
        if file.name in ignored_files or file.suffix == '.pyc':
            continue
        archive.write(file, Path(root.name) / file.relative_to(root))
with ZipFile(destination) as archive:
    assert archive.testzip() is None
    required = ('models/satlens/model.safetensors', 'data/imagery/635a64355f1fd800066121f3.tif',
                'frontend/app.js', 'frontend/planning_ui.js', 'run.bat', 'docs/CP4_FINDINGS.md',
                'data/roads/konari_osm.xml', 'data/species.json', 'golgekoridor/planning/scenario.py')
    entries = archive.namelist()
    for relative in required:
        assert any(entry.endswith(relative) for entry in entries), relative
print(f'{destination} ({destination.stat().st_size:,} bytes, {len(entries)} entries)')
