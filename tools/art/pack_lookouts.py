"""Pack 30 Blender atlases into the existing patch file names."""
import json
import sys
from pathlib import Path
from PIL import Image

source=Path(sys.argv[1])
web=Path(__file__).resolve().parents[2]/'web'
catalog=web/'data/art.json'
art=json.loads(catalog.read_text())
for kind in ('slingshot','boxtower'):
    stages=[]
    for lv in range(1,16):
        tier,offset=divmod(lv-1,3)
        variant=f'_v{offset+1}' if offset else ''
        filename=f't_{kind}_{tier+1}{variant}.webp'
        tag=f'{kind}-{lv:02}'
        meta=json.loads((source/(tag+'.json')).read_text())
        with Image.open(source/(tag+'.png')) as sheet:
            assert sheet.size==(960,768)
            for index in range(19):
                x,y=index%5*192,index//5*192
                bounds=sheet.crop((x,y,x+192,y+192)).getchannel('A').getbbox()
                assert bounds and min(bounds[:2])>0 and max(bounds[2:])<192,(tag,index,bounds)
            sheet.save(web/'assets'/filename,quality=85,method=5)
        stages.append(dict(file=filename,lookout=True,**meta))
    art['turrets'][kind]={'stages':stages}
catalog.write_text(json.dumps(art,ensure_ascii=False,separators=(',',':'))+'\n')
