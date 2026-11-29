"""Render the new Y-fork and lighthouse lookouts and export sprite attachment points.
blender -b -t 4 -P tools/art/blender/build_lookouts.py -- OUT slingshot 1 15
Repeat with boxtower, then run python tools/art/pack_lookouts.py OUT.
"""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_flame_tower import material, oval, beveled, drum, bar, stroke, feather

INK='24334e'; GOLD='ffbe51'; WHITE='fff1ca'; BRASS='c77b31'
SLING=['ee593f','27a58b','ff9e24','337cc9','e25388','20a68e','eb6733','9465d4','25acbf','dc3c50','4366b4','a4449c','05867e','ad3446','243e83']
LIGHT=['27b7c9','ff8144','508fee','bd63b1','218795','ed5c69','187cbd','8757c5','23a389','ce4f65','3260ad','a84d93','007e87','663b9f','223a76']
ACCENT=['ffe08b','7aece0','fff0aa','ffcf56','ffc764']
CELL=192
camera_axis=Vector((4,-4,4.2)).normalized()
right=Vector((1,1,0)).normalized()
up=camera_axis.cross(right)

def box(name,pos,scale,col,edge=.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    ob=bpy.context.object;ob.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return material(beveled(ob,edge),name,col)

def taper(name,z,r1,r2,height,col,sides=10):
    bpy.ops.mesh.primitive_cone_add(vertices=sides,radius1=r1,radius2=r2,depth=height,location=(0,0,z))
    return material(beveled(bpy.context.object,.032),name,col)

def keeper(x,y,z,col,lookout):
    def at(a,b,c):return (x+a,y+b,z+c)
    oval('Sailor jacket',at(-.05,0,.22),(.25,.24,.26),col)
    oval('Head',at(0,0,.53),(.30,.29,.29),WHITE)
    oval('Lower bill',at(.246,0,.45),(.163,.156,.052),'ec8036')
    oval('Upper bill',at(.25,0,.49),(.178,.17,.064),'ffae34')
    for sign in (-1,1):
        oval('Eye',at(.17,sign*.18,.60),(.052,.049,.084),'302f43')
        oval('Catchlight',at(.197,sign*.207,.635),(.019,.015,.027),'ffffff')
        feather('Flipper',at(-.12,sign*.17,.32),at(.16,sign*.25,.23),.09,.074,WHITE)
    oval('Cap brim',at(.02,0,.745),(.33,.32,.055),INK)
    oval('Pilot cap' if not lookout else 'Watch cap',at(-.03,0,.78),(.26,.276,.117),col)
    if lookout:
        oval('Pompom',at(-.09,0,.90),(.09,.09,.085),GOLD)
    else:
        for sign in (-1,1):
            oval('Goggle rim',at(.162,sign*.152,.763),(.09,.102,.075),GOLD)
            oval('Goggle glass',at(.221,sign*.17,.776),(.053,.072,.051),'43c4cf')

def sculpt(kind,lv):
    tier,step=divmod(lv-1,3);sling=kind=='slingshot'
    paint=(SLING if sling else LIGHT)[lv-1];trim=ACCENT[tier];sides=8+tier*2
    drum('Stone foundation',(0,0,.09),.94,.17,INK,8,.06)
    drum('Boot stripe',(0,0,.18),.905,.12,trim,8)
    if sling:
        z=.48+.052*tier+.014*step
        box('Rounded chassis',(0,0,(z+.18)/2),(1.47,1.35,z-.12),paint,.09)
        for sign in (-1,1):
            box('Runner',(0,sign*.64,.20),(1.37,.17,.23),BRASS,.075)
            for end in (-1,1):
                oval('Hub',(end*.50,sign*.67,.30),(.156,.096,.151),INK)
                oval('Axle cap',(end*.50,sign*.73,.30),(.098,.05,.095),trim)
            for j in range(step+1):
                box('Side vents',((j-step/2)*.17,sign*.682,z-.075),(.085,.035,.10),WHITE,.022)
            if tier>=2:
                for end in (-1,1):
                    cx=end*.50
                    for j in range(4):
                        ang=j*math.tau/4
                        oval('Hub pin',(cx+.073*math.cos(ang),sign*.779,.30+.069*math.sin(ang)),(.026,.014,.026),WHITE)
            if tier:
                feather('Side fin',(-.40,sign*.60,.36),(-.76,sign*.68,.50+tier*.095),.13,.08,trim)
        drum('Traverse ring',(0,0,z+.02),.62,.13,INK)
    else:
        z=1.05+.105*tier+.026*step
        taper('Light keeper tower',(z+.18)/2,.73,.50,z-.18,paint,sides)
        taper('Painted band',z*.64,.66,.62,.14,WHITE,sides)
        for i in range(4):
            ang=i*math.pi/2
            c,s=math.cos(ang),math.sin(ang)
            o=oval('Porthole bezel',(.65*c,.65*s,z*.48),(.073,.146,.156),GOLD);o.rotation_euler.z=ang
            o=oval('Blue porthole',(.70*c,.70*s,z*.48),(.057,.094,.105),'175076');o.rotation_euler.z=ang
            if tier:
                feather('Flying buttress',(.85*c,.85*s,.22),(.47*c,.47*s,z*.90),.105,.10,trim)
        drum('Lookout balcony',(0,0,z),.84,.16,INK,sides)
        drum('Bright raised rail',(0,0,z+.073),.835,.086,trim,sides)
        if tier>=2:
            for i in range(4):
                a=(i+.5)*math.pi/2;c,s=math.cos(a),math.sin(a)
                ob=oval('Lantern gallery',(.539*c,.539*s,z-.19),(.071,.128,.143),'1b4661');ob.rotation_euler.z=a
                ob=oval('Lit lantern',(.587*c,.587*s,z-.19),(.051,.078,.099),'ffc24b');ob.rotation_euler.z=a
        for j in range(4+step*2):
            ang=j*math.tau/(4+step*2)
            drum('Balcony bollard',(.74*math.cos(ang),.74*math.sin(ang),z+.15),.063,.14,paint,16)
    base=list(bpy.context.scene.objects)
    if sling:
        top=z+1.07+.087*tier+.021*step;half=.42+.047*tier+.018*step
        drum('Swivel block',(0,0,z+.12),.46,.19,paint,12)
        for sign in (-1,1):
            pts=[(.13,sign*.08,z+.16),(.16,sign*.12,z+.48),(.24,sign*half,top-.30),(.27,sign*half,top)]
            stroke('Giant curved fork',pts,.121+.013*tier,paint)
            stroke('Gilt pinstripe',[(x+.103,y,zz) for x,y,zz in pts],.032,trim)
            for n in range(2+step):
                drum('Binding',(.27,sign*half,top-.055*n),.146+.011*tier,.045,GOLD,24)
            oval('Fork tip',(.27,sign*half,top+.032),(.144,.15,.075),INK)
            for n in range(tier):
                feather('Wing blades',(.19,sign*half,top-.37),(-.06-.09*n,sign*(half+.04*n),top-.27+.1*n),.066,.044,trim)
        box('Outrigger seat',(-.36,-.52,z+.065),(.46,.44,.12),BRASS,.05)
        keeper(-.39,-.53,z+.16,paint,False)
        if tier>=2:
            for sign in (-1,1):
                for j in range(tier-1):
                    height=top-.32-j*.12
                    feather('Fork wing fan',(.22,sign*(half-.03),height-.11),
                            (.05-j*.045,sign*(half+.20+.08*tier-.08*j),height+.26-.07*j),.082,.052,trim)
                oval('Sling jewel',(.30,sign*(half+.05),top-.23),(.12,.122,.15),'55e4e2')
        points={'tips':[(.27,half,top+.025),(.27,-half,top+.025)],'R':(.24,0,top-.07),'P':(-.68-.04*tier,0,top-.22)}
        stroke('Shop elastic',[points['tips'][0],(-.34,0,top-.17),points['tips'][1]],.04,'a93a28')
        pouch=oval('Shop pouch',(-.34,0,top-.17),(.115,.10,.09),'613d35')
        shop_only=[o for o in bpy.context.scene.objects if o.name.startswith('Shop ')]
    else:
        h=z+.54
        keeper(-.28,.22,z+.13,paint,True)
        box('Optical carriage',(.21,-.18,z+.25),(.38,.42,.29),paint,.07)
        bar('Telescope',(-.24,-.20,h),(.77,-.20,h+.09),.139,INK)
        for a,b,r,col in [(-.22,.07,.17,paint),(.13,.42,.164,trim),(.43,.68,.193,paint),(.70,.82,.217,GOLD)]:
            bar('Nested telescope tube',(a,-.20,h+.083*(a+.24)),(b,-.20,h+.083*(b+.24)),r,col)
        oval('Optical glass',(.838,-.20,h+.089),(.045,.178,.171),'39dcea')
        for i in range(step+1):
            bar('Eyepiece grip',(-.24+i*.095,-.20,h+.008*i),(-.21+i*.095,-.20,h+.008*i),.178,trim)
        for i in range(tier):
            feather('Crest vanes',(-.52,.20,z+.54+i*.065),(-.72-i*.038,.23,z+.73+i*.15),.078,.048,trim)
        if tier>=2:
            roof=z+.99+.045*tier
            for sign in (-1,1):
                bar('Canopy strut',(-.46,.22+sign*.28,z+.12),(-.46,.22+sign*.28,roof-.02),.042,BRASS)
            rim=drum('Beacon canopy trim',(-.30,.18,roof),.49+tier*.028,.074,GOLD,6)
            bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.51+tier*.025,radius2=.105,depth=.25+.034*tier,
                location=(-.30,.18,roof+.12+.017*tier))
            material(beveled(bpy.context.object,.02),'Glazed pagoda roof',paint)
            if tier>=3:
                drum('Finial collar',(-.30,.18,roof+.28+.034*tier),.14,.09,trim,6)
                oval('Beacon jewel',(-.30,.18,roof+.385+.032*tier),(.102,.102,.14),'45d8d0')
        if tier>=3:
            for j in (-1,1):
                feather('Glazed eaves',(-.14,j*.36,z+.26),(-.64,j*.51,z+.42),.122,.060,paint)
        if tier>=2:
            bar('Pennant mast',(-.54,.42,z+.08),(-.54,.42,z+.98+tier*.06),.036,GOLD)
            feather('Swallowtail',(-.54,.42,z+.93+tier*.06),(-.85,.41,z+.88+tier*.06),.093,.036,paint)
        points={'lens':(.86,-.20,h+.089)}
        shop_only=[]
    crew=[o for o in bpy.context.scene.objects if o not in base+shop_only]
    return base,crew,shop_only,points

def render(kind,level,out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    base,crew,extra,points=sculpt(kind,level)
    # One sheet uses instances of the same editable meshes for all aim directions.
    def collect(name,items):
        group=bpy.data.collections.new(name)
        for ob in items:
            for old in list(ob.users_collection):old.objects.unlink(ob)
            group.objects.link(ob)
        return group
    foot=collect('Fixed base',base);head=collect('Rotating crew',crew);shop=collect('Display elastic',extra)
    span=3.36 if kind=='slingshot' else 3.77
    aim_height=1.03 if kind=='slingshot' else (1.48 if level>=13 else 1.24)
    def instance(group,cell,angle=0,squash=False):
        col,row=cell%5,cell//5
        ob=bpy.data.objects.new(group.name,None);sc.collection.objects.link(ob)
        ob.instance_type='COLLECTION';ob.instance_collection=group
        ob.location=right*((col-2)*span)+up*((1.5-row)*span)
        ob.rotation_euler.z=angle
        if squash:ob.scale=(1,.97,.40)
    for i in range(16):instance(head,i,-i*math.pi/8)
    instance(foot,16);instance(foot,17,squash=True)
    instance(foot,18);instance(head,18);instance(shop,18)
    target=Vector((0,0,aim_height))
    bpy.ops.object.camera_add(location=target+camera_axis*30)
    cam=bpy.context.object;cam.rotation_euler=(-camera_axis).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=5*span;sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.max_bounces=2;sc.cycles.use_denoising=False
    sc.world=bpy.data.worlds.new('Soft fill');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.91,1,1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.62
    for vec,power,c in [((3,-4,7),3.1,(1,.91,.80)),((-4,1,5),1.55,(.72,.89,1))]:
        bpy.ops.object.light_add(type='SUN');ob=bpy.context.object
        ob.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler();ob.data.energy=power;ob.data.color=c;ob.data.angle=.20
    sc.render.film_transparent=True;sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.35
    sc.render.resolution_x=CELL*5;sc.render.resolution_y=CELL*4;sc.render.resolution_percentage=100
    tag=f'{kind}-{level:02}'
    sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True)
    def project(point,d):
        a=-d*math.pi/8;x,y,z=point
        v=Vector((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z))-target
        return [round(CELL*(.5+right.dot(v)/span),2),round(CELL*(.5-up.dot(v)/span),2)]
    dirs=[]
    for d in range(16):
        dirs.append({k:([project(q,d) for q in v] if k=='tips' else project(v,d)) for k,v in points.items()})
    ax,ay=project((0,0,0),0)
    meta=dict(cell=CELL,ax=ax,ay=ay,ppu=round(CELL/span,4))
    if kind=='slingshot':meta['band']=dict(bw=4.1,pw=10,dirs=dirs)
    else:meta['lenses']=[d['lens'] for d in dirs]
    (out/(tag+'.json')).write_text(json.dumps(meta))
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(tag+'.blend')),compress=True)

if __name__=='__main__':
    folder,kind,first,last=sys.argv[sys.argv.index('--')+1:]
    out=Path(folder).resolve();out.mkdir(parents=True,exist_ok=True)
    for level in range(int(first),int(last)+1):render(kind,level,out)
