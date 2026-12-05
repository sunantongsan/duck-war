"""Blender --background --python tools/island-art/render.py -- OUTPUT_DIR"""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])
OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(37)
TAU = math.tau
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.image_settings.color_mode = 'RGBA'
scene.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("Skylight")
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.73, .86, 1, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = .68
bpy.ops.object.light_add(type='SUN', location=(-4,-6,9))
sun = bpy.context.object
sun.rotation_euler = Vector((4,6,-9)).to_track_quat('-Z','Y').to_euler()
sun.data.energy = 2.15
sun.data.angle = .16
bpy.ops.object.camera_add()
cam = bpy.context.object
scene.camera = cam
cam.data.type = 'ORTHO'
materials = {}


def linear(c):
    c = int(c, 16) / 255
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def material(color):
    if color not in materials:
        m = bpy.data.materials.new(color)
        m.diffuse_color = (*[linear(color[i:i+2]) for i in (0,2,4)],1)
        materials[color] = m
    return materials[color]


def mesh(name, points, faces, colors, indices=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    for c in colors:
        data.materials.append(material(c))
    for p, idx in zip(data.polygons, indices or []):
        p.material_index = idx
    return obj


def lump(pos, size, color, smooth=False, subdivisions=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, location=pos)
    obj = bpy.context.object
    obj.scale = size
    obj.rotation_euler.z = rng.random()*TAU
    obj.data.materials.append(material(color))
    for f in obj.data.polygons:
        f.use_smooth = smooth
    return obj


def log(a,b,r1,r2,col,verts=10):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=(b-a).length,location=(a+b)/2)
    obj=bpy.context.object
    obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(material(col))
    return obj


def render(name, width, height, scale, focus, elevation=49):
    target = Vector((0,0,focus))
    cam.location = target + Vector((9,-9,math.hypot(9,9)*math.tan(math.radians(elevation))))
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    scene.render.resolution_x,scene.render.resolution_y=width,height
    scene.render.resolution_percentage=100
    scene.render.filepath=str(OUT/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in list(scene.objects):
        if obj.type=='MESH':
            bpy.data.objects.remove(obj,do_unlink=True)


def coast(a):
    return (abs(math.cos(a))**4+abs(math.sin(a))**4)**(-.25)*(1+.065*math.sin(3*a+.4)+.038*math.cos(5*a-.6)+.024*math.sin(8*a))


def island(coast=coast):
    count=160
    # Concentric cross sections sculpt the reef, breakers, beach, cliff and meadow.
    layers=[(1.29,-.41,'57bec2'),(1.245,-.4,'7bd5cd'),(1.18,-.39,'9ce1ce'),
            (1.116,-.37,'c2efe3'),(1.103,-.35,'f5f5d5'),(1.089,-.33,'dfc98d'),
            (1.042,-.24,'f2d99c'),(.986,-.22,'f6dfa5'),(.966,-.19,'c79666'),
            (.961,-.10,'b88150'),(.953,-.045,'cba16c'),(.949,-.018,'72a84a'),
            (.928,0,'a1c65d'),(.88,0,'9dc35d'),(.65,0,'9dc35d'),(.32,0,'9dc35d')]
    pts=[]; faces=[]; cols=[]; ids=[]
    for j,(factor,z,color) in enumerate(layers):
        cols.append(color)
        for i in range(count):
            a=TAU*i/count
            radius=5*coast(a)*factor
            beach = (.10*math.cos(3*a+.5) + .07*math.sin(5*a) + .10)
            radius += beach * max(0, min(1, (factor-.96)/.10)) * 5
            if j<12:
                radius+=.023*math.sin(a*29)+.04*math.cos(a*17+j*.11)
            pts.append((radius*math.cos(a),radius*math.sin(a),z))
            if j:
                k=(i+1)%count
                faces.append(((j-1)*count+i,(j-1)*count+k,j*count+k,j*count+i))
                ids.append(j-1)
    faces.append(tuple(range((len(layers)-1)*count,len(pts))))
    ids.append(len(layers)-1)
    obj=mesh('Island cross sections',pts,faces,cols,ids)
    m=material('9dc35d')
    m.use_nodes=True
    nodes=m.node_tree.nodes
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=7
    noise.inputs['Detail'].default_value=3
    ramp=nodes.new('ShaderNodeValToRGB')
    for stop,color in zip(ramp.color_ramp.elements,['83b151','b6ce68']):
        stop.color=material(color).diffuse_color
    m.node_tree.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
    m.node_tree.links.new(ramp.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    # Fine meadow blades, beach shells and broken shallow-water highlights in one mesh.
    pts=[];faces=[];ids=[]
    palette=['85ad52','c1cd6c','abc464','e7be85','fff0c9','d8f2db']
    for _ in range(1750):
        x,y=rng.uniform(-7,7),rng.uniform(-7,7)
        r=math.hypot(x,y)/(5*coast(math.atan2(y,x)))
        if r<.925 and math.hypot(x-4.95,y+2.65)>2.28:
            z=.012; idx=rng.randrange(3); w=rng.uniform(.019,.043); h=w*1.6
            cluster=[(0,0),(.047,.018),(-.025,.032)]
        elif .988<r<1.055:
            z=-.175; idx=rng.choice([3,4]); w=.044; h=.026; cluster=[(0,0)]
        elif 1.14<r<1.235:
            z=-.375; idx=5; w=rng.uniform(.09,.21); h=.009; cluster=[(0,0)]
        else: continue
        for dx,dy in cluster:
            p=len(pts);u,v=x+dx,y+dy
            pts.extend([(u-w,v,z),(u+w,v+.012,z),(u+w*.7,v+.035,z+h)])
            faces.append((p,p+1,p+2));ids.append(idx)
    mesh('Grass, shells and glints',pts,faces,palette,ids)


    # Sandbars and tidal pools only at the waterline, clear of buildable plots.
    for angle,length in [(-.48,.70),(1.16,1.02),(2.82,.79)]:
        d=Vector((math.cos(angle),math.sin(angle),0))
        side=Vector((-d.y,d.x,0))
        shore=5*coast(angle)*1.30
        for j in range(7):
            foot=d*(shore+rng.uniform(-.20,.24))+side*((j-3)*.16)
            rock=lump((foot.x,foot.y,-.27),(length*.28,.21,rng.uniform(.12,.29)),rng.choice(['a09d83','809595','b6a484']),False,2)
            for vert in rock.data.vertices: vert.co.z=min(.72,vert.co.z)
        for j in range(4):
            root=d*(shore-.23)+side*rng.uniform(-.54,.54)+Vector((0,0,-.33))
            for k in range(3):
                tip=root+side*rng.uniform(-.08,.08)+d*rng.uniform(-.08,.08)+Vector((0,0,rng.uniform(.12,.23)))
                log(root,tip,.03,.022,'db937f',6)
                log((root+tip)*.5,tip+side*.046-Vector((0,0,.04)),.015,.012,'e8a18c',5)
    # Flowers appear as small meadow patches, leaving tile centres readable.
    for _ in range(26):
        a=rng.uniform(0,TAU); r=rng.uniform(.55,.91)*5*coast(a)
        for j in range(rng.randrange(3,8)):
            x=r*math.cos(a)+rng.uniform(-.13,.13)
            y=r*math.sin(a)+rng.uniform(-.10,.10)
            lump((x,y,.035),(.036,.034,.022),rng.choice(['efd77c','f5e8aa','efae74']))

    # Blend sand into the meadow on the same surface so objects stay grounded.
    # Position noise gives the boundary an irregular edge, with a grass fringe.
    geo=nodes.new('ShaderNodeNewGeometry')
    distance=nodes.new('ShaderNodeVectorMath')
    distance.operation='DISTANCE';distance.inputs[1].default_value=(4.95,-2.65,0)
    m.node_tree.links.new(geo.outputs['Position'],distance.inputs[0])
    grit=nodes.new('ShaderNodeTexNoise');grit.inputs['Scale'].default_value=2.4
    m.node_tree.links.new(geo.outputs['Position'],grit.inputs[0])
    add=nodes.new('ShaderNodeMath');add.operation='ADD'
    m.node_tree.links.new(distance.outputs['Value'],add.inputs[0])
    m.node_tree.links.new(grit.outputs['Fac'],add.inputs[1])
    edge=nodes.new('ShaderNodeMapRange');edge.inputs['From Min'].default_value=2.22;edge.inputs['From Max'].default_value=3.1
    m.node_tree.links.new(add.outputs[0],edge.inputs['Value'])
    blend=nodes.new('ShaderNodeMixRGB');blend.inputs[1].default_value=material('e7cf97').diffuse_color
    m.node_tree.links.new(edge.outputs[0],blend.inputs[0]);m.node_tree.links.new(ramp.outputs[0],blend.inputs[2])
    m.node_tree.links.new(blend.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
    for col in ('a1c65d','72a84a'):
        rim=material(col);rim.use_nodes=True
        tree=rim.node_tree;pos=tree.nodes.new('ShaderNodeNewGeometry')
        d=tree.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(4.95,-2.65,0)
        tree.links.new(pos.outputs['Position'],d.inputs[0])
        fade=tree.nodes.new('ShaderNodeMapRange');fade.inputs['From Min'].default_value=1.85;fade.inputs['From Max'].default_value=2.60
        tree.links.new(d.outputs['Value'],fade.inputs[0])
        tint=tree.nodes.new('ShaderNodeMixRGB');tint.inputs[1].default_value=material('e7cf97').diffuse_color
        tint.inputs[2].default_value=rim.diffuse_color
        tree.links.new(fade.outputs[0],tint.inputs[0]);tree.links.new(tint.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
    for j in range(80):
        t=rng.random();x=-3.7+5.7*t;y=1.9-.62*math.sin(t*6.2)-t*3.0
        lump((x+rng.uniform(-.12,.12),y+rng.uniform(-.16,.16),.006),
             (.035,.028,.009),rng.choice(['b8bc77','c4bc82','adbb70']),False,1)
    for a in (.8,1.17,1.45,2.45,2.68,-2.22):
        d=Vector((math.cos(a),math.sin(a),0))
        side=Vector((-d.y,d.x,0))
        for j in range(6):
            f=(j-2.5)/5
            c=d*(5*coast(a)*1.022)+side*f*.91
            height=.34+.37*(1-abs(f)*1.6)
            o=lump((c.x,c.y,-.17+height*.43),(.45,.29,height),rng.choice(['ab9979','ad9578','a2917b']),False,2)
            for v in o.data.vertices:v.co.z=min(v.co.z,.68)
            lump((c.x,c.y,-.13+height*1.1),(.33,.25,.075),'94b765',False,2)
    # Keel ribs and a broken mast on the wet sand tell the shipwreck story.
    a=-.46
    d=Vector((math.cos(a),math.sin(a),0));side=Vector((-d.y,d.x,0))
    c=d*(5*coast(a)*1.054)
    def rib(t,k,z):return c+side*t+d*k+Vector((0,0,z))
    log(rib(-.84,0,-.095),rib(.72,.02,-.04),.048,.057,'835f48')
    for j in range(7):
        t=-.65+j*.19
        for k in [-1,1]:
            log(rib(t,0,-.085),rib(t+.036,k*.18,.03),.036,.03,'966d4d')
            log(rib(t+.036,k*.18,.03),rib(t+.065,k*.25,.11+.06*math.cos(j)),.03,.021,'af8761')
    log(rib(-.44,-.22,.01),rib(.78,.32,.06),.053,.025,'ab8864')


def palm():
    pts=[(0,0,.03),(-.08,.02,.48),(-.11,0,.99),(.035,.025,1.5)]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        log(a,b,.119-.014*j,.107-.014*j,'a87545')
        a,b=Vector(a),Vector(b)
        for k in (.20,.64):
            p=a.lerp(b,k)
            log(p,p+(b-a)*.043,.119-.014*j,.115-.014*j,'755139')
    for n in range(11):
        a=n*2.399; d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0))
        start=Vector(pts[-1]); length=.80 if n<7 else .63
        def mid(t):
            return start+d*(t*length)+Vector((0,0,math.sin(math.pi*t)*.24+t*(.31 if n>=7 else -.17)))
        vs=[];fs=[];ids=[]
        for k in range(9):
            t=k/9;u=(k+1)/9
            for sign in [-1,1]:
                w=math.sin(math.pi*(.06+t*.89))*.17
                p=len(vs);vs.extend([mid(t),mid(u),mid(min(1,u+.05))+side*sign*w-Vector((0,0,w*.45)),mid(t+.026)+side*sign*w*.83])
                fs.append((p,p+1,p+2,p+3));ids.append(0 if sign==1 else 1)
        mesh('Pleated palm frond',vs,fs,['459a54','6bb34e'] if n<7 else ['71b64d','99c458'],ids)
    for a in range(3):
        lump((.035+.10*math.cos(a*2),.095*math.sin(a*2),1.43),(.10,.10,.12),'875431',True,2)


def tree(bush=False):
    if not bush:
        log((0,0,0),(.02,.04,.94),.16,.10,'80512f')
        for i in range(5):
            a=i*TAU/5
            log((0,0,.55),(.4*math.cos(a),.4*math.sin(a),1.04),.083,.035,'93633a')
    z=.32 if bush else 1.12
    for i in range(10):
        a=i*2.4;r=.37 if bush else .405
        xx=r*math.cos(a); yy=r*math.sin(a);zz=z+.16*math.sin(i*.72)
        lump((xx,yy,zz),(.35,.32,.31) if bush else (.48,.43,.48),rng.choice(['499552','59a154','64a64e','72ae54']),True,2)
    lump((-.05,.05,z+.28),(.48,.44,.37),'83b752',True,2)
    for i in range(17):
        a=i*2.4;r=rng.uniform(.45,.63)
        lump((r*math.cos(a),r*math.sin(a),z+rng.uniform(.06,.25)),(.055,.053,.061),'df7444' if not bush else 'e87769',True)

    for i in range(28):
        a=rng.random()*TAU
        t=rng.uniform(.30,1.42)
        r=.72 if not bush else .6
        x=r*math.sin(t)*math.cos(a);y=r*math.sin(t)*math.sin(a)
        leaf=lump((x,y,z+.04+.53*math.cos(t)),(.112,.063,.042),rng.choice(['87bf55','77b34d','aac765']),True)
        leaf.rotation_euler=(.3,t*.65,a)
    if not bush:
        for i in range(5):
            a=i*TAU/5
            log((.24*math.cos(a),.24*math.sin(a),.025),(0,0,.32),.045,.081,'7e5c39')


def rocks(ore):
    for x,y,z,w,h,c in [(-.12,.04,.22,.48,.42,'758894'),(.27,.08,.16,.32,.27,'899699'),(.06,-.34,.10,.22,.18,'99a7a0'),(-.42,-.21,.07,.14,.12,'81928f')]:
        obj=lump((x,y,z),(w,w*.82,h),c,False,2)
        for v in obj.data.vertices:
            v.co.z=min(v.co.z,.72)+.12*v.co.x
            v.co.x+=.13*v.co.z
        if ore:
            for j in range(3):
                p=(x+(j-1)*w*.34,y-.13,z+h*.56)
                crystal=log(p,(p[0]+.035,p[1],p[2]+w*.50),w*.14,w*.09,'dca855',5)
                top=crystal.location*2-Vector(p)
                log(top,top+Vector((.01,0,.08)),w*.09,0,'f8cd75',5)


def flowering_tree():
    log((0,0,0),(.06,0,1.16),.13,.068,'94704d')
    for j in range(8):
        a=j*2.4;r=.38
        x=r*math.cos(a);y=r*math.sin(a);z=1.1+.32*math.sin(j*.67)
        log((.03,0,.73),(x,y,z),.069,.035,'966e4b')
        lump((x,y,z),(.43,.37,.34),rng.choice(['50935b','589d61','77a95f']),True,2)
        for k in range(4):
            t=k*2.4
            lump((x+.23*math.cos(t),y+.23*math.sin(t),z+.18),(.14,.12,.105),rng.choice(['e2a68b','d68c76','edbf91']),True,2)
    lump((0,0,1.52),(.38,.34,.30),'96b463',True,2)

def field(stage):
    soil=['966537','a57246','855437']
    for j in range(6):
        y=-.38+j*.145
        log((-.46,y,.035),(.46,y,.035),.094,.094,soil[j%3],8)
        if stage:
            for k in range(5):
                x=-.35+k*.17
                for angle in (0,2.1,4.2):
                    h=(.13,.24,.32)[stage-1]*rng.uniform(.78,1.06)
                    tip=(x+.08*math.cos(angle),y+.08*math.sin(angle),h)
                    mesh('Rice blade',[(x-.019,y,.08),(x+.022,y+.016,.08),tip],[(0,1,2)],[('8ac557','77aa46','d0b44f')[stage-1]])
                    if stage==3:
                        lump(tip,(.037,.028,.062),'e0b451')


island()
render('terrain',1664,1296,20,0)
for name,build in [('palm',palm),('tree',tree),('flowerTree',flowering_tree),('bush',lambda:tree(True)),('rock',lambda:rocks(False)),('ore',lambda:rocks(True))]:
    build()
    render(name,240,240,3.0,.70)

for stage in range(4):
    field(stage)
    render('field'+str(stage),240,240,3.0,.70)


for x in (-.41,.41):
    for y in (-.36,.36):
        log((x,y,.01),(x,y,.56),.043,.04,'9e6c3d')
    log((x,-.39,.48),(x,.39,.48),.043,.039,'be905e')
    log((x,-.39,.12),(x,.39,.47),.034,.030,'e0aa68')
for j in range(5):
    log((-.4,-.32+j*.12,.065),(.34,-.32+j*.12,.065),.059,.056,'bd8b56')
render('site',240,240,3,.70)

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from settlement import bake_settlement
bake_settlement(render,mesh,log,lump,material)
from castaway import bake_castaway
bake_castaway(render,lump,log,mesh)

from market import bake_market
bake_market(render,mesh,log,lump,material)

from boats import bake_boats, bake_transports
bake_boats(render,mesh,log)
bake_transports(render,mesh,log,lump)

from raiders import bake_raiders
bake_raiders(render,lump,log,mesh)

# Keep a broad meadow and vary the inlets around each raid shoreline.
def bake_shores():
    island(lambda a: coast(a)*(.98+.13*math.sin(2*a-.3)+.08*math.cos(4*a)))
    render('tidalMeadow',960,748,20,0)
    island(lambda a: coast(a)*(.99+.16*math.cos(3*a+.9)-.08*math.sin(2*a)))
    render('coralBluff',960,748,20,0)

bake_shores()

from forts import bake_forts
bake_forts(render,mesh,log,material)

from crew_cast import bake_cast
bake_cast(OUT,material)

from reserves import bake_reserves
bake_reserves(render,mesh,log,lump)

from architecture import bake_architecture
bake_architecture(render,mesh,log,lump,material)
