"""Render the island's modular production yards with the existing isometric camera.
blender -b -t 4 --python tools/island-art/expansions.py -- OUTPUT_DIR
Merge the PNGs into the offline patch with pack_tech.py.
"""
from pathlib import Path
import math

here=Path(__file__).resolve().parent
exec(compile((here/'render.py').read_text().split('def coast')[0],'render.py','exec'))


def box(x,y,z,w,d,h,color,pitch=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    ob=bpy.context.object
    for v in ob.data.vertices:
        for i,s in enumerate((w,d,h)): v.co[i]*=s
    ob.rotation_euler.x=pitch
    ob.data.materials.append(material(color))
    bevel=ob.modifiers.new('Rounded edges','BEVEL')
    bevel.width=min(.014,w/6,d/6,h/6)
    bevel.segments=2
    ob.modifiers.new('Corner normals','WEIGHTED_NORMAL')
    return ob


def tube(x,y,z,r,h,color,top=None):
    return log((x,y,z),(x,y,z+h),r,r if top is None else top,color,12)


def beam(a,b,r,color):
    return log(a,b,r,r,color,10)


def roof(x,y,z,w,d,color):
    for side in (-1,1):
        box(x,y+side*d*.23,z,w,d*.54,.034,color,-side*.43)
    beam((x-w*.52,y,z+d*.10),(x+w*.52,y,z+d*.10),.019,'ddad70')


def shot(k):
    res=480 if k.startswith(('island','yard')) else 240
    render(k,res,res,3,.70)


def pen(kind,tier,cols):
    hen=kind=='coop'
    front=-.598
    left=-.65
    right=-.49+(cols-1)*.31+.17
    back=.21
    # Usable run gets longer as more animals arrive. Paid expansion adds
    # housing behind it, leaving all the feeding lanes visible from above.
    box((left+right)/2,(front+back)/2,.023,right-left,back-front,.049,'acac66')
    for y in (front,back):
        for j in range(cols+1):
            x=left+(right-left)*j/cols
            tube(x,y,.035,.021,.15,'926b44')
        beam((left,y,.132),(right,y,.132),.014,'c59a60')
    for x in (left,right):
        beam((x,front,.115),(x,back,.115),.016,'c59a60')
    w=.49+.088*tier
    hx=left+w*.50
    if hen:
        for x in (hx-w*.41,hx+w*.41):
            for y in (.23,.46):tube(x,y,.025,.033,.24,'865d3b')
        box(hx,.35,.34,w,.34,.26,'d4a45e')
        box(hx,.17,.325,.147,.022,.129,'583f2e')
        box(hx+.045,.075,.18,.148,.26,.035,'a87142',.49)
        roof(hx,.35,.515,w+.115,.50,'348686')
    else:
        for x in (hx-w*.44,hx+w*.44):
            for y in (.17,.49):tube(x,y,.025,.030,.44,'855b3b')
        box(hx,.51,.26,w,.04,.36,'bc7b52')
        roof(hx,.34,.52,w+.16,.54,'bd553d')
    if tier>=1:
        box(hx+w*.55,.31,.14,.18,.42,.21,'b38653')
        box(hx+w*.55,.31,.258,.20,.46,.043,'daba7d')
    if tier>=2:
        tube(left+.11,.48,.025,.087,.68,'739291')
        tube(left+.11,.48,.70,.097,.10,'427977',.02)
    if tier>=3:
        box(hx+.25,.41,.52,.26,.20,.22,'d7bc81')
        roof(hx+.25,.41,.66,.35,.32,'3e7678' if hen else 'a65239')
    if tier>=4:
        tube(right,.15,.025,.064,.45,'738c87')
        tube(right,.15,.48,.145,.16,'87aca1',.135)
        tube(right,.15,.64,.145,.06,'447b7b',.024)
    shot('yard'+kind+str(tier)+'c'+str(cols))


def animal(hen):
    # One isolated sprite per animal, placed in the yard from the actual save.
    if hen:
        for y in (-.040,.040):beam((.016,y,.009),(.018,y,.069),.014,'bf783d')
        lump((0,0,.119),(.111,.083,.090),'f7e3b6',True,2)
        for j,(y,z,col) in enumerate([(.036,.173,'a15d36'),(.0,.185,'a86638'),(-.031,.16,'cc9755')]):
            feather=lump((-.102-j*.005,y,z),(.075,.024,.040),col,True,2)
            feather.rotation_euler.y=.65
        lump((.003,-.063,.139),(.064,.030,.05),'dec59a',True,2)
        lump((.081,-.025,.188),(.061,.056,.067),'fff1c9',True,2)
        for dx,dz in [(-.029,-.006),(0,.006),(.025,0)]:
            lump((.079+dx,-.023,.251+dz),(.018,.021,.030),'bb3e31',True,2)
        lump((.112,-.049,.163),(.019,.017,.029),'b44a38',True,2)
        log((.117,-.035,.192),(.190,-.056,.18),.026,.001,'e69f37',8)
        lump((.103,-.070,.207),(.011,.009,.012),'493b30',True,2)
    else:
        for x in (-.102,.086):
            for y in (-.064,.058):
                beam((x,y,.018),(x,y,.16),.022,'7a6353')
        lump((-.01,0,.162),(.158,.089,.104),'f6e5c0',True,2)
        lump((-.061,-.060,.192),(.079,.043,.067),'534336',True,2)
        lump((.047,.042,.224),(.051,.045,.048),'665346',True,2)
        beam((-.144,.016,.18),(-.182,.019,.086),.010,'aa8761')
        lump((-.184,.018,.070),(.018,.015,.027),'594737',True,2)
        lump((.120,-.018,.195),(.081,.077,.087),'d7af88',True,2)
        lump((.182,-.042,.164),(.058,.062,.041),'d09b82',True,2)
        for y in (-.092,.069):
            lump((.112,y,.233),(.039,.043,.023),'9f7958',True,2)
        for y in (-.066,.035):
            log((.112,y,.246),(.13,y+(-.048 if y<0 else .048),.313),.020,.002,'f7dc9d',8)
        lump((.153,-.080,.215),(.013,.008,.013),'40382f',True,2)
    shot('islandHen' if hen else 'islandCow')


def annex(kind,step):
    wood='ab7849'; trim='d3ab73'; steel='64828a'; jade='468b85'
    box(0,0,.045,.50,.38,.09,'aa9b80')
    if kind=='grain':
        if step in (1,3):
            for x in (-.095,.095):
                tube(x,0,.09,.082,.24+step*.045,trim)
                tube(x,0,.32+step*.045,.10,.082,jade,.014)
        else:
            for y in (-.10,.06):
                for x in (-.12,.06):lump((x,y,.18),(.108,.09,.125),trim,True,2)
            roof(0,0,.38,.50,.38,'a16c46')
    elif kind=='timber':
        for j in range(step+2):
            y=(j%3-1)*.106;z=.145+(j//3)*.10
            beam((-.22,y,z),(.22,y,z),.055,wood)
            beam((.219,y,z),(.228,y,z),.047,trim)
        if step>=3:
            for x in (-.20,.20):tube(x,.11,.09,.025,.42,wood)
            box(0,.11,.51,.49,.09,.055,jade)
    elif kind=='forge':
        tube(-.048,.03,.09,.16,.21,'ab6649')
        tube(-.048,.03,.29,.14,.18,'c37b52',.068)
        tube(-.048,.03,.47,.069,.10*step,'6d6057')
        box(-.045,-.125,.24,.14,.025,.085,'efa344')
    elif kind=='food':
        for x in (-.115,.114):
            tube(x,0,.09,.095,.18+.046*step,'82a69b')
            tube(x,0,.27+.046*step,.10,.035,'c0c5a8')
        if step%2==0:roof(0,.02,.51,.50,.39,'bc6446')
    elif kind=='quarry':
        for j in range(step+2):
            x=(j%3-1)*.112;y=(j//3)*.115-.10
            lump((x,y,.16),(.122,.095,.085+(j%2)*.075),['899696','caa362','718791'][j%3],False,2)
        if step>=3:
            beam((-.19,.11,.11),(-.19,.11,.54),.032,wood)
            beam((-.20,.11,.54),(.14,.11,.54),.035,trim)
    elif kind=='industry':
        box(0,.03,.20,.36,.26,.23,'b78967')
        for j in range(min(step,3)):
            tube(-.12+.115*j,.055,.32,.047,.16+.064*(j%2),'789398')
        for j in range(4):box(-.16+j*.10,-.12,.18,.067,.04,.063,steel)
    elif kind=='data':
        for j in range(1+min(step,3)):
            x=-.17+(j%2)*.22;y=-.074+(j//2)*.16
            box(x,y,.22+.025*j,.126,.125,.28+.05*j,'365866')
            for z in (.20,.27,.34):box(x,y-.064,z,.088,.014,.021,'85dacf')
    elif kind=='orbit':
        tube(0,.045,.09,.085,.15,steel)
        tube(0,.045,.24,.10,.11,'c6c8b5',.075)
        for side in (-1,1):
            box(side*.145,-.016,.29,.158,.28,.023,'346a93',.36)
        tube(.035,.075,.348,.014,.065*step,trim)
    elif kind=='watch':
        for x in (-.135,.135):
            for y in (-.105,.11):tube(x,y,.09,.026,.29+step*.046,wood)
        box(0,0,.39+step*.046,.35,.28,.049,trim)
        roof(0,0,.48+step*.046,.42,.33,'568781')
    elif kind=='crew':
        mesh('Awning',[(-.21,-.16,.10),(.21,-.16,.10),(.21,0,.32+step*.033),(-.21,0,.32+step*.033),(-.21,.16,.10),(.21,.16,.10)],[(0,1,2,3),(3,2,5,4)],['408383' if step%2 else 'cb8c55'])
    elif kind=='garden':
        for j in range(step+2):
            x=(j%3-1)*.125;y=-.08+(j//3)*.15
            tube(x,y,.09,.014,.15,'688356')
            lump((x,y,.245),(.066,.059,.05),['d98575','edce67','c493af'][j%3],True,2)
    shot('annex'+kind+str(step))


for kind in ('coop','cow'):
    for tier in range(5):
        for cols in range(1,math.ceil((4+tier*2)/3)+1):
            pen(kind,tier,cols)
animal(True)
animal(False)
for family in ('grain','timber','forge','food','quarry','industry','data','orbit','watch','crew','garden'):
    for step in range(1,5):annex(family,step)

sys.dont_write_bytecode=True
sys.path.insert(0,str(here))
from architecture import bake_architecture
frames=OUT/'mill-turning'
frames.mkdir(exist_ok=True)
OUT=frames
bake_architecture(render,mesh,log,lump,material,mill_frames=True)
