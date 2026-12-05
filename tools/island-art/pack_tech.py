"""python tools/island-art/pack_tech.py <tech render output>
Merge the AI-era and space-era buildings from tech.py into the patch's ART table
without re-baking the rest of the island (same crop, scale and anchor as pack.py)."""
import base64
import io
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

folder = Path(sys.argv[1])
page = Path(__file__).resolve().parents[2] / 'app/src/main/assets/index.html'


def encode(image, quality):
    stream = io.BytesIO()
    image.save(stream, 'WEBP', quality=quality, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(stream.getvalue()).decode()


def silhouette(alpha):
    # Convex hit area keeps transparent corners from intercepting the row behind.
    outline = alpha.resize((25,25)).point(lambda v: 255 if v > 30 else 0)
    points = [(x*4,y*4) for x in range(25) for y in range(25) if outline.getpixel((x,y))]
    def turn(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def half(seq):
        hull=[]
        for p in seq:
            while len(hull)>1 and turn(hull[-2],hull[-1],p)<=0:
                hull.pop()
            hull.append(p)
        return hull[:-1]
    hull=half(points)+half(reversed(points))
    return 'polygon('+','.join(f'{x}% {y}%' for x,y in hull)+')'



text = page.read_text()
m = re.search(r'/\* baked art \*/\nconst ART = (.*?);\n/\* end art \*/', text, re.S)
art = json.loads(m.group(1))
for path in sorted(folder.glob('*.png')):
    im = Image.open(path).convert('RGBA')
    box = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    crop = im.crop(box)
    scale = 64/math.sqrt(2)*3/240*1.18
    anchor_y = 120+(.7*math.cos(math.radians(49)))*80
    art[path.stem] = {'src': encode(crop, 88), 'x': round((box[0]-120)*scale, 2),
                      'y': round((box[1]-anchor_y)*scale, 2), 'w': round(crop.width*scale, 2),
                      'h': round(crop.height*scale, 2), 'clip': silhouette(crop.getchannel('A'))}
page.write_text(text[:m.start(1)] + json.dumps(art, separators=(',', ':')) + text[m.end(1):])
print('merged', sorted(p.stem for p in folder.glob('*.png')))
