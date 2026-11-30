"""Bake helmet positions from the original sheets so phones never scan sprite pixels."""
import json
from pathlib import Path
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]
art = json.loads((root / "web/data/art.json").read_text())
layout = art["troopLayout"]
anchors = {}
for name in ("dog", "egret"):
    sprite = art["troops"][name]
    w, h = sprite.get("cw", layout["cw"]), sprite.get("ch", layout["ch"])
    pixels = np.asarray(Image.open(root / "web/assets" / sprite["file"]).convert("RGBA"))
    rows = []
    for direction in range(layout["dirs"]):
        poses = []
        for col in range(pixels.shape[1] // w):
            tile = pixels[direction*h:(direction+1)*h, col*w:(col+1)*w].astype(np.int16)
            r, g, b, a = tile.transpose(2, 0, 1)
            helmet = (a > 200) & (g > r + 8) & (g > b + 18) & (g < 170) & (r < 150)
            anchor = None
            for mask in (helmet, a > 140):
                ys = np.flatnonzero(mask.sum(axis=1) >= 4)
                if ys.size:
                    y = int(ys[0])
                    anchor = [round(float(np.flatnonzero(mask[y]).mean()), 2), y]
                    break
            poses.append(anchor)
        rows.append(poses)
    anchors[sprite["file"]] = rows
(root / "web/data/crown-anchors.json").write_text(json.dumps(anchors, separators=(",", ":")) + "\n")
