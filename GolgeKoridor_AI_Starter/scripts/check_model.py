import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from PIL import Image
import numpy as np
from golgekoridor.analysis.data.segformer import SegFormerAdapter,DEFAULT_MODEL
from golgekoridor.analysis.application.analyze import segment_image
from golgekoridor.analysis.domain.labels import summarize,colorize
from golgekoridor.analysis.domain.model_spec import MODEL_ID,REVISION

p=argparse.ArgumentParser(); p.add_argument('--image',type=Path); p.add_argument('--device',choices=['auto','cpu','cuda'],default='auto'); p.add_argument('--model-dir',type=Path,default=DEFAULT_MODEL); p.add_argument('--out',type=Path,default=Path('outputs')); args=p.parse_args()
model=SegFormerAdapter(path=args.model_dir,device=args.device)
# Synthetic input tests the execution path only; it never validates geographic accuracy.
image=Image.open(args.image).convert('RGB') if args.image else Image.fromarray(np.random.default_rng(42).integers(0,256,(512,512,3),dtype=np.uint8))
t=time.perf_counter(); mask=segment_image(image,model); elapsed=time.perf_counter()-t
assert mask.shape==(image.height,image.width)
report={'model':MODEL_ID,'revision':REVISION,'device':str(model.device),'runtime_seconds':round(elapsed,3),'input_type':'user_image' if args.image else 'synthetic_smoke_test_only','width':image.width,'height':image.height,'classes':summarize(mask),'accuracy_validated':False}
args.out.mkdir(parents=True,exist_ok=True)
Image.fromarray(mask).save(args.out/'mask_ids.png'); Image.fromarray(colorize(mask)).save(args.out/'mask_color.png')
Image.blend(image,Image.fromarray(colorize(mask)),.45).save(args.out/'overlay.png')
(args.out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
