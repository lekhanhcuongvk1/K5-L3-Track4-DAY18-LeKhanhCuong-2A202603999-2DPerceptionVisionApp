"""Pixel-based needle direction feature plus supervised learned calibration."""
import numpy as np
from PIL import Image, ImageOps


def feature(image, band=(.28, .62)):
    im = ImageOps.exif_transpose(image).convert('L').resize((192,192))
    gray = np.asarray(im, dtype=float) / 255
    angles = np.linspace(135, 405, 541)
    a = np.deg2rad(angles)
    radius = np.linspace(80*band[0], 80*band[1], 35)
    # Average three adjacent rays to tolerate thin needles and small offsets.
    scores=[]
    for offset in (-1, 0, 1):
        x = np.rint(96 + np.cos(a[:,None])*radius + offset).astype(int)
        y = np.rint(96 + np.sin(a[:,None])*radius).astype(int)
        scores.append((1-gray[y,x]).mean(axis=1))
    score = np.mean(scores, axis=0)
    k = int(np.argmax(score))
    # Learned regressor receives image-derived angle only, never file name or ground truth.
    return [angles[k]]


def predict(bundle, image):
    x = feature(image, tuple(bundle['band']))
    return float(np.clip(bundle['model'].predict([x])[0], 0, 100))


def state(value, low=20, high=70):
    return 'LOW' if value < low else 'HIGH' if value > high else 'NORMAL'
