
# ================================================================ surfaces with a past
CLIMATE = dict(wet=0., snow=0., moss=.35)
def climate(t, what): n = t.nodes.new("ShaderNodeValue"); n.name = "climate " + what; n.outputs[0].default_value = CLIMATE[what]; return E(t, n.outputs[0])
def weather(**kw):
    """Rain, snow and moss for everything made of wood, stone, tile or plaster (0 to 1)."""
    CLIMATE.update(kw)
    for tree_ in [m.node_tree for m in bpy.data.materials if m.node_tree] + list(bpy.data.node_groups):
        for n in tree_.nodes:
            if n.name.startswith("climate "): n.outputs[0].default_value = CLIMATE[n.name.split()[1].split(".")[0]]
def cellular(t, p, scale=1., feature="F1", out="Distance", rand=1.):
    n = t.nodes.new("ShaderNodeTexVoronoi"); n.feature = feature; put(t, n.inputs["Vector"], p); put(t, n.inputs["Scale"], scale); put(t, n.inputs["Randomness"], rand); return E(t, n.outputs[out], out in ("Color", "Position"))
def pbr(t, c, rough, h=None, metal=0., coat=0., spec=.45, emit=None, sheen=0., strength=1.):
    """h is a height in metres."""
    b = t.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in (("Base Color", c), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Specular IOR Level", spec), ("Sheen Weight", sheen)): put(t, b.inputs[k], v)
    if h is not None: n = t.nodes.new("ShaderNodeBump"); put(t, n.inputs["Height"], h); n.inputs["Strength"].default_value = strength; n.inputs["Distance"].default_value = 1.; t.links.new(n.outputs[0], b.inputs["Normal"])
    if emit is not None: put(t, b.inputs["Emission Color"], emit); b.inputs["Emission Strength"].default_value = 1
    return b.outputs[0]
def where_(t): g = t.nodes.new("ShaderNodeNewGeometry"); return E(t, g.outputs["Position"], True), E(t, g.outputs["True Normal"], True).split()[2]
def aged(t, c, rough, h, moss=1., grime=1., porous=1.):
    """What years outdoors do to anything: rain streaks, grime, moss on what faces the sky, water, snow."""
    P, up = where_(t); big, fine, run = noise(t, P, .45, 5, .62), noise(t, P, 3.1, 4, .62), noise(t, P * (2.1, 2.1, .13), 1., 4, .62); side = 1. - up.abs().min(1.)
    c = c * (1. - smooth(t, .5, .74, run) * side * grime * .55) * (.74 + big * .52); m = (smooth(t, .5, .62, big * .45 + fine * .45 + up.max(0.) * .16) * smooth(t, -.1, .7, up) * climate(t, "moss") * moss * 1.8).min(1.)
    c = mix(t, m, c, mix(t, fine, (.018, .03, .005), (.17, .2, .035))); w = climate(t, "wet"); c = c * (1. - w * .45 * porous); rough = (rough + m * .2) * (1. - w * .62)
    s = smooth(t, .42, .66, up * .85 + (fine - .5) * .7) * climate(t, "snow"); return mix(t, s, c, (.8, .86, .96)), rough * (1. - s) + s * .6, h + m * fine * .025 + s * (.04 + fine * .03)
def edges(t):
    x, a, b = attr(t, "loc", out="Vector").split(); p, q, r = attr(t, "half", out="Vector").split(); i, j, k = p - x.abs(), q - a.abs(), r - b.abs(); return x, a, b, i, i + j + k - i.min(j).min(k) - i.max(j).max(k), attr(t, "own", out="Fac"), attr(t, "tint")
def rounded(e, r): q = 1. - (e / r).min(1.); return q * q * r * .55
def timber_(planks=0.):
    def make(t):
        x, a, b, end, e, o, c = edges(t); s = o * 97.3; seam = None
        if planks: q = a / planks + 40.; f = q.fract(); s = s + (q - f) * 13.7; o = ((q - f) * .6180339 + o).fract(); seam = 1. - smooth(t, 0., .05, f.min(1. - f))
        w1 = noise(t, vec(t, x * .9 + s, a * 2.2 + s, b * 2.2), 1., 2, .5); long = noise(t, vec(t, x * .34 + s, a * 13. + s, b * 13.), 1., 5, .7); fib = noise(t, vec(t, x * 2.6 + s, a * 95., b * 95.), 1., 2, .6); u, v = a + (o - .5) * .5, b + ((o * 7.31).fract() - .5) * .4
        g = (((u * u + v * v) ** .5 + w1 * .07) * 52.).fract(); late = smooth(t, .4, .92, g) * (1. - smooth(t, .93, 1., g)); crack = (1. - smooth(t, 0., .024, (noise(t, vec(t, x * .5 + s * 2., a * 7. + s, b * 7.), 1., 3, .55) - .5).abs())) * smooth(t, .44, .6, w1)
        K = vec(t, x * 1.3 + s, a * 3.2 + s, b * 3.2); knot = (1. - smooth(t, .04, .17, cellular(t, K))) * smooth(t, .5, .55, cellular(t, K, out="Color").split()[0]); tone = (.55 + .55 * o) * (.5 + long) * (1. - late * .34) * (.84 + .32 * fib)
        c = mix(t, smooth(t, .5, .75, noise(t, vec(t, x * .5 + s, a, b), 1.7, 3, .6)) * .5, c * tone, vec(t, .2, .19, .17) * tone); c = mix(t, knot * .8, c, c * .25); c = mix(t, (1. - smooth(t, 0., .03, e + (long - .5) * .06)) * .65, c, c * 1.7 + .02); c = c * (1. - crack * .82) * (.62 + .38 * smooth(t, 0., .35, end)); h = long * .006 + fib * .0014 - late * .0014 - crack * .011 - rounded(e, .014) - knot * .003
        if planks: c = c * (1. - seam * .85); h = h - seam * .014
        c, k, h = aged(t, c, .74 - late * .14, h); return pbr(t, c, k, h, spec=.35)
    return make
def lacquer_(t):
    x, a, b, end, e, o, c = edges(t); s = o * 97.3; P, up = where_(t); big, long = noise(t, P, 1.1, 5, .65), noise(t, vec(t, x * .5 + s, a * 14. + s, b * 14.), 1., 4, .65); chip = smooth(t, .565, .6, noise(t, vec(t, x * 3.4 + s, a * 11. + s, b * 11.), 1., 5, .68) * .8 + (1. - smooth(t, 0., .07, e)) * .2 + (1. - smooth(t, 0., .3, end)) * .05)
    c = mix(t, smooth(t, .3, .9, up) * .3, c * (.6 + big * .75) * (.85 + long * .3), c * .7 + .06); c = mix(t, chip, c, vec(t, .15, .09, .05) * (.4 + long * 1.2)); c, k, h = aged(t, c, .26 + big * .22 + chip * .45, long * .0016 - chip * .0022 - rounded(e, .012), .55, .8, .4); return pbr(t, c, k, h, coat=(1. - chip) * .25, spec=.5)
def lichen(t, P, c, much=1.):
    g = noise(t, P, 5.2, 4, .65); d1, d2 = (cellular(t, P + (vec(t, g, g, g) - .5) * .22, k) for k in (1.9, 3.3)); w = noise(t, P, .8, 3, .6); c = mix(t, (1. - smooth(t, .2, .27, d1 + (g - .5) * .55)) * smooth(t, .46, .56, w) * .75 * much, c, mix(t, g, (.2, .23, .15), (.55, .57, .46))); return mix(t, (1. - smooth(t, .13, .19, d2 + (g - .5) * .5)) * smooth(t, .5, .6, 1.02 - w) * .75 * much, c, mix(t, g, (.24, .12, .012), (.55, .33, .06)))
def stone_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); g, sp = noise(t, P, 1.7, 6, .7), noise(t, P, 42., 2, .7); pit = 1. - smooth(t, .1, .42, cellular(t, P, 15.)); vein = 1. - smooth(t, 0., .02, (noise(t, P, .9, 4, .6) - .5).abs()); c = c * (.55 + .6 * o) * (.42 + g * 1.05) * (.72 + sp * .56); c = mix(t, (1. - smooth(t, 0., .05, e + (g - .5) * .1)) * .45, c, c * 1.6 + .02) * (1. - vein * .22); c = lichen(t, P, c, .7)
    c, k, h = aged(t, c, .86 - sp * .15, g * .035 + sp * .003 - pit * .007 - vein * .003 - rounded(e, .035), .9); return pbr(t, c, k, h, spec=.4)
def plaster_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); cloud, f = noise(t, P, .9, 6, .66), noise(t, P, 22., 3, .7); w = noise(t, P, 1.6, 3, .55); crack = (1. - smooth(t, 0., .012, cellular(t, P + vec(t, w, cloud, w) * .7, .55, "DISTANCE_TO_EDGE"))) * smooth(t, .46, .58, cloud); fallen = smooth(t, .635, .66, cloud * .75 + w * .3 + (1. - smooth(t, 0., .12, e)) * .06)
    c = c * (.7 + cloud * .5) * (.93 + f * .14); c = mix(t, smooth(t, .5, .8, w) * .3, c, c * vec(t, .86, .74, .55)); c = mix(t, fallen * .85, c, vec(t, .25, .17, .1) * (.6 + f * .8)) * (1. - crack * .65); c, k, h = aged(t, c, .9, cloud * .008 + f * .0012 - crack * .004 - fallen * .012 - rounded(e, .02), .35, .75); return pbr(t, c, k, h, spec=.25)
def claytile_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); g, f = noise(t, P, 5., 5, .68), noise(t, P, 38., 2, .7); c = c * (.42 + 1.05 * o) * (.55 + g * .9); c = mix(t, smooth(t, .52, .72, g) * .3, c, c * 1.3 + .035); c = lichen(t, P * 1.4, c, .22) * (.5 + .5 * smooth(t, 0., .1, b + .08)); c, k, h = aged(t, c, .4 + g * .3, g * .004 + f * .0008, .5, .8, .7); return pbr(t, c, k, h, spec=.6, coat=.08)
def metal_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); g, f = noise(t, P, 2.6, 6, .7), noise(t, P, 24., 3, .7); p = smooth(t, .5, .68, g + (f - .5) * .2); c = mix(t, p * .75, c * (.65 + .7 * f), mix(t, f, (.03, .1, .075), (.18, .34, .27))); c, k, h = aged(t, c, .28 + p * .45 + f * .12, f * .002 + p * .002 - rounded(e, .01), .3, .6, .3); return pbr(t, c, k, h, metal=1. - p * .8, spec=.5)
def bamboo_(t):
    x, a, b, end, e, o, c = edges(t); s = o * 41.; q = (x / .42 + s).fract(); n = 1. - smooth(t, 0., .035, (q - .5).abs()); band = 1. - smooth(t, 0., .12, (q - .56).abs()); f = noise(t, vec(t, x * 1.4 + s, a * 60., b * 60.), 1., 3, .65); m = noise(t, vec(t, x * .8 + s, a * 9., b * 9.), 1., 4, .65); c = mix(t, smooth(t, .35, .75, o * .6 + m * .5), c, c * vec(t, .62, .86, .42)) * (.6 + .5 * o) * (.7 + .6 * f); c = mix(t, band * .45, c, c + .1) * (1. - n * .6); c, k, h = aged(t, c, .42 + m * .2, n * .006 + f * .001, .5, .7, .5); return pbr(t, c, k, h, spec=.5, coat=.12)
def rope_(t): x, a, b, end, e, o, c = edges(t); q = ((x * 46. + b._m("ARCTAN2", a) * 1.5).sin() * .5 + .5); f = noise(t, vec(t, x * 70., a * 40., b * 40.), 1., 2, .7); c, k, h = aged(t, c * (.4 + q * .75) * (.65 + f * .7), .9, q * .012 + f * .003, .4); return pbr(t, c, k, h, spec=.15, sheen=.2)
def cloth_wov(t): x, a, b, end, e, o, c = edges(t); P, up = where_(t); w = (x * 700.).sin() * (a * 700.).sin(); g = noise(t, P, 3.2, 4, .6); c, k, h = aged(t, c * (.68 + g * .6) * (.92 + w * .08), .85, g * .02 + w * .0004, .1, .7); return pbr(t, c, k, h, spec=.15, sheen=.35)
def paper_(ribs=False):
    def make(t):
        x, a, b, end, e, o, c = edges(t); P, up = where_(t); g = attr(t, "glow", out="Fac"); fibre, cloud = noise(t, vec(t, x * 26. + o * 50., a * 26., b * 9.), 1., 4, .72), noise(t, P, 1.7, 3, .6); k = (.45 + .75 * o) * (.62 + .76 * cloud) * (.8 + .4 * fibre)
        if ribs: k = (.72 + .4 * fibre) * (.35 + .65 * smooth(t, .05, .3, ((x / .05).fract() - .5).abs()))
        else: k = k * (.45 + .55 * smooth(t, 0., .16, e))
        return pbr(t, c * (1. - smooth(t, .3, .8, g) * .85) * (.75 + .4 * fibre), .8, fibre * .001, spec=.2, emit=c * (g * k))
    return make
def bark_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); s = o * 40.; w = noise(t, vec(t, x * .7 + s, a * 1.4, b), 1., 4, .6); p = noise(t, vec(t, x * .55 + s, a * 7. + w * 2.4, b), 1., 6, .72); r = (p - .5).abs() * 2.; fur = 1. - smooth(t, .02, .2, r); f = noise(t, vec(t, x * 5. + s, a * 60., b), 1., 3, .7); c = c * (.4 + 1.1 * r) * (.62 + .76 * f) * (.7 + w * .6) * (1. - fur * .7); c = lichen(t, P, c, .7); c, k, h = aged(t, c, .92, r * .05 - fur * .05 + f * .006, 1.4); return pbr(t, c, k, h, spec=.2)
def glaze_(t):
    x, a, b, end, e, o, c = edges(t); P, up = where_(t); g, f = noise(t, vec(t, x * 9. + o * 30., a * 9., b * 9.), 1., 4, .65), noise(t, P, 60., 2, .7); c, k, h = aged(t, c * (.6 + .5 * o) * (.55 + g * .9), .16 + g * .22, g * .002 + f * .0004, .1, .5, .2); return pbr(t, c, k, h, coat=.3, spec=.55)
def straw_(t):
    x, a, b, end, e, o, c = edges(t); s = o * 60.; f, g = noise(t, vec(t, x * 3. + s, a * 85., b * 85.), 1., 4, .75), noise(t, vec(t, x * .8 + s, a * 11., b * 11.), 1., 4, .7); c, k, h = aged(t, c * (.35 + f * 1.1) * (.55 + g * .9), .88, f * .012 + g * .012, .7); return pbr(t, c, k, h, spec=.2)
SKINS = {n: material("Skin " + n, m) for n, m in dict(wood=timber_(), planks=timber_(.21), lacquer=lacquer_, stone=stone_, plaster=plaster_, tile=claytile_, metal=metal_, bamboo=bamboo_, rope=rope_, cloth=cloth_wov, paper=paper_(), lantern=paper_(True), bark=bark_, glaze=glaze_, straw=straw_).items()}
def kind_of(tint, glow, sheet=False):
    """Which surface a colour stands for."""
    if np.max(glow) > .05: return "paper"
    if isinstance(tint, str) and tint.lower() in ("#c9ad74", "#2c2a2c"): return "rope" if tint.lower() == "#c9ad74" else "metal"     # ROPE and IRON by name
    c = np.asarray(C_(tint) if isinstance(tint, str) else tint, float).reshape(-1, 3).mean(0); s = np.clip(c, 0, 1) ** (1 / 2.2); hi, lo = s.max(), s.min(); sat = (hi - lo) / (hi + 1e-6); import colorsys; h = colorsys.rgb_to_hsv(*s)[0]
    if hi < .17: return "lacquer"
    if sat < .2: return "plaster" if hi > .7 else "stone"
    if (h < .028 or h > .94) and sat > .58: return "cloth" if sheet else "lacquer"
    if .17 < h < .42: return "bamboo"
    if h < .17: return "planks" if sheet else "wood"
    return "cloth" if sheet else "lacquer"
