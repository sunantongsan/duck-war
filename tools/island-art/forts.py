"""Original coastal defenses for the 49-degree island camera."""
import math
import bpy


def bake_forts(render, mesh, log, material):
    def beam(a,b,r,col):
        log(a,b,r,r,col,10)
    def box(x,y,z,w,d,h,col,angle=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        obj=bpy.context.object
        for v in obj.data.vertices:
            for i,a in enumerate((w,d,h)):v.co[i]*=a
        obj.rotation_euler.z=angle
        obj.data.materials.append(material(col))
        bevel=obj.modifiers.new('Worn edges','BEVEL')
        bevel.width=.023;bevel.segments=2
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    def pennant(x,y,z,col):
        beam((x,y,z-.24),(x,y,z+.18),.019,'cfa067')
        mesh('Signal pennant',[(x,y,z+.16),(x+.17,y+.06,z+.12),(x+.34,y+.04,z+.07),
                               (x+.16,y+.06,z+.045),(x,y,z+.025)],[(0,1,3,4),(1,2,3)],[col])
    # A lightweight lookout with a signal bell, striped canopy and island pennant.
    for x in [-.28,.28]:
        for y in [-.25,.25]:
            beam((x*1.37,y*1.37,.02),(x,y,1.29),.048,'966747')
            box(x*1.37,y*1.37,.075,.17,.17,.14,'a39072')
        beam((x,-.29,.21),(x,.27,.84),.029,'b78551')
    for j in range(7):box((j-3)*.113,0,.85,.11,.72,.075,'d1a56a')
    for y in [-.32,.32]:beam((-.36,y,1.00),(.36,y,1.00),.026,'bb905a')
    for j in range(6):
        x=(j-2.5)*.16
        for side in [-1,1]:
            mesh('Woven canopy',[(x-.08,0,1.55),(x+.08,0,1.55),(x+.08,side*.42,1.27),(x-.08,side*.42,1.27)],[(0,1,2,3)],[('459b97','f1dbad')[j%2]])
    log((.15,-.33,1.02),(.15,-.33,1.18),.102,.04,'e6a648',12)
    pennant(-.3,.16,1.52,'e98951')
    render('lookout',240,240,3,.7)
    # Squat harbor battery, terraced stonework and oversized brass muzzle.
    for layer,r in enumerate((.53,.50,.48)):
        for j in range(10):
            a=(j+layer%2*.5)*math.tau/10
            box(r*math.cos(a),r*math.sin(a),.095+layer*.16,.33,.15,.17,
                ('778d91','93a4a0','b9b4a0')[(j+layer)%3],a+math.pi/2)
    log((0,0,.04),(0,0,.51),.48,.48,'647e81',10)
    log((0,0,.50),(0,0,.58),.50,.48,'d0a568',10)
    box(0,0,.66,.51,.49,.25,'995744')
    a,b=(0,.27,.80),(0,-.62,1.06)
    log(a,b,.18,.22,'455767',18)
    for y,z,r in ((.14,.84,.193),(-.28,.96,.22),(-.61,1.06,.25)):
        log((0,y+.035,z-.012),(0,y-.035,z+.012),r,r,'d9a656',18)
    log((0,-.647,1.071),(0,-.661,1.076),.164,.16,'303948',18)
    pennant(-.39,.25,.73,'dd7951')
    render('battery',240,240,3,.7)
