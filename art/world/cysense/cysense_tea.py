# The tea house at the fork, seen on the way in: number on its lamp, kettle on, everything wet stacked under the eaves.
def tea():
    at = pt(-4.72, -14.35); yaw = math.pi / 2
    o = shop("Tea house at the fork", "tea", w=7.4, floors=2, seed=6, d=6.9, lit=1.15, tint=None, wall=None, upper="lattice", extras=True)
    o.location = at; o.rotation_euler[2] = yaw
    KIT.update(cys_number=bt_lamp("四十七", "#ffb45c", "#fff0c4", R=.34, h=1.1, ribs=20, ink="#1a0d08", band="#160e0b", glow=3.2, shape=3.4))
    k = Twn(81); r = k.r
    with k.here(at, yaw):
        # number forty-seven on a paper lamp as tall as a child, under its own little roof beside the door
        x = 4.15
        for e in (-1, 1): th_beam(k, (x + e * .52, -1.35, -.05), (x + e * .52, -1.35, 2.35), .1, .1, "#4a2e1d", .012); th_stone(k, (x + e * .52, -1.35, .04), (.28, .28, .2), "#77786d", .2, .3, 8, .06, 90 + e)
        th_beam(k, (x - .7, -1.35, 2.22), (x + .7, -1.35, 2.22), .09, .11, "#4a2e1d", .012); th_beam(k, (x - .55, -1.35, .62), (x + .55, -1.35, .62), .06, .08, "#3c2618", .01)
        for s, a in ((-1, 0.), (1, math.pi)):
            with k.here((x, -1.35 + s * .56, 2.3), a): S_ = twn_slope(.56, .27, .98, seed=7 + s); twn_shakes(k, S_, "#87766a", .12, .16, .4, .24); twn_under(k, S_, 1., "#3c2618", .24, .036, True)
        k.set("cys_number", (x, -1.35, 2.14), 0., 1., 4, swing=.02); k.lamp((x, -1.75, 1.5), 90., "#ffb866", .3)
        # what a wet day brings under the eaves
        k.set("raincoat", (-2.9, -.42, 0.), .1, .82, 3); k.set("twn_firewood", (3.0, -.5, 0.), 0., .9, 2); k.set("stool", [(-1.5, -1.0, 0.), (-.9, -1.16, 0.)], [.2, -.4], 1., 1); k.set("twn_sandals", (.55, -.62, 0.), 0., 1., 2)
        k.set("teacans", (1.75, -.5, 0.), .2, .9, 1); k.set("umbrellarack", (-3.6, -.7, 0.), .1, .9, 2)
        k.set("twn_handcart", (-3.9, -2.3, 0.), 1.75, .95, 2); k.set("gp_butt", (3.95, -.42, 0.), 0., .85, 1)
        twn_steam(k, (.2, -.75, 1.0), 1.5, .5, .5); [twn_steam(k, (a, -.35, 2.95), 1.3, .8, .3) for a in (-1.6, 1.9)]
    k.done("Under the tea house eaves")
    # its light on the wet road, warm against the slate
    for x, p in ((-2.2, 150), (.3, 210), (2.5, 150)):
        q = at + xy(yaw) * x; spot("Tea house doorway", q + (1.25, 0, 2.35), q + (4.2, 0, 0), p, "#ffad5c", .5, 96)
    r = np.random.default_rng(82)
    for kind, n, tip, root in (("fern", 24, "#5f8a3c", "#1c2f18"), ("hosta", 12, "#6c9356", "#1d3420"), ("hydrangea", 9, "#7f96e8", "#22381f")):
        y = np.r_[r.uniform(-17.6, -16.45, n), r.uniform(-8.7, -7.6, n)]; x = r.uniform(-10.5, -4.6, 2 * n); grow("Tea garden " + kind, bank.points(x, y, -.02), plants(kind, 3, 4), tip, root, size=(.6, 1.15), seed=n)

tea()
said("The tea house")
