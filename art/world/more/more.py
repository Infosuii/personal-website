REGION = "more"; WIND = (.92, -.4, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))

quick = bool(os.environ.get("QUICK")) or "--quick" in args
rad = math.radians
sin, cos = np.sin, np.cos
pi = math.pi
def xyz(x, y, z): return np.stack(np.broadcast_arrays(x, y, z), -1)
def axis2(a): return np.array([cos(a), sin(a), 0.])
def bellhill(x, y, a, b, w, d): return np.exp(-((x-a)/w)**2 - ((y-b)/d)**2)
def side(P):
    v = np.cross(np.gradient(P, axis=0), UP)
    return v/np.linalg.norm(v, axis=1)[:, None]
def along(P, gap): return steps_(np.asarray(P, float), gap)
def xy(x, y, h=0.): return xyz(x, y, land.at(x, y)+h)
def plant_at(k, name, x, y, yaw=0., size=1., seed=0, dz=0.):
    add(k, name, xy(x, y, dz), yaw, size, seed)
def build(part):
    file = "more_"+part+".py"
    with open(os.path.join(SHOP, file)) as src: exec(compile(src.read(), file, "exec"), globals())
    said(part, f"{sum(len(m.polygons) for m in bpy.data.meshes if m.users):,} source faces")

# Morning in the notch, sunlight from the high eastern ridge.
sunpos = (35, 31)
light(sunpos, "#ffe1ab", 3.65, "#2787ad", "#b9e6df", "#ffdf8f",
      "#5e9299", "#21392a", "#84bcad", "#fff7ce", "#97bbba",
      mist=(.00128, .014, 1.), cloud=(.5, .41, .7), haze=.0001,
      exposure=.34, soft=1.65, gain=.9, lamps=.27)
weather(moss=.42, wet=.14)

# Across the west stair, out round the spur, then up the river.
eye, az, dip, focal = np.array((0., 0., 45.)), 0., 15.5, 19.5
ahead, right = heading(az, -dip), heading(az+90)
high = np.cross(right, ahead)
def route():
    shots = [
        (1, (-111,184,67), 119,-27,23,0),
        (11,(-108,178,63),117,-27,23,-1),
        (25,(-84,146,42), 95,-23,22,-4),
        (40,(-60,115,16.4), 76,-11,20,2),
        (51,(-53,104,12), 94,-14,18,4),
        (63,(-46,91,9.4), 110,-15,20,1),
        (72,(-47,79,8.15), 105,-20,21,-4),
        (82,(-43.5,65,6.8), 89,-18,20,-5),
        (94,(-25,41,12), 65,-9,19,-4),
        (105,(-11,22,29), 43,-17,18,-2),
        (117,(-3.1,6,43), 21,-19,18,1.4),
        (130,(-.57,.22,45.35), 5,-16.6,19,1),
        (150,eye,az,-dip,focal,0),
        (240,eye,az,-dip,focal,0),
        (330,eye,az,-dip,focal,0),
        (344,(-.98,2.6,45.18), -4,-21,19,-1),
        (355,(-4.2,16,36), -8,-28,18,-2.5),
        (369,(-9,43,16), -6,-20,19,2),
        (380,(-11,67,8), -1,-9,21,1),
        (396,(-11.8,104,8.4), 1,1,22,0),
        (410,(-12.6,139,7), -12,8,19,3),
        (422,(-21,163,15.5), -11,6,18,3.5),
        (434,(-19.5,187,23), 3,-7,18,-3),
        (445,(-12,209,15), 6,-14,19,-3.8),
        (459,(-19,231,6), -11,-3,22,2),
        (471,(-24,243.8,5.9), -15,10,28,0),
        (480,(-24.5,245,6), -15,10,28,0)
    ]
    flight([(f, p, p+heading(a,e)*1200, l, roll) for f,p,a,e,l,roll in shots],
           every=1, marks=[("arrive",1), ("rest",150), ("leave",330)])
    return np.array([p for _,p,*_ in shots])
route_ = route()

# Cone and two windward ranges; the nearer ridge opens to the snow.
def horizon():
    snow = massif("Snow at the head of the river", "#163d42", "#444758",
                  "#fff7e7", .52, .16, "#ffda9a", heading(60))
    mass("Giant", "volcano", (-286, 1870, -62), 328, 373, snow, -22, 4 if quick else 2)
    m = massif("Folded blue", "#134443", "#464b49", line=1.8)
    mass("Above the trees", "range1", (-445, 910, -63), 181, 127, m, -7, 6 if quick else 4)
    mass("East wall", "range0", (460, 613, -59), 124, 169, m, 42, 6 if quick else 4)
    mass("West wall", "range2", (-523, 460, -66), 132, 139, m, -34, 6 if quick else 4)
    def hills(x, y):
        w = fbm2(x/119, y/86, 4, 51)
        z = 41 + 49*w + 11*fbm2(x/18, y/29, 4, 13)
        z += 84*bellhill(x, y, 182, 312, 133, 180) + 75*bellhill(x, y, -217, 280, 133, 135)
        z -= 38*bellhill(x, y, -39, 392, 127, 196)
        return z*ss(83, 175, np.maximum(np.abs(x)-w*45, y-168))-17
    L = Land((-650, 620, -160, 780), 3.1 if quick else 1.9, hills)
    L.build("Across the gorge", rock("Wet forest", "#112627", "#324638", "#7c9270", "#275c33"))
    return L
hillside = horizon()

# A winding stream with two catchments. Negative inside the river bed.
def river(y):
    u = [-75, 22, 50, 66, 83, 102, 116, 140, 162, 176, 191, 207, 227, 241, 265]
    mid = np.interp(y, u, [-11, -5, -26, -33, -30, -27, -16, -9, -16, -20, -17, -12, -18, -24, -31])
    w = np.interp(y, u, [5, 9, 5, 8, 3, 3, 7, 13, 10, 7, 7, 7, 8, 11, 9])
    return mid,w
def channel(x, y):
    mid,w = river(y)
    pond = (np.hypot((x+34)/14, (y-66)/21)-1)*14
    lake = np.maximum((np.hypot((x+8)/33, (y-141)/30)-1)*30, -x-30)
    mill = np.hypot(x+8, y-92)-21
    return np.minimum(np.minimum(pond, lake), np.minimum(np.abs(x-mid)-w, mill))

# Eight landings cut into two great banks.
chess = (-11, 87)
angle = -.24
def boardxy(x, y):
    x, y = x-chess[0], y-chess[1]
    return x*cos(angle) + y*sin(angle), y*cos(angle)-x*sin(angle)
def field(x, y):
    return (np.hypot((x+4+.26*(y-54))/20, (y-54)/11.5)-1)*11
def bed(x, y):
    return (np.hypot((x+43-.17*(y-101))/14.5, (y-101)/13.2)-1)*13
def plot(x, y, a, b, w, d):
    return ((np.abs((x-a)/w)**4 + np.abs((y-b)/d)**4)**.25-1)*d
def ledge(x, y):
    grove = 6*ss(2,5,-x)+4.5*ss(1.4,3.45,x)
    return 1.2+grove+.5*sin(x*1.6)+.12*np.abs(x)-y
def steps(x, y):
    big, r = fbm2(x/36, y/35, 4, 31), fbm2(x/8.5, y/7.5, 4, 80)
    rough = .8*big+.48*r
    wav = 6*big+2*r
    west = -x-57-.16*(y-80)+wav-6*ss(80,145,y)
    east = x-23-.17*(y-84)+wav+3.5*sin(y/11)
    z = .7+rough
    z += 6*ss(-4, 3, west) + 13*ss(7, 13, west) + 15*ss(24, 32, west)
    z += 11*ss(-7, 0, east) + 13*ss(9, 17, east) + 23*ss(26, 43, east)
    z += (big*23+r*5)*ss(0, 37, np.maximum(west, east))
    # Eastward pass to the high saddle.
    L = y+.14*x + wav
    step = (8*ss(155, 160, L) + 10*ss(176, 183, L) +
            8*ss(197, 201, L) + 9*ss(215, 222, L))
    z += step*ss(-13, -3, x+.06*(y-155)+wav)
    # Low shelves for the flower garden, scriptorium and garrison.
    for a,b,w,d,h in [(-58,107,28,19,4.9), (-52,132,24,18,10.8),
                       (-57,175,30,25,20), (-70,217,41,33,28)]:
        u = plot(x,y,a,b,w,d)
        z = np.maximum(z, (h+rough*1.35)*ss(4, -1, u-wav*.83))
    z += 6*ss(201, 219, L)*ss(-27, -40, x+wav)
    z += (17+14*big)*ss(246, 266, L) + 6*ss(275, 305, L)
    z *= 1-.64*ss(205, 295, y)*ss(-160, -82, x)*ss(88, 0, x)
    z *= 1-.48*ss(10, 69, x)*ss(250, 87, y)
    # Lower courses, pond, meadow and chess court.
    bank = channel(x, y)+wav*.43
    z = z*ss(-1.1, 4.6, bank) - 2.2*ss(.8, -3, bank)
    for u,h,k in [(bed(x,y),5.15,.34), (plot(x,y,-46,130,16,13),10.8,.13),
                  (plot(x,y,-53,174,24,20),20,.1), (field(x,y),1.4,.79)]:
        z += (h+rough*k-z)*ss(4,-.8,u-wav*.29)
    a, b = boardxy(x, y)
    z += (.94-z)*ss(20.3, 17.6, np.maximum(np.abs(a), np.abs(b)))
    # A high spur falls away directly below the ledge.
    edge = ledge(x,y)+wav*(.16+1.3*ss(7,39,np.abs(x)))
    south = 8*ss(-17,-12,edge) + 9*ss(-11,-6,edge) + 25*ss(-5,0,edge)
    z = np.maximum(z, south+rough*(1.05+ss(5,26,np.abs(x))*13)-3*ss(-8,-14,edge))
    return z + np.minimum(.94-z,0)*ss(18.6, 17.7, np.maximum(np.abs(a), np.abs(b)))          # and stays under the stones of the chess court

land = Land((-153, 152, -60, 342), .68 if quick else .365, steps)
stonewall = rock("Gully", "#0c2324", "#37433a", "#7d8577", "#599139", .64, "#3f6627", wet=.6)
build("paths")
build("lake")
build("books")
build("town")
build("garden")
build("wood")
build("canyon")
veils("Morning", [((-52,177,16),125,16,.42), ((-87,248,35),156,23,.61),
                  ((0,370,37),468,41,.89)], bare("Mist", veil_("#aedec1","#ffe7b6")))

build("wishes")

# Joins. Out of green light at the start; at the end the gorge fills with blossom that glows pink.
def joins():
    veil([(1, None, .0001), (480, None, .0001)], fog="#8fb1b0")          # clear at both ends: the sky opens the first picture (joins.py, sky), a cherry in bloom closes the last one (blossom)
    x, y = scatter(360 if quick else 900, (-44, 8, 176, 262), lambda x, y: (land.at(x, y) > .4) & (np.abs(x-river(y)[0]) < river(y)[1]*1.4+9) & (np.abs(x-river(y)[0]) > river(y)[1]*.55) & (grade(x, y) < 1.7), 411)
    P = xy(x, y, -.3); P = P[clear(P, 7.2, 11)][:95]; t = np.array([C_(c) for c in ("#ffd3df", "#ffb7cb", "#ffeef1", "#f79fbc")])[np.random.default_rng(3).integers(0, 4, len(P))]
    if len(P): plant("Cherries of the upper river", P, treecol('sakura', 'forest' if quick else 'hero', 2, 5), np.column_stack([np.random.default_rng(4).normal(0, .05, (len(P), 2)), np.random.default_rng(5).uniform(0, 6.28, len(P))]), np.random.default_rng(6).uniform(.6, 1.05, len(P)), .012, .014, seed=7, tip=t, root=t*.7)
    said("cherries on the upper river", len(P))
    petals = drifting("Blossom in the gorge", 1500 if quick else 5200, bit("petal", mote_("Blossom in the gorge", .9), .042), (1.6, -2.6, -.7), box=(40, 46, 26), tints=[C_("#ffdbe4"), C_("#ffc0d1"), C_("#fff3f3")], size=(.7, 1.5), wobble=.7, spin=2.6, near=(2.2, 4.6), seed=12, ahead=.42)
    g = petals.modifiers[0].node_group; n = g.nodes.new("ShaderNodeValue"); s = [x for x in g.nodes if x.bl_idname == "GeometryNodeInstanceOnPoints"][-1]; m = g.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; i = s.inputs["Scale"]
    if i.links: g.links.new(i.links[0].from_socket, m.inputs[0])
    g.links.new(n.outputs[0], m.inputs["Scale"]); g.links.new(m.outputs[0], i)
    for f, v in ((1, 0.), (398, 0.), (425, .8), (455, 1.15), (480, 1.5)): n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)
    # the sun finds its way down to the fall, rosy from all that blossom
    for i, (a, b, p) in enumerate((((-30, 236, 44), (-26, 256, 8), 52000), ((-10, 222, 34), (-20, 244, 6), 26000), ((-22, 205, 40), (-18, 226, 10), 30000))): spot("Rosy light %d" % i, tuple(np.array(b) + 2.2 * (np.array(a) - b)), b, p * 3., "#ffc4c9", 11.).visible_glossy = False
def bough_ahead():
    """The cherry the flight ends in: the camera's last second goes right through it (../passage/blossom.py --save)."""
    import glide; W_ = glide.ways("more")["out"]; J_ = glide.plans()["JOINS"]["more-about"]; i = len(W_) - J_["a"] + J_["turn"]; M_ = glide.turned(W_)[0][i]; s = float(np.linalg.norm(W_[i, :3] - W_[i - 6, :3]) * 10) / 2.75; r_, u_, f_ = M_[:, 0], M_[:, 1], -M_[:, 2]; at = W_[i, :3] - s * (.06 * r_ + 3.32 * f_)
    with bpy.data.libraries.load(f"{FORGE}/crew/passage/thicket.blend", link=False) as (there, here): here.collections = ["Thicket"]
    o = bpy.data.objects.new("Bough ahead", None); o.instance_type = "COLLECTION"; o.instance_collection = here.collections[0]; S.collection.objects.link(o); o.matrix_world = Matrix([(*(s * np.array((r_[k], f_[k], u_[k]))).tolist(), float(at[k])) for k in range(3)] + [(0, 0, 0, 1)]); said("the bough ahead, scale", round(s, 2))
def bough_light():
    """In the thick of the blossom no sun gets through, so a soft light goes with the camera."""
    import glide; W_ = glide.ways("more")["out"]; J_ = glide.plans()["JOINS"]["more-about"]; i = len(W_) - J_["a"] + J_["turn"]; M_ = glide.turned(W_)[0]; s = float(np.linalg.norm(W_[i, :3] - W_[i - 6, :3]) * 10) / 2.75
    L_ = bpy.data.lights.new("In the blossom", "POINT"); L_.color = (1., .74, .76); L_.shadow_soft_size = .4 * s; L_.use_shadow = False; o = bpy.data.objects.new(L_.name, L_); S.collection.objects.link(o)
    for k in range(i - 96, len(W_), 6): F_ = 330.2 + k * .4; o.location = W_[k, :3] + s * (.55 * M_[k][:, 1] + .35 * M_[k][:, 2]); o.keyframe_insert("location", frame=F_); L_.energy = 26. * s * s * float(np.clip((k - i + 90) / 80., 0, 1) ** 2); L_.keyframe_insert("energy", frame=F_)
joins(); bough_ahead(); bough_light()
finish("more")
