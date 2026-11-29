"""Build editable animated Duck War torch crews and render their transparent sprite layers.
blender -b -t 4 -P tools/art/blender/build_flame_tower.py -- OUTPUT FIRST LAST
Each level exports 8 crew directions, a stationary platform, and a complete shop icon.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

PAINT = ['f68996','f7ac36','ed655d','30d4cb','369add','a6c836','f28344','e64664',
         'c72a52','9994fa','695ade','8544ba','0bafa1','217cc6','073f79']
TRIM = ['78d9ca','fff0ad','ffe7a4','ffe68a','fbca52']
INK, GOLD, CREAM, BILL = '28334c','ffba40','fff5d9','ff961e'


def material(o, name, color, metal=0):
    o.name = name
    m = bpy.data.materials.get(color) or bpy.data.materials.new(color)
    if not m.use_nodes:
        m.use_nodes = True
        def lin(i):
            v = int(color[i:i+2], 16) / 255
            return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
        rgba = (*[lin(i) for i in (0,2,4)],1)
        m.diffuse_color = rgba
        shader = m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value = rgba
        shader.inputs['Metallic'].default_value = metal
        shader.inputs['Roughness'].default_value = .32 if metal else .42
    o.data.materials.append(m)
    return o


def oval(name, pos, size, color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=18, location=pos)
    o=bpy.context.object
    o.scale=size
    for f in o.data.polygons: f.use_smooth=True
    return material(o,name,color)


def beveled(o, width):
    b=o.modifiers.new('Rounded casting','BEVEL');b.width=width;b.segments=3
    o.modifiers.new('Soft face normals','WEIGHTED_NORMAL')
    return o


def drum(name,pos,r,h,color,sides=48,edge=.025):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=r,depth=h,location=pos)
    o=bpy.context.object
    return material(beveled(o,edge),name,color,.22)


def bar(name,a,b,r,col):
    a,b=Vector(a),Vector(b)
    o=drum(name,(a+b)/2,r,(b-a).length,col,32,min(.023,r/3))
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return o


def stroke(name,pts,r,col,cyclic=False):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3
    sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1);sp.use_cyclic_u=cyclic
    for pt,xyz in zip(sp.bezier_points,pts):
        pt.co=xyz;pt.handle_left_type=pt.handle_right_type='AUTO'
    c.use_fill_caps=True
    o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o)
    return material(o,name,col)


def feather(name,a,b,width,depth,col):
    a,b=Vector(a),Vector(b)
    o=oval(name,(a+b)/2,(width,depth,(b-a).length*.6),col)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return o


def build(lv):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.name=f'Quack Torch | level {lv:02}'
    tier,step=divmod(lv-1,3); paint=PAINT[lv-1]; trim=TRIM[tier]
    sides=[8,10,12,10,8][tier]; deck=.29+.047*tier+.012*step
    drum('Cast foot',(0,0,.075),.98,.14,INK,sides,.045)
    drum('Polished bumper',(0,0,.14),.96,.10,trim,sides)
    drum('Enamel drum',(0,0,(deck+.15)/2),.91,deck-.13,paint,sides)
    drum('Rolled rim',(0,0,deck-.012),.97,.087,GOLD if tier>=2 else trim,sides)
    drum('Deck / nonslip inlay',(0,0,deck+.025),.87,.066,'375569',sides)
    drum('Turntable lip',(0,0,deck+.063),.66,.045,'93c0be')
    drum('Turntable',(0,0,deck+.091),.60,.04,INK)
    for i in range(8):
        a=i*math.tau/8
        x,y=math.cos(a),math.sin(a)
        drum('Deck rivet',(.77*x,.77*y,deck+.07),.036,.025,trim,12,.007)
    for i in range(4+tier):
        a=(i+.5)*math.tau/(4+tier);x,y=math.cos(a),math.sin(a)
        o=oval('Bumper lug',(.91*x,.91*y,.16+ .018*tier),(.104,.071,.075+.021*tier),paint)
        o.rotation_euler.z=a
    for n in range(1+step):
        for j in range(4):
            a=j*math.pi/2+(n-step*.5)*.17
            o=oval('Rank pip',(.915*math.cos(a),.915*math.sin(a),deck-.069),(.037,.051,.028),trim)
            o.rotation_euler.z=a
    # Four visible silhouettes: low drum, raised skids, split fins, gilded winged crown.
    if tier>=1:
        for side in (-1,1):
            for j in (-1,1):
                x,y=.61*j,.61*side
                foot=oval('Enamel skid',(x,y,.105),(.235,.133,.094),paint)
                foot.rotation_euler.z=j*side*math.pi/4
    if tier>=2:
        for side in (-1,1):
            for j in (-1,1):
                a=Vector((j*.63,side*.62,deck-.055))
                b=Vector((j*(.76+.022*step),side*.77,deck+.19+.055*tier))
                feather('Swept brass fin',a,b,.102,.063,GOLD)
                feather('Inset fin enamel',a+Vector((0,0,.04)),b+Vector((0,0,.065)),.071,.049,paint)
    if tier>=3:
        for side in (-1,1):
            for j in (-1,1):
                feather('Short crown point',(j*.56,side*.67,deck-.015),(j*.59,side*.79,deck+.15+.025*step),.074,.053,trim)
    if tier==4:
        for j in range(4):
            a=j*math.pi/2
            o=oval('Royal medallion',(.914*math.cos(a),.914*math.sin(a),deck*.54),(.042,.141,.117),GOLD)
            o.rotation_euler.z=a
            o=oval('Turquoise cabochon',(.947*math.cos(a),.947*math.sin(a),deck*.55),(.028,.095,.079),'30e3d0')
            o.rotation_euler.z=a
    base=list(sc.objects)
    # Local crew coordinates are measured from the turntable; the pivot stays at the feet.
    for y in (-.205,.205):
        oval('Webbed boot',(-.16,y,.10),(.24,.136,.082),BILL)
        for i in (-1,0,1):
            oval('Rounded web toe',(.004,y+i*.062,.081),(.118,.057,.053),'ffac32')
    oval('Padded overalls',(-.21,0,.43),(.33,.36,.36),paint)
    oval('Ivory bib',(-.018,0,.54),(.19,.299,.275),CREAM)
    oval('Scarf collar',(-.14,0,.73),(.318,.328,.084),'ed493d')
    feather('Trailing neckerchief',(-.37,.04,.72),(-.59,.11,.64),.093,.05,'f05943')
    for side in (-1,1):
        feather('Tail plume',(-.39,.04*side,.35),(-.65,.10*side,.56),.105,.077,'fff0cd')
    # Oversized cheek, a two-piece bill, and independently highlighted eyes.
    oval('Head',(-.14,0,1.035),(.398,.375,.375),CREAM)
    for side in (-1,1):
        oval('Puffy cheek',(.006,side*.252,.959),(.21,.146,.155),'fff1cf')
        oval('Eye white',(.136,side*.232,1.105),(.086,.094,.137),'fffaf1')
        oval('Velvet iris',(.19,side*.264,1.101),(.055,.057,.092),'482c33')
        oval('Pupil',(.222,side*.277,1.106),(.032,.040,.065),'192334')
        oval('Catch light',(.241,side*.297,1.141),(.020,.018,.025),'ffffff')
        stroke('Expressive brow',[(.109,side*.296,1.241),(.153,side*.238,1.259),(.184,side*.192,1.244)],.019,'53363d')
    oval('Lower bill',(.263,0,.925),(.199,.205,.065),'eb852a')
    oval('Smile line',(.29,0,.954),(.205,.21,.036),'7d4030')
    oval('Upper bill',(.26,0,.983),(.226,.219,.065),BILL)
    for s in (-1,1): oval('Nostril',(.305,s*.091,1.041),(.028,.015,.009),'af5923')
    oval('Cap brim',(-.162,0,1.303),(.414,.384,.075),paint)
    oval('Enamel pilot cap',(-.195,0,1.348),(.344,.335,.170),paint)
    # Goggles rest on the cap to keep the eyes visible.
    for side in (-1,1):
        oval('Goggle bezel',(.04,side*.202,1.412),(.075,.124,.107),GOLD)
        oval('Sea glass lens',(.094,side*.210,1.425),(.046,.099,.075),'39859b')
        oval('Lens sparkle',(.125,side*.238,1.456),(.016,.037,.012),'bdffea')
    for i in range(1+tier):
        y=(i-tier*.5)*.074
        feather('Flame crest',(-.19,y,1.47),(-.33-.034*tier,y*1.45,1.60+.047*tier-.025*abs(i-tier*.5)),.055,.046,GOLD if i%2==0 else 'f87434')
    # The kitchen lighter silhouette is a curved grip, open loop and a long slender wand.
    gy=-.30
    stroke('Lacquered long grip',[(.045,gy,.46),(.081,gy,.55),(.148,gy,.686),(.213,gy,.774),(.33,gy,.80)],.091,paint)
    stroke('Loop / brass outline',[(.165,gy,.68),(.23,gy,.605),(.346,gy,.647),(.36,gy,.749),(.318,gy,.787)],.029,trim)
    stroke('Thumb paddle',[(.28,gy,.764),(.263,gy,.704),(.236,gy,.693)],.026,INK)
    reach=.91+.051*tier+.011*step
    bar('Silver wand',(.31,gy,.80),(reach,gy,.85),.047,'afc5d2')
    bar('Painted socket',(.28,gy,.797),(.48,gy,.813),.091,paint)
    for j in range(1+step):
        x=.375+.04*j
        bar('Collar stripe',(x,gy,.807),(x+.021,gy,.808),.095,trim)
    bar('Nozzle collar',(reach-.081,gy,.845),(reach+.02,gy,.855),.066,INK)
    bar('Bright nozzle tip',(reach+.018,gy,.855),(reach+.055,gy,.858),.062,GOLD)
    for side in (-1,1):
        sy=.26*side
        feather('Shoulder wing',(-.22,sy,.66),(-.007,sy*1.36,.55),.122,.108,CREAM)
    feather('Holding wing',(-.033,-.35,.54),(.102,-.348,.62),.106,.091,'fff3d9')
    feather('Far wing',(-.06,.29,.56),(.165,.059,.667),.093,.083,'ffeaca')
    if tier>=2:
        for side in (-1,1):
            oval('Epaulette',(-.224,side*.325,.686),(.135,.098,.054),GOLD)
    if tier>=3:
        for side in (-1,1):
            feather('Cap wing',(-.27,side*.31,1.35),(-.46,side*.38,1.48+.030*tier),.064,.036,trim)
    crew=[o for o in sc.objects if o not in base]
    root=bpy.data.objects.new('Crew / flexible foot pivot',None)
    sc.collection.objects.link(root);root.location.z=deck+.111
    for o in crew: o.parent=root
    for fr,scale,tilt in [(1,(1,1,1),0),(10,(1.06,1.04,.90),-.085),(14,(.96,.96,1.12),.10),
                          (20,(1.04,1.03,.95),-.045),(28,(.99,.99,1.025),.018),(36,(1,1,1),0)]:
        root.scale=scale;root.rotation_euler.y=tilt
        root.keyframe_insert(data_path='scale',frame=fr);root.keyframe_insert(data_path='rotation_euler',frame=fr,index=1)
    for fr,label in [(1,'Ready'),(10,'Anticipation'),(14,'Flame burst'),(20,'Recoil'),(36,'Settle')]:
        sc.timeline_markers.new(label,frame=fr)
    sc.frame_end=36;sc.frame_set(1)
    target=Vector((0,0,1.02))
    bpy.ops.object.camera_add(location=target+Vector((4,-4,4.2)))
    cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=3.18;sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=2
    sc.world=bpy.data.worlds.new('Apricot studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.84,.89,1,1);bg.inputs[1].default_value=.45
    for pos,power,size,color in [((2,-4,6),360,4,(1,.87,.75)),((-3,1,4),260,3,(.64,.88,1)),((3,4,4),230,3,(1,.85,.65))]:
        bpy.ops.object.light_add(type='AREA',location=pos);light=bpy.context.object
        light.data.energy=power;light.data.shape='DISK';light.data.size=size;light.data.color=color
        light.rotation_euler=(target-light.location).to_track_quat('-Z','Y').to_euler()
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.film_transparent=True;sc.render.resolution_percentage=100
    sc.render.resolution_x=sc.render.resolution_y=640
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.shading.color_type='MATERIAL'
    name=f'Flame-Duck-{lv:02}'
    bpy.context.view_layer.objects.active=root;bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
    def render(suffix):
        sc.render.filepath=str(out/(name+suffix+'.png'));bpy.ops.render.render(write_still=True)
    sc.cycles.samples=72
    render('-portrait')
    sc.render.resolution_x=sc.render.resolution_y=192
    sc.cycles.samples=16
    render('-9')
    for o in crew: o.hide_render=True
    render('-8')
    for o in crew: o.hide_render=False
    for o in base: o.hide_render=True
    for side in range(8):
        root.rotation_euler.z=-side*math.pi/4
        render('-'+str(side))


if __name__ == '__main__':
    directory, first, last = sys.argv[sys.argv.index('--') + 1:]
    out = Path(directory).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for level in range(int(first),int(last)+1): build(level)
