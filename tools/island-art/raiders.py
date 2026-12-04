"""Two original island skirmishers. Render each articulated pose from the map camera."""
import math
from mathutils import Vector

def bake_raiders(render, lump, log, mesh):
    for role in ('skipper','raider'):
        captain = role == 'skipper'
        coat, scarf = ('286e69','f2b555') if captain else ('944552','62bccc')
        skin = 'bf8058' if captain else 'ad704e'
        for move in ('run','strike','guard','flinch','run-away','strike-away','guard-away','flinch-away'):
            action=move.split('-')[0]
            away=move.endswith('-away')
            for frame in range(8):
                p=frame*math.tau/8
                stride=math.sin(p)
                # Wind up through the first three frames, contact on frame four, then recover.
                hit=(0,-.18,-.36,-.20,1,.79,.38,.09)[frame]
                swing=math.sin(p)
                recoil=math.sin(p/2)**2 if action=='flinch' else 0
                bob=.055*abs(stride) if action=='run' else -.08*recoil-.018*(1+math.cos(p))
                lean=.09 if action=='run' else .13*hit if action=='strike' else -.10*recoil
                yaw=(math.pi/2 if away else 0)+(.38*hit if action=='strike' else .075*stride)
                def pos(x,y,z):
                    return Vector((y*math.cos(yaw)+x*math.sin(yaw),y*math.sin(yaw)-x*math.cos(yaw),z))
                def oval(x,y,z,w,d,h,col):
                    return lump(pos(x,y,z),(d,w,h),col,True,2)
                def rod(a,b,r,s,col):log(pos(*a),pos(*b),r,s,col,12)
                for sign in (-1,1):
                    step=sign*(.26*stride if action=='run' else .14)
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
                    swing=sign*stride if action=='run' else ((hit if sign==-1 else -.4*hit) if action=='strike' else (.50+.16*math.sin(p)+recoil*.65))
                    elbow=(sign*.37,lean+.04+.095*swing,z+.025+.08*swing)
                    hand=(sign*.33,lean+.18+.16*swing,z+.06+.22*swing)
                    rod(shoulder,elbow,.10,.083,coat);rod(elbow,hand,.078,.064,skin)
                    oval(*hand,.078,.067,.073,skin)
                    if sign==-1:
                        x,y,h=hand;angle=1.30+.35*stride if action=='run' else (1.65-1.92*hit if action=='strike' else 1.10+.12*stride)
                        end=(x,y+.41*math.cos(angle),h+.41*math.sin(angle))
                        if captain:
                            rod(hand,end,.029,.048,'ad8158')
                            oval(*end,.080,.105,.086,'d4b176')
                        else:
                            tip=(x,y+.60*math.cos(angle)+.05,h+.60*math.sin(angle)+.085)
                            base=(x,y+.095*math.cos(angle),h+.095*math.sin(angle))
                            mesh('Curved theatrical blade',[pos(*base),pos(x,end[1]-.055,end[2]+.048),
                                 pos(*tip),pos(x,end[1]+.034,end[2]-.025)],[(0,1,2),(0,2,3)],['c2ddda','f7e7b4'],[0,1])
                            rod((x-.072,base[1],base[2]),(x+.072,base[1],base[2]),.019,.019,'dfb369')
                render(f'crew-{role}-{move}-{frame}',112,112,2.65,.90)
