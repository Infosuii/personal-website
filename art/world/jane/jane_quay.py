"""Life along the two quays: loaded boats at their ropes, goods half carried in, lamps on posts, willows, supper smoke, geese over the moon."""
on_quay = lambda y, e, back=2.: np.array((float(bank(y, e)) + e * back, y, QUAY + .04))
afloat = lambda y, e, out=2.: (float(bank(y, e)) - e * out, y, 0.)

def moored(o, at, yaw): o.location = at; o.rotation_euler = (0, 0, yaw); return o

def moorings():
    """Barges and skiffs alongside, pleasure boats out in the stream, clear of the lanterns."""
    up, down = math.pi / 2, -math.pi / 2
    for i, (load, y, e, yaw, sail) in enumerate((("tiles", 46., -1, up + .03, False), ("rice", 90., -1, down - .04, False), ("sake", 112., 1, up, False), ("cloth", 156., -1, down, True), ("timber", -58., 1, up, False), ("rice", -92., -1, down, False))):
        moored(cargo(f"Barge {i}", load, 20 + i, True, sail), afloat(y, e, 2.6), yaw)
    for i, (load, at, yaw) in enumerate((("market", (-10.4, 41.5), 1.2), ("flowers", (9.4, 49.), -1.05), ("traps", (-14.8, 66.), 1.5), ("wood", (-17.6, 74.5), 1.7), ("market", (12.8, 82.), 1.3), ("flowers", (-11.6, 58.), 1.9), ("market", (-8.8, -30.), 1.4), ("traps", (9.6, -46.), -1.5))):
        moored(sampan(f"Skiff {i}", 30 + i, True, load), (*at, 0), yaw)
    for i, (at, yaw, L) in enumerate((((-10.6, 77.), up - .06, 17.), ((-18.2, 104.), up + .05, 15.), ((19.4, 118.), down, 16.), ((-22., 150.), up, 17.), ((24.5, 164.), down + .05, 18.), ((-27., 208.), up, 17.), ((29., 224.), down, 16.))):
        moored(yakata(f"Pleasure boat {i}", L, 40 + i), (*at, 0), yaw); glowball(f"Pleasure light {i}", (*at, 2.4), 240., "#ff9440", .7)
    moored(lanternboat("The boat that brought the lanterns", 3, 14), (5.4, 43.5, 0), 1.75)

GOODS = ("twn_sacks", "bales", "casks", "crate", "bt_netpile", "barrel", "twn_rainbarrels", "bt_firewood", "twn_crateheap", "bt_pailika", "basket", "bt_tilestack", "timberstack", "clothbolts", "coil", "twn_strawcrate", "bucket", "steamers")
def goods():
    """What came off the boats this evening, most of it still on the stones."""
    k = Works(700); r = k.r
    for e, ys in ((-1, np.r_[np.arange(-100, -6, 5.2), np.arange(26, 122, 4.4), np.arange(136, 246, 8.)]), (1, np.r_[np.arange(-100, 8, 5.2), np.arange(84, 246, 7.)])):
        for y in ys:
            for _ in range(int(r.integers(1, 4))): n = GOODS[int(r.integers(len(GOODS)))]; add(k, n, on_quay(y + r.uniform(-1.4, 1.4), e, r.uniform(1., 2.6)), r.uniform(0, math.tau), r.uniform(.9, 1.2), int(r.integers(99)))
    for y, e, a in ((35., -1, 1.2), (61., -1, -1.9), (-24., 1, .8), (-70., -1, 2.2)): add(k, "twn_handcart", on_quay(y, e, 3.), a, 1.1, int(y) % 9); add(k, "bales", on_quay(y + .3, e, 3.) + UP * .72, a, .8, 2)
    for y, e in ((30., -1), (52., -1), (-40., 1), (-82., -1), (98., -1)): add(k, "fishrack", on_quay(y, e, 1.5), math.pi / 2, 1.1, int(y) % 7); add(k, "bt_umbrella", on_quay(y + 3.1, e, 2.4), .4, 1.1, int(y) % 5)
    k.done("Goods on the stones")

def lamps_out():
    """Lamp posts along the kerbs. Behind the words they are few and low."""
    k = Works(710); lit = []
    for e, ys in ((-1, np.r_[np.arange(-98, 0, 12.), np.arange(27, 118, 9.5), np.arange(134, 250, 14.)]), (1, np.r_[np.arange(-98, 6, 12.), np.arange(84, 250, 14.)])):
        for y in ys: p = on_quay(y, e, 1.15); add(k, "lamppost", p, math.pi if e > 0 else 0., 1.05, int(abs(y))); lit.append(p + (-e * .7, 0, 2.5))
    k.done("Lamp posts")
    for i, p in enumerate(lit): glowball(f"Post {i}", p, 130. if p[1] < 24 or p[1] > 124 else 85., "#ff9a4c", .22)

def life():
    g = treecol("willow", lod="forest", seeds=3); P = np.array([(*on_quay(y, e, 3.6)[:2], QUAY) for y, e in ((-88, 1), (-66, -1), (-52, 1), (-18, -1), (118, -1), (134, 1), (148, -1), (172, 1), (190, -1), (214, 1), (236, -1))]); r = np.random.default_rng(6); stand("Quay willows", P, g, yaw=r.uniform(0, 6.3, len(P)), size=r.uniform(.72, .95, len(P)), kind=r.integers(0, 3, len(P)))
    home = bpy.data.objects.new("Supper smoke", None); S.collection.objects.link(home)
    for i, (x, y, z) in enumerate(((-33, 66, 11.), (-47, 104, 12.), (-58, 148, 11.), (46, 128, 12.), (-40, 190, 12.), (62, 226, 13.))): bt_smoke(home, f"Supper smoke {i}", (x, y, z), 13., 1.7, .34, .35, .6, i)
    birds("Geese over the moon", 9, tuple(np.array(REST) + heading(11., 9.6) * 420), -78., 7., 2.7, "vee", "#241733", "#0e0918", 6., 4, (26, 5, 5), 90., .2)
    gp_wash("Dusk on the left bank", (6., -30., 60.), (-34., 74., 4.), 60., 60., 52000., "#9a78ff"); gp_wash("Dusk on the right bank", (-6., -30., 60.), (38., 80., 4.), 60., 60., 46000., "#b07cff"); gp_wash("Lanterns on the hulls", (0., 60., 9.), (0., 60., -2.), 26., 60., 5200., "#ff9a4c")
moorings(); said("moorings"); goods(); lamps_out(); said("quays full"); life(); said("life")
