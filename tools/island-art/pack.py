"""python tools/island-art/pack.py <render output> — embed WebP art in the offline patch."""
import base64
import io
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageFilter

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


sys.dont_write_bytecode = True
from harbors import make_harbors
from crew_cast import CAST, FIGHT, LABOUR, TILE, FOCUS, SCALE

art = {"harbors":make_harbors(folder)}
for path in sorted(folder.glob('*.png')):
    im = Image.open(path).convert('RGBA')
    if path.stem.startswith(('lin-','crew-','cast-')):
        continue
    if path.stem in ('terrain','tidalMeadow','coralBluff'):
        # Ease the underwater shelf into the game's ocean.
        alpha = im.getchannel('A')
        edge = alpha.resize((416,324)).filter(ImageFilter.MinFilter(11)).filter(ImageFilter.GaussianBlur(3))
        im.putalpha(edge.resize(im.size,Image.Resampling.BILINEAR))
        art[path.stem] = encode(im, 85)
        continue
    alpha=im.getchannel('A')
    box=alpha.point(lambda v: 255 if v>8 else 0).getbbox()
    crop=im.crop(box)
    # The orthographic prop render covers 3 world units at 240px.
    scale=64/math.sqrt(2)*3/240
    if path.stem in ('hut','hutframe','site'):scale*=1.35
    elif path.stem.startswith(('hall','home')) or path.stem in ('mill','coop','dock','cow','mine','smith','carp','kitchen','camp','wall','lookout','battery','factory','cannery','chipfab','ailab','spaceport'):scale*=1.18
    anchor_y=120+(.7*math.cos(math.radians(49)))*80
    art[path.stem]={'src':encode(crop,88),'x':round((box[0]-120)*scale,2),
                    'y':round((box[1]-anchor_y)*scale,2),'w':round(crop.width*scale,2),
                    'h':round(crop.height*scale,2),'clip':silhouette(crop.getchannel('A'))}
actions=('idle','walk','away','chop','mine','craft','build','sow','harvest','gather')
frames=12
atlas=Image.new('RGBA',(168*frames,168*len(actions)))
for row,action in enumerate(actions):
    for frame in range(frames):
        with Image.open(folder/f'lin-{action}-{frame}.png') as im:
            atlas.paste(im,(168*frame,168*row))
with Image.open(folder/'lin-portrait.png') as portrait:
    art['portrait']=encode(portrait,90)
art['worker']={'src':encode(atlas,82),'actions':list(actions),'frames':frames,
               'anchor':.5+1.02*math.cos(math.radians(49))/2.85}
fighters=Image.new('RGBA',(112*8,112*16))
for role, model in enumerate(('skipper','raider')):
    for action, move in enumerate(('run','strike','guard','flinch','run-away','strike-away','guard-away','flinch-away')):
        for frame in range(8):
            with Image.open(folder/f'crew-{model}-{move}-{frame}.png') as im:
                fighters.paste(im,(112*frame,112*(role*8+action)))
art['fighters']=encode(fighters,86)
def work_clips(atlas):
    """Small shared loops for the island workers, with one still per pose for reduced motion."""
    tile = atlas.width // 8
    loops, stills = {}, {}
    for row in (0, 2, 4, 8, 9, 10, 11, 12, 13):
        frames = []
        for col in range(8):
            box = (col * tile, row * tile, (col + 1) * tile, (row + 1) * tile)
            frames.append(atlas.crop(box).resize((88, 88), Image.Resampling.LANCZOS))
        buf = io.BytesIO()
        frames[0].save(buf, 'WEBP', save_all=True, append_images=frames[1:],
                       duration=130, loop=0, quality=82, method=4)
        loops[row] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
        stills[row] = encode(frames[0], 82)
    return loops, stills

for model in CAST:
    moves=FIGHT+(LABOUR if model=='dockhand' else ())
    poses=Image.new('RGBA',(TILE*8,TILE*len(moves)))
    for row,move in enumerate(moves):
        for frame in range(8):
            with Image.open(folder/f'cast-{model}-{move}-{frame}.png') as im:
                poses.paste(im,(TILE*frame,TILE*row))
    with Image.open(folder/f'cast-{model}-portrait.png') as im:
        portrait=encode(im,91)
    art[model]={'src':encode(poses,85),'portrait':portrait,'moves':moves,'size':TILE,
                'anchor':.5+FOCUS*math.cos(math.radians(49))/SCALE}
    if model=='dockhand':
        art[model]['loops'],art[model]['stills']=work_clips(poses)
page.write_text(re.sub(r'/\* baked art \*/.*?/\* end art \*/',
                       '/* baked art */\nconst ART = '+json.dumps(art,separators=(',',':'))+';\n/* end art */',
                       page.read_text(),flags=re.S))
