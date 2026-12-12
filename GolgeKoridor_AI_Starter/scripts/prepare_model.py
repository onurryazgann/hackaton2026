import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from huggingface_hub import snapshot_download
from golgekoridor.analysis.domain.model_spec import MODEL_ID, REVISION, FILES
from golgekoridor.analysis.data.segformer import DEFAULT_MODEL, verify_files

if __name__=='__main__':
    snapshot_download(repo_id=MODEL_ID,revision=REVISION,allow_patterns=list(FILES),local_dir=DEFAULT_MODEL)
    verify_files(DEFAULT_MODEL)
    print(f'Checkpoint downloaded and SHA256 verified: {DEFAULT_MODEL}')
