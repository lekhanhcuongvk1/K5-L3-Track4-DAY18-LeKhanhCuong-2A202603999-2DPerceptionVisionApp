"""Capture actual HTTP inference outputs as annotated evidence cards, not UI screenshots."""
import io
import json
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

from .data import ROOT, render


def demo():
    folder=ROOT/'docs/demo';folder.mkdir(exist_ok=True)
    font_path='C:/Windows/Fonts/arial.ttf'
    font=ImageFont.truetype(font_path,22) if __import__('pathlib').Path(font_path).exists() else ImageFont.load_default()
    entries=[]
    for name,value in (('normal',45),('high',90),('low',10)):
        im=render(value,31,9);raw=io.BytesIO();im.save(raw,format='PNG')
        boundary='GaugeWatchDemo1800'
        body=(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="gauge.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+raw.getvalue()+f'\r\n--{boundary}--\r\n'.encode())
        req=Request('http://127.0.0.1:8018/api/read',data=body,headers={'Content-Type':f'multipart/form-data; boundary={boundary}'})
        with urlopen(req) as response: result=json.load(response)
        card=Image.new('RGB',(900,480),'#101925');card.paste(im.resize((384,384)),(24,64));d=ImageDraw.Draw(card)
        for y,text in ((24,'GAUGEWATCH | Actual local HTTP inference'),(100,f"Reading: {result['value']:.2f} / 100"),(155,f"Decision: {result['state']}"),(210,'Normal range: 20 - 70'),(270,f'Ground truth: {value:.2f}'),(325,'Independent demo source: design-31'),(450,'Synthetic input; not a browser screenshot.')):
            d.text((24 if y in (24,450) else 440,y),text,font=font,fill='#67e4cc' if y==155 else '#edf4fc')
        card.save(folder/f'{name}.png');im.save(folder/f'input-{name}.png');entries.append({'case':name,'actual':value,**result})
    (folder/'http-results.json').write_text(json.dumps(entries,indent=2),encoding='utf-8')
    # Keep the reviewed demo documentation when regenerating inference artifacts.
    print(json.dumps(entries,indent=2))


if __name__=='__main__': demo()
