"""The council itself: five delegations' chairs and standards, what each of them carried up the mountain, and a treaty half written."""
AIM = heading(6, -11)
def floor_at(sx, sy, z=.24):
    """The place on the terrace that shows at (sx, sy) of the resting picture."""
    f = np.array(AIM); r = np.cross(f, UP); r /= np.linalg.norm(r); u = np.cross(r, f); d = f + r * ((sx - .5) * 36 / 19) + u * ((.5 - sy) * 36 / 19 * 9 / 16); t = (H + z - EYE[2]) / d[2]; return EYE + d * t

def facing(p, q=(1.2, 1.2)): return math.atan2(q[0] - p[0], -(q[1] - p[1]))

BRINGS = (("coinbox", "abacus", "scrollboxes"), ("teaset", "spyglass", "scrolls"), ("armour", "swordrack", "drum"), ("spyglass", "swordrack", "scrollboxes"), ("signalfan", "inkset", "armour"))
def delegations():
    shift = np.array((1.2, 1.2, 0)); mid = np.array((1.2, 1.2, 0))
    for i, c0 in enumerate(SEATS):
        p = np.array((*(c0[:2] + shift[:2]), H + .24)); away = (p - mid) * (1, 1, 0); away /= np.linalg.norm(away); p = p + away * .55; side = np.array((-away[1], away[0], 0)); yaw = facing(p); k = Works(400 + i)
        add(k, "seat", (0, 0, 0), 0, .92, i); k.box((0, -.05, .006), (2.5, 2.5, .012), DYES[i], .0, kind="cloth"); k.box([(0, -1.25, .012), (0, 1.15, .012), (-1.23, -.05, .012), (1.23, -.05, .012)], [(2.5, .07, .012)] * 2 + [(.07, 2.5, .012)] * 2, GOLD, kind="gilt"); k.done(f"{REALMS[i]} | chair", at=p, yaw=yaw)
        g = Works(430 + i)
        for j, (n, q, a, z) in enumerate(((BRINGS[i][0], side * 1.7 + away * .2, .3, 1.), (BRINGS[i][1], -side * 1.75 + away * .5, -.4, 1.), (BRINGS[i][2], side * 1.5 - away * .9, .7, .9))):
            if n in KIT: add(g, n, p + q, yaw + a, z, i * 3 + j)
        [add(g, "cushion", p + side * s - away * .95, yaw + .2 * s, .9, i) for s in (-.85, .85)]; g.done(f"{REALMS[i]} | what they brought")
        q = MOUTHS[i]; b = np.array((q[0], q[1], H)); m = Works(460 + i); m.pole(b, q + UP * .25, .085, "#2a1712", .06, 14, kind="lacquer"); m.turned([(.0, 0), (.42, 0), (.46, .1), (.36, .2), (.2, .3), (.14, .62), (.1, .64)], b + UP * .2, "#8d8a80", 20, kind="stone"); m.turned([(.0, 0), (.09, .02), (.13, .12), (.08, .24), (.02, .42), (0, .5)], q + UP * .2, GOLD, 14, kind="gilt")
        [ring(m, b + UP * z, .092, .014, GOLD, 16, "gilt") for z in (1.2, 1.32, 2.6, 2.72, 4.2)]; m.path(sag(q, TARGETS[i], DROP[i], 96), .028, GOLD, glow=1.3, r1=.1)
        [m.pole(b + UP * 3.1, b + np.array((math.cos(a), math.sin(a), 0)) * 1.05 + UP * .25, .012, ROPE, kind="rope") for a in (yaw + .6, yaw + 2.7, yaw + 4.8)]; m.done(f"{REALMS[i]} | standard pole"); standard(i, q - UP * .15, .1, 1.5, 4.3, 50 + i, False, .3)

def treaty():
    """The low table in front where the terms are being written, and what a long night leaves on the floor."""
    k = Works(500); c = floor_at(.715, .925); yaw = .28; ca, sa = math.cos(yaw), math.sin(yaw); at = lambda x, y, z=0.: c + np.array((x * ca - y * sa, x * sa + y * ca, z))
    k.box(at(0, 0, .31), (2.3, 1.05, .055), LAC, yaw, kind="lacquer"); k.box([at(x, y, .15) for x in (-1.02, 1.02) for y in (-.4, .4)], (.09, .09, .3), "#241512", yaw, kind="lacquer"); k.box([at(0, y, .31) for y in (-.53, .53)], (2.32, .02, .06), GOLD, yaw, kind="gilt"); k.box(at(0, .0, .003), (3.9, 2.9, .012), "#6d2018", yaw, kind="cloth"); k.box([at(0, y, .012) for y in (-1.36, 1.36)], (3.9, .1, .01), GOLD, yaw, kind="gilt")
    add(k, "inkset", at(.62, .02, .34), yaw, 1.05, 3); k.box(at(-.32, -.02, .342), (.98, .62, .006), "#efe2c4", yaw + .04, kind="paper"); [(lambda w: (write(w, t, (0, 0, 0), .125, "#1a1210"), k.put(w, at(x, .22, .349), yaw + .04, 1., -math.pi / 2)))(Works(1)) for x, t in ((.06, "五国盟約"), (-.14, "糧油兵塩"), (-.3, "霜月廿二"))]; k.blob(at(-.66, -.18, .35), (.09, .09, .02), "#b3261a", kind="lacquer"); add(k, "signalfan", at(-1.0, .3, .34), yaw + .5, .8, 1); [add(k, "cushion", at(x, y), yaw + a, 1.05, 2) for x, y, a in ((-.55, -.95, .1), (.6, -.98, -.08), (0., 1.0, 0.))]
    b = floor_at(.795, .905); add(k, "brazier", b, .4, 1.35, 2); add(k, "teaset", floor_at(.835, .93), .7, 1.5, 4); add(k, "stool", floor_at(.845, .875), 2.2, 1.15, 1); add(k, "stool", floor_at(.905, .85), 2.6, 1.15, 2)
    add(k, "scrollboxes", floor_at(.655, .955), .5, 1.6, 5); add(k, "scrolls", floor_at(.4, .925), -.5, 1.15, 6); add(k, "spyglass", floor_at(.415, .965), .9, 1.5, 7); add(k, "wardrum", floor_at(.955, .70), -.9, 1.15, 8); add(k, "swordrack", floor_at(.935, .78), -1.1, 1.3, 9)
    r = np.random.default_rng(8)
    for j in range(16): q = floor_at(r.uniform(.44, .84), r.uniform(.86, .985)); k.box(q + UP * (.006 + j * .0011), (.42, .29, .004), ("#efe2c4", "#e6d6b2", "#f4ead2")[j % 3], r.uniform(0, 3), kind="paper")
    o = k.done("The treaty table"); bt_smoke(o, "Kettle steam", tuple(b + UP * .95), 1.5, .16, .28, .5); glowball("Brazier light", b + UP * 1., 60., "#ff8a3c", .3); glowball("Treaty lamp", c + UP * 1.5, 90., "#ffb469", .35); add_lamp = Works(502); add(add_lamp, "andon", at(1.5, .55), .3, 1.5, 1); add(add_lamp, "andon", at(-1.6, .5), .3, 1.5, 1); add_lamp.done("Treaty lamps")
delegations(); treaty()
