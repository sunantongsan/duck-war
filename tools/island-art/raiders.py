"""Two original island skirmishers. Render each articulated pose from the map camera."""
import math
from mathutils import Vector

def bake_raiders(render, lump, log, mesh):
    for role in ('skipper','raider'):
        captain = role == 'skipper'
        coat, scarf = ('286e69','f2b555') if captain else ('944552','62bccc')
        skin = 'bf8058' if captain else 'ad704e'
        for action in ('run','strike'):
            for frame in range(8):
                p=frame*math.tau/8
                stride=math.sin(p)
                hit=(1-math.cos(p+.4*math.sin(p)))/2
                bob=.055*abs(stride) if action=='run' else .05*hit
                lean=.07 if action=='run' else .12*hit
                def pos(x,y,z): return Vector((y,-x,z))
                def oval(x,y,z,w,d,h,col):
                    return lump(pos(x,y,z),(d,w,h),col,True,2)
                def rod(a,b,r,s,col):log(pos(*a),pos(*b),r,s,col,12)
                for sign in (-1,1):
                    step=sign*(.21*stride if action=='run' else .083)
                    lift=max(0,sign*math.cos(p))*.14 if action=='run' else 0
                    rod((sign*.16,0,.59+bob),(sign*.16,step,.18+lift),.115,.09,'374a59')
                    oval(sign*.16,step+.05,.15+lift,.106,.149,.105,'79533e')
                z=.85+bob
                oval(0,lean,z,.335,.286,.37,coat)
                oval(0,lean,z-.16,.32,.28,.085,'77563e')
                oval(0,lean+.275,z-.15,.066,.023,.05,'e9bc76')
                oval(0,lean,z+.28,.23,.20,.08,scarf)
                oval(0,lean+.025,z+.53,.265,.24,.276,skin)
                for sign in (-1,1):
                    oval(sign*.247,lean,z+.52,.053,.071,.080,skin)
                    oval(sign*.096,lean+.228,z+.58,.025,.018,.033,'342b32')
                    rod((sign*.063,lean+.232,z+.63),(sign*.147,lean+.202,z+.653),.015,.018,'483535')
                oval(0,lean+.25,z+.50,.054,.067,.046,'cb8b63')
                if captain:
                    oval(0,lean+.207,z+.435,.123,.055,.041,'e0c7a5')
                    oval(0,lean,z+.73,.38,.33,.05,'ba8650')
                    oval(0,lean,z+.79,.264,.243,.126,'e5b568')
                    oval(0,lean,z+.758,.269,.248,.033,coat)
                else:
                    oval(0,lean,z+.70,.27,.245,.094,scarf)
                    oval(-.236,lean-.06,z+.61,.066,.13,.044,scarf)
                    oval(-.025,lean+.195,z+.385,.14,.067,.075,'533c36')
                for sign in (-1,1):
                    shoulder=(sign*.27,lean,z+.18)
                    swing=sign*stride if action=='run' else (hit if sign==-1 else -.4*hit)
                    elbow=(sign*.37,lean+.04+.095*swing,z+.025+.08*swing)
                    hand=(sign*.33,lean+.18+.16*swing,z+.06+.22*swing)
                    rod(shoulder,elbow,.10,.083,coat);rod(elbow,hand,.078,.064,skin)
                    oval(*hand,.078,.067,.073,skin)
                    if sign==-1:
                        x,y,h=hand;angle=1.38+.35*stride if action=='run' else 2.25-2.45*hit
                        end=(x,y+.41*math.cos(angle),h+.41*math.sin(angle))
                        rod(hand,end,.029,.043,'a97b50')
                        oval(*end,.066,.076,.063,'d5b280')
                render(f'crew-{role}-{action}-{frame}',112,112,2.65,.90)
