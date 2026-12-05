"""Bake waterfront tiles and civilian vessels with the island's map camera."""
from pathlib import Path
here = Path(__file__).resolve().parent
exec(compile((here / 'render.py').read_text().split('def coast')[0], 'render.py', 'exec'))


def box(x, y, z, w, d, h, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,z))
    part = bpy.context.object
    part.dimensions = (w,d,h)
    part.data.materials.append(material(color))


def bake(name):
    render(name, 240, 240, 3, .70)


# Close-set cobbles and sandy shoulders form a continuous surface across tile edges.
box(0,0,.014,.86,.86,.028,'b89a6c')
for row in range(5):
    for col in range(4):
        x = -.31 + col*.207
        y = -.33 + row*.164
        box(x,y,.034,.196,.151,.028,rng.choice(['d2b48a','dfc69b','ceb68f','e6cdaa']))
bake('road')

for pier in (False, True):
    for x in (-.34,.34):
        for y in (-.34,.34):
            log((x,y,-.13),(x,y,.23),.057,.048,'815639',8)
            log((x,y,.22),(x,y,.25),.059,.059,'e7bb73',8)
    for n in range(8):
        box(-.37+n*.105,0,.095,.098,.85,.09,'af754c' if n%3 else 'd19a62')
    if pier:
        for x in (-.28,.19):
            log((x,.32,.14),(x,.32,.45),.048,.044,'536471')
            log((x,.32,.44),(x,.32,.48),.075,.075,'f6c46b')
        for y in (-.24,.06):
            box(-.23,y,.25,.22,.23,.22,'c79050')
            box(-.23,y,.37,.035,.23,.025,'805838')
    bake('pier' if pier else 'bridge')

for liner in (False, True):
    deck = 'f8e6b9' if liner else '9b7256'
    sides = 'f1eee0' if liner else '277a85'
    outline = [(-.85,-.27),(.51,-.30),(.91,0),(.51,.30),(-.85,.27)]
    rings = [[(x*s,y*s,z) for x,y in outline] for s,z in ((.80,.02),(1,.13),(1,.33))]
    for tier in (0,1):
        for j in range(5):
            k=(j+1)%5
            mesh('Hull',[rings[tier][j],rings[tier][k],rings[tier+1][k],rings[tier+1][j]],[(0,1,2,3)],
                 ['bd5544' if tier==0 else sides])
    mesh('Deck',rings[-1],[(0,1,2,3,4)],[deck])
    if liner:
        for i,(w,d) in enumerate(((1.19,.49),(.96,.39),(.68,.29))):
            z=.40+.12*i
            box(-.05,0,z,w,d,.12,'fff5df')
            for sign in (-1,1):
                for j in range(round(w/.115)):
                    box(-.05-w/2+.065+j*.115,sign*d/2,z,.079,.012,.048,'38859c')
            box(-.05,0,z+.064,w+.055,d+.045,.032,'e0b783')
        for x in (-.28,.02):
            log((x,0,.69),(x-.035,0,.86),.071,.068,'df744c')
            log((x-.035,0,.85),(x-.042,0,.89),.07,.07,'37495a')
    else:
        box(-.65,0,.49,.28,.5,.32,'f4e3c3')
        box(-.63,0,.62,.30,.52,.07,'426b7a')
        for j,color in enumerate(('da764c','e2b34a','42968b','a95548','537d9c','cc9949')):
            x=-.32+.29*(j//2); y=(-1)**j*.132
            box(x,y,.45,.27,.245,.22,color)
            for k in (-.07,0,.07):
                box(x+k,y,.564,.012,.24,.012,'d5c5a6')
    bake('cruise' if liner else 'cargo')
