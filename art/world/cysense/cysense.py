REGION = "cysense"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))

QUICK = bool(os.getenv("QUICK") or "--quick" in args)
RZ = 5.
def pt(x, y, h=0.): return np.array((x, y, RZ + h))
def xy(a): return np.array((math.cos(a), math.sin(a), 0.))
def load_place(part):
    path = os.path.join(SHOP, "cysense_" + part + ".py")
    with open(path) as src: exec(compile(src.read(), path, "exec"), globals())

# The break in the cloud is on the far side of the tree.
weather(wet=.94, moss=.6)
light((7, 16), "#b2dfeb", .56, "#122b37", "#659298", "#b5daca", "#435f6a", "#18262b",
      "#355c63", "#6f8991", "#1d3544", (.0, "#618082", 0.), shape=(3.8, 4., .78),
      mist=(.00058, .005, 6.), cloud=(.64, .3, .92), exposure=.4, lamps=.7, soft=7.)

# Post road, gullies and the climb to the upper village.
load_place("road")
load_place("pass")
load_place("wood")
k = Works(8)
k.box(pt(-7, -12.5, 1.75), (6, 7, 4), OLD)
k.box(pt(-7, -12.5, 3.87), (7, 9, .55), "#2a3033")
k.done("Teahouse")

# Broken giant, root flare and fresh scar.
load_place("cedar")
spot("Blue edge", (3, 5, 14), COLLAR, 2300, "#addfff", 3.)
spot("Fork", (5, -4, 13), pt(0, -4), 1020, "#bddff6", 7).data.specular_factor = .17
spot("Tree", (-2, -4, 11), pt(0, 2, 2), 460, "#8dccdf", 5)

# Bicycle, beam and red stand.
k = Works(3)
for s_ in (-.61,.61):
    a = np.linspace(0, math.tau, 65)
    k.tube(np.column_stack([s_ + .36 * np.cos(a), a * 0, .39 + .36 * np.sin(a)]), .037, "#171d21", 8, kind="metal")
k.path([(-.61,0,.39),(-.24,0,.89),(.42,0,.89),(.61,0,.39)], .033, "#ffce72", kind="glaze")
k.path([(-.61,0,.39),(-.07,0,.32),(.42,0,.82),(.36,0,1.18)], .033, "#ffce72", kind="glaze")
k.box((-.3,0,1.), (.29,.15,.1), "#492716")
k.pole((.36,-.35,1.18), (.36,.35,1.18), .028, IRON)
k.blob((.47,0,1.19), .12, "#f6ffff", kind="paper", glow=24)
BIKE = pt(.59, -4.6)
k.done("Bike", at=BIKE, yaw=2.64)
lamp = BIKE + xy(2.64) * .53 + UP * 1.19
hit = pt(-2.6, -1.21, 2.52)
spot("Beam", lamp, hit, 750, "#fff6d0", .04, 35)
cone_of_light("In the beam", lamp, hit, .06, 1.1, "#fff7da", 1.22)
k = Works()
warn = pt(-1.24,-4.1,1.23)
k.pole(warn-UP*1.23, warn, .06, OLD)
k.blob(warn, (.49,.49,.7), "#ff1406", kind="paper", glow=5.)
k.done("Stop")
glowball("Alarm", warn, 125, "#ff1006", .39)

# Two sheets, side by side, and a roof above.
B = pt(3.67, -5.52, 1.03); pitch = -.5
across = xy(pitch); front = xy(pitch - math.pi/2)
k = Works()
k.box(B, (2.94,.12,1.6), "#533e26", pitch)
k.box(B + UP * .92, (3.7,.99,.19), "#322c28", pitch)
for e in (-1, 1):
    c = B + across * e * 1.53
    k.box(c-UP*.51,(.13,.16,2.92), OLD, pitch)
    k.blob(c+front*.25+UP*.53,(.23,.23,.35), "#ffad55", glow=6, kind="paper")
k.done("Roofed board")
for i, (d, w) in enumerate(((-.36,2.08),(1.07,.636))):
    picture("cysense-" + str(i), f"cysense-{i}.webp", B + across*d + front*.08, pitch, w, glow=.23, frame=None)

# From the cloud to the saddle, then the climbing turn into snow.
def key(f,p,az,el,lens=22.,roll=0.):
    return f,p,p+heading(az,el)*13.7,lens,roll
def ride(f,y,h,dx,az,el,roll):
    return key(f,road(dx,y,h),az,el,22.7,roll)
flight([
    ride(1,-114.,55.,-1.,4.,-53.,-4.),
    ride(14,-108.,47.,-.7,7.,-52.,-6.),
    ride(27,-96.,30.5,.23,23.,-45.,-7.),
    ride(40,-82.,14.7,.45,26.,-32.,-2.),
    ride(54,-69.,4.56,.04,7.,-17.,3.),
    ride(67,-58.,1.73,-.37,-9.,-5.6,5.),
    ride(80,-46.,1.56,.25,-16.3,-3.1,3.),
    ride(94,-34.4,1.39,.13,-14.,-.7,-2.),
    ride(109,-23.1,1.64,.04,-3.4,.59,-3.),
    key(125,pt(.04,-15.7,2.71),.04,-3.46,21.7,-1.6),
    key(150,pt(.23,-12.35,3.48),-.52,-7.08,20.98),
    (240,pt(.45,-12,3.5),pt(.11,0,1.99),20.8,0.),
    key(330,pt(.61,-11.76,3.46),-2.44,-7.24,20.55),
    key(344,pt(.78,-11.12,3.35),4.3,-7.94,20.42,-2.4),
    key(357,pt(1.14,-8.73,3.06),23.,-9.63,20.13,-4.6),
    key(367,pt(1.58,-5.39,3.13),36.,-8.1,20.36,-3.31),
    key(380,pt(5.74,.47,4.07),43.,-7.24,21.56,-.83),
    key(392,pt(11.08,5.79,4.42),40.,-6.48,22.97,2.1),
    key(402,pt(16.21,10.9,3.28),27.,-3.1,23.,3.3),
    key(412,pt(20.14,17.65,3.57),15.,-3.16,22.61,.45),
    key(421,pt(21.76,24.36,5.25),27.,-9.63,21.52,-3.45),
    key(431,pt(26.1,30.9,10.55),46.,-17.7,21.,-5.2),
    key(445,pt(35.6,39.67,21.5),70.,-25.7,21.5,-2.6),
    key(459,pt(48.,53.,41.),72.,-7.4,22.8,1.94),
    key(480,pt(61.,67.,65.),58.,24.,23.1,3.37)
], every=2, marks=[("arrive",1),("rest",150),("leave",330)])
for f,density in ((1,.38),(16,.042),(36,.014),(79,.009),(105,.00038),(141,0.),(345,0.),(404,.00017),(448,.00013),(464,.025),(480,.45)):
    u = dial["haze"].outputs[0]; u.default_value=density; u.keyframe_insert("default_value",frame=f)
finish("cysense")
