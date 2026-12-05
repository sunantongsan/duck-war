"""Bake four headings of the island freight truck, empty and laden."""
from pathlib import Path
import math
here=Path(__file__).resolve().parent
exec(compile((here/'waterfront.py').read_text().split('# Close-set')[0],'waterfront.py','exec'))

for heading,angle in [('east',0),('south',-90),('west',180),('north',90)]:
    for loaded in (False,True):
        box(0,0,.22,1.13,.49,.15,'344655')
        for x in (-.35,.34):
            for sign in (-1,1):
                y=sign*.29
                log((x,y-.048,.18),(x,y+.048,.18),.14,.14,'293940',12)
                log((x,y+.05*sign,.18),(x,y+.06*sign,.18),.064,.064,'cfbc8b',12)
        box(.32,0,.41,.36,.54,.33,'dd8b36')
        box(.31,0,.58,.34,.52,.18,'4e95a5');box(.30,0,.69,.39,.57,.06,'f1cc6d')
        box(.54,0,.36,.13,.50,.19,'dca452');box(.61,0,.265,.05,.56,.055,'c6c8ad')
        for y in (-.18,.18):box(.61,y,.397,.026,.091,.055,'faeb9d')
        box(-.225,0,.32,.75,.54,.10,'507e80')
        for y in (-.258,.258):box(-.225,y,.41,.74,.044,.16,'5c9390')
        box(-.58,0,.41,.044,.54,.16,'588a85')
        if loaded:
            for k,col in enumerate(('ce985c','ddad74','b3784d')):
                x=-.45+k*.22
                box(x,0,.49,.21,.41,.24,col)
                box(x,0,.615,.035,.42,.021,'f1d093')
        root=bpy.data.objects.new('Truck heading',None);scene.collection.objects.link(root)
        for obj in list(scene.objects):
            if obj.type=='MESH':obj.parent=root
        root.rotation_euler.z=math.radians(angle)
        render('truck'+heading+('Load' if loaded else 'Empty'),200,200,3,.70)
        bpy.data.objects.remove(root,do_unlink=True)
