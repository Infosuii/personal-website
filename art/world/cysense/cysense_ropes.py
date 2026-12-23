# Sacred cedars. Down the old road every great trunk wears a straw rope with paper streamers, and lamps of cut bamboo burn at its foot.
def bark_round(dg, c, z, n=56):
    """The trunk at one height: how far its bark is from the axis, all the way round."""
    a = np.arange(n) / n * math.tau; R = np.full(n, np.nan)
    for i, t in enumerate(a):
        d = Vector((math.cos(t), math.sin(t), 0.)); p, far = Vector((c[0], c[1], z)) + d * 4.4, 4.4
        for _ in range(9):                               # on through ferns and twigs to the trunk itself
            hit, q, _n, _i, o, _m = S.ray_cast(dg, p, -d, distance=max(far, .01))
            if not hit: break
            if o.name.startswith("sugi"): R[i] = math.hypot(q[0] - c[0], q[1] - c[1]); break
            p = q - d * .02; far = math.hypot(p[0] - c[0], p[1] - c[1])
    ok = np.isfinite(R) & (R > .25) & (R < 3.2)
    if ok.sum() < n // 3: return None
    R = np.interp(a, a[ok], R[ok], period=math.tau); W = np.max([np.roll(R, s) for s in range(-3, 4)], 0); w = np.array([1, 2, 3, 2, 1.]) / 9
    return a, sum(np.roll(W, s - 2) * w[s] for s in range(5))

def sacred_cedars():
    dg = bpy.context.evaluated_depsgraph_get(); r = np.random.default_rng(515); k, lamp = Works(516), Works(517); count = 0
    straw, paper = "#cdb27a", "#fbf6ea"
    for x, y, z, u in CEDARS:
        if not (-94 < y < -13.5) or abs(x - rx(y)) > 11.5: continue
        level = float(rz(y)) + r.uniform(2.55, 3.05); got = bark_round(dg, (x, y), level)
        if got is None: continue
        a, R = got; count += 1; face = math.atan2(-.62, 1. if rx(y) > x else -1.)      # towards the road, and a little towards whoever comes down it
        t = np.linspace(0, math.tau, 220); q = np.interp(t, a, R, period=math.tau) + .085; tilt = r.uniform(-.09, .09); lift = .05 * np.sin(t * 3 + r.uniform(0, 6)) + tilt * np.cos(t - r.uniform(0, 6)); out = np.column_stack([np.cos(t), np.sin(t), 0 * t]); P = np.array((x, y, level)) + out * q[:, None] + UP * lift[:, None]
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; turns = round(run[-1] / .62)
        for s in range(3): f = run / run[-1] * turns * math.tau + s * math.tau / 3; k.path(P + out * (np.cos(f) * .062)[:, None] + UP * (np.sin(f) * .062)[:, None], .066, np.array(C_(straw)) * r.uniform(.85, 1.1), 8, kind="rope")
        for i, d in enumerate(np.radians((-74, -50, -26, -2, 22, 46, 70))):
            b = face + d; j = int(((b % math.tau) / math.tau) * 219); at = P[j] + out[j] * .07 - UP * .1; side_ = np.array((-math.sin(b), math.cos(b), 0.))
            if i % 2: k.turned([(.018, .03), (.05, -.03), (.066, -.16), (.092, -.44), (.0, -.45)], at, np.array(C_(straw)) * r.uniform(.9, 1.15), 12, kind="rope"); continue
            for m in range(4): k.box(at + side_ * ((m % 2) - .5) * .115 + out[j] * (.012 * m) - UP * (.1 + .17 * m), (.004, .15, .19), paper, b + r.normal(0, .1), .16, kind="paper")
        foot = np.array((x, y, 0.)) + np.array((math.cos(face), math.sin(face), 0.)) * (float(np.interp(face % math.tau, a, R, period=math.tau)) + .95); foot[2] = float(bank.at(foot[0], foot[1]))
        for i, (h, d) in enumerate(((.98, 0.), (.7, 2.2), (.5, 4.3))):
            p = foot + np.array((math.cos(d), math.sin(d), 0.)) * (.13 if i else 0.); lamp.pole(p - UP * .15, p + UP * h, .062, "#a9964a", .058, 14, kind="bamboo")
            for v in np.arange(.12, h - .04, .28): lamp.pole(p + UP * v, p + UP * (v + .022), .069, "#8a7a3c", .069, 14, kind="bamboo")
            n = int(h * 34); e = np.arange(n); g = e * 2.4; lamp.box(p + np.column_stack([np.cos(g) * .061, np.sin(g) * .061, .07 + e / n * (h - .12)]), (.012, .022, .022), "#ffa63c", g, 22.)
            lamp.pole(p + UP * (h + .001), p + UP * (h + .004), .044, "#ffb14a", .044, 12, 13.)
        glowball("Bamboo lamp", tuple(foot + UP * .85), 26, "#ffad5c", .12); spot("Lamplight up the trunk", tuple(foot + UP * .5), (x, y, level + 2.6), 170, "#ffe6c6", .4).visible_glossy = False
    k.done("Ropes round the cedars"); lamp.done("Bamboo lamps"); said("sacred cedars", count)
def calm(name, sat, value=1.):
    """Lamplight turns red bark to scarlet, so the bark itself is made browner."""
    for m in [m for m in bpy.data.materials if m.name.split(".")[0] == name]:
        t = m.node_tree
        for n in [n for n in t.nodes if n.type == "BSDF_PRINCIPLED"]:
            i = n.inputs["Base Color"]; h = t.nodes.new("ShaderNodeHueSaturation"); h.inputs["Hue"].default_value = .512; h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = value
            if i.links: t.links.new(i.links[0].from_socket, h.inputs["Color"])
            else: h.inputs["Color"].default_value = i.default_value
            t.links.new(h.outputs["Color"], i)
calm("Grove / cedar", .84, 1.08); calm("Grove / solid", .62, .7)
sacred_cedars()
