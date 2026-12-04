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
