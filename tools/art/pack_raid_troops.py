"""Bake the normal-zoom battle sheets. Run after changing troop artwork."""
import json
from pathlib import Path

from PIL import Image

web = Path(__file__).resolve().parents[2] / 'web'
art = json.loads((web / 'data/art.json').read_text())
layout = art['troopLayout']
for troop in art['troops'].values():
    src = web / 'assets' / troop['file']
    with Image.open(src) as image:
        cw = troop.get('cw', layout['cw'])
        ch = troop.get('ch', layout['ch'])
        cols, rows = image.width // cw, image.height // ch
        assert (cols * cw, rows * ch) == image.size
        assert (cols, rows) == (21, layout['dirs'])
        # Tiles have transparent margins. Premultiplied resampling preserves feather edges.
        sheet = image.convert('RGBa').resize((cols * 90, rows * 96), Image.Resampling.LANCZOS)
        sheet.convert('RGBA').save(src.with_name('raid_' + src.name), quality=85, method=4)
