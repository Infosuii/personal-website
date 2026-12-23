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
sun.visible_glossy = False                              # the break in the cloud should glint on the wet stones, not burn on them

# Post road, gullies and the climb to the upper village.
load_place("road")
load_place("pass")
load_place("wood")
# Broken giant, root flare and fresh scar.
load_place("cedar")
spot("Blue edge", (3, 5, 14), COLLAR, 2300, "#addfff", 3.).visible_glossy = False
spot("Fork", (5, -4, 13), pt(0, -4), 1500, "#bddff6", 7).visible_glossy = False
spot("Tree", (-2, -4, 11), pt(0, 2, 2), 460, "#8dccdf", 5).visible_glossy = False

# The bicycle, its lamp on the break, and the red light behind it.
load_place("bike")
BIKE = pt(.59, -4.6); HIT = pt(-2.6, -1.21, 2.52)
bike, bike_lamp, bike_tail = bicycle("Bicycle", BIKE, 2.64, steer=-.31)
aim = (HIT - bike_lamp) / np.linalg.norm(HIT - bike_lamp); beam0 = bike_lamp + aim * .06
spot("Beam", beam0, HIT, 750, "#fff6d0", .04, 35)
cone_of_light("In the beam", beam0, HIT, .05, 1.1, "#fff7da", 1.1)
glowball("Tail lamp", bike_tail, 3.2, "#ff1c0c", .03)
# A warm side from the board's lanterns and a cold edge from the break in the cloud, so the machine is the first thing seen.
spot("Bicycle, warm side", BIKE + (1.9, -3.1, 2.3), BIKE + UP * .6, 520, "#ffd29a", .4, 27)
spot("Bicycle, cold edge", BIKE + (-1.2, 2.9, 3.9), BIKE + UP * .7, 900, "#c4ecff", .4, 27).visible_glossy = False

# The fork: the closed road, the way round, the board, the tea house, and the weather over all of it.
load_place("board")
load_place("gang")
glowball("Alarm", WARN, 118, "#ff1408", .16)
load_place("tea")
load_place("ropes")
load_place("rain")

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
    (150,pt(.45,-12,3.5),pt(.11,0,1.99),20.8,0.),
    (240,pt(.45,-12,3.5),pt(.11,0,1.99),20.8,0.),
    (330,pt(.45,-12,3.5),pt(.11,0,1.99),20.8,0.),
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
# out of Jane's slate-blue dusk, and at the end the rain turns to snow until there is nothing else
veil([(1,"#4c6875",.034),(8,"#547480",.012),(17,None,.0075),(29,None,.0044),(43,None,.0019),(58,None,None),(438,None,None),(453,"#8fa6b8",.0012),(464,"#c2d0e0",.009),(473,"#dde6f4",.07),(480,"#dde6f4",.4)])
for n_ in ("Blue silver", "Low scud", "A cold break", "Understory rain"):
    if bpy.data.materials.get(n_): fade(bpy.data.materials[n_], ((1, 0.), (4, 0.), (12, 1.), (442, 1.), (465, 0.)))
for f,density in ((1,.38),(16,.042),(36,.014),(79,.009),(105,.00038),(141,0.),(345,0.),(404,.00017),(448,.00013),(464,.025),(480,.45)):
    u = dial["haze"].outputs[0]; u.default_value=density; u.keyframe_insert("default_value",frame=f)
finish("cysense")
