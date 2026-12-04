"""Original island shipwright, posed and photographed once per animation frame."""
import math
from mathutils import Vector

ACTIONS = ('idle', 'walk', 'away', 'chop', 'mine', 'craft', 'build', 'sow', 'harvest')


def bake_castaway(render, lump, log, mesh):
    pose('idle',2,lump,log,mesh)
    render('lin-portrait',320,320,1.04,1.27,18)
    for action in ACTIONS:
        for frame in range(8):
            pose(action, frame, lump, log, mesh)
            render(f'lin-{action}-{frame}', 144, 144, 2.7, .85)


def pose(action, frame, lump, log, mesh):
    phase = frame * math.tau / 8
    wave = math.sin(phase)
    lift = (1 + math.cos(phase)) / 2
    walk = action in ('walk','away')
    swing = action in ('chop','mine','build','craft')
    farm = action in ('sow','harvest')
    bob = .048*abs(wave) if walk else .022*wave
    lean = (.11 if farm else .075 if swing else .012) * (1-lift)
    squat = (.27 if farm else .14 if swing else .025)*(1-lift)
    theta = math.radians(130 if action=='away' else -22)
    front = Vector((math.cos(theta),math.sin(theta),0))
    side = Vector((-front.y,front.x,0))

    def pt(x,y,z):
        return side*x + front*y + Vector((0,0,z))
    def oval(x,y,z,w,d,h,color, tilt=0):
        o=lump(pt(x,y,z),(d,w,h),color,True,2)
        o.rotation_euler=(0,tilt,theta)
    def rod(a,b,r1,r2,color):
        log(pt(*a),pt(*b),r1,r2,color,12)

    skin='bb754b'; light='d99160'; hair='36252d'
    waist=.66 + bob - squat
    # Boots, turned-up indigo trousers, canvas overalls, brass buckles.
    for sign in (-1,1):
        step=sign*wave*.24 if walk else 0
        raised=max(0,sign*math.cos(phase))*.115 if walk else 0
        foot=(sign*.16,.055+step,.10+raised)
        knee=(sign*.15,.06+step*.53+squat*.63,.34+raised*.4)
        rod((sign*.14,0,waist+.02),knee,.137,.105,'315473')
        rod(knee,foot,.108,.082,'355970')
        oval(sign*.16,foot[1]+.038,foot[2],.112,.165,.097,'754733')
        rod((sign*.155,foot[1],foot[2]+.055),(sign*.155,foot[1],foot[2]+.11),.10,.105,'76a4ac')
    torso=waist+.23
    oval(0,lean,torso,.278,.201,.335,'18898b',-.09)
    oval(0,lean+.14,torso-.045,.211,.067,.217,'365b73')
    for sign in (-1,1):
        rod((sign*.148,lean+.193,torso+.05),(sign*.167,lean+.09,torso+.23),.032,.03,'354f68')
        oval(sign*.148,lean+.197,torso+.06,.021,.016,.022,'efbd65')
    rod((-.23,lean+.052,torso-.11),(.20,lean+.15,torso-.18),.036,.039,'985d39')
    oval(-.24,lean+.06,torso-.21,.102,.102,.105,'cc8750')
    # An asymmetrical cropped fringe and a saffron head wrap with a side knot.
    hy=lean*1.6+.015; hz=torso+.472
    oval(0,hy,hz,.265,.245,.286,skin,-.14)
    oval(0,hy-.038,hz+.105,.276,.246,.236,hair,-.1)
    oval(0,hy-.038,hz+.184,.285,.25,.144,'e8a832',-.09)
    oval(-.185,hy-.17,hz+.234,.105,.101,.095,'ffbd46')
    oval(-.263,hy-.14,hz+.245,.097,.067,.045,'eca133')
    oval(.02,hy-.22,hz+.20,.138,.133,.119,hair)
    for j in range(4):
        x=-.14+.081*j
        rod((x,hy+.198,hz+.182),(x+.030,hy+.198,hz+.206),.012,.009,'ffe1a1')
    for sign in (-1,1):
        oval(sign*.252,hy+.008,hz,.048,.058,.069,light)
        oval(sign*.109,hy+.210,hz+.050,.061,.040,.055,'fff1db')
        oval(sign*.108,hy+.243,hz+.056,.031,.015,.036,'392b2c')
        oval(sign*.102-.006,hy+.251,hz+.066,.009,.008,.011,'ffffff')
        rod((sign*.056,hy+.224,hz+.119),(sign*.166,hy+.192,hz+.128),.018,.022,hair)
    oval(0,hy+.243,hz+.005,.056,.060,.048,light)
    rod((-.062,hy+.214,hz-.073),(.042,hy+.224,hz-.069),.012,.009,'804c3b')
    oval(.11,hy+.20,hz+.164,.122,.064,.061,hair,-.17)
    oval(0,lean+.011,torso+.251,.185,.164,.065,'e67a42')
    rod((-.075,lean+.131,torso+.247),(-.145,lean+.195,torso+.11),.052,.016,'ed8348')

    for sign in (-1,1):
        shoulder=(sign*.255,lean,torso+.147)
        if swing:
            # Wind-up, follow-through, recovery; the leading hand carries the tool.
            reach=.55 if action=='chop' else .43
            forward=.14+reach*(1-lift)
            hand=(sign*(.20 if sign<0 else .16),lean+forward,torso+.53*lift-.19)
            if action=='craft': hand=(sign*.21,lean+.38,torso+.20*lift-.10)
            if sign>0: hand=(.19,lean+.26,torso+.10*lift-.12)
        elif farm:
            hand=(sign*.24,lean+.16+.30*(1-lift),torso-.18-.16*(1-lift))
        else:
            arm=-sign*wave*.22 if walk else .028*wave
            hand=(sign*(.30+.025*lift),lean+.04+arm,torso-.225+abs(arm)*.12)
        elbow=(sign*.325,(shoulder[1]+hand[1])/2-.045,(shoulder[2]+hand[2])/2-.073)
        rod(shoulder,elbow,.101,.077,'21959a')
        rod(elbow,hand,.074,.056,skin)
        oval(*hand,.071,.070,.074,light)
        if sign<0 and swing:
            x,y,z=hand
            length=.52 if action in ('chop','mine') else .35
            dy=length*math.cos(.05+lift*2.21)
            dz=length*math.sin(.05+lift*2.21)
            end=(x,y+dy,z+dz)
            rod((x,y-dy*.27,z-dz*.27),end,.032,.031,'9c683e')
            if action=='chop':
                blade=[pt(x+sx,y+dy+oy,z+dz+oz) for sx in (-.046,.046) for oy,oz in [(-.08,.055),(.09,.07),(.175,-.11),(.065,-.15)]]
                mesh('Stone axe',blade,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],['819ca3'])
            elif action=='mine':
                rod((x,y+dy-.12,z+dz+.04),end,.021,.07,'95aeb4')
                rod(end,(x,y+dy+.17,z+dz-.10),.075,.012,'708891')
            else:
                rod((x,y+dy-.075,z+dz+.035),(x,y+dy+.103,z+dz-.038),.077,.074,'748994')
        if sign<0 and farm and action=='harvest':
            x,y,z=hand
            rod(hand,(x,y+.21,z+.07),.025,.022,'b6854b')
            rod((x,y+.21,z+.07),(x+.11,y+.25,z+.10),.034,.008,'c4cdc0')
