"""Download the exact official revision; validate before using it."""

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from golgekoridor.model_spec import FILES, MODEL_ID, REVISION, verify_model_dir


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, default=ROOT / "models" / "satlens-segformer")
    args = parser.parse_args()
    try:
        from huggingface_hub import hf_hub_download
        args.model_dir.mkdir(parents=True, exist_ok=True)
        for name in FILES:
            source = Path(hf_hub_download(repo_id=MODEL_ID, filename=name, revision=REVISION))
            target = args.model_dir / name
            temporary = target.with_suffix(target.suffix + ".partial")
            shutil.copyfile(source, temporary)
            temporary.replace(target)
        verify_model_dir(args.model_dir)
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        print(f"Model preparation failed: {exc}\nTry again with network access or supply the authorized three files in --model-dir.", file=sys.stderr)
        return 1
    print(f"Verified official model: {MODEL_ID}@{REVISION} at {args.model_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
