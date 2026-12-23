# The way in: over the rim in blowing snow, down the couloir, through the gate, along the shore. The way out: past all ninety stones and into the aurora.
REST_AT = (0., 0., 5.)
def fly():
    v = lambda f, p, az, el, lens=23., roll=0.: (f, p, tuple(np.array(p, float) + heading(az, el) * 90.), lens, roll); rest_ = (0., 90., 5. + 90. * math.tan(math.radians(3.)))
    flight([
        v(1, (182, 24, 95.), -92, -13), v(12, (161, 21, 89.6), -91, -14, 23, -1.), v(25, (140, 18, 83.2), -90, -17, 22.6, -2.), v(37, (121, 17.4, 78.2), -86, -25, 22, .6), v(49, (99, 21.8, 63.4), -88, -28, 21.6, 3.4), v(60, (78, 21.6, 45.6), -94, -24, 21.6, -3.6),
        v(72, (57, 17.4, 29.), -95, -18, 22, -3.), v(84, (36.4, 16.4, 13.2), -90, -11, 22.6, 2.), v(94, (23.4, 14.3, 7.), -85, -4.6, 23, 3.4), v(103, (13.8, 11.9, 4.7), -73, -.6, 23.4, 4.4), v(113, (7.4, 8.1, 4.), -53, 1.7, 24, 4.4), v(125, (2.8, 3.5, 4.1), -28, 2.7, 24.8, 2.8), v(138, (.5, .7, 4.75), -7.6, 3., 25.3, .9),
        (150, REST_AT, rest_, 25.5, 0.), (240, REST_AT, rest_, 25.5, 0.), (330, REST_AT, rest_, 25.5, 0.),
        v(344, (-.6, 3.6, 4.5), -3, 2.4, 25), v(357, (-3.3, 17, 3.5), -9, 2, 24, -1.6), v(369, (-7.6, 38, 3.9), -5, 3, 23.4, 1.), v(380, (-8.4, 56.5, 4.9), 6, 4, 23, 3.4), v(391, (-4.6, 77, 7.), 20, 5.4, 22.6, 4.6), v(402, (2.6, 96, 11.4), 36, 7.6, 22.4, 5.),
        v(413, (14, 111.5, 18.4), 51, 9.6, 22.4, 4.6), v(424, (30, 123.5, 28.4), 58, 12, 22.4, 2.4), v(435, (47.5, 131.5, 42.6), 50, 15, 22.2, -2.6), v(447, (60, 143, 60), 33, 18, 22, -6.), v(460, (67, 160, 82), 11, 22, 22, -6.4), v(471, (68, 181, 106), -4, 27, 22, -3.), v(480, (66, 203, 128), -9, 31, 22, 0)
    ], every=2, marks=[("arrive", 1), ("rest", 150), ("leave", 330)])
    # white at the start, green light at the end
    veil([(1, "#dde6f4", .34), (8, "#dde6f4", .12), (17, "#cfdcf2", .024), (28, "#8ea6dc", .006), (44, None, .0006), (70, None, None), (440, None, None), (456, "#2c8f70", .0011), (466, "#66c493", .008), (474, "#a6d3a0", .07), (480, "#b9dbb0", .4)])
    for f, k in ((1, .035), (104, .035), (136, 1.), (330, 1.)): pink.data.energy = .12 * k; pink.data.keyframe_insert("energy", frame=f)
    # snow in the air: thick over the rim, slow and sparse by the lake, thick again on the crest
    flake = bit("flake", fluff_("Flying snow", .85), .015); o = drifting("Snow in the air", 4000 if QUICK else 13000, flake, (WIND[0] * 2.4, WIND[1] * 2.4, -1.), box=(44, 44, 26), tints=[C_("#f4f8ff"), C_("#cfdcff")], size=(.6, 1.5), wobble=.7, spin=1.2, near=(2.6, 7.), seed=18, ahead=.4)
    g = o.modifiers[0].node_group; n = g.nodes.new("ShaderNodeValue"); s = [x for x in g.nodes if x.bl_idname == "GeometryNodeInstanceOnPoints"][-1]; m = g.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; i = s.inputs["Scale"]
    if i.links: g.links.new(i.links[0].from_socket, m.inputs[0])
    g.links.new(n.outputs[0], m.inputs["Scale"]); g.links.new(m.outputs[0], i)
    for f, k in ((1, 1.9), (30, 1.7), (60, 1.1), (110, .75), (380, .75), (430, 1.1), (480, 1.3)): n.outputs[0].default_value = k; n.outputs[0].keyframe_insert("default_value", frame=f)
def lights():
    """Curtains of the aurora close enough to fly through. They only light up once the camera has left the lake."""
    on = {}
    def make(t):
        u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); T = now(t)["time"]; ray = noise(t, vec(t, u * 2.6 + T * .05, v * .12, 2.), 1., 5, .66); hair = noise(t, vec(t, u * 17. - T * .16, v * .3, 7.), 1., 3, .6); broad = noise(t, vec(t, u * .35, T * .07, 3.), 1., 3, .55)
        q = v / (.5 + .5 * ray); fade = smooth(t, 0., .05, v - (ray - .5) * .03) * (q * -3.4).exp() * (1. - smooth(t, .7, 1., v)); ends = smooth(t, 0., .16, attr(t, "k", out="Fac")); c = mix(t, smooth(t, .05, .3, q), C_("#3dffa0"), C_("#22cfd0")); c = mix(t, smooth(t, .26, .74, q), c, C_("#8a48f0"))
        n = t.nodes.new("ShaderNodeValue"); n.outputs[0].default_value = 0.; on["v"] = n.outputs[0]; x = t.nodes.new("ShaderNodeAddShader"); t.links.new(emit(t, c, fade * (.08 + 1.25 * smooth(t, .34, .76, ray * .6 + hair * .4)) * (.4 + .9 * broad) * ends * E(t, n.outputs[0])), x.inputs[0]); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1]); return x.outputs[0]
    m_ = bare("Near aurora", make)
    for i, (y0, z0, high, wave, off) in enumerate(((236, 92, 130, 30, 0.), (262, 104, 170, 44, 2.1), (300, 96, 220, 52, 4.4), (356, 90, 270, 64, 1.2), (430, 84, 330, 80, 3.3))):
        n, m = 420, 16; s = np.linspace(-1, 1, n); x = 62 + s * (170 + i * 46); y = y0 + wave * np.sin(s * 5.2 + off) + wave * .42 * np.sin(s * 12.7 + off * 2.); l = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))] / 40.; v = np.linspace(0, 1, m)
        P = np.stack([np.broadcast_to(x, (m, n)) + v[:, None] * high * .12, np.broadcast_to(y, (m, n)) + v[:, None] * high * .1, z0 + 9 * np.sin(s * 3.1 + off) + v[:, None] * high], -1); o = mesh(f"Near aurora {i}", P.reshape(-1, 3), grid(m, n), m_, True, np.stack([np.broadcast_to(l, (m, n)), np.broadcast_to(v[:, None], (m, n))], -1).reshape(-1, 2), {"k": np.broadcast_to(1 - np.abs(s), (m, n)).ravel()}); o.visible_shadow = False
    for f, k in ((1, 0.), (418, 0.), (446, .5), (464, 1.35), (473, .8), (480, .35)): on["v"].default_value = k; on["v"].keyframe_insert("default_value", frame=f)
def slope_lamps():
    """Pairs of snow lanterns down the slope, so there is a way to follow from the rim to the gate. Nobody at the lake can see them."""
    r = np.random.default_rng(8); x = np.linspace(24, 118, 11); y = np.interp(x, [12, 23.4, 36.4, 57, 78, 99, 121], [11.9, 14.3, 16.4, 17.4, 21.6, 21.8, 17.4]); P = np.concatenate([np.column_stack([x + r.normal(0, .5, len(x)), y + e * (3.5 + .012 * x) + r.normal(0, .25, len(x)), 0 * x]) for e in (-1, 1)]); P[:, 2] = L.at(P[:, 0], P[:, 1]) - .06
    stand("Slope lanterns", P, lan, yaw=r.uniform(0, 6.28, len(P)), kind=np.arange(len(P)) % 3, size=r.uniform(1.1, 1.3, len(P)), seed=9)
    for i, p in enumerate(P): g_ = glowball(f"Slope light {i}", p + UP * 1.05, 46, "#ff8a30", .3); g_.data.use_shadow = False; g_.visible_glossy = False
slope_lamps(); lights(); fly(); said("flight")
