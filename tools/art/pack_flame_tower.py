"""Pack directional Blender renders into one 5x2 atlas per upgrade."""
import sys
from pathlib import Path

from PIL import Image

renders = Path(sys.argv[1])
assets = Path(__file__).resolve().parents[2] / 'web/assets'
for level in range(1, 16):
    atlas = Image.new('RGBA', (960, 384))
    for cell in range(10):
        with Image.open(renders / f'Flame-Duck-{level:02}-{cell}.png') as im:
            assert im.size == (192, 192)
            atlas.paste(im, (192 * (cell % 5), 192 * (cell // 5)))
    atlas.save(assets / f'flameduck_{level:02}.webp', quality=88, method=6)
