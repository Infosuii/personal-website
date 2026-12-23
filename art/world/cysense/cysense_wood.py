# Standing cedars set back from the centre of the dive. A few great ones frame the wreck.
def tuck(col, reach=3.1):
    """Keeps the buttresses of a cedar to its own foot: past that they dive, instead of crossing the road at head height."""
    for o in col.all_objects:
        if o.type != "MESH": continue
        v = np.zeros(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); d = np.hypot(v[:, 0], v[:, 1])
        v[:, 2] -= ss(reach - .7, reach + .9, d) * ss(6.5, 4., v[:, 2]) * 5.; o.data.vertices.foreach_set("co", v.ravel()); o.data.update()

def near_cedar(at, size):
    """The one at the left edge of the picture: every root goes into the bank before it reaches the road, and its low branches roof the view."""
    col = treecol('sugi', 'hero', 1, seed=5, crown=.4, each=35 if QUICK else 66, spread=8.94)
    # Turn it until no buttress of its own points at the road.
    V = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in col.all_objects if o.type == "MESH" and len(o.data.vertices) < 4_000_000]); V = V[(V[:, 2] > .55) & (V[:, 2] < 2.2)]
    b = ((np.arctan2(V[:, 1], V[:, 0]) % math.tau) / math.tau * 72).astype(int) % 72; reach = np.zeros(72); np.maximum.at(reach, b, np.hypot(V[:, 0], V[:, 1])); reach = reach * (reach < 14)
    turns = [max(reach[(j - s_) % 72] for j in range(-13, 15)) for s_ in range(72)]; best = int(np.argmin(turns)); NEAR_YAW = best / 72 * math.tau; said("Near cedar turned", round(NEAR_YAW, 2), "reach to the road", round(turns[best], 2), "worst", round(max(turns), 2))
    # Whatever would still cross the wall goes underground there.
    c, s_ = math.cos(NEAR_YAW), math.sin(NEAR_YAW)
    for o in col.all_objects:
        if o.type != "MESH": continue
        v = np.zeros(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); wx = at[0] + (v[:, 0] * c - v[:, 1] * s_) * size
        v[:, 2] -= ss(-4.75, -3.5, wx) * ss(5., 3., v[:, 2]) * 3.; o.data.vertices.foreach_set("co", v.ravel()); o.data.update()
    plant("Cedar by the wall", (at - UP * .75)[None], col, np.array([[0., 0., NEAR_YAW]]), np.array([size]), .003, .001, seed=1, tip=np.array([C_("#426241")]), root=np.array([C_("#101c19")]))
    k = Works(92); r = k.r; P, R, L = [], [], []
    for h, az, long, drop in ((7.5, .3, 5.1, 1.3), (6.9, -.02, 4.6, 1.3), (7.9, .72, 4.7, 1.), (6.5, -.42, 4., 1.25), (6.2, .5, 3.3, .8)):
        t = np.linspace(0, 1, 18)[:, None]; w = np.cumsum(r.normal(0, .035, (18, 3)), 0); Q = pt(-7.24, -5.46, h) + xy(az) * (1.2 + long * t) + UP * (.3 * np.sin(t * 2.4) - drop * t ** 2) + w * t
        k.tube(Q, .1 * (1 - t[:, 0]) ** .8 + .011, "#4d3322", 10, .1, kind="bark")
        for i in range(4, 18):
            for s in (-1, 1):
                a = az + s * r.uniform(.45, 1.15); l = r.uniform(.5, 1.35) * (1.25 - i / 18); v = np.linspace(0, 1, 6)[:, None]; T = Q[i] + xy(a) * l * v - UP * (.35 * l * v ** 2) + r.normal(0, .015, (6, 3)) * v
                k.path(T, .017, "#4a3221", 5, r1=.004, kind="bark")
                for j in range(1, 6):
                    for _ in range(2): P.append(T[j]); R.append((r.normal(0, .35), r.uniform(.1, .75), a + r.normal(0, .55))); L.append(r.uniform(.5, 1.05))
        P.append(Q[-1]); R.append((0., .6, az)); L.append(1.2)
    k.done("Low branches"); n = len(P); g = np.array([C_(x) for x in ("#4c6a3a", "#3f5c34", "#5a7440")])[r.integers(0, 3, n)] * r.uniform(.7, 1.25, (n, 1))
    plant("Low sprays", np.array(P), boughs, np.array(R), np.array(L), .1, .03, seed=4, tip=g, root=g * .34)

def plantation():
    r = np.random.default_rng(243)
    trees = [(-7.24,-5.46,1.02), (-6.04,5.71,1.06), (-10.3,10.6,1.19),
             (-1.46,24.2,.78),(-16.75,14.21,1.09),(-4.02,37.,1.14),(-6.75,52.,.94)]
    for side in (-1,1):
        p = -126.
        while p< -18.:
            d=side*r.uniform(7.87,8.62)*(1.+ss(-68,-88,p)*.24)
            trees.append((rx(p)+d,p,r.uniform(.82,1.26)))
            p += r.uniform(7.09,11.32)
    trees.append((rx(-22.)+7.66,-22.,1.02))
    X,Y,U = np.array(trees).T; A = bank.points(X,Y,-.42)
    # Sink the near roots into the torn bank. Keep the outer row out of the beck.
    A[:,2] = np.maximum(A[:,2],rz(Y)-.3)
    near_cedar(A[0], U[0]); A, U, Y = A[1:], U[1:], Y[1:]
    global CEDARS; CEDARS = np.column_stack([A, U])
    lower = Y > -73
    close = (Y > -104) & (Y < -50) & (np.abs(X[1:]-rx(Y)) < 13)      # the camera comes down between these, so they are the detailed kind
    for name,j,gap,spread in [("Trunks in cloud",~lower&~close,.49,5.31),("Cedar gates",lower&~close,.38,8.94),
                              ("Trunks beside the way down",~lower&close,.49,5.31),("Gates beside the way down",lower&close,.38,8.94)]:
        said(name, int(j.sum()))
        if not j.any(): continue
        # An occasional last tier is jittered above the tip in the original sugi maker.
        with np.errstate(invalid="ignore"):
            obj=sugi(name,A[j],U[j],2,crown=gap,tip="#426241",root="#101c19",each=35 if QUICK else 66,spread=spread)
            tuck(treecol('sugi','forest' if j.sum() > 12 else 'hero',min(int(j.sum()),3),2,crown=gap,each=35 if QUICK else 66,spread=spread))
        if obj and obj.data.attributes.get("size"):
            for a in obj.data.attributes["size"].data:
                if not math.isfinite(a.value): a.value=1.
    # Broken-aged rows on the slope, crowded where they catch the light.
    x,y = np.meshgrid(np.arange(-44.,-.4,6.87), np.arange(-128.,87.,7.21))
    x+=r.uniform(-2.2,2.2,x.shape); y+=r.uniform(-1.9,1.9,y.shape)
    ok=(x<rx(y)-11.57)&(abs(y-.31*x-1.66)>5.6)
    P = bank.points(x[ok],y[ok],-1.23)
    stand("Behind the aisle",P,trunks,size=r.uniform(.49,1.29,len(P)))
    high=P[P[:,0]<rx(P[:,1])-18.]
    stand("Canopy beyond",high+UP*16.83,greenfirs,size=r.uniform(1.45,2.42,len(high)),tip=C_("#2e513c"),root=C_("#0b1c19"))
    # The same wind tugs at lower, living sprays. Start every one inside a bole.
    P=[]; R=[]; scale=[]
    for p in A:
        for i in range(r.integers(8,16)):
            z=r.uniform(6.7,31.)
            yaw=r.uniform(-math.pi,math.pi) if p[1]>-70. else r.choice((.21,2.96))+r.uniform(-.45,.45)
            length=r.uniform(3.1,7.4) * (1. if p[1]>-70. else .63)
            P.append(p + UP*z); R.append((r.uniform(-.42,.42), r.uniform(-.19,.32),yaw)); scale.append(length)
    plant("Eaves of green",P,boughs,np.array(R),np.array(scale),.074,.016,
          tip=np.tile(C_("#45633d"),(len(P),1)),root=np.tile(C_("#16261d"),(len(P),1)))

def cold_(t):
    """The cold air behind the fall, as veil_ has it, but clear inside the tunnel, which runs through the last sheet."""
    q = now(t); p = node(t, "ShaderNodeNewGeometry", "Position", True); w = tuple(float(v) * 1.1 for v in WIND)
    m = vec(t, q["time"] * w[0], q["time"] * w[1], q["time"] * -.05); f = attr(t, "a", out="Fac"); x = (p - m) * (.014 / .31, .014 / .31, .034 / .31)
    n = noise(t, x, 1., 6, .58); n2 = noise(t, x * 2.7 + 5., 1., 5, .6); far = (p - (32.6, 61., 14.2)).len()
    al = smooth(t, .34, .74, n * .7 + n2 * .3 + (f - .5) * .32) * smooth(t, 0., .55, f) * smooth(t, 3.9, 5.6, far)
    return seen_only(t, al * attr(t, "k", out="Fac"), mix(t, smooth(t, .4, .7, n2), C_("#537779"), C_("#8eb4a9")), 1.)
def outskirts():
    # A dark skirt under the big trees; saplings come and go in stands along the verge.
    r = np.random.default_rng(25)
    x,y = scatter(1300,(-48.,16.,-129.,90.),
                  lambda x,y:(abs(x-rx(y))>7.4)*(x<edge(y)-1.1)*((y<-19.)|(y>9.)|(x< -13.)),26)
    stand("Understorey",bank.points(x,y,-.52),greenfirs,size=r.uniform(.27,.96,len(x)),
          tip=C_("#445a2a"),root=C_("#17231a"))
    x,y = scatter(470,(-28.,17.,-119.,98.),
                  lambda x,y:(abs(x-rx(y))>7.75)*(x<edge(y)-2.)*((y<-20.)|(y>11.)|(x< -16.)),55)
    stand("Young hardwoods",bank.points(x,y,-.43),groves, size=r.uniform(.32,.92,len(x)),
          tip=C_("#616829"),root=C_("#172619"))
    for side in (-1,1):
        y=r.uniform(-113.,35.,491)
        d=rx(y)+side*r.uniform(5.24,8.5,len(y))
        ok=((y < -18.) | (y > 8.) | ((y > -7.8)&(side < 0))) & (d<edge(y)+.34)
        P=bank.points(d[ok],y[ok],-.17)
        grow("Undergrowth",P,bushes,["#627833","#485932","#435b28"],size=(.52,1.78),seed=26+side)
    # Tiny clearings open the crown. Silver air but no sun disk in the storm.
    veils("Fog well behind the fall",[((-8,16,15),29,47,.57),((-3,33,22),36,62,.8),((1,64,14),83,69,.9)],
          bare("A cold break",cold_),(0,-12))
    veils("Tatter in the trees",[((-6,-58,6),27,14,.45),((18,-38,11),21,17,.54),
          ((-13,-22,9),22,11,.46),((-3,-73,17),16,21,.52),((12,-89,27),26,23,.46)],
          bare("Understory rain",veil_("#476067","#778e90",.33,1.44)),(0,-95))
    shafts("Cut by rain",[(1.,7.,19.),(6.,4.,16.),(-3.,-2.,14.),(1.,6.,18.6)],
           (-.61,-.05,-1.),23.,2.2,"#ade5da",.18,(0,-12,8),26)

plantation()
outskirts()
said("The avenue")
