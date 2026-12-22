# Frontline: the edge of the settlement is drawn twice, with points and lights.
signal_fires = []
def lookout():
    k = Works(59)
    A = np.array([[s*1.65,t*1.65,0.] for s in (-1,1) for t in (-1,1)])
    k.box(A,(.75,.75,.86),"#676658",kind="stone")
    k.pole(A,A*.885+9.4*UP,.253,inkwood,.17,10)
    for j in (0.,3.68):
        for i in range(4):
            a,b = [(0,1),(1,3),(3,2),(2,0)][i]
            k.beam(A[a]+UP*(j+.48),A[b]+UP*(j+3.86),.21,.21,hinoki)
            k.beam(A[b]+UP*(j+.48),A[a]+UP*(j+3.86),.19,.19,hinoki)
        ring_beam(k,1.58,j+3.88,.24,.36,OLD,.4)
    ring_beam(k,2.23,7.9,.26,.34,RED,.15)
    k.box((0,0,8.1),(4.67,4.67,.21),hinoki,kind="planks")
    railing(k,2.23,8.18,1.27,1.,inkwood,cap=brass_lake)
    for x in (-.3,.3): k.pole((x,-2.93,-.3),(x,-2.41,8.8),.065,BAMB)
    z = np.arange(.34,8.72,.37)
    k.beam(xyz(-.36,-2.91+z*.058,z),xyz(.36,-2.91+z*.058,z),.074,.069,hinoki)
    # Fire basket hung in an iron tripod above the deck.
    a = np.arange(3)*2*pi/3+.7
    k.pole(xyz(cos(a)*1.13,sin(a)*1.13,8.21),xyz(cos(a)*.41,sin(a)*.41,10.08),.09,IRON,m=9)
    add(k,"firebasket",(0,0,9.96),0.,3.85)
    return k.done("Beacon")

def stronghold():
    k = Works(121)
    tower = lookout()
    for j,(x,y,yaw) in enumerate([(-66,161,-.4),(-35,164,.36),(-38,187,.15),(-73,184,-.15)]):
        p = xy(x,y,-.14)
        t = tower if not j else copy(tower,p,yaw)
        t.location,t.rotation_euler.z = p,yaw
        signal_fires.append(p+11.2*UP)
        glowball("Fire over the trees",p+11.6*UP,800,"#ff7b24",.94)
        flag(k,p+(-1.35,1.43,8.12),2.17,5.,2,j)
    # Stagger the houses back from the crenelated edge to leave a lane.
    for name,col,P in [
        ("Belfry",turrets,[(-56,181,.09,1.4,1)]),
        ("Garrison",houses,[(-59.6,166,-.12,.9,1),(-44,165,.06,.88,3),(-67,174,.86,.87,4),
                       (-40.24,175,.37,.76,5),(-48.5,188,-.14,.78,2)]),
        ("Grain store",minka,[(-63.4,188,.36,.68,1),(-46.1,181,-.13,.65,0)])]:
        x,y,a,s,j = np.array(P).T
        stand(name,xy(x,y,-.18),col,a,s,j.astype(int))
    # The line breaks only at the stair and the hanging bridge.
    outlines = [
        [(-48.65,157.6),(-41,158),(-34,161),(-31.5,170),(-31.5,182)],
        [(-31.7,186),(-39,191.5),(-54,192),(-69,190),(-75,183),(-74.5,168),
         (-68,159),(-61,156.8),(-53.35,157.6)]]
    runs = []
    for outline in outlines:
        p = along([(*q,0.) for q in outline],.75)
        p[:,2] = land.at(p[:,0],p[:,1])-.04
        palisade(k,p,3.36,.365,OLD)
        m = p[::9]
        k.pole(m-UP,m+4.84*UP,.131,inkwood,m=8)
        for a,b in zip(m,m[1:]): runs.append((a+4.79*UP,b+4.79*UP,.43))
        k.beam(p[:-1]+UP*2.46,p[1:]+UP*2.46,.34,.16,hinoki)
    string_of("Boundary fires",runs,lamps("Garrison",color="#ff5714",core="#ffdb66",power=16.),2.85,1.51)
    for s in (-1,1):
        a = xy(-51+2.3*s,157.62)
        k.pole(a-UP,a+5.35*UP,.3,inkwood,.28,11)
        k.pole(a-.41*UP,a+UP,.393,"#938c76",m=10,kind="stone")
        add(k,"lamp_plain",a+(0,-.39,4.17),0.,1.98)
        flag(k,a+(1.54*s,.46,0),1.62,7.45,2,3+s)
    k.box((-51,157.61,24.3),(6.32,.54,.57),RED)
    b = Build()
    b.pitch = .36
    b.roof((-51,157.6,24.93),5.4,1.7,1.34,.78,hipped=.56)
    b.done("Signal gate")
    for p in [(-57,171),(-50,164),(-51,175),(-44,172),(-41,184)]:
        plant_at(k,"lamppost",*p)
    for name,x,y in [("bales",-45,161),("bales",-58,162),("barrel",-42,162),
                     ("bales",-61,171),("coil",-37,185),("chest",-39,183)]:
        plant_at(k,name,x,y,.1,1.19)
    k.done("Palisade and gate")
stronghold()

# A clockwork cart follows the camber of the pass. Two brass eyes and a pair
# of oil lamps face the road. The drums feed a route drawn on a roll of paper.
def cart():
    k = Works(250)
    scarlet, enamel = "#a12c19", "#162d2b"
    C = np.array([(x,y,.513) for y in (-.8,.8) for x in (-.984,.984)])
    k.pole(C[:2],C[2:],.081,IRON,m=12)
    k.box((0,0,.793),(3.05,1.36,.22),OLD,kind="planks")
    k.box((-.09,0,1.09),(2.79,1.31,.452),scarlet,kind="lacquer")
    for s in (-1,1):
        for y in (-.61,.61):
            k.pole((1.24*s,y,.64),(1.24*s,y,2.33),.051,brass_lake,m=10,kind="metal")
        k.beam((-1.52,.66*s,1.32),(1.32,.66*s,1.32),.101,.098,enamel)
        k.box((-.61,.66*s,1.11),(.86,.032,.32),enamel,kind="lacquer")
        k.pole((-.9,s*.731,1.14),(.04,s*.731,1.14),.064,brass_lake,m=10,kind="metal")
        for x in (-1.21,.5,1.21):
            k.box((x,.682*s,1.13),(.09,.052,.43),brass_lake,kind="metal")
        k.beam((.31,.47*s,1.29),(.41,.47*s,1.93),.045,.072,brass_lake,kind="metal")
        p = np.array((1.55,.532*s,1.34))
        k.beam(p,p+(-.45,0,-.11),.15,.12,enamel)
        k.pole(p-.16*UP,p+.22*UP,.145,"#ffc252",m=16,glow=13.)
        for z in (-.21,.22): k.pole(p+UP*z,p+UP*(z+.066),.184,brass_lake,m=18,kind="metal")
        for b in range(5):
            q = p+axis2(pi*(b+.45)*.4)*.149
            k.pole(q-.19*UP,q+.23*UP,.009,IRON)
        k.pole((.85,.174*s,1.64),(1.34,.174*s,1.65),.12,brass_lake,.147,14,kind="metal")
        k.blob((1.349,.174*s,1.65),(.088,.24,.24),"#95dfd0",kind="glaze")
    k.box((.9,0,1.49),(.27,.513,.49),enamel,kind="lacquer")
    k.box((-.573,0,1.58),(.65,1.05,.519),OLD,kind="wood")
    k.box((-.58,0,1.85),(.696,1.096,.082),enamel,kind="lacquer")
    for x,z in [(.01,1.39),(.435,1.95)]:
        k.pole((x,-.54,z),(x,.54,z),.07,hinoki,m=10)
        k.pole((x,-.389,z),(x,.389,z),.098,cream,m=18,kind="paper")
    k.beam((.13,0,1.39),(.526,0,1.93),.76,.026,cream,kind="paper")
    # Ribbed rush hood, gold piping, a spare coiled line and boxes for charts.
    u,v = np.meshgrid(np.linspace(-1.66,1.51,22),np.linspace(-.91,.91,19))
    P = xyz(u,v,2.531-.28*v*v+.032*sin(u*41))
    k.sheet(P,enamel,kind="cloth")
    for i in (0,-1): k.path(P[i],.04,goldtrim,8,kind="metal")
    for p in P.transpose(1,0,2)[::3]: k.path(p-.035*UP,.026,BAMB)
    add(k,"coil",(-1.16,-.16,1.32),1.45,.66)
    cart = k.done("The cart with no driver")
    rim = Works(23)
    for r,t,c in [(.48,.042,IRON),(.428,.044,hinoki),(.152,.023,brass_lake)]:
        ring(rim,(0,0,0),r,t,c,40,yaw=pi/2,tilt=pi/2)
    A = np.linspace(0,2*pi,13)[:-1]
    rim.pole((0,0,0),xyz(.433*cos(A),0,.433*sin(A)),.022,hinoki,m=7)
    rim.pole((0,-.14,0),(0,.14,0),.127,brass_lake,m=18,kind="metal")
    wheel = rim.done("Cam wheel")
    wheels = [wheel]+[copy(wheel,p) for p in C[1:]]
    for ob,p in zip(wheels,C): ob.parent,ob.location = cart,p
    for s in (-1,1):
        p = (1.657,s*.536,1.36)
        glowball("Headlamp",p,58,"#ffb237",.18).parent = cart
        spot("Oil on the road",p,(4.5,p[1],-.34),236,"#ffb234",.29,59).parent = cart
    L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(passway,axis=0),axis=1))]
    def point(t): return np.array([np.interp(t,L,a) for a in passway.T])
    for f in range(0,481,4):
        s = L[np.argmin(np.hypot(passway[:,0]-8,passway[:,1]-177))]-(f-240)*.079
        a,b = point(s+1),point(s-1)
        cart.location = (a+b)*.5
        cart.rotation_euler = (0,math.asin((a-b)[2]*.5),yaw_to(b-a))
        for prop_ in ("location","rotation_euler"): cart.keyframe_insert(prop_,frame=f)
        for ob in wheels:
            ob.rotation_euler.y = -s/.51
            ob.keyframe_insert("rotation_euler",frame=f)
cart()

# Dry retaining stones and short stretches of guardrail at the hairpins.
def bends():
    k = Works(52)
    P = along(passway,.71)
    D = side(P)
    for sign_ in (-1,1):
        edge = P+D*2.34*sign_
        q = edge+k.r.normal(0,(.035,.035,.033),edge.shape)
        k.beam(q[:-1]-.04*UP,q[1:]-.04*UP,.234,.147,"#a19571",kind="stone")
        outside = P+D*3.7*sign_
        drop = P[:,2]-land.at(outside[:,0],outside[:,1])
        for a,b in zip(*np.flatnonzero(np.diff(np.r_[False,drop>1.2,False])).reshape(-1,2).T):
            if b-a<4: continue
            co = edge[a:b:2]
            k.box(co+UP*.37,(.16,.16,1.24),inkwood)
            k.path(co+UP*.82,.063,hinoki,7)
            k.path(co+UP*.51,.04,ROPE,5)
        Q = edge[14 if sign_==1 else 28::41]
        for p in Q: toro(k,p-UP*.1,.64,8.)
    k.done("The guard rail")
bends()
