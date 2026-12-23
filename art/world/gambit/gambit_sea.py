# The sea of cloud. Sixteen thin sheets lie one above the other, all torn by the same noise and the upper ones most, so the tops stay as soft as vapour.
# Rock goes under sheet by sheet, and takes on the cloud's own colour as it nears the surface.
SEA = -1860., 2610., -630., 3120.
FLUFF, SHEETS = 36., 6 if QUICK else 16

def swell():
    """How high the cloud stands everywhere: long waves, heaps upon heaps, the saddle under the sun and the hollow behind the navy fort."""
    def f(X, Y):
        x, y = (X * .96 + Y * .28) / 196., (Y * .96 - X * .28) / 196.
        b = fbm2(x * .48, y * 1.23, 3, 15); w = fbm2(x * .85, y * .9, 2, 22); a = fbm2(x * 1.35 + .6 * b, y * 1.76 + .6 * w, 2, 28)
        z = 48. + 101. * np.clip(.105 + .66 * ss(-.63, .63, b) + .34 * ss(-.53, .56, a) + w * .19, -.16, 1.28)
        heap = 0.
        for o, (size, high) in enumerate(((176., 37.), (83., 21.), (39., 11.), (18., 4.5))):
            u, v = X / size + fbm2(X / size * .7, Y / size * .7, 3, 50 + o) * .8, Y / size + fbm2(X / size * .7, Y / size * .7, 3, 60 + o) * .8
            heap = heap + ((1. - np.minimum(cells2(u, v, 70 + o, .95)[0] * 1.12, 1.) ** 2) - .56) * high
        z = z + heap; hump = np.exp(-((X + 132) / 212) ** 2 - ((Y - 206) / 177) ** 2); z = z + hump * (104. - (z - 102.) * .68)
        z = z - 44. * np.exp(-((X + 163) / 93.) ** 2 - ((Y - 132) / 76.) ** 2)
        return z - (z - 16.) * ss(.22, .86, np.exp(-((X - 351) / 114) ** 2 - ((Y - 547) / 139) ** 2))
    return Land(SEA, 14. if QUICK else 6., f)

def sunlit(L):
    """Low sun over the heaps: long soft shadows, and hollows that see little of the sky."""
    d = heading(*SUN); flat = math.hypot(d[0], d[1]); open_ = np.ones_like(L.Z)
    for l in (9., 17., 31., 55., 96., 168., 290.):
        gap = L.Z + l * d[2] / flat * 1.6 - L.at(L.X + d[0] / flat * l, L.Y + d[1] / flat * l); open_ = np.minimum(open_, ss(-.34 * l, .16 * l, gap))
    gy, gx = np.gradient(blur(L.Z, 1), L.step); face = (-(gx * d[0] + gy * d[1]) + d[2]) / np.sqrt(1 + gx * gx + gy * gy); sky_ = sum(ss(-r_ * .32, r_ * .3, L.Z - blur(L.Z, max(1, int(r_ / L.step)))) for r_ in (22., 60., 150.)) / 3.
    return np.clip(.62 * blur(open_, 1) * ss(-.5, .62, face) + .56 * sky_ - .1, 0, 1)

def torn(t, p):
    """How far the vapour reaches up through the sheets here, from 0 to 1, drifting and changing."""
    T = now(t)["time"]; q = p - vec(t, T * 7.2, T * 2.6, T * 1.1); wide = noise(t, q * (1., 1., 1.5), .021, 4, .56); fine = noise(t, q * (1., 1.25, 1.7) - vec(t, T * 2., 0., T * .5), .092, 5, .63)
    return smooth(t, .3, .72, wide) * .78 + (fine - .5) * .95 + .1, wide, fine

def shade(t, k, up, fine):
    """Peach where the sun reaches, periwinkle in the hollows, and gold where thin cloud stands before the sun."""
    q = now(t); eye = node(t, "ShaderNodeNewGeometry", "Incoming", True) * -1.; ahead = eye.dot(q["sun"]).max(0.) ** 7.
    g = (k * .86 + up * .3 - .1 + (fine - .5) * .42).sat(); c = mix(t, smooth(t, .3, .92, g), mix(t, smooth(t, 0., .42, g), C_("#45438f"), C_("#a48bcf")), C_("#ffe8d0"))
    return _air_fog(t, c + q["glow"] * (ahead * (.12 + up * .5) + g ** 4. * .1), q)

def sea():
    L = swell(); k = sunlit(L); said("The swell", L.Z.shape, np.round(np.percentile(L.Z, (2, 50, 98))))
    def spread(a, b, lo, hi, fine, wide):
        """Points close together where the camera goes, and ever further apart away from it."""
        s = [lo]; grow = 1.045
        while s[-1] < hi: s.append(s[-1] + fine)
        g = fine
        while s[-1] < b: g = min(g * grow, wide); s.append(s[-1] + g)
        g = fine
        while s[0] > a: g = min(g * grow, wide); s.insert(0, s[0] - g)
        return np.clip(np.array(s), a, b)
    X, Y = np.meshgrid(spread(SEA[0], SEA[1], -460., 640., 9. if QUICK else 4.2, 34.), spread(SEA[2], SEA[3], -90., 820., 9. if QUICK else 4.2, 34.)); Z, K = L.at(X, Y), L.sample(k, X, Y); n, m = X.shape; V, F, A = [], [], []
    for i in range(SHEETS): u = i / (SHEETS - 1); V.append(np.stack([X, Y, Z + FLUFF * u + (fbm2(X / 47., Y / 47., 2, 300 + i) * 2.6 * FLUFF / (SHEETS - 1) if i else 0.)], -1).reshape(-1, 3)); F.append(grid(n, m)[:, ::-1] + i * n * m); A.append(np.full(n * m, u))
    def make(t):
        p, _ = where_(t); s = attr(t, "s", out="Fac"); top, wide, fine = torn(t, p)
        # Each ray sees the sheets a little higher or lower, so their edges melt into each other.
        dice = t.nodes.new("ShaderNodeTexWhiteNoise"); put(t, dice.inputs["Vector"], p * 917.3); d = E(t, dice.outputs["Value"]) - .5
        a = smooth(t, -.34, .34, top - s + d * (2. / (SHEETS - 1))) * (.42 if SHEETS > 8 else .72)
        # A sheet seen edge-on would end in a line, so it thins out as it turns away.
        g = t.nodes.new("ShaderNodeNewGeometry"); a = a * smooth(t, .04, .36, E(t, g.outputs["Normal"], True).dot(E(t, g.outputs["Incoming"], True)).abs()); a = a.max(1. - smooth(t, 0., .02, s))
        return _air_lace(t, shade(t, attr(t, "k", out="Fac"), s, fine), a)
    o = mesh("The white sea", np.concatenate(V), np.concatenate(F), bare("Peach and periwinkle", make), True, None, {"s": np.concatenate(A), "k": np.tile(K.ravel(), SHEETS)}); _air_eye(o, True); ASK["depth"] = max(ASK["depth"], 72); said("The white sea", o)
    # What the solid things need to know about it: its height and its light, as a map seen from above.
    h, w = L.Z.shape; im = bpy.data.images.new("Where the cloud lies", w, h, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.stack([L.Z / 512., k, k * 0, k * 0 + 1], -1).astype("f4").ravel()); im.update()
    t = air; out = next(v for v in t.nodes if v.type == "GROUP_OUTPUT"); was = out.inputs[0].links[0].from_socket; p, _ = where_(t); x, y, z = p.split()
    tx = t.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.extension = "EXTEND"; put(t, tx.inputs["Vector"], vec(t, (x - SEA[0]) * (1 / (SEA[1] - SEA[0])), (y - SEA[2]) * (1 / (SEA[3] - SEA[2])), 0.)); r, g, _ = E(t, tx.outputs[0], True).split(); top, wide, fine = torn(t, p)
    a = 1. - smooth(t, 0., 1., (z - r * 512. - FLUFF * .1) * (1 / (FLUFF * 1.15)) - (top - .5) * .85); a = a * node(t, "ShaderNodeLightPath", "Is Camera Ray"); e = t.nodes.new("ShaderNodeEmission"); put(t, e.inputs[0], shade(t, g, .45, fine)); x_ = t.nodes.new("ShaderNodeMixShader"); put(t, x_.inputs[0], a.sat()); t.links.new(was, x_.inputs[1]); t.links.new(e.outputs[0], x_.inputs[2]); t.links.new(x_.outputs[0], out.inputs[0])
    return L
