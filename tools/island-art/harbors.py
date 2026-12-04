"""Lay out raid settlements on the actual grass and beach of each baked shore."""
import math
import random
from PIL import Image

def make_harbors(folder):
    result=[]
    for slot,pier_x in enumerate((148,226,112,194,263,168,241,120,202,256)):
        rng=random.Random(1037+slot*607)
        coast=('terrain','tidalMeadow','coralBluff')[slot%3]
        im=Image.open(folder/(coast+'.png')).convert('RGBA').resize((660,513))
        def pixel(x,y): return im.getpixel((x+130,y+90))
        def grass(x,y):
            r,g,b,a=pixel(x,y)
            return a>210 and g>r*1.025 and g>b*1.16 and r>65
        def sand(x,y):
            r,g,b,a=pixel(x,y)
            return a>210 and r>g and g>b*1.12 and r>175
        beach=max(y for y in range(185,385) if sand(pier_x,y))
        hx=rng.randint(137,245);hy=rng.randint(99,141)
        court=(hx,hy+47);bend=(round((hx+pier_x)/2)+rng.randint(-24,24),round((court[1]+beach)/2))
        road=[(pier_x,beach+2),(pier_x,beach-14),bend,court]
        def segment(p,a,b):
            u,v=b[0]-a[0],b[1]-a[1]
            t=max(0,min(1,((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v)))
            return math.hypot(p[0]-a[0]-t*u,p[1]-a[1]-t*v)
        def clear(x,y):
            return not (abs(x-hx)<70 and hy-25<y<hy+93) and min(segment((x,y),a,b) for a,b in zip(road,road[1:]))>22
        sites=[]
        for _ in range(6000):
            x,y=rng.randint(22,378),rng.randint(60,305)
            if grass(x,y) and grass(x,y+5) and clear(x,y) and all(math.hypot((x-a)*.90,y-b)>52 for a,b in sites):
                sites.append((x,y))
                if len(sites)==8:break
        assert len(sites)==8
        props=[]
        for _ in range(10000):
            x,y=rng.randint(-72,460),rng.randint(-18,330)
            if not grass(x,y) or not clear(x,y):continue
            if min(math.hypot(x-a,(y-b)*1.3) for a,b in sites)<33:continue
            if any(math.hypot(x-p[1],y-p[2])<18 for p in props):continue
            if abs(x-hx)<77 and hy<y<hy+146:continue
            key=rng.choice((('palm','bush','palm','pebbles'),('tree','flowerTree','bush','rock'),('rock','palm','tree','ore'))[slot%3])
            width=rng.randint(46,77) if key in ('palm','tree','flowerTree') else rng.randint(20,39)
            props.append((key,x,y,width))
            if len(props)==27:break
        result.append(dict(coast=coast,home=[hx,hy],road=road,sites=sites,props=props))
    return result
