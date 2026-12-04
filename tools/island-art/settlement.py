"""Coastal buildings: hand-cut timber, split palm thatch, glazed tiles and rope."""
import math
import random
import bpy
from mathutils import Vector


def bake_settlement(render,mesh,log,lump,material):
    rng=random.Random(88)
    wood=['a77952','bd9065','c59c74','96734f','ad8766']
    slate=['397b81','4c9595','68aaa1','397b83']
    terra=['a55643','c46950','d68960','b8674e']

    def box(pos,size,col,angle=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
        o=bpy.context.object
        for v in o.data.vertices:
            for i in range(3):v.co[i]*=size[i]
        o.rotation_euler.z=angle
        o.data.materials.append(material(col))
        bevel=o.modifiers.new('Hand-planed corners','BEVEL')
        bevel.width=.017;bevel.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    def timber(a,b,r=.035,color='8a6445'):
        log(a,b,r,r*.91,color,9)
    def foot(w,d):
        for j in range(8):
            x=(j/7-.5)*w*1.13
            box((x,-d*.52,.09),(w*.15,.25,.073),wood[j%5])
        box((0,0,.11),(w,d,.15),'987d64')
    def cottage(w,d,h,roof,worn=False):
        foot(w,d)
        # Separate planks leave fine vertical seams and irregular lower edges.
        for side in (-1,1):
            for j in range(10):
                col=wood[(j+int(side))%5] if worn else ['debd89','e4c795','d4b581'][j%3]
                x=w*((j+.5)/10-.5)
                if side<0 and abs(x)<w*.14:continue
                box((x,side*d*.48,h*.49+.095),(w*.102,.055,h*.97),col)
            for j in range(7):
                y=d*((j+.5)/7-.5)
                box((side*w*.49,y,h*.49+.09),(.059,d*.15,h*.97),wood[j%5] if worn else 'd9b987')
            for y in [-d/2,d/2]:
                timber((side*w/2,y,.035),(side*(w/2+.016),y,h+.11),.05)
        box((0,-d*.46,h*.38+.08),(w*.26,.025,h*.78),'443b32')
        for x in [-w*.14,w*.14]:box((x,-d*.51,h*.42+.08),(.045,.04,h*.85),'986b45')
        for y in [-.09,.15]:
            box((w*.52,y,h*.60+.08),(.035,.19,.21),'45645d')
            box((w*.546,y,h*.48+.07),(.068,.23,.032),'996941')
        rise=.44 if worn else .52
        for side in (-1,1):
            for row in range(3):
                for j in range(9):
                    x=(j-4)*w*.132+(.017 if row==1 else 0)
                    low=(row+1)/3
                    high=max(0,(row-.17)/3)
                    if worn and row==2 and j in (1,4,7):low-=.20
                    if worn and row==1 and j==2 and side==-1:continue
                    z=h+.11
                    def corner(a,t,offset):
                        return (x+a*w*.071,side*(d*.65*t),z+rise*(1-t)-offset+(.11*math.sin(x*5)*(1-t)+.03*math.cos(j*2) if worn else 0))
                    sag=.036*(abs(x)/w)**2
                    color=rng.choice(roof)
                    poly=[corner(-1,high,sag),corner(1,high,sag),corner(1,low,sag),
                          corner(.05,low+.013,sag+.015),corner(-1,low,sag+.012)]
                    mesh('Individual overlapping shingles',poly,[tuple(range(5))],[color])
        timber((-w*.61,0,h+.11+rise),(w*.61,0,h+.10+rise),.043)
        if worn:
            timber((-.32,-d*.52,.23),(-.49,-d*.54,h+.1),.035,'9b815e')
            mesh('Mended sailcloth roof',[(-.42,-.12,h+.11+rise*.77),(-.05,-.12,h+.11+rise*.77),
                 (.02,-d*.55,h+.235),(-.31,-d*.57,h+.205)],[(0,1,2,3)],['8caaa0'])
        for side in (-1,1):
            mesh('Gable',[(side*w*.49,-d*.48,h+.08),(side*w*.49,d*.48,h+.08),(side*w*.49,0,h+.10+rise)],[(0,1,2)],['a98056'])
    def awning(x,y,z,width,color):
        for i in range(6):
            xx=x+(i-2.5)*width/6
            mesh('Sun awning',[(xx-.085,y,z),(xx+.085,y,z),(xx+.085,y-.28,z-.15),(xx-.085,y-.28,z-.15)],[(0,1,2,3)],[color if i%2 else 'eed2a1'])
    def stack(x,y):
        for j in range(4):
            timber((x-.25,y+.09*j,.13),(x+.28,y+.09*j,.11),.059,'ae7951')
    def wheel(x,y,z,r):
        for j in range(12):
            a=j*math.tau/12;b=a+math.tau/12
            tip=(x,y+r*math.cos(a),z+r*math.sin(a))
            timber(tip,(x,y+r*math.cos(b),z+r*math.sin(b)),.042)
            if j%2==0:timber((x,y,z),tip,.032,'c39460')
    def fence():
        for x in (-.52,-.2,.16,.52):
            timber((x,-.48,.015),(x,-.48,.32),.035)
        for z in (.12,.23):timber((-.52,-.48,z),(.52,-.48,z),.026,'c7a36a')
    def save(name):
        render(name,240,240,3,.70)

    # Crooked first house, and four visually distinct generations of the island hall.
    # The intermediate site has walls on only two sides, visible while building.
    for x in (-.43,.43):
        for y in (-.34,.34):timber((x,y,0),(x+.04,y,.72),.048)
    for j in range(7):
        box((-.4+j*.13,.32,.30),(.124,.054,.60-j%3*.07),wood[j%5])
    for x in [-.43,.43]:
        timber((x,-.38,.64),(x+.02,.01,.99),.044)
        timber((x+.02,.01,.99),(x,.37,.64),.041)
    stack(0,-.12);save('hutframe')
    cottage(.94,.76,.58,['827456','9f8a61','baa276','b6a17a','96835d'],True)
    for j in range(21):
        x=rng.uniform(-.55,.55);y=rng.uniform(-.54,-.45)
        timber((x,y+.12,.85),(x+rng.uniform(-.04,.02),y,.63+rng.uniform(-.06,.07)),.013,'ae975e')
    for x in [-.38,.34]:
        timber((x+.05,-.72,.04),(x,-.64,.58),.029)
    mesh('Frayed shade over doorway',[(-.43,-.36,.69),(.40,-.37,.74),(.34,-.71,.54),
       (.10,-.67,.52),(.04,-.63,.56),(-.08,-.71,.50),(-.40,-.68,.55)],[(0,1,2,3,4,5,6)],['adab83'])
    stack(-.40,-.54);save('hut')
    for level in range(1,5):
        cottage(.98,.83,.64+level*.07,slate if level in (1,3) else terra)
        awning(0,-.43,.74,.70,'cf7753')
        if level>=2:box((-.34,.18,1.19),(.19,.19,.62),'ac8167')
        if level>=3:
            for x in [-.5,.5]:
                log((x,.13,.08),(x,.13,1.18),.16,.15,'dbc498',12)
                log((x,.13,1.18),(x,.13,1.54),.215,0,'548b88',12)
        if level==4:
            timber((.36,.11,1.37),(.36,.11,1.87),.022)
            mesh('Pennant',[(.36,.11,1.86),(.66,.09,1.78),(.36,.11,1.70)],[(0,1,2)],['e98043'])
        save('hall'+str(level))

    for kind in ('coop','cow','mill','carp','kitchen','mine','smith','camp'):
        cottage(.78,.60,.47 if kind in ('coop','cow') else .67,terra if kind in ('kitchen','smith','cow') else slate)
        if kind in ('coop','cow'):
            fence()
            for x in (-.24,.15):
                lump((x,-.40,.18),(.10,.076,.081),'fff0c6',True,2)
                lump((x+.07,-.40,.23),(.054,.05,.06),'d3ab76',True)
        if kind=='cow':
            lump((.16,-.44,.26),(.22,.12,.14),'b18967',True,2)
            lump((.36,-.46,.31),(.11,.10,.10),'d3b698',True,2)
            for x in [.05,.26]:
                for y in [-.50,-.38]:timber((x,y,.03),(x,y,.21),.026,'80674f')
        if kind=='mill':wheel(.43,.03,.35,.32)
        if kind in ('kitchen','smith'):
            box((.24,.08,1.02),(.21,.23,.56),'b78369')
            box((.24,.08,1.31),(.28,.28,.08),'865d52')
            if kind=='smith':box((.36,-.36,.24),(.24,.21,.16),'758a8c')
        if kind=='carp':stack(.23,-.52);awning(0,-.31,.77,.69,'669f91')
        if kind=='mine':
            box((0,-.32,.33),(.48,.042,.50),'3b4946')
            for x in [-.26,.26]:timber((x,-.36,.03),(x*.92,-.36,.61),.047)
            timber((-.30,-.35,.62),(.30,-.35,.62),.053)
            for x in [-.13,.13]:timber((x,-.72,.05),(x,-.33,.07),.020,'818f91')
            for j in range(5):
                lump((.38,-.28+j*.105,.20),(.21,.14,.21),'778b93',False,2)
        if kind=='camp':fence();awning(0,-.32,.78,.70,'bb8954')
        save(kind)
    for j in range(10):box(((j-4.5)*.115,0,.18),(.111,.64,.084),wood[j%5])
    for x in [-.51,.51]:
        for y in [-.27,.27]:timber((x,y,0),(x,y,.39),.054)
    timber((-.38,.16,.2),(-.38,.16,1.15),.029)
    mesh('Dock sail',[(-.38,.16,1.10),(-.38,.16,.53),(.22,.13,.57)],[(0,1,2)],['eecb8f'])
    save('dock')
    for x in [-.28,.28]:
        for y in [-.24,.24]:timber((x*1.25,y*1.25,0),(x,y,1.17),.05)
        timber((x,-.24,.2),(x,.24,.91),.034)
    box((0,0,.85),(.73,.67,.08),'bc8c5d')
    log((0,0,1.18),(0,0,1.49),.57,.035,'a67651',4)
    save('wall')
    for z,w in [(.09,.62),(.18,.43)]:box((0,0,z),(w,w,.14),'a6a899')
    lump((0,0,.61),(.19,.20,.43),'93a49d',False,2)
    lump((0,0,1.02),(.19,.20,.19),'b0b6a3',False,2);save('statue')
    for j in range(20):
        x=rng.uniform(-.43,.43);y=rng.uniform(-.35,.35);z=rng.uniform(.15,.33)
        timber((x,y,.02),(x,y,z),.013,'62894f')
        for k in range(5):
            a=k*math.tau/5;lump((x+.038*math.cos(a),y+.038*math.sin(a),z),(.038,.029,.021),['df855d','ebbb68','edcab0'][j%3],True)
    save('flower')
    # Twisted, sun-bleached branches rather than sawn stock in a pile.
    for j,(a,b,c) in enumerate([
        ((-.53,-.13,.055),(-.09,.012,.09),(.48,.16,.074)),
        ((-.27,.32,.06),(.06,.07,.13),(.28,-.32,.06)),
        ((-.46,.13,.05),(-.28,.17,.105),(-.05,.28,.071))
    ]):
        col=['b69975','c2a382','ae8e69'][j]
        timber(a,b,.045 if j<2 else .030,col);timber(b,c,.040 if j<2 else .027,col)
        timber(b,(b[0]+.14,b[1]-.12,b[2]+.15),.025,col)
        timber((b[0]+.14,b[1]-.12,b[2]+.15),(b[0]+.23,b[1]-.18,b[2]+.17),.013,'c8ae88')
    save('driftwood')

    for x,y,w in [(-.24,-.03,.12),(.05,.08,.14),(.22,-.10,.10),(-.04,-.17,.085),(.25,.15,.065)]:
        lump((x,y,w*.38),(w*1.28,w,w*.54),rng.choice(['a9ac9f','8c9e9c','c1b69c']),True,2)
    save('pebbles')
