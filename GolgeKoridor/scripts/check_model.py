"""Actual-weight smoke test; synthetic RGB exercises inference, not accuracy."""

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from golgekoridor.model_spec import LABELS, REVISION, verify_model_dir


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-dir", type=Path, default=ROOT / "models" / "satlens-segformer")
    parser.add_argument("--image", type=Path)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    try:
        verify_model_dir(args.model_dir)
        import numpy as np
        import torch
        from PIL import Image
        from transformers import AutoImageProcessor, SegformerForSemanticSegmentation

        if args.device == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA was requested but torch.cuda.is_available() is false")
        device = "cuda" if args.device == "cuda" or (args.device == "auto" and torch.cuda.is_available()) else "cpu"
        image = Image.open(args.image).convert("RGB") if args.image else Image.new("RGB", (512, 512), (42, 74, 100))
        processor = AutoImageProcessor.from_pretrained(args.model_dir, local_files_only=True, trust_remote_code=False)
        model = SegformerForSemanticSegmentation.from_pretrained(
            args.model_dir, local_files_only=True, trust_remote_code=False, use_safetensors=True
        ).to(device).eval()
        if tuple(model.config.id2label[i] for i in range(9)) != LABELS:
            raise RuntimeError("Loaded model label mapping is invalid")
        inputs = processor(images=image, return_tensors="pt").to(device)
        started = time.perf_counter()
        with torch.inference_mode():
            logits = model(**inputs).logits
            assert logits.ndim == 4 and logits.shape[0] == 1 and logits.shape[1] == 9
            assert bool(torch.isfinite(logits).all())
            resized = torch.nn.functional.interpolate(logits, size=(image.height, image.width), mode="bilinear", align_corners=False)
            mask = resized.argmax(dim=1).squeeze(0).cpu().numpy()
        assert mask.shape == (image.height, image.width)
        assert np.issubdtype(mask.dtype, np.integer) and mask.min() >= 0 and mask.max() < 9
        print(f"PASS real weights, revision={REVISION}, device={device}, logits={tuple(logits.shape)}, mask={mask.shape}, seconds={time.perf_counter()-started:.2f}")
        if not args.image:
            print("Synthetic smoke input only; no accuracy or local imagery validation.")
        return 0
    except (OSError, ValueError, RuntimeError, ImportError, AssertionError) as exc:
        print(f"Smoke test FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
