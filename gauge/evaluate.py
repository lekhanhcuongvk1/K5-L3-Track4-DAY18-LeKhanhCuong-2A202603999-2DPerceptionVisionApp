import csv
import hashlib
import json
import time

import joblib
import numpy as np
from PIL import Image, ImageDraw

from .data import ROOT
from .model import predict,state


def evaluate():
    selection=json.loads((ROOT/'models/selection.json').read_text())
    assert hashlib.sha256((ROOT/'models/final.joblib').read_bytes()).hexdigest()==selection['model_sha256']
    bundle=joblib.load(ROOT/'models/final.joblib')
    with (ROOT/'dataset/manifest.csv').open(encoding='utf-8') as f: rows=[r for r in csv.DictReader(f) if r['split']=='test']
    predictions=[]; latencies=[]
    for r in rows:
        with Image.open(ROOT/r['path']) as im:
            start=time.perf_counter(); p=predict(bundle,im);latencies.append((time.perf_counter()-start)*1000)
        y=float(r['value'])
        predictions.append(dict(path=r['path'],source=r['source'],actual=y,predicted=p,abs_error=abs(y-p),actual_state=state(y),predicted_state=state(p)))
    error=np.array([r['abs_error'] for r in predictions])
    metrics={'test_count':len(rows),'MAE':float(error.mean()),'within_5':float((error<=5).mean()),'alert_accuracy':float(np.mean([r['actual_state']==r['predicted_state'] for r in predictions])),'max_error':float(error.max()),'errors_over_5':int((error>5).sum()),'baseline_constant_MAE':float(np.mean([abs(float(r['value'])-selection['baseline_train_mean']) for r in rows])),'mean_inference_ms':float(np.mean(latencies)),'model_sha256':selection['model_sha256'],'low':20,'high':70}
    (ROOT/'docs/test-metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    (ROOT/'docs/test-metrics.txt').write_text(f"Kết quả test: MAE = {metrics['MAE']:.6f}\n"+json.dumps(metrics,indent=2),encoding='utf-8')
    with (ROOT/'docs/test-predictions.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=predictions[0]);w.writeheader();w.writerows(predictions)
    (ROOT/'docs/errors').mkdir(exist_ok=True)
    # Largest actual numerical residuals; do not pretend small residuals exceed the tolerance.
    for i,r in enumerate(sorted(predictions,key=lambda r:r['abs_error'],reverse=True)[:3],1):
        with Image.open(ROOT/r['path']) as im:
            card=Image.new('RGB',(384,438),'white');card.paste(im.resize((384,384)),(0,0))
        d=ImageDraw.Draw(card);d.text((8,390),f"Actual: {r['actual']:.2f}  Predicted: {r['predicted']:.2f}",fill='black');d.text((8,410),f"Absolute error: {r['abs_error']:.2f} | {r['source']}",fill='black')
        card.save(ROOT/f'docs/errors/error-{i}.png')
    print(json.dumps(metrics,indent=2))


if __name__=='__main__': evaluate()
