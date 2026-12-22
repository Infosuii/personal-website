# The sentinel trees are trained out across the court. Sprays on their tips
# use the same fan as the leaves in the air, here in bunches on short shoots.
FANS = bit("fan", mote_("Falling fans"), .103)
AUTUMN = ("#ffec32", "#ffda0c", "#ffbd04", "#ffe833")

def fan_sprays():
    col = collection("Ginkgo spurs")
    for j, ob in enumerate(FANS.objects):
        k = Works(449 + j); r = k.r
        fan = np.array([p.co[:] for p in ob.data.vertices])
        ff = np.array([p.vertices[:] for p in ob.data.polygons])
        p = bend_([(0, 0, 0), (.07, .04, .24), (-.01, .06, .5), (.1, -.04, .94)], 9)
        k.path(p, .018, BARK, 5, r1=.006, kind="bark")
        a = np.arange(17) * 2.4 + j
        s = np.repeat(p[np.arange(1, 8)], (3, 3, 3, 2, 2, 2, 2), 0)
        d = np.column_stack([np.cos(a), np.sin(a), r.uniform(.21, 1.43, len(s))])
        e = s + d * (.65 - s[:, 2:3] * .58) * r.uniform(.67, 1.14, (len(s), 1))
        k.pole(s, e, .0073, BARK2, .0012, 4, kind="bark")
        m = 47 if QUICK else 66; n = m * len(s)
        q = np.repeat(s, m, 0) + np.repeat(e - s, m, 0) * r.uniform(.17, 1., (n, 1)) + r.normal(0, .032, (n, 3))
        D = ball(n, r) + .41 * np.repeat(d, m, 0) - UP * .13
        D /= np.linalg.norm(D, axis=1)[:, None]
        W_ = np.cross(D, UP + .74 * ball(n, r)); W_ /= np.linalg.norm(W_, axis=1)[:, None]
        R = np.stack([W_, D, np.cross(W_, D)], 1) * r.uniform(.73, 1.44, (n, 1, 1))
        Q = fan[None] @ R + q[:, None]
        depth = np.clip(.12 + .65 * q[:, 2] + r.normal(0., .22, n), 0., 1.)
        F = ff[None] + np.arange(n)[:, None, None] * len(fan)
        leaves = mesh("Split fans", Q.reshape(-1, 3), F.reshape(-1, 3), leafage, True, None,
                      {"own": np.repeat(r.random(n), len(fan)), "deep": np.repeat(depth, len(fan))})
        fuse("Golden spurs", [leaves, k.done("Shoot")], col)
    return col

# Each break is an elbow of the old wood, not a roughly cylindrical tree
# with a mass of leaves intersecting it. The west branch frames the sun.
def elders():
    k = Works(761); r = k.r; twigs = fan_sprays()
    sprig, rot, sizes, tips = [], [], [], []

    def clouds(p, size, shade):
        L = 18 if QUICK else 30
        a = np.arange(L) * 2.4 + r.uniform(0, 3.)
        radius = size * np.sqrt(r.random(L))
        off = np.stack([np.cos(a) * radius, np.sin(a) * radius * .82,
                        .5 * size - radius * .57 + r.normal(0, size * .29, L)], 1)
        q = p + off
        d = off / size + UP * .5
        end = q + d * r.normal(.41, .32, (L, 1))
        v = (p + q) * .5 + UP * r.uniform(-.16, .13, (L, 1))
        k.pole(p, v, .049, BARK, .025, 6, kind="bark")
        k.pole(v, q, .025, BARK, .01, 5, kind="bark")
        tilt = r.uniform(.01, 1.56, L)
        for branch in (q, end):
            if branch is end:
                k.pole(q, end, .014, BARK, .007, 5, kind="bark")
            sprig.extend(branch); rot.extend(np.column_stack([r.normal(0, .45, L), tilt, a]))
            sizes.extend(r.uniform(.79, 1.47, L))
            t = np.array([C_(c) for c in AUTUMN])[r.integers(0, len(AUTUMN), L)]
            tips.extend(t * shade * r.uniform(.5, 1.2, (L, 1)))

    def limb(path, wide, end, seed, crown=0., shade=1.):
        q = bend_(path, 41)
        u = np.linspace(0., 1., len(q))
        q += (r.normal(0., .025, q.shape) * np.sin(math.pi * u)[:, None])
        trunk = wide > 1.
        w = (end + (wide - end) * (1 - u) ** .96) * (1 + .055 * np.sin(22 * u))
        k.tube(q, w, "#493532", 36 if trunk else 15, .28, 5., .68 if trunk else 0., seed)
        if not crown:
            return
        clouds(q[-1], crown, shade)
        for j, t in enumerate((16, 25, 32)):
            a = (.3 + j * 2.4 + seed * 4.1)
            tip = q[t] + crown * np.array((math.cos(a), math.sin(a), .63)) * r.uniform(.77, 1.26)
            u = bend_([q[t], (q[t] + tip) * .5 + UP * r.uniform(-.18, .36), tip], 9)
            k.tube(u, np.linspace(w[t] * .62, .02, len(u)), BARK, 8, .15)
            clouds(tip, .49 * crown, shade)

    limb([(-11.3, -9.4, -7), (-11., -9.4, -.3), (-10.32, -9.5, 3.2), (-10.49, -9.5, 5.46),
          (-10.08, -9.72, 7.1), (-10.94, -9.1, 9.14), (-11.8, -8.7, 12.06)], 1.55, .54, 13)
    limb([(-10.45, -9.5, 7.58), (-9.73, -9.32, 9.55), (-9.56, -8.94, 10.7),
          (-8.63, -8.96, 11.33), (-8.06, -8.26, 12.24), (-6.2, -8.45, 12.94)], .57, .061, 8, 1.36)
    limb([(-10.19, -9.4, 6.88), (-11.91, -8.8, 7.51), (-13.14, -7.7, 9.42),
          (-14.16, -7.25, 10.06)], .68, .073, 3, 1.17, .54)
    limb([(-10.55, -9.5, 5.61), (-11.55, -8.3, 6.41), (-12.56, -6.55, 6.73),
          (-14.37, -5.43, 7.32)], .53, .081, 13, 1.02, .21)
    limb([(-10.3, -9.4, 4.36), (-11.57, -8.1, 4.12), (-13.5, -6.76, 4.73),
          (-13.9, -4.67, 5.35)], .39, .07, 24, 1.48, .21)
    limb([(12.82, .27, -7), (12.96, -.14, 1.34), (12.5, .26, 4.26), (12.34, 1.19, 7.39),
          (10.46, .18, 10.01), (9.5, .54, 12.7), (6.83, -.8, 14.55)], 1.46, .145, 27, 2.21)
    limb([(12.5, .62, 5.81), (13.86, .95, 8.21), (13.2, 2.1, 10.5),
          (10.76, 3.16, 13.16)], .5, .1, 1, 1.68)
    limb([(12.8, .35, 2.18), (13.72, 2.13, 3.25), (13.36, 3.43, 4.21),
          (11.82, 3.08, 4.61)], .45, .062, 7, 1.66)
    limb([(13., 0., 1.42), (12.2, -1.1, 2.1), (11.67, -2.47, 3.48),
          (11.47, -3.27, 4.65)], .36, .047, 15, 1.35)
    k.done("Trees left standing in the stone", at=UP * H)
    T = np.array(tips)
    plant("Last fortnight of gold", np.array(sprig) + H * UP, twigs, np.array(rot), np.array(sizes),
          .067, .025, tip=T, root=T * (.55, .41, .15))
    spot("Open sky on the bark", (-6., -13., H + 9.), (-11., -8., H + 6.), 171, "#b8c4ff", 4.)
    grow("Pines under the fork", [(-13.6, .2, H - 4.3), (-15.2, 1.2, H - 6.), (-14.8, 4., H - 8.)],
         pines, "#424f2d", "#1b242b", (.44, .67), lean=.03, shiver=.005, seed=19)

elders()
