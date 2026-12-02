import io

import joblib
from flask import Flask, jsonify, render_template, request
from PIL import Image, UnidentifiedImageError

from .data import ROOT
from .model import predict,state

app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=5*1024*1024
bundle=None


def get_model():
    global bundle
    if bundle is None: bundle=joblib.load(ROOT/'models/final.joblib')
    return bundle


@app.get('/')
def index(): return render_template('index.html')


@app.post('/api/read')
def read():
    try:
        low=float(request.form.get('low',20));high=float(request.form.get('high',70))
        if not (0<=low<high<=100): raise ValueError('Ngưỡng phải thỏa 0 ≤ thấp < cao ≤ 100.')
        if 'image' not in request.files: raise ValueError('Vui lòng chọn ảnh đồng hồ.')
        with Image.open(request.files['image'].stream) as source:
            if source.width*source.height>12_000_000: raise ValueError('Ảnh tối đa 12 megapixel.')
            im=source.convert('RGB');im.load()
        if abs(im.width/im.height-1)>.15: raise ValueError('Cần ảnh gần vuông, cắt sát một mặt đồng hồ.')
        value=predict(get_model(),im)
        return jsonify(value=round(value,2),state=state(value,low,high),low=low,high=high)
    except (ValueError,UnidentifiedImageError,OSError) as exc:
        return jsonify(error=str(exc)),400


@app.get('/api/sample')
def sample():
    # Independent demo source, not part of train/val/test metrics.
    from .data import render
    try:
        value=float(request.args.get('value',78))
    except ValueError:
        return jsonify(error='Value must be a number'),400
    if not 0<=value<=100: return jsonify(error='Value must be 0–100'),400
    out=io.BytesIO();render(value,30,5).save(out,format='PNG')
    from flask import Response
    return Response(out.getvalue(),mimetype='image/png')


if __name__=='__main__': app.run(host='127.0.0.1',port=8018,debug=False)
