"""Render the island's three original wooden boats from the map camera."""
def bake_boats(render, mesh, log):
    for tier, trim in enumerate(('388d87', 'd67d44', 'aa4544')):
        # Timber strakes follow the raised bow and taper to a narrow keel.
        sections = [(-.96, .035, .45), (-.69, .31, .30), (-.27, .38, .27),
                    (.27, .38, .27), (.67, .30, .32), (.98, .025, .51)]
        profile = [(-1, 1), (-.85, .55), (-.47, .12), (.47, .12), (.85, .55), (1, 1)]
        points = [(x, width*y, .07+height*z) for x,width,height in sections for y,z in profile]
        bands = ['bd754a', '995c39', '784831', '995c39', 'bd754a']
        for j in range(len(sections)-1):
            for k,col in enumerate(bands):
                a=j*6+k
                mesh('Hull strake',[points[i] for i in (a,a+1,a+7,a+6)],[(0,1,2,3)],[col])
            for sign in (-1,1):
                x,w,h=sections[j]; xx,ww,hh=sections[j+1]
                log((x,sign*w,.07+h),(xx,sign*ww,.07+hh),.035,.034,trim,10)
        for x in (-.54,-.20,.18,.53):
            log((x,-.28,.31),(x,.28,.31),.042,.042,'e4b879',8)
        log((-.55,-.36,.40),(.35,.30,.37),.021,.019,'e2c594',8)
        if tier:
            masts=[(-.19,1.18)] if tier==1 else [(-.33,1.32),(.37,1.02)]
            for x,h in masts:
                log((x,0,.18),(x,0,h),.032,.021,'95683d',12)
                log((x,-.38,h-.12),(x,.38,h-.12),.019,.019,'c49a64',8)
                for n in range(3):
                    z=h-.13-n*.16
                    for a,b in [(-.36,0),(0,.36)]:
                        def vertex(y,zz):
                            return (x+.10*(1-abs(y)/.36)+.05*(h-zz),y,zz)
                        mesh('Striped sail',[vertex(a,z),vertex(b,z),vertex(b,z-.16),vertex(a,z-.16)],
                             [(0,1,2,3)],[trim if n==1 else 'f6dfb3'])
                mesh('Pennant',[(x,0,h),(x-.21,.035,h-.05),(x,0,h-.10)],[(0,1,2)],['e8ad46'])
        render('ship'+str(tier),240,240,3,.70)


def bake_transports(render, mesh, log, lump):
    """An island-built lift barge and a winged orbital tender, both with a crew deck."""
    for name, orbital in [('liftBarge', False), ('starTender', True)]:
        main = 'c4dfe2' if orbital else '59988b'
        accent = 'de8e59' if orbital else 'f0bc54'
        def pod(x, y, z, size, color):
            part = lump((x,y,z),size,color,True,2)
            part.rotation_euler.z = 0
        pod(0,0,.30,(.40,.84,.20),main)
        pod(0,.56,.46,(.28,.32,.13),'36768b')
        pod(0,.56,.55,(.14,.21,.05),'8fcbcf')
        for sign in [-1,1]:
            log((sign*.32,-.52,.46),(sign*.32,.34,.46),.025,.025,accent)
            for end in [-1,1]:
                log((sign*.15,end*.32,.31),(sign*.65,end*.41,.28),.07,.06,'546878')
                x, y = sign*.62, end*.43
                if orbital:
                    pod(x,y,.28,(.15,.32,.13),accent)
                    log((x,y-.21,.29),(x,y-.32,.29),.083,.071,'508895')
                else:
                    log((x,y,.26),(x,y,.36),.19,.21,main,20)
                    log((x,y,.36),(x,y,.375),.16,.16,'354c61',20)
                    log((x-.14,y,.383),(x+.14,y,.383),.023,.023,accent)
                    log((x,y-.13,.385),(x,y+.13,.385),.023,.023,accent)
            if orbital:
                mesh('Wing',[(sign*.25,.48,.32),(sign*.79,-.36,.27),(sign*.4,-.60,.31)],
                     [(0,1,2)],['748eab'])
        render(name,240,240,3,.70)
