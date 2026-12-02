"""Deterministic synthetic data; sources are split before rendering."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def render(value, source, sample):
    rng = np.random.default_rng(18000 + source * 1000 + sample)
    design = np.random.default_rng(7200 + source)
    size = 192
    bg = tuple(int(x) for x in design.integers(185, 240, 3))
    im = Image.new('RGB', (size, size), bg)
    d = ImageDraw.Draw(im)
    cx, cy = 96 + rng.uniform(-2, 2), 96 + rng.uniform(-2, 2)
    radius = 80
    face = int(design.integers(228, 256))
    d.ellipse((cx-radius-3, cy-radius-3, cx+radius+3, cy+radius+3), fill=(55, 62, 70))
    d.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=(face, face, face))
    for i in range(51):
        a = np.deg2rad(135 + i * 5.4)
        r0 = radius * (0.80 if i % 5 == 0 else 0.89)
        d.line((cx+r0*np.cos(a), cy+r0*np.sin(a), cx+radius*.95*np.cos(a), cy+radius*.95*np.sin(a)), fill=(45, 45, 45), width=2 if i % 5 == 0 else 1)
    for i in range(0, 101, 20):
        a = np.deg2rad(135+i*2.7)
        d.text((cx+radius*.68*np.cos(a)-5, cy+radius*.68*np.sin(a)-4), str(i), fill=(65, 65, 65))
    a = np.deg2rad(135 + value * 2.7)
    length = radius * rng.uniform(.73, .83)
    color = [(175, 25, 25), (30, 35, 45), (25, 60, 145)][source % 3]
    d.line((cx, cy, cx+length*np.cos(a), cy+length*np.sin(a)), fill=color, width=int(design.integers(2, 5)))
    d.ellipse((cx-5, cy-5, cx+5, cy+5), fill=(45, 45, 45))
    d.text((cx-17, cy+37), '0 - 100', fill=(90, 90, 90))
    # Source-level blur and photo-like noise; no model output or label is stamped onto image.
    im = im.filter(ImageFilter.GaussianBlur(float(design.uniform(.05, .85))))
    arr = np.asarray(im).astype(float)
    yy, xx = np.mgrid[:size, :size]
    lighting = 1 + float(design.uniform(-.12, .12)) * (xx/size-.5)
    arr = arr * lighting[..., None] + rng.normal(0, design.uniform(1, 5), arr.shape)
    return Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))


def generate():
    rows = []
    # Independent design IDs, not shuffled adjacent frames. No augmentation before splitting.
    for source in range(24):
        split = 'train' if source < 16 else 'val' if source < 20 else 'test'
        out = ROOT / 'dataset' / split
        out.mkdir(parents=True, exist_ok=True)
        for sample in range(40):
            rng = np.random.default_rng(990000 + source * 100 + sample)
            value = float(rng.uniform(0, 100))
            path = out / f's{source:02d}_{sample:03d}.png'
            render(value, source, sample).save(path)
            rows.append(dict(path=path.relative_to(ROOT).as_posix(), split=split, source=f'design-{source:02d}', value=f'{value:.6f}', sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    with (ROOT/'dataset/manifest.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    sources = {s: {r['source'] for r in rows if r['split']==s} for s in ('train','val','test')}
    assert not (sources['train'] & sources['val'] or sources['train'] & sources['test'] or sources['val'] & sources['test'])
    assert len({r['sha256'] for r in rows}) == len(rows)
    assert all(0 <= float(r['value']) <= 100 for r in rows)
    audit = {'counts': {s: sum(r['split']==s for r in rows) for s in sources}, 'sources': {s: sorted(v) for s,v in sources.items()}, 'duplicate_images': 0, 'labels_in_range': True, 'label_method': 'Exact renderer control value; analytic angle = 135 + 2.7 * value degrees.', 'license': 'Project-generated synthetic images, CC0-1.0 dedication.', 'limitations': 'All sources share one renderer and circular scale geometry; unseen designs are not independent real photographs.'}
    (ROOT/'docs').mkdir(exist_ok=True)
    (ROOT/'docs/data-audit.json').write_text(json.dumps(audit, indent=2), encoding='utf-8')
    test = [r for r in rows if r['split']=='test']
    # Every test image is represented, not just selected examples.
    sheet = Image.new('RGB', (10*128, 16*146), 'white')
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(test):
        x,y = i%10*128, i//10*146
        with Image.open(ROOT/r['path']) as im: sheet.paste(im.resize((128,128)), (x,y))
        d.text((x+2,y+129), f"{Path(r['path']).stem}: {float(r['value']):.1f}", fill='black')
    sheet.save(ROOT/'docs/test-contact-sheet.jpg')
    print(json.dumps(audit['counts']))


if __name__ == '__main__': generate()
