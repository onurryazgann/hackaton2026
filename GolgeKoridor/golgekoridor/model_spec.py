"""Pinned, independently checkable model identity and class contract."""

import hashlib
import json
from pathlib import Path

MODEL_ID = "boehnen/satlens-segformer"
REVISION = "19cdd879e535d76e7fcbbd1e8b54dac9c1da90d6"
WEIGHTS_SHA256 = "68f1c70396d3e1b5a9b752408cadbafa90c655da816564ce7d9646b112392ac0"
WEIGHTS_SIZE = 14_891_980
FILES = ("config.json", "preprocessor_config.json", "model.safetensors")
LABELS = (
    "Background", "Bareland", "Rangeland", "Developed space", "Road",
    "Tree", "Water", "Agriculture land", "Building",
)


def verify_model_dir(directory: Path) -> None:
    directory = Path(directory)
    missing = [name for name in FILES if not (directory / name).is_file()]
    if missing:
        raise ValueError(f"Missing model files in {directory}: {', '.join(missing)}")
    weights = directory / "model.safetensors"
    if weights.stat().st_size != WEIGHTS_SIZE:
        raise ValueError(f"Wrong model weight size: {weights.stat().st_size} bytes")
    with weights.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != WEIGHTS_SHA256:
        raise ValueError(f"Model SHA256 mismatch: {digest}")
    config = json.loads((directory / "config.json").read_text(encoding="utf-8"))
    labels = config.get("id2label", {})
    if config.get("model_type") != "segformer" or config.get("num_labels", len(labels)) != 9:
        raise ValueError("Model architecture/label count does not match pinned SegFormer")
    if tuple(labels.get(str(i)) for i in range(9)) != LABELS:
        raise ValueError("Model label mapping differs from the pinned nine classes")
    processor = json.loads((directory / "preprocessor_config.json").read_text(encoding="utf-8"))
    if processor.get("image_processor_type") != "SegformerImageProcessor":
        raise ValueError("Unexpected image processor")
