"""Lin, an original coastal carpenter. Positions are in character-local space."""
import math
from mathutils import Vector

ACTIONS=('idle','walk','away','chop','mine','craft','build','sow','harvest','gather')
FRAMES=12


def bake_castaway(render,lump,log,mesh):
    pose('idle',2,lump,log,mesh)
    render('lin-portrait',448,448,1.15,1.65,9)
    for action in ACTIONS:
        for frame in range(FRAMES):
            pose(action,frame,lump,log,mesh)
            render(f'lin-{action}-{frame}',168,168,2.85,1.02)


def pose(action,frame,lump,log,mesh):
    phase=frame*math.tau/FRAMES
    wave=math.sin(phase)
    # Slow anticipation, quick strike, cushioned recovery.
    swing=(1-math.cos(phase+.62*math.sin(phase-.65)))/2
    walking=action in ('walk','away')
    working=action in ('chop','mine','craft','build')
    bending=action in ('sow','harvest','gather')
    bend=(.33 if action=='gather' else .48)*swing if bending else .11*swing if working else 0
    bob=.036*(1-math.cos(2*phase)) if walking else .014*wave
    weight=.047*wave if walking else .027*math.sin(phase+.3)
    base=bob-bend
    yaw=math.radians(164 if action=='away' else 18 if action=='gather' else -22)+.09*wave
    front=Vector((math.cos(yaw),math.sin(yaw),0))
    side=Vector((-front.y,front.x,0))
    skin='c38460'; hair='382634'; copper='78444a'; dark='33262f'

    def point(x,y,z):
        # Separate chest lean and head swivel from the hips and planted feet.
        upper=max(0,min(1,(z-(.81+base))/.43))
        y+=upper*(bend*.33+.025*math.sin(phase-.36))
        z-=upper*bend*.30
        head=max(0,min(1,(z-(1.33+base))/.16))
        turn=head*(.12*math.sin(phase-.48) if action=='idle' else .06*wave)
        x,y=x*math.cos(turn)-y*math.sin(turn),x*math.sin(turn)+y*math.cos(turn)
        return side*x+front*y+Vector((0,0,z))
    def ball(x,y,z,w,d,h,col,angle=0):
        obj=lump(point(x,y,z),(d,w,h),col,True,3 if max(w,d,h)>.12 else 2)
        obj.rotation_euler=(angle,0,yaw)
        return obj
    def tube(a,b,r,s,col):
        log(point(*a),point(*b),r,s,col,16)
    def surface(name,rings,col):
        # Cross sections allow a continuous cheek, waist, sleeve or boot silhouette.
        vs=[];fs=[];n=24
        for j,(x,y,z,w,d) in enumerate(rings):
            for k in range(n):
                a=k*math.tau/n
                vs.append(point(x+w*math.cos(a),y+d*math.sin(a),z))
                if j:
                    h=(k+1)%n
                    fs.append(((j-1)*n+k,j*n+k,j*n+h,(j-1)*n+h))
        fs.extend([tuple(range(n)),tuple(reversed(range(len(vs)-n,len(vs))))])
        obj=mesh(name,vs,fs,[col])
        for f in obj.data.polygons:f.use_smooth=True
        sub=obj.modifiers.new('Soft silhouette','SUBSURF');sub.levels=1;sub.render_levels=1
    def ribbon(name,path,shade):
        vs=[];fs=[];n=10
        for j,(x,y,z,rx,ry) in enumerate(path):
            for k in range(n):
                a=k*math.tau/n
                vs.append(point(x+rx*math.cos(a),y+ry*math.sin(a),z))
                if j:
                    h=(k+1)%n
                    fs.append(((j-1)*n+k,j*n+k,j*n+h,(j-1)*n+h))
        obj=mesh(name,vs,fs,[shade])
        for f in obj.data.polygons:f.use_smooth=True
        sub=obj.modifiers.new('Flow','SUBSURF');sub.levels=1;sub.render_levels=1
    def curve(points,col):
        for (a,r),(b,s) in zip(points,points[1:]):
            tube(a,b,r,s,col)
            ball(*b,s,s,s,col)

    # Long legs and short sea boots; the planted leg takes the weight.
    for sign in (-1,1):
        stride=sign*.255*wave if walking else sign*.055
        lift=max(0,sign*math.cos(phase))*.145 if walking else 0
        x=sign*.114
        surface('Rolled trouser leg',[(x,stride,.15+lift,.058,.064),(x,stride,.25+lift,.075,.077),
          (x+weight*.6,stride*.53+.08+bend*.60,.48+lift*.5,.077,.092),
          (x+weight,0,.78+base,.126,.127),(x+weight,0,.91+base,.119,.124)],'295967')
        ball(x,.045+stride,.101+lift,.075,.140,.079,'774937')
        surface('Sea boot',[(x,stride,.075+lift,.073,.098),(x,stride,.21+lift,.083,.085),(x,stride,.245+lift,.092,.088)],'9c6445')
    x=weight;y=bend*.61
    surface('Linen wrap blouse',[(x,0,.76+base,.196,.141),(x,0,.86+base,.207,.148),
       (x,y*.4,.99+base,.147,.119),(x,y,1.13+base,.185,.139),(x,y,1.23+base,.222,.149),
       (x,y,1.31+base,.203,.116),(x,y,1.345+base,.092,.081)],'158a91')
    surface('Woven sash',[(x,.005,.945+base,.157,.126),(x,.005,.977+base,.162,.128),
          (x,y*.4,1.008+base,.151,.119)],'e5ab59')
    ribbon('Hip kerchief',[(x-.11,.077,.97+base,.08,.041),(x-.166,.068,.88+base,.085,.034),
            (x-.20+.022*wave,.085,.73+base,.048,.03),(x-.19+.033*wave,.11,.68+base,.003,.004)],'de794c')
    for sign in (-1,1):
        ribbon('Folded collar',[(x+sign*.082,y+.045,1.344+base,.033,.028),
            (x+sign*.07,y+.102,1.313+base,.049,.025),
            (x+sign*.046,y+.13,1.258+base,.029,.020),
            (x+sign*.027,y+.136,1.233+base,.003,.005)],'ead1a4')
    for dz in (1.16,1.10):ball(x+.008,y+.146,dz+base,.011,.007,.011,'e4ac62')
    tube((x,y,1.27+base),(x,y+.015,1.49+base),.08,.075,skin)
    hx=x+.018*wave;hy=y+.04+bend*.65;hz=1.60+base
    # A tapered chin, broad cheekbones and a swept auburn bob frame the eyes.
    surface('Face',[(hx,hy+.035,hz-.193,.055,.076),(hx,hy+.016,hz-.167,.117,.136),
      (hx,hy,hz-.097,.185,.175),(hx,hy,hz,.232,.213),(hx,hy-.005,hz+.113,.236,.223),
      (hx,hy-.025,hz+.237,.194,.19),(hx,hy-.027,hz+.292,.093,.09)],skin)
    ball(hx,hy-.069,hz+.14,.243,.212,.210,hair)
    for sign in (-1,1):
        ball(hx+sign*.219,hy-.005,hz-.012,.042,.039,.060,skin)
        ball(hx+sign*.22,hy+.018,hz-.055,.018,.02,.027,'ebc270')
    blink=.19 if action=='idle' and frame==10 else 1
    for sign in (-1,1):
        ex=hx+sign*.094;ey=hy+.174;ez=hz+.032
        ball(ex,ey,ez,.071,.028,.052*blink,dark,sign*.10)
        ball(ex,ey+.005,ez-.005,.067,.032,.048*blink,'fff0db',sign*.10)
        ball(ex+.006,ey+.030,ez-.003,.037,.012,.041*blink,'548077')
        ball(ex+.006,ey+.038,ez,.022,.009,.029*blink,'302936')
        if blink>.2:ball(ex-.005,ey+.045,ez+.014,.009,.005,.010,'fff9e9')
        curve([((ex-sign*.062,ey+.012,ez+.064),.010),((ex,ey+.018,ez+.085+.008*wave),.012),
               ((ex+sign*.063,ey-.010,ez+.065),.005)],hair)
    ball(hx,hy+.192,hz-.008,.027,.031,.058,skin)
    ball(hx,hy+.202,hz-.044,.039,.037,.030,'ce8969')
    ball(hx+.004,hy+.166,hz-.122,.045,.013,.014,'ba6d62')
    curve([((hx-.064,hy+.155,hz-.104),.005),((hx-.023,hy+.176,hz-.119),.009),
           ((hx+.018,hy+.177,hz-.118),.010),((hx+.070,hy+.152,hz-.095),.004)],'90534e')
    for sign in (-1,1):
        for j in range(3):
            ball(hx+sign*(.11+j*.017),hy+.17-j*.013,hz-.054+.006*(j%2),.004,.004,.004,'956044')
    lag=.046*math.sin(phase-.65)
    for sign in (-1,1):
        ribbon('Wave at temple',[(hx+sign*.08,hy-.018,hz+.294,.13,.14),
            (hx+sign*.191,hy+.007,hz+.202,.095,.126),
            (hx+sign*.218,hy+.01,hz+.055,.067,.092),
            (hx+sign*(.20+lag*.6),hy+.055,hz-.104,.052,.056),
            (hx+sign*.176+lag,hy+.079,hz-.16,.004,.005)],hair)
    ribbon('Swept forelock',[(hx+.092,hy+.02,hz+.28,.073,.074),
       (hx+.062,hy+.118,hz+.256,.115,.080),(hx-.053,hy+.169,hz+.19,.109,.06),
       (hx-.147,hy+.15,hz+.135,.065,.05),(hx-.192,hy+.12,hz+.065,.005,.005)],'52313a')
    ribbon('Loose ponytail',[(hx-.1,hy-.18,hz+.14,.090,.087),
      (hx-.17,hy-.22,hz+.04,.132,.111),(hx-.16+lag,hy-.25,hz-.12,.106,.087),
      (hx-.22+lag,hy-.17,hz-.26,.066,.054),(hx-.18+lag,hy-.13,hz-.30,.004,.005)],hair)
    ball(hx-.165,hy-.164,hz+.164,.10,.065,.052,'ee8b51',-.35)
    # Small star-shaped hair pin, readable even on the distant island.
    for k in range(5):
        a=k*math.tau/5
        ball(hx-.184+.032*math.cos(a),hy+.103,hz+.135+.032*math.sin(a),.026,.018,.025,'f6b65c')
    ball(hx-.184,hy+.12,hz+.135,.02,.012,.019,'e57641')

    for sign in (-1,1):
        shoulder=(x+sign*.197,y,1.246+base)
        if working:
            amp=.77 if action in ('chop','mine') else .46
            ang=1.55+amp*(1-2*swing) if sign<0 else .72+.27*swing
            fore=ang+(.46 if sign<0 else .61)
        elif bending:
            ang=.88-.65*swing;fore=ang+.73-.61*swing
        else:
            ang=.14-sign*(.58*wave if walking else .08*wave)
            fore=ang+.37
        elbow=(shoulder[0]+sign*.042,shoulder[1]+.231*math.sin(ang),shoulder[2]-.231*math.cos(ang))
        hand=(elbow[0]-sign*.027,elbow[1]+.218*math.sin(fore),elbow[2]-.218*math.cos(fore))
        tube(shoulder,elbow,.063,.054,skin);ball(*elbow,.055,.055,.055,skin)
        cuff=tuple(a+(b-a)*.48 for a,b in zip(shoulder,elbow))
        tube(shoulder,cuff,.088,.077,'26949b');ball(*shoulder,.087,.084,.084,'26949b')
        tube(cuff,tuple(a+(b-a)*.55 for a,b in zip(shoulder,elbow)),.079,.076,'a3d4bf')
        tube(elbow,hand,.053,.032,skin)
        ball(*hand,.044,.047,.063,skin)
        if working and sign<0:
            xx,yy,zz=hand
            a=(2.22-2.62*swing) if action in ('chop','mine') else 1.85-1.98*swing
            length=.44 if action in ('chop','mine') else .28
            dy=length*math.cos(a);dz=length*math.sin(a)
            end=(xx,yy+dy,zz+dz)
            tube((xx,yy-dy*.2,zz-dz*.2),end,.027,.023,'a87b4d')
            if action=='mine':
                tube((xx,yy+dy-.1,zz+dz+.04),end,.019,.055,'92a8a5')
                tube(end,(xx,yy+dy+.15,zz+dz-.08),.055,.009,'778e94')
            elif action=='chop':
                ball(*end,.05,.107,.071,'859d9d',.4)
            else:
                tube((xx,yy+dy-.065,zz+dz+.04),(xx,yy+dy+.09,zz+dz-.035),.060,.056,'7f938c')
        if sign<0 and action=='gather' and swing<.68:
            xx,yy,zz=hand
            tube((xx,yy-.13,zz-.05),(xx+.09,yy+.21,zz+.04),.033,.019,'ac8059')
