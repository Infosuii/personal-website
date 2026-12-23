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
load_place("pool")
load_place("pass")
load_place("wood")
gorge()
load_place("tunnel")
tunnel()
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
load_place("still")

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
veil([(1,None,None),(480,None,None)])          # its own air from the tarn to the tunnel: the water and the rock join it to its neighbours (joins.py, dive and tunnel)
# the way in slips between two cedars into the old road: the storm's light on their bark, from the gorge and through the crowns ahead, so that the forest can be seen
gp_wash("Storm light on the cedars", (28., -76., 28.), (13., -59., 9.), 9., 9., 12000., "#7fb2c8"); gp_wash("Light through the crowns", (-7., -47., 22.), (14., -63., 9.), 7., 7., 7000., "#8fbccb"); gp_wash("Storm light over the wall", (13., -68., 13.), (-6., -45., 8.), 5., 4., 1900., "#7fb2c8"); gp_wash("Storm light on the avenue", (19., -52., 26.), (1., -40., 6.), 8., 8., 7000., "#86b4c6")
finish("cysense")
