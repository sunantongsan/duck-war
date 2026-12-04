"""Orthographic market goods, crops and island technology buildings."""
import math
import bpy


def bake_market(render, mesh, log, lump, material):
    def box(x,y,z,w,d,h,color):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        o=bpy.context.object
        for v in o.data.vertices:
            for axis,size in enumerate((w,d,h)): v.co[axis]*=size
        o.data.materials.append(material(color))
        mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=.025;mod.segments=2
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    def photo(key):
        render(key,240,240,3,.70)
    def tube(x,y,z,h,r1,r2,col):
        return log((x,y,z),(x,y,z+h),r1,r2,col,16)

    # Farm produce enters the red-roofed packing hall beside the canning kettles.
    box(0,0,.09,1.25,1.03,.16,'899383')
    box(-.12,.09,.44,.82,.64,.59,'e3be7d')
    for x in (-.32,.02):
        box(x,-.237,.42,.18,.035,.19,'528e8b')
    for x,angle in [(-.35,-.38),(.1,.38)]:
        box(x,.09,.81,.53,.77,.095,'b95741')
        bpy.context.object.rotation_euler.y=angle
    for x in (-.33,.02,.37):
        tube(x,-.35,.16,.25,.125,.125,'99a6a1')
        tube(x,-.35,.27,.08,.129,.129,'d78248')
        tube(x,-.35,.41,.025,.126,.11,'d8d8b7')
    tube(.40,.22,.16,.65,.14,.14,'609997')
    lump((.40,.22,.82),(.14,.14,.07),'a8b9a3',True,2)
    photo('cannery')

    # Windowed chip cleanroom with a wafer emblem and rooftop air handlers.
    box(0,0,.09,1.27,.98,.17,'647f85')
    box(0,0,.46,1.06,.76,.62,'d7ded0')
    box(0,-.391,.48,.91,.035,.23,'436c85')
    for x in (-.32,-.09,.14,.36):
        box(x,-.414,.48,.025,.018,.24,'b4d4d3')
    box(0,0,.81,1.15,.84,.11,'466f7e')
    for x in (-.35,.34):
        box(x,.12,.90,.25,.34,.13,'94b3b2')
        for j in range(4):
            box(x,.02+j*.055,.98,.18,.022,.02,'527981')
    tube(0,-.04,.87,.11,.20,.20,'d2a450')
    for j in (-.09,0,.09):
        box(j,-.04,.985,.013,.29,.014,'f4dba2')
        box(0,j-.04,.985,.29,.014,.014,'f4dba2')
    photo('chipfab')

    box(0,0,.10,1.22,.92,.18,'626f69')
    box(-.09,0,.44,.88,.72,.60,'bb8062')
    for j in range(3):
        box(-.39+j*.26,-.371,.48,.18,.03,.22,'436c72')
    box(-.09,0,.76,.97,.80,.11,'507e7a')
    for x in (.22,.42):
        tube(x,.22,.18,.90,.12,.096,'aa7058')
        tube(x,.22,1.05,.12,.116,.116,'dfbf8a')
    for j in range(6):box(.41,-.26+j*.081,.26,.32,.06,.09,'a5aaa0')
    photo('factory')

    box(0,0,.14,1.12,.85,.22,'598281')
    box(0,0,.39,.89,.66,.37,'e5d9ad')
    box(0,-.34,.41,.66,.04,.19,'34878c')
    for x in (-.22,0,.22):box(x,-.367,.43,.11,.017,.074,'92ddc7')
    tube(0,.04,.54,.12,.38,.34,'466c76')
    lump((0,.04,.77),(.33,.32,.27),'74c9bd',True,3)
    for x in (-.45,.45):
        tube(x,.16,.18,.57,.065,.05,'74979a');lump((x,.16,.81),(.067,.067,.09),'dcb772',True,2)
    photo('ailab')

    box(0,0,.10,1.16,.94,.18,'748182')
    box(-.03,-.02,.22,.81,.67,.11,'cbbd93')
    tube(-.03,0,.26,.16,.17,.13,'b87953')
    tube(-.03,0,.41,.51,.17,.16,'e3d9b6')
    tube(-.03,0,.91,.28,.16,.014,'d9845c')
    lump((.093,-.085,.76),(.068,.055,.076),'407a87',True,2)
    for angle in [0,2.1,4.2]:
        dx,dy=math.cos(angle),math.sin(angle)
        mesh('Tail fin',[(-.03+dx*.13,dy*.13,.59),(-.03+dx*.30,dy*.30,.32),(-.03+dx*.11,dy*.11,.34)],[(0,1,2)],['ce7956'])
    for y in [-.19,.15]:
        tube(-.42,y,.19,.84,.035,.033,'748888')
    for j in range(6):log((-.42,-.19,.30+j*.13),(-.42,.15,.39+j*.13),.021,.018,'869e99')
    photo('spaceport')

    for crop in ('corn','pumpkin'):
        for j in range(5):
            y=(j-2)*.168
            log((-.46,y,.046),(.46,y,.046),.093,.093,'966748',8)
        for j in range(3):
            for k in range(3):
                x=(j-1)*.29;y=(k-1)*.26
                if crop=='corn':
                    tube(x,y,.06,.46,.021,.014,'75a252')
                    for dx,dy,z in [(.13,.06,.23),(-.11,-.07,.34)]:
                        mesh('Leaf',[(x,y,.15),(x+dx*.5+.028,y+dy*.5,z),(x+dx,y+dy,z+.06),(x+dx*.5-.02,y+dy*.5,z)],[(0,1,2,3)],['72a846'])
                    lump((x+.025,y,.37),(.048,.045,.092),'e5b751',True,2)
                else:
                    lump((x,y,.135),(.12,.11,.088),'dc8447',True,2)
                    tube(x,y,.207,.047,.021,.014,'6e8051')
                    lump((x+.088,y+.047,.094),(.087,.047,.018),'729454',True,2)
        photo(crop+'Field')
