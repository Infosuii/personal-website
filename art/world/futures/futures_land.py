# ================================================================ the shape of the bowl
ROW = np.array([(-14, 64, .9), (-14.6, 80, 2.), (-10, 100, 4.8), (1, 121, 9.6), (18, 138, 17), (41, 149, 26.5), (68, 153, 36)], float)      # the foot of the ninety stones
CREST = bend_(np.vstack([[(-13, 56, .3)], ROW, [(97, 149, 45), (124, 138, 58)]]), 300)
RIM = bend_(np.array([(126, 226, 50), (134, 170, 55), (136, 118, 65), (132, 60, 72), (124, 16, 75), (118, -40, 79), (86, -110, 82), (0, -164, 86), (-100, -176, 80)], float), 300)
GULLY = bend_(np.array([(124, 17, 74.5), (104, 22, 61), (82, 22, 43), (60, 17, 26), (44, 17, 12.5), (30, 17, 4.4), (20, 13.4, 1.9)], float), 200)          # the couloir, down to the gate
TIP = bend_(np.array([(66, 15, 27), (46, 17.4, 11), (31, 17, 4), (21, 13.6, 1.8), (14, 11.6, 1.1), (10.4, 10.8, .8)], float), 120)            # the point of land the gate stands on
smax = lambda a, b, k: (lambda h: a * (1 - h) + b * h + k * h * (1 - h))(np.clip(.5 + .5 * (b - a) / k, 0, 1))
def beside(X, Y, C):
    """For every place: the nearest point of a path, how far it is, and how far to the path's right."""
    d = np.gradient(C[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; x, y = X.ravel().astype("f4"), Y.ravel().astype("f4"); D, I = np.empty(len(x), "f4"), np.empty(len(x), int); c = C[:, :2].astype("f4")
    for a in range(0, len(x), 30000): q = (x[a:a + 30000, None] - c[None, :, 0]) ** 2 + (y[a:a + 30000, None] - c[None, :, 1]) ** 2; i = q.argmin(1); I[a:a + 30000] = i; D[a:a + 30000] = np.sqrt(q[np.arange(len(i)), i])
    return I.reshape(X.shape), D.reshape(X.shape), ((x - C[I, 0]) * d[I, 1] - (y - C[I, 1]) * d[I, 0]).reshape(X.shape)
def spine(X, Y, C, front, back, ledge=1.5, pf=2.1, pb=1.4):
    """A ridge: how high the ground is on either side of a path that climbs. The front, to the right of the path, is hollow like a wave."""
    I, D, side = beside(X, Y, C); z = C[I, 2]; e = np.maximum(D - ledge, 0); return np.where(side > 0, z * np.clip(1 - e / front(z), 0, 1) ** pf, z * np.clip(1 - e / back(z), 0, 1) ** pb)
wind2 = lambda X, Y: (X * WIND[0] + Y * WIND[1], Y * WIND[0] - X * WIND[1])                     # along the wind, across it
def ground(X, Y):
    """The whole bowl. The lake bed lies under 0."""
    X, Y = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float)); a, b = wind2(X, Y); big = fbm2(X / 58, Y / 58, 5, 8)
    w = spine(X, Y, CREST, lambda z: 6 + z * 1.65, lambda z: 6 + z * 1.05, 1.3 + 0.); r = spine(X, Y, RIM, lambda z: z * 1.3, lambda z: z * 2.1, 1.2, 1.55, 1.2); far = 10 * ss(128, 182, Y + .1 * X + 26 * fbm2(X / 70, Y / 70, 3, 4)) * ss(60, 0, X) + 105 * ss(-112, -330, X + .22 * Y + 40 * fbm2(X / 90, Y / 90, 4, 6)) ** 1.25
    z = smax(smax(w, r, 7.) - 1.75, far, 5.) - 1.25; rib = ridge3(X / 46, Y / 46, 0 * X + 3, 5, 12) - .55; z = z + (big * 7 + rib * 13) * ss(9, 46, z) * ss(3, 16, np.hypot(np.minimum(beside(X, Y, CREST)[1], 99), 0)); I, D, side = beside(X, Y, GULLY); g = GULLY[I, 2] - 1.2 + np.maximum(D - 3.4, 0) ** 1.5 * .9; z = np.where(D < 40, np.minimum(z, smax(g, z - 6, 3.)), z)
    I, D, _ = beside(X, Y, TIP); z = np.maximum(z, (TIP[I, 2] + .6) * np.clip(1 - np.maximum(D - 4.6, 0) / (3. + TIP[I, 2] * 1.5), 0, 1) ** 1.6 + .2); live = np.clip(z / 3, 0, 1); return z + (fbm2(a / 15, b / 4.6, 5, 21) * .75 + fbm2(a / 4.5, b / 1.5, 3, 25) * .13) * live - 2.6 * (1 - ss(0., 1.6, z))

# ---------------------------------------------------------------- the mountains round it
CHAINS = (("range1", (-1000, 1950), 560, 640, 78), ("range0", (1080, 1900), 560, 760, 97), ("range2", (-2700, 3300), 760, 1050, 70), ("range2", (2500, 3600), 760, 1000, 110), ("range0", (-300, 5600), 620, 300, 8))
def relief_at(x, y, name, at, unit_, high, yaw):
    """A worn mountain chain from the shop's maps, laid down anywhere and asked for its height and the depth of its gullies."""
    q = np.load(f"{HERE}/data/relief/{name}.npz"); q = q["z"], q["h"]; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); n, m = q[0].shape; u, v = ((x - at[0]) * c + (y - at[1]) * s) / unit_ / 9 + .5, ((y - at[1]) * c - (x - at[0]) * s) / unit_ / 5.4 + .5; ok = (u > 0) & (u < 1) & (v > 0) & (v < 1); i, j = np.clip(u * (m - 1), 0, m - 1.01), np.clip(v * (n - 1), 0, n - 1.01); a, b = i.astype(int), j.astype(int); f, g = i - a, j - b
    return [np.where(ok, (A[b, a] * (1 - f) + A[b, a + 1] * f) * (1 - g) + (A[b + 1, a] * (1 - f) + A[b + 1, a + 1] * f) * g, 0) * k for A, k in zip(q, (high, 1.))]
def valley(x, y):
    c = np.interp(y, (200, 800, 1500, 2600, 5000), (-90, -130, -60, -40, -100))
    # Keep the glacial floor bounded: the old quadratic swallowed the actual
    # relief maps at the sides of the picture.
    return 11 + 34 * ss(200, 1200, y) + 50 * ss(1000, 3200, y) + 65 * ss(100, 1200, np.abs(x-c))
def far_land(name, mat, cols=1100, rows=360, near=235., far=7600., wide=(-106., 64.)):
    """The land beyond the lake on a fan of points: as fine to the eye close by as far away."""
    cols = int(cols * (wide[1] - wide[0]) / 128); A, R = np.meshgrid(np.radians(np.linspace(*wide, cols)), near * (far / near) ** np.linspace(0, 1, rows)); x, y = R * np.sin(A), R * np.cos(A); z, flow = np.full(x.shape, -60.), np.zeros(x.shape)
    for ch in CHAINS: h, f = relief_at(x, y, *ch); h = h - 40; flow = np.where(h > z, f, flow); z = np.maximum(z, h)
    high = ss(20, 160, z); z = z + (np.asarray(ridge3(x / 110, y / 110, z / 140, 5, 5)) - .5) * 70 * high + fbm2(x / 38, y / 38, 4, 9) * 15 * high; g = valley(x, y); crev = np.asarray(ridge3(x / 60, (y + x * x / 700) / 17, 0 * x, 4, 9)); g = g - 9 * ss(.72, .95, crev) * ss(200, 500, y) * (1 - ss(900, 1700, y)); Z = smax(z, g, 24.) - 260 * ss(6000, 7600, R)
    # The inner edge of the mountain fan runs under the bowl. Let the glacier
    # climb out of it gradually, so we never see the underside of a relief map.
    apron = ss(near,near+165.,R)
    Z = -6. + (g+6.)*apron + (Z-g)*ss(near,near+470.,R)
    crest_spray(x,y,Z)
    return skin(name, np.stack([x, y, Z], -1), mat, {"flow": np.clip(flow / 9 * .8 + .4, 0, 1), "ice": ss(6, -10, z - g), "tall": np.clip(Z / 500, 0, 1)}, True)
def range_():
    """Far slopes: snow packed into the flutes, black ribs between them, and down in the valley old ice striped with rubble."""
    def make(t):
        P, up = where_(t); g = t.nodes.new("ShaderNodeNewGeometry"); nz = E(t, g.outputs["Normal"], True).split()[2]; f, i, h = attr(t, "flow", out="Fac"), attr(t, "ice", out="Fac"), attr(t, "tall", out="Fac"); a, b, d = noise(t, P, .006, 5, .6), noise(t, P, .035, 7, .68), noise(t, P, .16, 6, .7); lie = nz + (b - .5) * .5 + (d - .5) * .22 + (.5 - f) * .34 + (a - .5) * .2; lay = smooth(t, .54, .68, lie); c = mix(t, smooth(t, .4, .65, d), C_("#0b0d1e"), C_("#262540")); c = mix(t, lay, c, mix(t, b, C_("#8b9bd2"), C_("#c5d0f2"))); x, y, z = P.split(); run = noise(t, vec(t, x * .022 + (y * .0021).sin() * 1.1, y * .0011, 0.), 1., 6, .6); s = mix(t, smooth(t, .52, .66, run) * .8, mix(t, noise(t, P, .05, 5, .7), C_("#4f86b4"), C_("#b9cdee")), C_("#1d1d30"))
        return surface(t, mix(t, i, c, s), .75, b * .8 + d * .25, .7, 3., .25)
    return make

# ================================================================ rock, snow and ice
def alp_():
    """Mountainside: snow wherever it can lie, black rock where it is too steep, and a dust of snow on every ledge."""
    snow = snow_(1.)
    def make(t):
        P, up = where_(t); g = t.nodes.new("ShaderNodeNewGeometry"); nz = E(t, g.outputs["Normal"], True).split()[2]; big, mid, fine = noise(t, P, .05, 5, .6), noise(t, P * (1., 1., .6), .32, 7, .68), noise(t, P * (1., 1., .7), 2.3, 7, .7); x, y, z = P.split(); beds = noise(t, vec(t, x * .05, y * .05, z * .9 + big * 6.), 1., 5, .66); crack = smooth(t, 0., .045, (noise(t, P * (1., 1., .22), .5, 6, .6) - .5).abs())
        c = mix(t, smooth(t, .35, .65, mid * .6 + fine * .4), C_("#0f1020"), C_("#34334a")); c = mix(t, smooth(t, .5, .7, beds) * .6, c, C_("#544d62")) * (.35 + .65 * crack); rock_ = pbr(t, c, .78, mid * .7 + fine * .16 + beds * .3 - (1. - crack) * .2, spec=.4)
        lie = nz + (mid - .5) * .34 + (fine - .5) * .2 + (big - .5) * .12; m = t.nodes.new("ShaderNodeMixShader"); put(t, m.inputs[0], smooth(t, .6, .7, lie)); t.links.new(rock_, m.inputs[1]); t.links.new(snow(t), m.inputs[2]); return m.outputs[0]
    return make
def ice_():
    """Black lake ice, clear to its bed: white fractures that go down into it, strings of trapped bubbles, a skin polished by the wind."""
    def make(t):
        P, up = where_(t); I = node(t, "ShaderNodeNewGeometry", "Incoming", True); ix, iy, iz = I.split(); down = vec(t, ix, iy, 0.) * (-1. / (iz + .16)); a, b = float(WIND[0]), float(WIND[1]); far = node(t, "ShaderNodeCameraData", "View Distance"); near = 1. - smooth(t, 19., 44., far); dust = attr(t, "dust", out="Fac"); white = 0.
        big, mid, fine = noise(t, P, .05, 4, .55), noise(t, P, .4, 5, .6), noise(t, P, 5., 5, .7)
        def crack(q, s, w, seed): k = q * s + (noise(t, q * s * 1.6 + seed, 1., 4, .62, 1) - .5) * .55 + seed; e = cellular(t, k, 1., "DISTANCE_TO_EDGE"); return 1. - smooth(t, 0., w, e)
        for i,dz in enumerate((0.,.018,.044,.082,.134,.194)):
            q = P + down*dz
            line = crack(q,.1,(.0032,.0039,.006,.008,.011,.014)[i],3.1)
            broken = smooth(t,.32,.57,noise(t,q,1.+i*.42,3,.6))
            white = white + line*(.65,.20,.115,.067,.042,.024)[i]*broken
        for i in range(3):
            q = P + down*(.027*i)
            white = white + crack(q,.36,.005+.002*i,8.4)*(.35,.105,.05)[i]*smooth(t,.46,.62,big)*near
        white = white + crack(P, 1.5, .012, 5.7) * .12 * smooth(t, .5, .66, mid) * near
        # Each trapped air column recurs at several depths, offset in parallax.
        for i, dz in enumerate((.024,.068,.132,.22,.325)):
            q = P + down*dz + vec(t, dz*.13, dz*.08, 0.)
            q = vec(t, q.split()[0], q.split()[1], 1.2)
            k = cellular(t,q,1.65,out="Color").split()
            d = cellular(t,q,1.65)
            R = (.026 + .107*k[0])*(1.-.105*i)
            rim = smooth(t, .48,.9,d/R)
            air = (1.-smooth(t,.77,1.15,d/R))*(.33+.67*rim)
            white = white + air*smooth(t,.73,.89,k[1])*(.72-.092*i)*near
        c = mix(t, smooth(t, .35, .7, big), C_("#02050b"), C_("#03141e")); c = mix(t, (white * (.6 + .8 * fine)).sat(), c, C_("#b8d6ee")); frost = smooth(t, .2, .9, dust + (fine - .5) * .9 + (mid - .5) * .4); c = mix(t, frost * .85, c, C_("#c3d0ec"))
        h = noise(t, P * (1., 1.6, 1.), .55, 3, .5) * .006 + white * .0025 + fine * .0006 + frost * .01; body = pbr(t, c, .55, h, spec=.3, emit=vec(t,.16,.35,.51) * (white * near * (1.-frost) * .7)); gl = t.nodes.new("ShaderNodeBsdfGlossy"); put(t, gl.inputs["Color"], (.93, .97, 1.)); put(t, gl.inputs["Roughness"], .02 + .05 * smooth(t, .4, .75, mid) + frost * .5); n = t.nodes.new("ShaderNodeBump"); put(t, n.inputs["Height"], h); n.inputs["Strength"].default_value = .55; n.inputs["Distance"].default_value = 1.; t.links.new(n.outputs[0], gl.inputs["Normal"])
        face = node(t, "ShaderNodeLayerWeight", "Facing"); x = t.nodes.new("ShaderNodeMixShader"); put(t, x.inputs[0], ((.054 + .9 * face ** 3.55) * (1. - frost * .85) * (1. - white * .45).max(0.)).sat()); t.links.new(body, x.inputs[1]); t.links.new(gl.outputs[0], x.inputs[2]); return x.outputs[0]
    return make

# ================================================================ sky fire
def aurora_(t):
    """Thin rays in a luminous curtain, dissolving upward into the night."""
    u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split()
    T = now(t)["time"]
    k, long = attr(t, "k", out="Fac"), attr(t, "long", out="Fac")
    ray = noise(t, vec(t, u*12 + T*.04, v*.15, 2.), 1., 5, .68)
    hair = noise(t, vec(t, u*75 - T*.11, v*.35, 7.), 1., 3, .62)
    broad = noise(t, vec(t, u*1.7, T*.06, 3.), 1., 3, .55)
    foot = .018 + (ray-.5)*.018
    q = (v-foot) / (long*(.75+.6*ray))
    fade = smooth(t, 0., .035, v-foot) * (q*-4.1).exp() * (1-smooth(t,.7,1.,v))
    threads = .10 + 1.3*smooth(t,.34,.76,.62*ray+.38*hair)
    body = fade * threads * (.45 + .75*broad) * k
    c = mix(t, smooth(t,.055,.31,q), C_("#32ff99"), C_("#1ec8cd"))
    c = mix(t, smooth(t,.25,.7,q), c, C_("#8042e8"))
    p = node(t, "ShaderNodeLightPath", "Is Camera Ray") + node(t, "ShaderNodeLightPath", "Is Glossy Ray")
    x = t.nodes.new("ShaderNodeAddShader")
    t.links.new(emit(t, c, body*p.sat()), x.inputs[0])
    t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], x.inputs[1])
    return x.outputs[0]
def curtain(name, path, high=.5, far=15000., over=(24, 80), fine=900):
    """path: (azimuth, height, brightness, length of the rays)… along the foot of a curtain; its rays run together at over."""
    Q = bend_(np.array(path, float), fine); B, Z = np.array([heading(a, e) for a, e in Q[:, :2]]), heading(*over); m = 22; v = np.linspace(0, 1, m)[:, None, None] ** 1.3; V = B[None] * (1 - v * high) + Z * v * high; V /= np.linalg.norm(V, axis=2)[..., None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))] * 57.3 / 8; full = lambda a: np.broadcast_to(a, (m, fine))
    o = mesh(name, (V * far).reshape(-1, 3), grid(m, fine), bpy.data.materials.get("Aurora") or bare("Aurora", aurora_), True, np.stack([full(l), full(v[..., 0])], -1).reshape(-1, 2), {"k": full(Q[:, 2]).ravel(), "long": full(Q[:, 3]).ravel()}); o.visible_shadow = o.visible_diffuse = False; return o
def volcano(name, mat):
    """The old cone, cut by radial gullies and a small summit caldera."""
    a, r = np.meshgrid(np.linspace(0, math.tau, 721), np.linspace(.001, 1., 320))
    radius = 5100 * r
    x = -1180 + radius * np.cos(a)
    y = 8300 + radius * np.sin(a)
    # Warp the drainage downhill. Secondary cuts branch as the flank broadens.
    ca, sa = np.cos(a), np.sin(a)
    warp = fbm2(x/490, y/490, 4, 104)
    angle = a + .085*warp + .23*r*np.sin(4*a+.6)
    u, v = np.cos(angle), np.sin(angle)
    primary = np.abs(fbm2(4.4*u + r*3.7, 4.4*v - r*1.7, 3, 29))
    branch = np.abs(fbm2(10*u + 5*r, 10*v + r*8, 3, 9))
    snowfield = ss(-.31,.26, fbm2(x/640,y/640,4,174))
    ridge = np.exp(-8*primary) * (.3 + .7*snowfield)
    fork = np.exp(-11*branch) * ss(.07,.31,r) * (.9 - .6*snowfield)
    envelope = ss(.025,.115,r) * (1-ss(.52,.92,r))
    rim = .037 + .006*np.sin(5*a) + .004*np.sin(9*a+.4)
    h = (1 - np.maximum(r,rim)) ** 2.15
    h -= .051 * (1-ss(.014,rim,r))
    shoulder = np.exp(-((r-.215)/.096)**2) * ss(.18,.92,ca) * ss(-.88,-.18,sa)
    h += .053*shoulder + envelope * (.041*warp - .032*ridge - .018*fork)
    h += envelope * fbm2(x/95,y/95,4,41)*.011
    h += .006*fbm2(x/72,y/72,3,24) * (1-ss(.04,.23,r))
    z = -170 + 3450*h
    return skin(name, np.stack([x,y,z], -1), mat,
                {"flow": ridge + fork - .28*snowfield, "tall": np.clip(h,0,1)}, True)

def giant_():
    """Blue-violet foothills, fluted snow, and a trace of sun on the summit."""
    s = tuple(float(v) for v in heading(205, 22))
    def make(t):
        p = node(t, "ShaderNodeNewGeometry", "Position", True)
        n = node(t, "ShaderNodeNewGeometry", "Normal", True)
        f, h = attr(t, "flow", out="Fac"), attr(t, "tall", out="Fac")
        a, b = noise(t, p, .004, 5, .62), noise(t, p, .025, 5, .65)
        lay = smooth(t, .24, .66, n.split()[2] + (a-.5)*.6 + (b-.5)*.34 - f*.45)
        c = mix(t, lay, C_("#211c48"), C_("#abbbe2"))
        c = mix(t, smooth(t, .1, .55, h), C_("#362c69"), c)
        sun_ = (n.dot(s)*1.4 + .45).sat() * smooth(t, .635, .88, h+(a-.5)*.085)
        return surface(t, c, .8, b*.6 + a, .55, 5., .2,
                       emit=vec(t, .95,.38,.42) * (sun_*(.08+lay*.78)) + vec(t,.04,.025,.11)*(1-smooth(t,.05,.55,h)))
    return make


def wind_bank(land):
    """Sastrugi, the broken lip at the shore and the impressions of a passing bird."""
    def crust(x,y):
        a,b = wind2(x,y)
        sweep = fbm2(a/2.3,b/.74,4,321)
        phase = b*16. + sweep*6. + .6*np.sin(a*3.)
        waves = (.5+.5*np.cos(phase))**3
        chip = fbm2(a/.45,b/.25,4,323)
        ledge = ss(-.04,.04,sweep + .24*chip)
        bank = land.at(x,y)
        layers = .062*waves*(.65+sweep) + .065*ledge + .082*chip + .09*sweep
        edge = np.minimum(np.minimum(x-3,14-x), np.minimum(y-7,17-y))
        return bank + .12 + layers - .45*(1-ss(.12,.88,edge))
    bank = Land((3,14,7,17),.03 if QUICK else .016,crust)
    pressed = np.zeros_like(bank.Z)
    for j in range(14):
        x = 6.1+.233*j
        y = 10.52+.217*j + .094*(-1)**j + .25*np.sin(.5*j)
        ix = np.flatnonzero(abs(bank.x-x)<.24)
        iy = np.flatnonzero(abs(bank.y-y)<.24)
        area = np.ix_(iy,ix)
        dx,dy = bank.X[area]-x, bank.Y[area]-y
        for yaw,length in ((-.78,.102),(0.,.137),(.78,.102),(math.pi,.049)):
            theta = .76+yaw+.11*(-1)**j
            u,v = np.cos(theta),np.sin(theta)
            r = np.clip(dx*u+dy*v,0.,length)
            dent = np.hypot(dx-u*r,dy-v*r)
            pressed[area] = np.maximum(pressed[area],1.-ss(.004,.026,dent))
    bank.Z -= pressed*.047
    bank.build("Wind-cut bank", material("Rimed crust",snow_(5.2,1.8)), {"track":pressed})
    straw = Works(34)
    rng = straw.r
    for x,y,count in ((6.05,12.42,11),(6.37,12.53,5),(7.9,13.56,12),(8.1,13.51,4),(7.03,11.12,6)):
        for j in range(count):
            p = np.array([x+rng.normal(0,.066),y+rng.normal(0,.056),0])
            p[2] = bank.at(*p[:2])-.036
            h = rng.uniform(.21,.65)
            tip = np.array([rng.uniform(-.27,.46),rng.uniform(-.3,.3),h])
            u = np.linspace(0,1,8)[:,None]
            line = p + tip*u + (.16, .05, -.12)*u**2
            straw.path(line,.008,"#bf9455",5,r1=.002,kind="straw")
            if j%3 == 0:
                straw.pole(line[-2],line[-1],.018,"#dcb477",.003,6,kind="straw")
                for point in line[3:6]:
                    straw.pole(point,point+(rng.uniform(-.09,.15),.022,.087),.009,"#987040",.001,3,kind="straw")
    straw.done("Winter sedge")
    glints = collection("Snow crystals")
    mesh("Crystal", [(0,0,.008),(.012,0,0),(0,0,-.008),(-.012,0,0)], [(0,1,2,3)],
         bare("Glint",lambda t:emit(t,(.46,.82,1.),3.8)),where=glints)
    x,y = rng.uniform((5.5,10),(10.,15.),(140,2)).T
    visible = bank.at(x,y)>.45
    stand("Frost glints",bank.points(x[visible],y[visible],.006),glints,size=rng.uniform(.35,1.,visible.sum()),seed=38)
    return bank
