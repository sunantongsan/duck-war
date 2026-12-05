"""Island workshops and tiered island residences. Render alone with
blender -b -t 4 --python tools/island-art/architecture.py -- OUTPUT_DIR
then merge the PNGs with pack_tech.py.
"""
import math
import sys
from pathlib import Path

import bpy


def bake_architecture(render, mesh, log, lump, material, mill_frames=False):
    oak, honey, rope = '845334', 'c28a50', 'e0bd76'
    marine, aqua, cream = '285b64', '429591', 'ffdfa1'
    red, tile, basalt, iron = 'b74d38', 'd76d45', '53636a', '374c57'

    def box(x,y,z,w,d,h,col,tilt=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        obj=bpy.context.object
        for vertex in obj.data.vertices:
            for axis,size in enumerate((w,d,h)):
                vertex.co[axis]*=size
        obj.rotation_euler.x=tilt
        obj.data.materials.append(material(col))
        bevel=obj.modifiers.new('Worn edges','BEVEL')
        bevel.width=min(.018,w/5,d/5,h/5)
        bevel.segments=2
        obj.modifiers.new('Corner normals','WEIGHTED_NORMAL')
        return obj

    def rod(a,b,r,col):
        return log(a,b,r,r,col,12)

    def drum(x,y,z,h,r,top,col,sides=16):
        return log((x,y,z),(x,y,z+h),r,top,col,sides)

    def roof(x,y,z,w,d,rise,col,trim):
        # Hipped roofs with a separate ridge cap and visible eave fascia.
        p=[(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),
           (x-w*.30,y,z+rise),(x+w*.30,y,z+rise)]
        mesh('Hip roof',p,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)], [col])
        for j in range(4):
            rod(p[j],p[(j+1)%4],.023,trim)
            rod(p[j],p[4 if j in (0,3) else 5],.015,trim)
        rod(p[4],p[5],.029,trim)

    def deck(x,y,w,d,z=.09):
        for j in range(7):
            box(x,y+d*((j+.5)/7-.5),z,w,d/7-.006,.075,(honey,'aa774a','bc8955')[j%3])

    def rail(x,y,x2,y2,h=.37):
        for s in (0,.5,1):
            xx=x+(x2-x)*s; yy=y+(y2-y)*s
            drum(xx,yy,0,h+.05,.035,.031,oak,8)
        for zz in (.15,h):
            rod((x,y,zz),(x2,y2,zz),.024,honey)

    def sacks(x,y):
        for dx,dy,z in [(0,0,.13),(.16,.065,.14),(.07,.065,.31)]:
            lump((x+dx,y+dy,z),(.12,.096,.13),'dcc08a',True,2)
            drum(x+dx,y+dy,z+.095,.055,.030,.049,rope,8)

    def awning(x,y,z,w,d,a,b):
        for i in range(6):
            xx=x+w*((i+.5)/6-.5)
            col=a if i%2==0 else b
            box(xx,y,z,w/6+.002,d,.036,col,.21)
            box(xx,y-d*.48,z-d*.10-.038,w/6,.027,.105,col)
        for xx in (x-w*.47,x+w*.47):
            rod((xx,y-d*.45,.06),(xx,y-d*.45,z-d*.10),.022,oak)

    def flag(x,y,z,col):
        rod((x,y,z),(x,y,z+.32),.018,honey)
        mesh('Swallowtail',[(x,y,z+.31),(x+.27,y+.025,z+.28),(x+.19,y,z+.22),
                            (x+.26,y,z+.17),(x,y,z+.19)],[(0,1,2,3,4)],[col])

    def photo(key):
        render(key,240,240,3,.70)

    def rice_mill(angle):
        # Rice mill with four lattice sails, flared masonry base and grain sacks.
        drum(-.08,.07,.02,.69,.37,.245,'e5be80',8)
        drum(-.08,.07,.68,.10,.30,.29,oak,8)
        drum(-.08,.07,.77,.34,.35,.026,marine,8)
        box(-.06,-.255,.23,.17,.035,.28,oak)
        for j in range(4):
            a=math.radians(25)+angle+j*math.pi/2
            ux,uz=math.cos(a),math.sin(a)
            def blade(r,t):
                return (-.08+ux*r-uz*t,-.306,.71+uz*r+ux*t)
            rod(blade(0,0),blade(.63,0),.026,oak)
            mesh('Canvas sail',[blade(.19,.023),blade(.61,.023),blade(.61,.224),blade(.24,.16)],[(0,1,2,3)],[cream])
            for r in (.29,.43,.57):
                rod(blade(r,0),blade(r,.138),.011,honey)
        lump((-.08,-.333,.71),(.069,.055,.069),tile,True,2)
        sacks(.23,-.24)

    if mill_frames:
        for n in range(12):
            rice_mill(n*math.pi/24)
            photo('frame'+str(n).zfill(2))
        return

    # Elevated nesting house, open run, ramp and three hens.
    deck(-.16,.16,.70,.57,.28)
    for x in (-.43,.09):
        for y in (-.07,.38):
            drum(x,y,0,.32,.047,.042,oak)
    box(-.16,.17,.50,.57,.48,.39,'d6a251')
    box(-.12,-.078,.48,.22,.025,.22,'553b32')
    roof(-.16,.16,.71,.86,.70,.24,marine,aqua)
    box(-.12,-.34,.18,.23,.58,.055,honey,.49)
    for j in range(5):
        box(-.12,-.54+j*.09,.10+j*.048,.25,.033,.038,rope)
    rail(.48,-.43,.48,.39,.22)
    for x,y in [(.33,-.33),(.29,-.04),(-.40,-.40)]:
        lump((x,y,.112),(.109,.074,.096),'f9dfae',True,2)
        lump((x+.07,y-.018,.20),(.060,.057,.067),'fff1c7',True,2)
        lump((x+.063,y-.02,.263),(.039,.027,.032),red)
        log((x+.11,y-.02,.198),(x+.158,y-.03,.185),.025,0,'e2a434',6)
    photo('coop')

    # Cattle shelter with an open feeding yard and a piebald dairy cow.
    deck(-.16,.23,.90,.46)
    for x in (-.56,.25):
        for y in (.03,.43):
            drum(x,y,0,.56,.041,.036,oak)
    box(-.15,.43,.33,.88,.05,.44,'bb7146')
    roof(-.16,.24,.57,1.07,.61,.20,red,tile)
    rail(-.58,-.45,-.58,.40);rail(.52,-.41,.52,.37)
    box(.02,-.49,.12,.52,.115,.15,honey)
    box(.02,-.49,.20,.46,.085,.04,'a6b951')
    for x in (-.20,.13):
        for y in (-.24,-.06):
            rod((x,y,.05),(x,y,.33),.042,'7d6553')
    lump((-.025,-.15,.35),(.29,.15,.175),'f4dcb0',True,2)
    lump((-.12,-.243,.40),(.123,.067,.107),'564a3d',True,2)
    lump((.216,-.18,.43),(.138,.121,.14),'d0a57d',True,2)
    lump((.308,-.225,.39),(.085,.093,.059),'d5957c',True,2)
    for y in (-.26,-.10):
        log((.19,y,.51),(.20,y+(-.04 if y<-.18 else .04),.595),.033,.008,cream)
    photo('cow')

    rice_mill(0);photo('mill')

    # Open saw shed with a visible blade, log cradle and stacked cut timber.
    deck(0,.015,1.15,.89)
    for x in (-.53,.22):
        for y in (.04,.36):
            drum(x,y,.12,.60,.041,.037,oak)
    box(-.15,.26,.76,.91,.42,.067,aqua,.22)
    box(-.09,-.055,.31,.92,.36,.24,'a16b3e')
    box(-.09,-.055,.452,1.03,.39,.07,honey)
    rod((-.09,-.235,.55),(-.09,-.18,.55),.22,'a4b7b7')
    for j in range(12):
        a=j*math.tau/12
        def tooth(r,t):
            return (-.09+r*math.cos(a+t),-.24,.55+r*math.sin(a+t))
        mesh('Saw tooth',[tooth(.188,-.12),tooth(.241,.09),tooth(.188,.16)],[(0,1,2)],['b7c5be'])
    for y,z in [(-.37,.18),(-.48,.17),(-.42,.28)]:
        rod((-.43,y,z),(.34,y,z),.078,oak)
        rod((.342,y,z),(.35,y,z),.062,rope)
    for j in range(4):
        box(.45,.045,.16+j*.06,.16,.71,.052,honey)
    photo('carp')

    # An outdoor cookhouse built around a domed clay oven and serving counter.
    deck(0,0,1.10,.86)
    box(-.28,.13,.26,.52,.50,.28,'bd8661')
    lump((-.28,.13,.41),(.35,.30,.32),tile,True,3)
    box(-.23,-.137,.392,.24,.032,.18,'553a33')
    box(-.23,-.158,.35,.19,.026,.045,'ffad38')
    drum(-.36,.18,.61,.34,.085,.067,'9c5544')
    box(.19,-.20,.32,.53,.31,.36,aqua)
    box(.19,-.20,.52,.60,.35,.058,cream)
    for x in (.03,.27):
        drum(x,-.20,.55,.055,.081,.091,'ddd4b4')
        lump((x,-.20,.605),(.064,.063,.037),'d9a244',True,2)
    awning(.24,.08,.78,.66,.50,red,cream)
    photo('kitchen')

    # Ore adit cut into rock; the timber portal follows the rail gauge.
    for x,y,z,w,d,h,c in [(-.30,.12,.34,.40,.43,.39,'71858a'),(.12,.25,.44,.39,.33,.50,'839394'),(.36,.025,.24,.27,.34,.29,'586e76'),(-.43,-.12,.22,.24,.28,.25,'899594')]:
        lump((x,y,z),(w,d,h),c,False,2)
    box(-.06,-.285,.31,.47,.076,.49,'273b40')
    for x in (-.32,.21):
        rod((x,-.345,.045),(x*.88,-.345,.59),.056,oak)
    box(-.05,-.342,.60,.69,.12,.095,honey)
    for j in range(5):
        box(-.05,-.35-j*.081,.046,.43,.044,.045,honey)
    for x in (-.18,.08):
        box(x,-.51,.083,.031,.46,.035,iron)
    box(-.04,-.48,.20,.32,.24,.18,'986643')
    for x in (-.18,.10):
        lump((x,-.56,.125),(.060,.032,.06),iron)
    for j in range(5):
        lump((-.14+.05*j,-.48+.03*(j%2),.30),(.059,.06,.07),('ddad54','809ca2')[j%2])
    photo('mine')

    # Hot forge with tapered masonry chimney, bellows and horned steel anvil.
    box(0,0,.078,1.04,.85,.15,basalt)
    box(-.24,.14,.31,.49,.49,.39,'a55740')
    box(-.24,-.117,.33,.31,.032,.18,'593c37')
    box(-.24,-.14,.32,.24,.03,.095,'ffae36')
    drum(-.24,.14,.49,.32,.30,.159,red,4)
    drum(-.24,.14,.80,.43,.158,.122,'825344',4)
    drum(-.24,.14,1.205,.08,.165,.166,basalt,4)
    drum(-.24,.14,1.286,.009,.10,.10,iron,4)
    drum(.22,-.23,.14,.22,.16,.143,oak,10)
    box(.22,-.23,.41,.26,.18,.12,iron)
    box(.22,-.23,.49,.34,.20,.065,'a2aeb0')
    log((.38,-.23,.48),(.55,-.23,.50),.089,.008,'859799',8)
    lump((.28,.22,.28),(.18,.11,.11),'be884b',True,2)
    photo('smith')

    # A canvas encampment, with a mast, a pennant and a ring of hearth stones.
    for x,y,w,d,h,col in [(-.22,.12,.76,.69,.60,marine),(.31,.27,.45,.43,.37,'bb7748')]:
        end1=(x-w/2,y,h);end2=(x+w/2,y,h)
        for side in (-1,1):
            mesh('Canvas tent',[end1,end2,(x+w/2,y+d/2*side,.07),(x-w/2,y+d/2*side,.07)],[(0,1,2,3)],[col])
            rod((x+w/2,y+d/2*side,.07),end2,.018,rope)
        rod((x-w*.59,y,h),(x+w*.59,y,h),.024,honey)
    flag(-.46,-.18,.67,red);drum(-.46,-.18,0,.71,.025,.022,honey)
    for j in range(7):
        a=j*math.tau/7
        lump((.25+.15*math.cos(a),-.32+.12*math.sin(a),.055),(.061,.054,.046),basalt)
    for dx in (-.05,.03):
        log((.25+dx,-.32,.045),(.27+dx,-.315,.23),.064,.008,tile)
    photo('camp')

    # Shipwright's slipway with an unfinished hull and lifting gantry.
    deck(0,0,1.25,.83)
    for x in (-.52,.49):
        drum(x,.25,.12,.79,.052,.048,oak)
    rod((-.60,.25,.91),(.59,.25,.91),.054,honey)
    for x in (-.28,.28):
        rod((x,.25,.88),(x,.01,.51),.014,rope)
    for j in range(7):
        x=(j-3)*.159; span=.22*(1-(abs(j-3)/3.7)**2)
        for side in (-1,1):
            rod((x,-.08,.17),(x,-.08+side*span,.43+.065*(abs(j-3)/3)),.034,honey)
    for side in (-1,1):
        for j in range(6):
            def bow(k):
                u=(k-3)/3.7
                return ((k-3)*.159,-.08+side*.22*(1-u*u),.43+.065*abs(k-3)/3)
            rod(bow(j),bow(j+1),.027,oak)
    photo('dock')

    # Survey lander with sampling pods, fold-out solar panels and control kiosk.
    drum(.10,-.04,.025,.14,.48,.48,basalt,8)
    drum(.10,-.04,.165,.025,.40,.40,'bead76',8)
    for j in range(3):
        a=j*math.tau/3
        x=.10+.24*math.cos(a);y=-.04+.24*math.sin(a)
        rod((.10,-.04,.48),(x,y,.22),.033,iron)
        drum(x,y,.19,.044,.070,.061,'cd9456',8)
    drum(.10,-.04,.36,.32,.21,.17,'d7af59',8)
    lump((.10,-.04,.70),(.173,.17,.134),'a9d8d1',True,2)
    for side in (-1,1):
        x=.10+side*.33
        rod((.10,-.04,.58),(x,-.04,.58),.024,honey)
        box(x,-.04,.605,.23,.48,.037,'35678a')
        for j in range(4):
            box(x,-.22+j*.119,.63,.22,.012,.014,'82b9c0')
    box(-.39,.26,.25,.28,.27,.43,marine)
    box(-.39,.26,.48,.33,.30,.06,cream)
    flag(-.46,.30,.50,tile)
    photo('spaceport')

    # The AI centre exposes a crystalline core between three cooled server racks.
    drum(0,0,.015,.16,.61,.57,iron,8)
    drum(0,0,.18,.10,.36,.30,aqua,8)
    drum(0,0,.28,.37,.11,.235,'47b7b7',6)
    drum(0,0,.65,.32,.235,.024,'94e9d9',6)
    for a in (.30,2.36,4.46):
        x=.41*math.cos(a); y=.41*math.sin(a)
        box(x,y,.44,.21,.20,.54,marine)
        box(x,y,.73,.242,.22,.05,'9ac8be')
        for j in range(4):
            box(x,y-.104,.28+j*.10,.147,.02,.033,'71d6be')
    photo('ailab')

    # Stamping press and its flywheel dominate the parts factory.
    box(0,0,.075,1.19,.87,.14,basalt)
    box(-.14,.18,.30,.76,.43,.34,'ae704e')
    for x in (-.47,.19):
        box(x,.13,.57,.096,.18,.81,marine)
    box(-.14,.13,.92,.82,.32,.17,aqua)
    drum(-.14,.045,.53,.33,.096,.093,'bbbfac')
    box(-.14,.04,.52,.36,.29,.10,iron)
    box(.02,-.25,.25,.83,.23,.17,honey)
    for j in range(5):
        box(-.27+j*.15,-.25,.36,.085,.20,.06,'839794')
    for j in range(12):
        a=j*math.tau/12;b=(j+1)*math.tau/12
        def rim(t):
            return (.30,-.04+.25*math.cos(t),.58+.25*math.sin(t))
        rod(rim(a),rim(b),.047,tile)
        if j%2==0:rod((.30,-.04,.58),rim(a),.028,honey)
    photo('factory')

    def windows(x,y,z,w,d,pane):
        for xx in (x-w*.32,x+w*.32):
            box(xx,y-d/2-.006,z,.125,.028,.151,oak)
            box(xx,y-d/2-.024,z,.091,.021,.120,pane)
            box(xx,y-d/2-.034,z-.076,.147,.049,.031,honey)
        box(x+w/2+.009,y,z,.029,d*.38,.14,pane)

    def pavilion(x,y,z,w,d,h,body,cap,trim):
        box(x,y,z+h/2,w,d,h,body)
        windows(x,y,z+h*.57,w,d,marine)
        box(x,y-d*.505,z+h*.35,.15,.044,h*.70,oak)
        roof(x,y,z+h,w+.14,d+.14,.25,cap,trim)

    def turret(x,y,z,r,h,shape,cap,trim):
        drum(x,y,z,h,r,r*.91,'e5c594',8)
        box(x+r*.42,y-r*.84,z+h*.68,.064,.025,.137,marine)
        drum(x,y,z+h-.038,.083,r*1.18,r*1.18,trim,8)
        if shape==0:
            drum(x,y,z+h+.04,r*1.8,r*1.37,.018,cap,8)
        elif shape==1:
            for j in range(6):
                a=j*math.tau/6
                box(x+r*math.cos(a),y+r*math.sin(a),z+h+.077,.080,.080,.102,trim)
        else:
            lump((x,y,z+h+.05),(r*1.23,r*1.23,r*.98),cap,True,2)
            drum(x,y,z+h+r*.94,.14,.036,.008,trim)

    def house(stage,step):
        if stage==0 and step==0:  # The salvaged sail and patched thatch of the first hut.
            return
        if stage<2:
            cap=('b59858',marine)[stage]
            body=('b4834c','dfa96e')[stage]
            deck(0,0,1.03,.90,.12)
            pavilion(-.10,.11,.15,.69,.53,.36+.10*stage,body,cap,rope)
            if step in (1,3):
                awning(-.11,-.275,.56,.69,.31,cream,'c17d4a')
            if step>=2:
                if step%2==0:
                    roof(.31,.12,.48,.43,.61,.18,cap,rope)
                    box(.31,.12,.30,.30,.46,.32,body)
                else:
                    drum(.26,.20,.52,.45,.079,.073,tile,8)
                rail(-.46,-.35,-.12,-.35,.24)
            if step>=3:
                if step==3:
                    roof(-.25,.14,.83+.10*stage,.40,.34,.15,cap,rope)
                    box(-.25,.14,.75+.10*stage,.28,.23,.15,body)
                else:
                    turret(.32,.21,.12,.128,.72+stage*.12,0,cap,honey)
        elif stage==2:
            deck(0,0,1.19,.94)
            pavilion(-.11,.10,.13,.82,.60,.52,'ecc690',red,rope)
            box(-.10,.13,.86,.58,.37,.25,'f2d59d')
            windows(-.10,.13,.86,.58,.37,marine)
            roof(-.10,.13,1.0,.72,.50,.18,red,rope)
            awning(-.12,-.30,.49,.61,.31,cream,marine)
            if step in (1,3):
                pavilion(.32,.10,.12,.35,.48,.42,'ddb77d',red,rope)
            if step>=2:
                pavilion(-.24,.14,1.085,.29,.22,.14,'f2d496',marine,rope)
            if step in (3,4):
                turret(.31,.15,.13,.157,.80,step%3,red,rope)
            if step==4:
                flag(-.20,.13,1.43,red)
        else:
            royal=stage==4
            cap=(('356b90','317e86','4a6594')[step%3] if royal else '268278')
            trim='eac081'; stone='e9d0a5'
            box(0,0,.09,1.22,.98,.17,'ac9278')
            box(0,0,.19,1.14,.90,.07,stone)
            h=.57 if royal else .49
            pavilion(-.035,.06,.22,.73,.56,h,stone,cap,trim)
            if royal or step>=2:
                upper_z=.22+h+.12 if royal else 1.10
                upper_h=(.17,.32,.23)[step%3]
                upper_w=(.52,.34,.45)[step%3]
                pavilion(-.075,.105,upper_z,upper_w,.36,upper_h,stone,cap,trim)
            if royal:
                # Crenellated curtain walls and a projecting gatehouse enclose the keep.
                for x in (-.37,.37):
                    box(x,-.34,.37,.34,.12,.31,'bd9a7b')
                    for j in (-1,0,1):
                        box(x+j*.112,-.34,.55,.067,.14,.094,stone)
                for x in (-.51,.51):
                    box(x,-.04,.37,.105,.60,.29,'caaa85')
                    for j in range(4):
                        box(x,-.28+j*.15,.54,.125,.075,.092,stone)
            else:
                # Stacked flared eaves and golden finials of the island palace.
                roof(-.04,.075,.80,.82,.64,.22,cap,trim)
                roof(-.04,.075,1.01,.55,.44,.23,cap,trim)
                for side in (-1,1):
                    rod((-.04+side*.165,.075,1.24),(-.04+side*.245,.075,1.34),.025,trim)
            # Distinct gate, bastions and rooflines are visible from above.
            box(0,-.35,.31,.49,.21,.19,'d3ae80')
            box(0,-.465,.30,.19,.034,.18,oak)
            roof(0,-.35,.42,.57,.35,.16,cap,trim)
            turret(-.43,.16,.21,.166,.48+(.15 if royal else 0),0,cap,trim)
            if royal or step in (1,3,4):
                turret(.41,.18,.21,.168,.58+.07*(step%3),step%3,cap,trim)
            if step>=2:
                if step%3==2:
                    turret(-.39,-.25,.20,.143,.48,0,cap,trim)
                else:
                    pavilion(-.37,-.20,.22,.27,.29,.29,stone,cap,trim)
            if step>=3:
                turret(.40,-.26,.20,.146,.38+.09*(step%3),(step+1)%3,cap,trim)
            if step>=4:
                # The keep gains an upper lantern, belfry or drum observatory.
                crown=upper_z+upper_h+.22
                if step%3==1:
                    turret(-.085,.11,crown,.117,.19,0,cap,trim)
                elif step%3==2:
                    for x in (-.18,.025):
                        for y in (.015,.205):
                            drum(x,y,crown,.18,.027,.026,honey)
                    roof(-.08,.11,crown+.18,.33,.30,.12,cap,trim)
                else:
                    turret(-.08,.11,crown,.128,.15,2,cap,trim)
            if step>=6:
                turret(-.39,.32,.51,.12,.41+.065*(step%2),step%3,cap,trim)
                if step%2:
                    flag(.40,-.26,.85,red)
                else:
                    roof(0,-.34,.62,.38,.25,.12,red,trim)
            if step>=9:
                if step%2:
                    turret(.25,.31,.83,.126,.28,0,cap,trim)
                else:
                    pavilion(.21,.27,.81,.31,.28,.22,stone,red,trim)
                flag(-.33,.22,1.22,'d8663d')
        photo(f'home{stage}_{step}')

    for tier,count in enumerate((5,5,5,5,14)):
        for variant in range(count):
            house(tier,variant)


if __name__=='__main__':
    here=Path(__file__).resolve().parent
    exec(compile((here/'render.py').read_text().split('def coast')[0],'render.py','exec'))
    bake_architecture(render,mesh,log,lump,material)
