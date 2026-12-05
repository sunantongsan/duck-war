"""blender -b --python tools/island-art/tech.py -- OUTPUT_DIR
AI-era and space-era buildings (patch 21), rendered with the same camera,
light and scale as render.py so they sit on the island like the rest."""
import math
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
# Reuse render.py's scene, camera, materials and helpers without running the full bake.
exec(compile(HERE.joinpath('render.py').read_text().split('def coast')[0], 'render.py', 'exec'))


def box(x, y, z, w, d, h, color, bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    for v in o.data.vertices:
        for axis, size in enumerate((w, d, h)):
            v.co[axis] *= size
    o.data.materials.append(material(color))
    mod = o.modifiers.new('Rounded edges', 'BEVEL'); mod.width = bevel; mod.segments = 2
    o.modifiers.new('Normals', 'WEIGHTED_NORMAL')
    return o


def tube(x, y, z, h, r1, r2, col, verts=20):
    return log((x, y, z), (x, y, z + h), r1, r2, col, verts)


def dome(x, y, z, r, col, squash=1.0):
    o = lump((x, y, z), (r, r, r * squash), col, True, 3)
    return o


def glow(color, strength=3.0):
    key = 'glow-' + color
    if key not in materials:
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        bsdf = m.node_tree.nodes['Principled BSDF']
        c = (*[linear(color[i:i+2]) for i in (0, 2, 4)], 1)
        bsdf.inputs['Base Color'].default_value = c
        bsdf.inputs['Emission Color'].default_value = c
        bsdf.inputs['Emission Strength'].default_value = strength
        materials[key] = m
    return materials[key]


def lit(obj, color, strength=3.0):
    obj.data.materials.clear(); obj.data.materials.append(glow(color, strength)); return obj


def photo(key):
    render(key, 240, 240, 3, .70)


def plinth(color='6f7d80', w=1.22, d=.98):
    box(0, 0, .09, w, d, .16, color)
    for x in (-w * .42, w * .42):
        for y in (-d * .42, d * .42):
            tube(x, y, .17, .03, .035, .035, 'c9c3a8', 10)


# ---------- AI era ----------
# Research lab: white clean-room block, big glass front, rooftop sensor dome.
plinth('6d8285')
box(0, .05, .43, .96, .70, .52, 'eef0e8')
box(0, -.31, .43, .80, .03, .38, '3f7f95')
for x in (-.30, -.10, .10, .30):
    box(x, -.33, .43, .02, .02, .38, 'dfe9ea')
box(0, .05, .72, 1.02, .76, .07, '5f8f96')
tube(.25, .18, .76, .10, .17, .17, 'cfd8d6')
dome(.25, .18, .86, .16, '9fd8df', .8)
for j in range(3):
    lit(box(-.36 + j * .07, -.335, .68, .04, .01, .03, '69e0c0'), '69e0c0', 4)
tube(-.32, .22, .76, .32, .015, .012, '8a9a9a', 8)
lump((-.32, .22, 1.09), (.03, .03, .03), 'f25d4a', True, 2)
photo('lab')

# Research tower: tall stepped tower with antenna ring and glowing data band.
plinth('5f7378', 1.12, .96)
box(0, 0, .40, .86, .74, .46, 'd8d3c4')
box(0, 0, .80, .64, .56, .36, 'e4e0d2')
box(0, 0, 1.10, .44, .38, .26, 'eceadf')
for z, w in [(.63, .87), (.98, .65), (1.23, .45)]:
    lit(box(0, 0, z, w, w * .86, .03, '6fd3ff'), '6fd3ff', .8)
for z in (.30, .48):
    for x in (-.26, 0, .26):
        box(x, -.375, z, .14, .02, .09, '35667a')
tube(0, 0, 1.23, .42, .02, .008, '9aa3a3', 8)
log((-.12, 0, 1.45), (.12, 0, 1.45), .012, .012, 'b9c2c2', 8)
log((0, -.12, 1.52), (0, .12, 1.52), .012, .012, 'b9c2c2', 8)
lump((0, 0, 1.66), (.035, .035, .035), 'f25d4a', True, 2)
photo('research')

# Robot assembly hall: saw-tooth factory roof, open bay with a robot on the line, arm.
plinth('6a7470', 1.26, 1.0)
box(-.05, .06, .40, 1.0, .74, .46, 'c9d0c8')
for j in range(3):
    x = -.40 + j * .33
    box(x, .06, .70, .30, .76, .10, '3f6f86')
    o = box(x + .08, .06, .78, .12, .76, .14, 'a9e3ee'); o.rotation_euler.y = .55
box(-.05, -.31, .34, .50, .03, .34, '2f3b40')
# conveyor and a robot coming off the line
box(-.05, -.52, .19, .78, .16, .05, '3b4448')
for x in (-.38, -.20, -.02, .16, .30):
    tube(x, -.52, .12, .05, .04, .04, '20282b', 10)
tube(-.10, -.52, .22, .12, .055, .05, 'e0e6e4', 14)
box(-.10, -.52, .38, .13, .10, .13, 'e7ece9')
lump((-.10, -.52, .50), (.07, .07, .06), 'dfe6e4', True, 2)
lit(lump((-.08, -.58, .51), (.016, .01, .012), '6fd3ff', True, 1), '6fd3ff', 5)
# industrial arm
tube(.40, -.40, .17, .10, .07, .06, 'e0a43c', 14)
log((.40, -.40, .27), (.30, -.44, .55), .03, .028, 'e0a43c', 10)
log((.30, -.44, .55), (.12, -.50, .48), .025, .02, 'e0a43c', 10)
lump((.30, -.44, .55), (.04, .04, .04), '3b4448', True, 2)
photo('robotfab')

# ---------- Space era ----------
# Fuel refinery: bio-fuel from corn — tall tanks, pipes and a flare stack.
plinth('6c6f66', 1.24, 1.0)
for x, y, h, r in [(-.32, .16, .62, .19), (.05, .22, .74, .2), (.38, .10, .50, .16)]:
    tube(x, y, .17, h, r, r, 'e6e1d1', 24)
    dome(x, y, .17 + h, r * .98, 'd8d2c0', .45)
    lit(tube(x, y, .17 + h * .55, .04, r * 1.01, r * 1.01, 'f2a93b', 24), 'f2a93b', 1.2)
for a, b in [((-.32, .16, .30), (.05, .22, .30)), ((.05, .22, .40), (.38, .10, .40)), ((-.32, .16, .55), (-.32, -.30, .55))]:
    log(a, b, .03, .03, '9aa3a1', 10)
box(-.15, -.30, .30, .40, .26, .26, 'b9c0b8')
tube(.38, -.30, .17, .95, .035, .03, '7d8584', 10)
lit(lump((.38, -.30, 1.16), (.05, .05, .09), 'ff9a3c', True, 2), 'ff9a3c', 6)
photo('fuelplant')

# Rocket launch pad: concrete pad, gantry tower and a white rocket.
box(0, 0, .09, 1.28, 1.04, .16, '8b8f88')
lit(box(0, 0, .175, .62, .62, .012, 'ffd14a'), 'ffd14a', .6)
box(0, 0, .18, .52, .52, .02, '6e7270')
tube(-.04, -.02, .19, .66, .13, .13, 'f2f1ea', 24)
tube(-.04, -.02, .85, .32, .13, .015, 'd9573f', 24)
for j in range(3):
    lit(tube(-.04, -.02, .30 + j * .18, .02, .132, .132, '2d3e4a', 24), '2d3e4a', .1)
for a in (0, 2.1, 4.2):
    dx, dy = math.cos(a), math.sin(a)
    mesh('Fin', [(-.04 + dx * .12, -.02 + dy * .12, .44), (-.04 + dx * .30, -.02 + dy * .30, .19), (-.04 + dx * .12, -.02 + dy * .12, .20)], [(0, 1, 2)], ['d9573f'])
for x in (.32, .48):
    for y in (.20, .36):
        tube(x, y, .17, 1.05, .022, .022, 'c34e3a', 8)
for z in (.35, .60, .85, 1.10):
    box(.40, .28, z, .2, .2, .02, 'c34e3a', .005)
log((.40, .28, .95), (.08, -.0, .95), .02, .02, '8c8f8d', 8)
photo('rocketpad')

# Satellite station: control hut with a big tilted dish and a small satellite model.
plinth('6b7c86', 1.16, .96)
box(-.25, .12, .33, .52, .52, .32, 'e9ece6')
box(-.25, .12, .51, .58, .58, .05, '43708a')
lit(box(-.25, -.15, .36, .30, .02, .12, '7fe0ff'), '7fe0ff', 2.5)
tube(.28, -.05, .17, .38, .06, .05, 'bfc6c4', 14)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.42, location=(0, 0, 0))
d = bpy.context.object
for v in d.data.vertices:
    if v.co.z > -.12:
        v.co.z = -.12 + (v.co.z + .12) * .02
d.scale = (1, 1, .55)
d.location = (.28, -.05, .76)
d.rotation_euler = (math.radians(55), 0, math.radians(-35))
d.data.materials.append(material('f1f2ec'))
for f in d.data.polygons:
    f.use_smooth = True
log((.28, -.05, .70), (.10, -.30, 1.02), .015, .012, '9aa3a3', 8)
lit(lump((.10, -.30, 1.03), (.035, .035, .035), 'ff6a4a', True, 2), 'ff6a4a', 4)
box(-.25, .12, .66, .10, .10, .10, 'd8b24a')
for s in (-1, 1):
    box(-.25 + s * .17, .12, .66, .20, .07, .012, '3364a8', .004)
photo('satellite')

# Moon base: pressurised domes linked by tubes, solar panels and a landing light.
box(0, 0, .09, 1.24, 1.0, .16, '9a9b97')
for x, y, r in [(-.25, .10, .30), (.28, .20, .22), (.18, -.28, .18)]:
    tube(x, y, .17, .06, r, r, 'cfd2cc', 28)
    dome(x, y, .23, r * .98, 'e8ebe6', .78)
    lit(box(x, y - r * .85, .30, .10, .02, .07, '7fe0ff'), '7fe0ff', 2)
for a, b in [((-.25, .10, .27), (.28, .20, .27)), ((.28, .20, .27), (.18, -.28, .27))]:
    log(a, b, .05, .05, 'd7dad4', 12)
for j in range(3):
    o = box(-.44 + j * .19, -.36, .30, .16, .22, .015, '2d4f93', .004)
    o.rotation_euler.x = math.radians(35)
    tube(-.44 + j * .19, -.36, .17, .12, .012, .012, '8b908e', 6)
tube(.48, -.38, .17, .42, .015, .012, '9aa3a3', 8)
lit(lump((.48, -.38, .60), (.04, .04, .04), '7dff9a', True, 2), '7dff9a', 5)
dome(-.25, .10, .75, .05, 'c8ced0')
photo('moonbase')
