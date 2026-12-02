import csv
import hashlib
import json
import time

import joblib
import numpy as np
from PIL import Image
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error

from .data import ROOT
from .model import feature


def train():
    start=time.perf_counter()
    with (ROOT/'dataset/manifest.csv').open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
    logs=[]; best=None
    for band in ((.22,.55), (.28,.62), (.35,.68)):
        parts={}
        for split in ('train','val'):
            selected=[r for r in rows if r['split']==split]
            x=[]
            for r in selected:
                with Image.open(ROOT/r['path']) as im: x.append(feature(im,band))
            parts[split]=(x,np.array([float(r['value']) for r in selected]))
        for alpha in (.01,1,100):
            model=Ridge(alpha=alpha).fit(*parts['train'])
            mae=float(mean_absolute_error(parts['val'][1],np.clip(model.predict(parts['val'][0]),0,100)))
            logs.append({'band_low':band[0],'band_high':band[1],'alpha':alpha,'val_mae':mae})
            if best is None or mae<best['val_mae']:
                best={'model':model,'band':band,'alpha':alpha,'val_mae':mae}
    (ROOT/'models').mkdir(exist_ok=True)
    joblib.dump(best, ROOT/'models/final.joblib')
    with (ROOT/'docs/train-log.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=logs[0]);w.writeheader();w.writerows(logs)
    selection={k:v for k,v in best.items() if k!='model'}
    selection.update(train_seconds=time.perf_counter()-start, train_count=640, val_count=160, test_used=False, model_sha256=hashlib.sha256((ROOT/'models/final.joblib').read_bytes()).hexdigest(), learned_coefficient=best['model'].coef_.tolist(), learned_intercept=float(best['model'].intercept_), baseline_train_mean=float(np.mean(parts['train'][1])), alert_low=20, alert_high=70, tolerance=5)
    (ROOT/'models/selection.json').write_text(json.dumps(selection,indent=2),encoding='utf-8')
    print(json.dumps(selection,indent=2))


if __name__=='__main__': train()
