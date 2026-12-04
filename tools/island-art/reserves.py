"""Two small offshore gathering sites rendered by the island's map camera."""
import math
import random


def bake_reserves(render, mesh, log, lump):
    for site in ('woodIslet', 'stoneIslet'):
        woods=site=='woodIslet'
        rng=random.Random(17 if woods else 71)
        outline=[(math.cos(i*math.tau/22)*rng.uniform(.90,1.03),
                  math.sin(i*math.tau/22)*rng.uniform(.70,.84)) for i in range(22)]
        verts=[]
        for scale,z in [(1.03,.015),(1,.07),(.88,.14),(.75,.21)]:
            verts.extend((x*scale,y*scale,z) for x,y in outline)
        faces=[];indices=[]
        for row in range(3):
            for i in range(22):
                a=row*22+i;b=row*22+(i+1)%22
                faces.append((a,b,b+22,a+22));indices.append(row)
        faces.append(tuple(range(66,88)));indices.append(3)
        mesh('Reef and sand banks',verts,faces,['8dd4c9','d7c395','ecd59e','91aa63' if woods else 'b4a181'],indices)
        if woods:
            for i,(x,y,h) in enumerate([(-.50,.06,.77),(-.14,.28,1.05),(.35,.20,.85),(.15,-.29,.49)]):
                log((x,y,.20),(x+.03,y,.20+h*.75),.069,.035,'936947',9)
                for j,(ox,oy,oz) in enumerate([(-.10,.015,-.06),(.10,.035,-.08),(.025,0,.07)]):
                    lump((x+ox,y+oy,.20+h*.82+oz),(.20,.20,.20+h*.06),
                         ['427f64','65a06d','86b870'][(i+j)%3],True,2)
            for j in range(3):
                log((-.36,-.43+j*.069,.24),(-.02,-.38+j*.069,.24),.042,.040,'b18a5a',10)
        else:
            for j,(x,y,z) in enumerate([(-.45,.08,.28),(-.16,.29,.37),(.20,.26,.32),(.43,.01,.24),(-.17,-.10,.17)]):
                lump((x,y,.19+z*.53),(z*1.25,z,z),['7d8f94','9ca9ab','aeb7ad'][j%3],False,1)
            for j in range(7):
                x,y=rng.uniform(-.50,.14),rng.uniform(-.44,-.26)
                lump((x,y,.224),(.06,.046,.046),'aab0a1',False,1)
        for side in [-1,1]:
            log((side*.15+.31,-.53,.08),(side*.15+.31,-.53,.23),.030,.030,'997654')
            log((side*.15+.31,-.88,.005),(side*.15+.31,-.88,.22),.030,.030,'997654')
        for j in range(6):
            y=-.52-j*.071
            log((.12,y,.21),(.51,y,.21),.043,.043,'b9905f' if j%2 else 'c49f70',8)
        render(site,240,240,3,.70)
