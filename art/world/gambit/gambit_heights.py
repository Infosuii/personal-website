# The snowfield and four ranks of distant hills, fading toward the dawn.
def beyond():
    ice = massif("Rose of dawn", "#202745", "#32395a", "#c6cced", .42, .15, (1.95, .66, .48), (-1, 0, .12))
    blue = massif("Ink", "#142243", "#39364c", "#aba2bc", .86)
    mass("The giant", "volcano", (-1120, 6700, -120), 1430., 1710., ice, yaw=17, step=7 if QUICK else 4)
    for i, (x, y, w, h, a) in enumerate(((-2780, 4370, 800, 760, 13), (2450, 4380, 830, 774, -15),
                                       (3300, 1100, 620, 603, -82), (440, 2750, 460, 430, -4))):
        mass("The high passes", "range" + str(i % 3), (x, y, 0), w, h, blue, a, 14 if QUICK else 9)

# Heaped cloud country: a high saddle beneath the sun, a deep trough behind the navy fort.
def monsoon():
    sea = material("Peach and periwinkle", cloud_("#fff4ea", "#746c9d", .39))
    bank = bare("In the hollows", veil_("#aca7cc", "#ffe5d6", .84, 3.3))
    box = -1860, 2610, -630, 3120
    obj, L = cloudsea("The white sea", box, 13.5 if QUICK else 7.5, 48., 101., sea, seed=15, size=196.)
    x, y = L.X, L.Y
    hump = np.exp(-((x + 132) / 212) ** 2 - ((y - 206) / 177) ** 2)
    L.Z += 26. * fbm2(x / 56., y / 67., 4, 44) + hump * (104. - (L.Z - 102) * .68)
    L.Z -= 44. * np.exp(-((x + 163) / 93.) ** 2 - ((y - 132) / 76.) ** 2)
    trough = np.exp(-((x - 351) / 114) ** 2 - ((y - 547) / 139) ** 2)
    L.Z -= (L.Z - 16.) * ss(.22, .86, trough)
    obj.data.vertices.foreach_set("co", np.stack([x, y, L.Z], -1).astype("f4").ravel())
    obj.data.update()
    g = Geo("Wind lifting the cloud tops")
    q = g.pos - vec(g.t, g.T * 7.5, g.T * 2.71, g.T * .23)
    roll = noise(g.t, q, .013, 4, .57) - .5
    g.move(offset=vec(g.t, 0., 0., roll * 16.)); g.on(obj)
    veils("Banks of light", [((-162, 525, 211), 650, 104, .82), ((34, 391, 174), 310, 101, .75),
                             ((178, 427, 191), 281, 74, .86), ((482, 628, 193), 476, 116, .72),
                             ((-480, 988, 238), 770, 98, .82), ((13, 190, 202), 180, 57, .78),
                             ((76, 176, 218), 90, 32, .54), ((281, 282, 228), 132, 33, .63),
                             ((-40, 102, 208), 163, 32, .72), ((-52, 146, 191), 131, 46, .92),
                             ((174, 322, 180), 147, 58, .78), ((157, 197, 141), 161, 82, .88)], bank)
    veils("Ragged crest", [((-137, 199, 228), 127, 47, .79), ((-85, 215, 221), 158, 38, .81),
                            ((-94, 187, 209), 114, 47, .9), ((-180, 226, 218), 124, 42, .77),
                            ((-52, 310, 192), 126, 58, .85)], bank, eye=(-121, 105))
    veils("Shadow side", [((187, 505, 143), 123, 89, .84), ((457, 567, 140), 177, 106, .88),
                          ((456, 632, 96), 314, 126, 1.)], bare("Blue vapour", veil_("#454576", "#998abc", 1., 4.6)),
          eye=(159, 320))

# Inside the two banks. Wind pulls apart the bright curtain from the top;
# on the way out the violet one rises up through the picture from below.
def in_cloud(start):
    centre, az, el = ((-189., 128., 194.), -19, 0) if start else ((389., 586., 94.), 32, -24)
    da, db = (("#f19d49", "#fff3bf") if start else ("#29234b", "#6b5a8c"))
    n, a = heading(az, el), heading(az + 90)
    b = np.cross(a, n)
    u, v = np.meshgrid([-1., 1.], [-1., 1.])
    P = centre + a * u[..., None] * 108 + b * v[..., None] * 87.
    def vapour(t):
        T = now(t)["time"]
        p = where_(t)[0] - vec(t, T * 9., T * 3.25, T * .71)
        f = noise(t, p * (.02, .013, .04), 1, 5, .61)
        m = noise(t, p - vec(t, T * 4., T, T * .36), .078, 6, .62)
        g = f * .66 + m * .34
        rise = node(t, "ShaderNodeNewGeometry", "Incoming", True).split()[2]
        k = smooth(t, 10., 26., T * 24.) if start else 1. - smooth(t, 451., 470., T * 24.)
        mist = smooth(t, .04, .91, 1 - k + k * (1 - k) * (rise * 1.47 + (g - .5) * 4.8))
        return seen_only(t, mist, mix(t, smooth(t, .25, .78, g), C_(da), C_(db)), 1.15 if start else .63)
    o = skin("First light" if start else "Violet hollow", P, bare("Inside the sea", vapour))
    o.visible_shadow = False

# Two skeins, one almost within reach as we emerge, the other across the sun.
def geese():
    for j, (p, f, speed, span, count) in enumerate([((-112, 168, 224), 28, 21., 1.67, 9),
                                                   (EYE + heading(*SUN) * 139, 204, 9., 1.7, 13),
                                                   ((135, 309, 302), 398, 12., 1.1, 9)]):
        a = 70.
        centre = np.array(p) + heading(a) * (236 - f / 24 * speed)
        birds("The passage", count, centre, a, speed, span, color="#756558", dark="#10141e",
              beat=12.2, seed=7 + j, lap=472., glide=.21)

# Cracked limestone, undercut beneath the high terraces. The summit of a wild
# needle breaks on an incline; a castle's builders have levelled theirs off.
def spires():
    rock_ = rock("Vertical beds", "#101d34", "#3e475b", "#897e77", "#666327", .65, "#30442d",
                 band=.34, scale=.61, wet=.52)
    far = collection("Pines beyond the pass")
    for j in range(3):
        matsu("On the high ledges", 11, 232 + j, .62, 8, far, fine=.13, spread=1.15, down=.12)
    stands_ = [[], []]

    def needle(name, site, radius, seed, tier=0, ratio=.74, yaw=0., level=False, trees=1.):
        x, y, z = site
        r = np.random.default_rng(112 + seed)
        a = np.linspace(0, math.tau, 52, endpoint=False)
        b = np.stack([np.cos(a), np.sin(a), a * 0], -1)
        if level:
            b = np.sign(b) * np.abs(b) ** .76
        q = radius * (1. + (.04 if level else .16) * np.sin(a * 3 + seed) + .043 * np.cos(a * 7))
        xy = turn(q[:, None] * b * (1, ratio, 1), yaw)[:, :2] + (x, y)
        def edge(u):
            m = u * math.tau
            t = np.cos(m + seed) * .61 + .29 * np.sin(m * 3.) + .23 * np.cos(m * 8 + 3)
            return z - (3 + t * 2.3 if level else radius * (.83 + t * .82))
        top = 4 if level else radius * 1.06
        size = np.clip(radius / 30, .38, 2.)
        def profile(u, t):
            rise = (z - 28.) / 24 * 1.24 * size
            bulge = 1.36 * (1 - t) ** 3 + .13 * np.sin(u * 18.85 + seed) * (1 - t)
            return rise + radius * bulge
        nu, nv = ((43, 35), (91, 68), (164, 110), (324, 175), (205, 114))[tier]
        if QUICK:
            nu, nv = round(nu * .69), round(nv * .72)
        _, P, N = cliff(name, xy, 28., edge, rock_, nu, nv, seed=seed, closed=True,
                        buttress=(radius * (.14 if level else .33), 32 * size), ledge=(1.24 * size, 24),
                        joint=(2.4 * size, 8.8 * size), rough_=size, prof=profile)
        _, Q = cap(name + " | gullies", P, rock_, top, max(10, nu // 6), seed, float(level), 17. * size)
        if not trees:
            return
        # Outward facing roots, just proud of a shelf. Keep the front wall clear for the stairs.
        bank = P[:, nv // 2:-2, :]
        xy = turn(bank - site, -yaw)
        outward = np.linalg.norm(xy[..., :2], axis=-1)
        ok = (outward > radius * ratio) & (-N[:, nv // 2:-2, 2] > .20)
        if level:
            ok &= (xy[..., 1] > -radius * .48) | (np.abs(xy[..., 0]) > .72 * radius) | (xy[..., 2] < -60)
        if not level:
            ok &= (xy[..., 2] > -1.9 * radius)
        good = bank[ok]; n = min(len(good), int(radius * trees * .34))
        crown = Q[1:-2].reshape(-1, 3)
        if level:
            crown = Q[1:max(2, len(Q) // 7)].reshape(-1, 3)
            rel = turn(crown - site, -yaw)
            crown = crown[(np.abs(rel[:, 0]) > radius * .9) & (rel[:, 1] > -radius * .43)]
        n2 = min(len(crown), int(trees * radius * .46))
        A = np.vstack([good[r.choice(len(good), n, False)], crown[r.choice(len(crown), n2, False)]])
        D = A - site
        ys = np.arctan2(D[:, 1], D[:, 0]) + r.normal(0, .6, len(A))
        sz = r.uniform(.29, 1.18, len(A)) * np.clip(radius / 22., .52, 1.55)
        A -= sz[:, None] * (np.stack([np.cos(ys), np.sin(ys), sz * 0], 1) * .43 + UP * .62)
        stands_[int(tier >= 3)].append(np.column_stack([A, ys, sz]))

    # A group reads as one shape until the camera comes alongside.
    for i, (site, radius) in enumerate(zip(CROWNS, (74, 70, 39., 36., 91))):
        needle(REALMS[i], site, radius, i + 22, 3 if i in (2, 3) else 1, .7, YAW[i], True, 1.23)
    needle("The council", (0, 0, H - 2.75), 16.5, 63, 4, .95, .0, True, 0.)
    near = [(-222, 243, 311, 27, .22), (-156, 258, 245, 12, .76), (-231, 274, 354, 26, .73),
            (-88, 280, 234, 17, .9), (-58, 357, 212, 26, .34), (-32, 356, 226, 10, .91),
            (27, 248, 252, 13, .76), (39, 243, 267, 11, .1), (112, 208, 227, 13, 1.65),
            (130, 274, 254, 23, 1.2), (136, 255, 266, 10, .65), (48, 115, 277, 14, -.21),
            (33, 131, 244, 13, .3), (292, 273, 244, 19, .24), (300, 295, 250, 11, 1.4),
            (235, 352, 262, 16, .65), (192, 449, 311, 40, 1.1), (488, 486, 292, 38, -.7),
            (394, 421, 288, 22, .2), (372, 414, 215, 14, 1.1)]
    for j, (x, y, z, rad, a) in enumerate(near):
        needle("Split stone", (x, y, z), rad, 60 + j, 4 if j in (6, 11, 15, 18) else 1, .66, a, trees=1.4)
    r = np.random.default_rng(219)
    for j, (x, y, z, rad) in enumerate([(-422, 562, 289, 49), (-178, 745, 245, 29), (352, 667, 215, 36),
                                        (495, 567, 246, 42), (112, 571, 279, 38), (-604, 955, 314, 22),
                                        (-265, 1236, 282, 56), (560, 878, 357, 37), (642, 689, 309, 43),
                                        (660, 1180, 379, 71), (380, 1024, 254, 32), (23, 840, 216, 13)]):
        for l in range(3 if not QUICK else 2):
            s = (.94, .56, .32)[l]
            xyz = (x + l * rad * .84, y + l * r.uniform(-rad, rad), z - l * rad * .67)
            needle("Outlying islets", xyz, rad * s, 98 + j * 3 + l, yaw=r.uniform(-1.2, 1.2), trees=.54)
    for i, trees in enumerate((far, pines)):
        p = np.vstack(stands_[i])
        grow_ = r.uniform(.7, 1.2, (len(p), 1))
        plant("Through the cracks", p[:, :3], trees, np.column_stack([r.normal(0, .1, (len(p), 2)), p[:, 3]]),
              p[:, 4], .026, .005, tip=C_("#496140") * grow_, root=C_("#102529") * grow_)

beyond()
monsoon()
spires()
in_cloud(True)
in_cloud(False)
geese()
said("The five summits")
