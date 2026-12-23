REGION = "about"; WIND = (-.86, .5, 0.); import os, sys
FORGE = os.environ["FORGE"]; SHOP = os.environ.get("SHOP", os.getcwd()); sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
for part in ("far", "tree", "lake"): exec(compile(open(f"{SHOP}/about_{part}.py").read(), f"about_{part}.py", "exec"))
QUICK = "QUICK" in os.environ or "--quick" in args; said("kit")

# ---------------------------------------------------------------- where we stand, and the light
EYE, TILT, LENS = np.array((0., 0., 2.9)), math.tan(math.radians(1.6)), 24.
SUN, DAWN = (23, 8.), (84, 13)
light(SUN, "#ffd2ab", 4., glow="#ffcf9a", above="#b3bfcb", below="#5a4a4c", disc=(.024, "#ffe9c4", 8.), mist=(.00016, .02, 0.), cloud=(.3, .5, 0.), exposure=.35)
sun.visible_glossy = False                             # the lake shows the sun itself; its lamp would only burn a hole in the mirror
ab_sky(); ab_air()

# ---------------------------------------------------------------- the point and the lake
ground = ab_point(QUICK); ab_lake()
fx, fy = np.meshgrid([-9000., 9000.], [-3000., 9500.]); skin("Lake floor", np.stack([fx, fy, 0 * fx - 3.3], -1), bpy.data.materials["Turf"], {"shore": np.full((2, 2), -9.)})      # nothing shines up through the deep water

# ---------------------------------------------------------------- the far shores
near_ = set(S.objects); ab_volcano((-500, 6900, -40), heading(*DAWN)); ab_farland(QUICK); ab_woods(QUICK); ab_places(QUICK)
g = torii("Far gate", 14, 13); g.location = (-17.5, 168, 0); ab_dawn([o for o in S.objects if o not in near_ and o.type == "MESH"], DAWN, "#ff8a86", 11.)

# ---------------------------------------------------------------- the cherry, pruned so that the mountain is seen through it
def screen(P): d = P[:, 1] - EYE[1]; return .5 + (P[:, 0] - EYE[0]) / np.maximum(d, .1) / (36 / LENS), d
def drape(P):
    """The lowest a strand may hang: clear of the mountain on the left, and short where the near boughs would hide the trunk and the light behind it."""
    u, d = screen(P); v = np.interp(u, (.3, .325, .335, .36, .4, .44, .5, .545, .575, .6, .62), (1.2, 1.2, .8, .83, .875, .89, .865, .78, .66, .5, .34)); v = np.where((d < 17.5) & (u > .56), np.maximum(v, np.interp(u, (.56, .62, .72, .8, .9, 1.), (.8, .74, .78, .7, .6, .5)) + .07 * np.sin(P[:, 0] * 2.1)), v); return np.where((d > 2) & ((u < .62) | (d < 17.5)), EYE[2] + d * ((v - .5) * 36 / LENS * 9 / 16 + TILT), -9.)
tree_at = np.array((*AB_TREE, float(ground.at(*AB_TREE)) - .12)); ab_cherry(tree_at, EYE, drape, None, floor=lambda x, y: np.maximum(ground.at(x, y), 0.), quick=QUICK)

# ---------------------------------------------------------------- what somebody left here, and the spring round it
exec(compile(open(f"{SHOP}/about_home.py").read(), "about_home.py", "exec"))
exec(compile(open(f"{SHOP}/about_south.py").read(), "about_south.py", "exec"))
finish("about")
