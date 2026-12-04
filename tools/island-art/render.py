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


def island():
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
        if r<.925:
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

    # Fishing landing on the sheltered beach, with a slender painted wooden canoe.
    a=-1.02
    direction=Vector((math.cos(a),math.sin(a),0))
    side=Vector((-direction.y,direction.x,0))
    root=direction*(5*coast(a)*.99)
    def point(f,t,z):
        return root+direction*f+side*t+Vector((0,0,z))
    for j in range(13):
        f=j*.074
        plank=log(point(f,-.23,-.09),point(f,.23,-.09),.047,.046,rng.choice(['a9794a','c39558','b4804b']),6)
    for f in (0,.43,.87):
        for t in (-.18,.18):
            log(point(f,t,-.40),point(f,t,.045),.039,.035,'835f40')
    bow=point(.72,.55,-.29)
    vs=[]; fs=[]; mids=[]
    for j in range(13):
        t=j/12
        w=.13*math.sin(math.pi*t)**.65
        center=bow+side*((t-.5)*1.18)
        for across,z in [(-w,.09),(-.60*w,0),(.60*w,0),(w,.09)]:
            vs.append(center+direction*across+Vector((0,0,z+.065*abs(t*2-1)**3)))
        if j:
            for k in range(3):
                n=4*j+k
                fs.append((n-4,n-3,n+1,n)); mids.append(1 if k==1 else 0)
    mesh('Painted canoe',vs,fs,['ae5139','714c39'],mids)
    for t in (-.21,.10):
        log(bow+side*t-direction*.09+Vector((0,0,.07)),bow+side*t+direction*.09+Vector((0,0,.07)),.021,.021,'dfba73')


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


def hut():
    # Stilt house with woven roof, ridge poles, porch, doorway and shutters.
    for x in [-.51,.51]:
        for y in [-.39,.39]:
            log((x,y,0),(x,y,.91),.055,.052,'734729')
    def box(pos,size,color):
        bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
        o=bpy.context.object;o.dimensions=size;o.data.materials.append(material(color))
    box((0,0,.48),(1.11,.84,.65),'cd9857')
    box((0,-.43,.49),(.29,.03,.59),'513c32')
    for y in [-.22,.19]:
        box((.562,y,.55),(.025,.235,.24),'44665a')
        box((.58,y,.69),(.05,.27,.046),'e0b97d')
    for j in range(9):
        box((-.52+j*.13,-.53,.14),(.122,.37,.065),'b7814f')
    for j in range(25):
        x=-.71+j*.058
        for side in (-1,1):
            end=side*rng.uniform(.57,.65)
            z=rng.uniform(.75,.81)
            vs=[(x-.035,0,1.39),(x+.034,0,1.39),(x+.037,end,z),(x-.034,end,z-.028)]
            mesh('Overlapping thatch',vs,[(0,1,2,3)],[rng.choice(['ca8e46','dfa650','edb957','dba34e'])])
    log((-.78,0,1.39),(.78,0,1.39),.045,.045,'b48140')
    mesh('Gables',[(-.56,-.45,.8),(-.56,.45,.8),(-.56,0,1.32),(.56,-.45,.8),(.56,.45,.8),(.56,0,1.32)],[(0,1,2),(3,4,5)],['ad7748'])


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
for name,build in [('palm',palm),('tree',tree),('bush',lambda:tree(True)),('rock',lambda:rocks(False)),('ore',lambda:rocks(True)),('hut',hut)]:
    build()
    render(name,240,240,3.0,.70)

for stage in range(4):
    field(stage)
    render('field'+str(stage),240,240,3.0,.70)


# Salvaged sailcloth supported by forked driftwood, before the first house.
for x in (-.51,.51):
    for y in (-.45,.45):
        log((x,y,0),(x,0,.78),.034,.028,'966941')
log((-.62,0,.78),(.62,0,.78),.032,.032,'835c38')
for sign in (-1,1):
    for j in range(7):
        x=-.58+j*.165
        mesh('Salvaged sail',[(x,0,.79),(x+.168,0,.79),(x+.175,sign*.55,.10),(x-.01,sign*.52,.12)],[(0,1,2,3)],['e3bc83' if j!=1 else '4c9494'])
for j in range(3):
    log((.52,-.21+j*.12,.07),(.89,-.18+j*.12,.07),.075,.07,'976940')
render('shelter',240,240,3,.70)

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
from castaway import bake_castaway
bake_castaway(render,lump,log,mesh)
