"""Bake four headings of the wooden handcart used on gravel roads, empty and laden.

python3 tools/island-art/handcart.py -- OUTPUT_DIR   (needs the bpy module or Blender)
Then pack with: python3 tools/island-art/pack_cart.py OUTPUT_DIR
"""
from pathlib import Path
import math
here=Path(__file__).resolve().parent
exec(compile((here/'waterfront.py').read_text().split('# Close-set')[0],'waterfront.py','exec'))

# Blender 5 renders every material through nodes, so also set the Principled base colour.
_flat=material
def material(color):
    m=_flat(color)
    if m.node_tree and 'Principled BSDF' in m.node_tree.nodes:
        bsdf=m.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value=m.diffuse_color
        bsdf.inputs['Roughness'].default_value=.9
    return m

for heading,angle in [('east',0),('south',-90),('west',180),('north',90)]:
    for loaded in (False,True):
        # Two spoked wheels on one axle under the tray.
        for sign in (-1,1):
            y=sign*.27
            log((.02,y-.035,.2),(.02,y+.035,.2),.2,.2,'5b3b25',16)
            log((.02,y+.04*sign,.2),(.02,y+.05*sign,.2),.07,.07,'d8b27a',10)
        # Plank tray with low sides.
        box(.02,0,.3,.82,.46,.05,'b07a45')
        for k in range(4):
            box(-.29+k*.205,0,.33,.18,.44,.012,'c99258' if k%2 else 'bd8650')
        for sign in (-1,1):box(.02,sign*.235,.4,.82,.035,.16,'9c6a3b')
        box(.43,0,.4,.035,.46,.16,'9c6a3b');box(-.39,0,.4,.035,.46,.16,'9c6a3b')
        # Handles reach back toward the pusher, with a resting leg at the front.
        for sign in (-1,1):
            log((-.38,sign*.19,.42),(-.78,sign*.21,.47),.03,.03,'7a5230',8)
            log((-.78,sign*.21,.47),(-.86,sign*.21,.48),.034,.034,'e2c48c',8)
        log((.4,0,.29),(.44,0,.08),.03,.03,'7a5230',8)
        if loaded:
            for k,(x,y,col) in enumerate([(-.2,-.1,'e8dcc0'),(-.2,.11,'ddcda9'),(.15,0,'e9dfc6'),(.2,-.12,'d4c39e')]):
                lump((x,y,.47),(.12,.1,.085),col,smooth=True,subdivisions=2)
            box(.15,0,.6,.04,.17,.02,'b98d52')
        root=bpy.data.objects.new('Cart heading',None);scene.collection.objects.link(root)
        for obj in list(scene.objects):
            if obj.type=='MESH':obj.parent=root
        root.rotation_euler.z=math.radians(angle)
        render('cart'+heading+('Load' if loaded else 'Empty'),200,200,3,.70)
        bpy.data.objects.remove(root,do_unlink=True)
