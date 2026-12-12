from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image
from ..domain.labels import LABELS
from ..domain.model_spec import WEIGHTS_SHA256, FILES

DEFAULT_MODEL = Path(__file__).resolve().parents[3] / 'models' / 'satlens'

def verify_files(path):
    path=Path(path)
    for name in FILES:
        if not (path/name).is_file():
            raise FileNotFoundError(f'Missing {name}; run scripts/prepare_model.py')
    weights=path/'model.safetensors'
    if weights.stat().st_size != 14_891_980:
        raise ValueError('Checkpoint size mismatch')
    with weights.open('rb') as stream:
        actual=hashlib.file_digest(stream,'sha256').hexdigest()
    if actual != WEIGHTS_SHA256:
        raise ValueError('Checkpoint SHA256 mismatch')
    config=json.loads((path/'config.json').read_text(encoding='utf-8'))
    if config.get('model_type')!='segformer' or config.get('architectures')!=['SegformerForSemanticSegmentation']:
        raise ValueError('Unexpected model architecture')
    if {int(k):v for k,v in config.get('id2label',{}).items()} != LABELS:
        raise ValueError('Unexpected model label mapping')
    if config.get('num_labels',len(LABELS)) != len(LABELS):
        raise ValueError('Unexpected model class count')
    processor=json.loads((path/'preprocessor_config.json').read_text(encoding='utf-8'))
    if processor.get('image_processor_type')!='SegformerImageProcessor' or processor.get('size')!={'height':512,'width':512}:
        raise ValueError('Unexpected image preprocessing configuration')

class SegFormerAdapter:
    def __init__(self, path=DEFAULT_MODEL, device='auto'):
        import torch
        from transformers import AutoImageProcessor, SegformerForSemanticSegmentation
        verify_files(path)
        self.torch=torch
        self.device=torch.device(('cuda' if torch.cuda.is_available() else 'cpu') if device=='auto' else device)
        self.processor=AutoImageProcessor.from_pretrained(str(path), local_files_only=True, trust_remote_code=False, use_fast=False)
        self.model, info=SegformerForSemanticSegmentation.from_pretrained(str(path), local_files_only=True, trust_remote_code=False, use_safetensors=True, output_loading_info=True)
        if any(info.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')):
            raise RuntimeError(f'Checkpoint loading issues: {info}')
        if self.model.config.id2label != LABELS:
            raise ValueError(f'Unexpected class mapping: {self.model.config.id2label}')
        self.model.to(self.device).eval()

    def predict(self,image):
        image=image.convert('RGB')
        inputs=self.processor(images=image,return_tensors='pt').to(self.device)
        with self.torch.inference_mode():
            logits=self.model(**inputs).logits
            if logits.shape[1]!=9 or not self.torch.isfinite(logits).all().item():
                raise RuntimeError('Invalid logits')
            logits=self.torch.nn.functional.interpolate(logits,size=(image.height,image.width),mode='bilinear',align_corners=False)
            return logits.argmax(dim=1)[0].cpu().numpy().astype(np.uint8)
