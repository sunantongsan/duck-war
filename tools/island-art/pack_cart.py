"""Pack the handcart bakes into a 4x2 WebP sheet laid out like the freight truck sheet.

Columns: east, south, west, north. Rows: empty, laden. Each 84 px cell is drawn at 28 px.
Prints a CSS data URL for the .freight-truck.cart rule.
"""
import base64, io, sys
from pathlib import Path
from PIL import Image

src = Path(sys.argv[1])
CELL, CROP = 84, (48, 64.5, 153, 169.5)  # same framing as the truck sheet
sheet = Image.new('RGBA', (CELL*4, CELL*2))
for col, heading in enumerate(['east', 'south', 'west', 'north']):
    for row, state in enumerate(['Empty', 'Load']):
        im = Image.open(src/f'cart{heading}{state}.png').convert('RGBA')
        im = im.resize((CELL, CELL), Image.LANCZOS, box=CROP)
        sheet.alpha_composite(im, (col*CELL, row*CELL))
out = io.BytesIO()
sheet.save(out, 'WEBP', quality=88, method=6)
sheet.save(src/'cart-sheet.png')
print('data:image/webp;base64,' + base64.b64encode(out.getvalue()).decode())
