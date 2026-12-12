import numpy as np

LABELS = {0:'Background',1:'Bareland',2:'Rangeland',3:'Developed space',4:'Road',5:'Tree',6:'Water',7:'Agriculture land',8:'Building'}
PALETTE = np.array([(0,0,0),(128,0,0),(0,255,36),(148,148,148),(255,255,255),(34,97,38),(0,69,255),(75,181,73),(222,31,7)], dtype=np.uint8)

def summarize(mask):
    if mask.ndim != 2 or not mask.size or mask.min()<0 or mask.max()>8 or not np.issubdtype(mask.dtype,np.integer):
        raise ValueError('Invalid class mask')
    counts=np.bincount(mask.ravel(),minlength=9)
    return {LABELS[i]: {'pixels':int(n),'percent':round(100*int(n)/mask.size,3)} for i,n in enumerate(counts)}

def colorize(mask):
    summarize(mask)
    return PALETTE[mask]
