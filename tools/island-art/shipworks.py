"""Render the five shipworks and wharf silhouettes using the island map camera."""
from pathlib import Path
here = Path(__file__).resolve().parent
exec(compile((here/'waterfront.py').read_text().split('# Close-set')[0], 'waterfront.py', 'exec'))

timber, oak, steel, ink = 'ad7249', 'dfaf74', '527384', '284654'
cream, teal, amber, glass = 'f3ddad', '348b92', 'f4bc45', '85ccd2'


def block(pos, size, color):
    box(*pos, *size, color)


def beam(a, b, r, color):
    log(a, b, r, r, color, 8)


def platform(w, d, wood):
    z = .13
    block((0,0,.055),(w,d,.14),timber if wood else steel)
    block((0,0,z),(w,d,.037),'c69260' if wood else 'b3c5be')
    for x in (-w*.42,w*.42):
        for y in (-d*.4,d*.4):
            beam((x,y,-.13),(x,y,.14),.053,timber if wood else ink)
    if wood:
        for i in range(1,10):
            block(((i/10-.5)*w,0,z+.02),(.012,d,.009),'9a734f')
    else:
        for i in range(8):
            block(((i/8-.43)*w,-d*.49,.15),(w/17,.031,.015),amber)
    for x in (-w*.35,w*.35):
        beam((x,-d*.48,.13),(x,-d*.48,.23),.046,ink)


def shed(x,y,w,d,h,metal=False,roof='b96341'):
    bottom=.15
    block((x,y,bottom+h/2),(w,d,h),'c39d75' if not metal else 'c0d1ca')
    # Large dark slip door, roller shutter slats and glazing on the long facade.
    block((x+w/2+.004,y,bottom+h*.38),(.013,d*.69,h*.74),ink)
    for row in range(3):
        block((x+w/2+.016,y,bottom+h*(.57+.055*row)),(.018,d*.72,.012),steel)
    for xoff in (-.32,0,.32):
        block((x+w*xoff,y-d/2-.005,bottom+h*.56),(w*.23,.024,h*.27),glass)
        block((x+w*xoff,y-d/2-.02,bottom+h*.56),(.02,.02,h*.28),cream)
    edge=bottom+h
    for side in (-1,1):
        yy=y+side*(d/2+.044)
        mesh('Roof panel',[(x-w*.55,yy,edge),(x+w*.55,yy,edge),
                            (x+w*.55,y,edge+.14),(x-w*.55,y,edge+.14)],[(0,1,2,3)],[roof])
    for xx in (x-w*.5,x+w*.5):
        mesh('Gable',[(xx,y-d/2,edge),(xx,y+d/2,edge),(xx,y,edge+.14)],[(0,1,2)],[cream])


def crane(x,y,length,height,portal=False):
    z=.16; top=z+height; near=y-.45 if portal else y
    if portal:
        for yy in (near,y+.14):
            for xx in (x-.06,x+.06):
                beam((xx,yy,z),(xx,yy,top),.033,amber)
            beam((x-.06,yy,z+.12),(x+.06,yy,top-.06),.019,steel)
        block((x,(near+y+.14)/2,top),(.16,.68,.095),amber)
    else:
        block((x,y,z+.08),(.21,.20,.16),ink)
        beam((x,y,z+.14),(x,y,top),.046,amber)
    block((x+length*.37,near,top+.07),(length*1.26,.10,.085),amber)
    beam((x-.12,near,top+.07),(x,near,top+.27),.025,steel)
    beam((x,near,top+.27),(x+length,near,top+.07),.022,amber)
    block((x-.13,near,top+.02),(.16,.14,.14),ink)
    beam((x+length*.86,near,top+.05),(x+length*.86,near,top-.22),.012,ink)
    block((x+length*.86,near,top-.24),(.07,.045,.055),amber)


def hull(x,y,length,width,z,color,unfinished=False):
    rings=[]
    for a,b,c in ((.74,.49,0),(.99,.93,.10),(1,1,.21)):
        outline=[(-.48,-.8),(-.15,-1),(.28,-.85),(.51,0),(.28,.85),(-.15,1),(-.48,.8)]
        rings.append([(x+u*length*a,y+v*width*.5*b,z+c) for u,v in outline])
    for j in range(2):
        for i in range(7):
            k=(i+1)%7
            mesh('Hull plating',[rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]],[(0,1,2,3)],[color if j else 'a65440'])
    mesh('Hold',rings[-1], [tuple(range(7))],['5d5040' if unfinished else oak])
    if unfinished:
        for q in (-.32,-.13,.06,.23):
            xx=x+q*length
            beam((xx,y-width*.43,z+.25),(xx,y+width*.43,z+.25),.017,oak)


def boxes(x,y,stack):
    colors=['cb6848','3b8491','e2a337','5e91a8']
    for j in range(stack):
        xx=x+(j%2)*.22; zz=.22+j//2*.15
        block((xx,y,zz),(.21,.20,.145),colors[j%4])
        for k in (-.06,.015,.075):
            block((xx+k,y-.103,zz),(.009,.012,.128),cream)


def exhaust(x,y,h):
    beam((x,y,.15),(x,y,h),.064,'687e87')
    for z in (h-.15,h-.025):
        beam((x,y,z),(x,y,z+.031),.069,'db8b62')


def assembly_hall(x,y,w,d,h,sawtooth):
    block((x,y,.15+h/2),(w,d,h),'9db6c1' if sawtooth else 'd6cbb4')
    # A glazed sawtooth roof for the heavy works, a curved steel vault for liner assembly.
    strips=9 if sawtooth else 12
    for j in range(strips):
        def point(n):
            t=n/strips
            return y+(t-.5)*d, .15+h+(.16*(n%3)/2 if sawtooth else .27*math.sin(math.pi*t))
        y0,z0=point(j);y1,z1=point(j+1)
        mesh('Roof bay',[(x-w/2,y0,z0),(x+w/2,y0,z0),(x+w/2,y1,z1),(x-w/2,y1,z1)],
             [(0,1,2,3)],[('97d9df' if j%3==2 else '3d637a') if sawtooth else ('5c8e9b' if j%3 else '99b7ba')])
        for end in (-w/2,w/2):
            mesh('End panels',[(x+end,y0,.15+h),(x+end,y1,.15+h),(x+end,y1,z1),(x+end,y0,z0)],[(0,1,2,3)],[cream])
    block((x+w/2+.01,y,.15+h*.43),(.025,d*.72,h*.86),ink)
    for j in range(6):
        block((x+(j/6-.41)*w,y-d/2-.015,.15+h*.7),(w*.135,.024,h*.28),glass)


for step in range(5):
    w=1.00+.20*step; d=.91+.11*step
    platform(w,d,step<2)
    # The open slip and ribbed hull remain legible in front of the fabrication halls.
    hull(.02,-d*.28,w*.79,d*.32,.21,'aa734a' if step<2 else '40677c',True)
    hall_w=w*(.72 if step<2 else .63)
    if step<3:
        shed(-w*.13,d*.18,hall_w,d*.47,.31+step*.044,step>=2,
             ['a15741','a25b42','447f8c'][step])
    else:
        assembly_hall(-w*.12,d*.18,hall_w*1.12,d*.55,.48 if step==3 else .64,step==4)
    if step==0:
        for x in (-.30,.28):
            beam((x,-.41,.16),(x,-.41,.62),.027,timber)
        beam((-.35,-.41,.62),(.32,-.41,.62),.034,oak)
        beam((.16,-.41,.62),(.16,-.41,.43),.012,ink)
    elif step==1:
        exhaust(-.43,.29,.93)
        crane(.12,.08,.37,.65)
    else:
        shed(w*.28,d*.24,w*.28,d*.34,.34,True,'5c8590')
        for j in range(step-1):
            block((-.39+j*.18,d*.16,.84+step*.006),(.12,.21,.06),glass)
        exhaust(-w*.39,d*.29,.97+step*.06)
        if step==4:
            for xx in (-.57,.55):
                for yy in (-.46,-.11):
                    beam((xx,yy,.16),(xx,yy,1.19),.041,'bc5a40')
                beam((xx,-.46,1.17),(xx,-.11,1.17),.047,cream)
            block((0,-.30,1.20),(1.50,.21,.11),'e28650')
            for xx in (-.5,-.20,.12,.43):
                block((xx,-.412,1.20),(.12,.012,.07),cream)
            block((.16,-.30,1.11),(.23,.18,.11),'36596b')
            beam((.16,-.30,1.05),(.16,-.30,.56),.012,ink)
        else:
            crane(-.12,-.08,w*.39,.70+step*.068,True)
        if step>=3:
            exhaust(-w*.31,d*.33,1.02)
            boxes(w*.18,-d*.12,2)
        if step==4:
            crane(-w*.36,-.06,.39,.77)
            block((w*.37,d*.27,.73),(.28,.30,.29),glass)
            block((w*.37,d*.27,.90),(.32,.33,.05),cream)
    render('dock' if step==0 else 'shipworks'+str(step),320,320,3,.70)

for step in range(5):
    w=.88+.17*step; d=.83+.11*step
    platform(w,d,step<2)
    if step==0:
        boxes(-.23,.22,1)
        beam((.25,.23,.15),(.25,.23,.55),.028,timber)
        mesh('Harbor pennant',[(.25,.23,.55),(.04,.23,.49),(.25,.23,.42)],[(0,1,2)],['e98149'])
    elif step==1:
        shed(-.19,.16,.45,.35,.31,roof='648877')
        boxes(.13,.18,2)
        beam((-.35,-.31,.16),(-.35,-.31,.62),.027,timber)
        lump((-.35,-.31,.65),(.065,.065,.078),'f3d279')
    elif step==2:
        shed(-.12,.16,.71,.43,.34,True,'5e98a2')
        for j in range(3):
            xx=-.36+j*.22
            block((xx,-.18,.21),(.20,.18,.09),teal)
            for k in (-.04,.045):lump((xx+k,-.18,.27),(.07,.032,.026),'a6d2c9')
        beam((.34,.23,.15),(.34,.23,.78),.03,ink)
        beam((.34,.23,.78),(.11,.23,.78),.025,cream)
    elif step==3:
        for j in range(3):
            xx=-.46+j*.34
            block((xx,.13,.38),(.31,.45,.45),glass)
            block((xx,.13,.65-j*.028),(.39,.55,.085),'faf2d9')
        for xx in (-.48,-.16,.20,.46):
            beam((xx,-.24,.15),(xx,-.24,.46),.024,steel)
        block((0,-.24,.47),(1.15,.08,.05),cream)
    else:
        boxes(-.54,.23,4);boxes(-.03,.28,3);boxes(.25,-.25,2)
        crane(-.28,-.10,.88,.89,True)
        shed(.47,.17,.32,.32,.48,True,'527e94')
    render('pier' if step==0 else 'port'+str(step),320,320,3,.70)

# Stern trawler with an enclosed wheelhouse, working derrick, net drum and floats.
hull(0,0,1.7,.60,.025,teal)
block((.24,0,.38),(.49,.46,.32),'f3e6c5')
block((.24,0,.47),(.50,.47,.105),'3b7183')
block((.24,0,.55),(.55,.52,.055),'e6a64d')
beam((.22,.04,.57),(.22,.04,.90),.019,ink)
for sign in (-1,1):
    beam((-.56,sign*.23,.24),(-.36,sign*.20,.80),.032,amber)
beam((-.36,-.20,.80),(-.36,.20,.80),.035,amber)
beam((-.36,-.19,.79),(-.78,-.22,.35),.012,ink)
beam((-.52,-.14,.38),(-.52,.14,.38),.104,'849480')
for j in range(4):lump((-.58+.15*j,-.29,.27),(.050,.034,.050),'ed9949')
render('trawler',320,320,3,.70)
