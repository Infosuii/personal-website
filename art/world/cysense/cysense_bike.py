# The courier's bicycle, left on its stand in the rain: spokes, chain, cables, bags, a lamp and the small camera that saw the tree.
# Built along +x, the rear wheel behind, the ground at z = 0.
INKY, STEEL, PAINT, HIDE = "#11151a", "#b9c0c4", "#f0a82a", "#5a2f18"
def bicycle(name, at, yaw, steer=.38, lit=1.):
    k = Works(303); r = k.r
    rear, axle, crank = np.array((-.47, 0., .345)), np.array((.6, 0., .345)), np.array((-.035, 0., .285))
    seat, neck, chin = np.array((-.205, 0., .8)), np.array((.402, 0., .9)), np.array((.446, 0., .745))
    turnc, turns = math.cos(steer), math.sin(steer)
    def bar(P):                                                                 # everything that turns with the fork
        P = np.asarray(P, float); q = P - neck; return np.stack([q[..., 0] * turnc - q[..., 1] * turns, q[..., 0] * turns + q[..., 1] * turnc, q[..., 2]], -1) + neck
    same = lambda P: np.asarray(P, float)
    def hoop(c, R, rad, tint, kind, way, m=9, a0=0., a1=math.tau, n=73, y=0.):
        a = np.linspace(a0, a1, n); k.path(way(np.column_stack([c[0] + R * np.cos(a), a * 0 + y, c[2] + R * np.sin(a)])), rad, tint, m, kind=kind)
    def wheel(c, way, seed):
        hoop(c, .338, .0205, INKY, "cloth", way, 10); hoop(c, .352, .0125, "#1c2126", "cloth", way, 8)      # tyre and its tread
        for y in (-.0145, .0145): hoop(c, .338, .0055, "#7d5a36", "cloth", way, 6, y=y)
        for y in (-.009, .009): hoop(c, .314, .0062, STEEL, "metal", way, 6, y=y)                             # rim
        hoop(c, .309, .006, STEEL, "metal", way, 6)
        n = 32; i = np.arange(n); a = i * math.tau / n + seed; side = np.where(i % 2, 1., -1.); lead = np.where(i % 4 < 2, 1., -1.) * 1.05
        hub = np.column_stack([c[0] + .021 * np.cos(a + lead), side * .031, c[2] + .021 * np.sin(a + lead)]); rim = np.column_stack([c[0] + .307 * np.cos(a), side * .003, c[2] + .307 * np.sin(a)])
        k.pole(way(hub), way(rim), .0014, STEEL, .0012, 4, kind="metal")
        k.pole(way(c + (0, -.045, 0)), way(c + (0, .045, 0)), .0125, STEEL, m=14, kind="metal")
        for y in (-.031, .031): k.pole(way(c + (0, y - .002, 0)), way(c + (0, y + .002, 0)), .0245, STEEL, m=18, kind="metal")
        for y in (-.058, .058): k.pole(way(c + (0, y * .8, 0)), way(c + (0, y, 0)), .008, STEEL, m=6, kind="metal")
        v = way(c + np.array((.31 * math.cos(-.9), 0, .31 * math.sin(-.9)))); w = way(c + np.array((.268 * math.cos(-.9), 0, .268 * math.sin(-.9)))); k.pole(v, w, .003, IRON, m=6, kind="metal")
    wheel(rear, same, .1); wheel(axle, bar, .4)
    def guard(c, way, a0, a1, stays):
        a = np.linspace(a0, a1, 40); s = np.linspace(-1, 1, 7); P = np.stack([np.column_stack([c[0] + (.386 - .016 * v * v) * np.cos(a), a * 0 + v * .031, c[2] + (.386 - .016 * v * v) * np.sin(a)]) for v in s], 1)
        k.sheet(way(P), "#0f1a1e", kind="paint"); k.path(way(P[:, 0]), .0022, STEEL, 5, kind="metal"); k.path(way(P[:, -1]), .0022, STEEL, 5, kind="metal")
        for q in stays:
            for v in (-1, 1): k.pole(way(c + (0, v * .046, 0)), way(np.array((c[0] + .372 * math.cos(q), v * .031, c[2] + .372 * math.sin(q)))), .0022, STEEL, m=5, kind="metal")
    guard(rear, same, .55, 3.35, (1.5, 2.3, 3.2)); guard(axle, bar, .35, 2.75, (.45, 1.6)); flap = axle + (.386 * math.cos(2.75), 0, .386 * math.sin(2.75))
    k.box(bar(flap + (-.012, 0, -.05)), (.004, .06, .1), INKY, kind="cloth")
    # Frame: lugged steel tubes, brazed joints and a second thin line of brass.
    top = neck + (chin - neck) * .16; low = neck + (chin - neck) * .86; up = seat + (seat - crank) * .04
    for A, B, rad in ((up, top, .0138), (crank, low, .0158), (crank, seat + (seat - crank) * .1, .0145), (neck + (neck - chin) * .08, chin - (neck - chin) * .08, .0185)): k.pole(A, B, rad, PAINT, m=16, kind="paint")
    for y in (-1., 1.):
        k.path([crank + (-.02, y * .024, 0), crank + (-.12, y * .034, .012), rear + (.03, y * .052, .004), rear + (0, y * .05, 0)], .0082, PAINT, 9, kind="paint")
        k.path([seat + (-.004, y * .014, .0), seat + (-.09, y * .036, -.14), rear + (0, y * .05, .02)], .0066, PAINT, 9, kind="paint")
        P = bar([chin + (.004, y * .012, -.01), chin + (.012, y * .044, -.05), chin + (.05, y * .047, -.2), axle + (-.02, y * .049, .1), axle + (0, y * .05, 0)]); k.path(bend_(P, 22), .0112, PAINT, 10, kind="paint", r1=.0072)
        for c, way in ((rear, same), (axle, bar)): k.box(way(c + (0, y * .05, .0)), (.03, .005, .034), STEEL, kind="metal")
    k.pole(bar(chin + (.004, -.052, -.012)), bar(chin + (.004, .052, -.012)), .013, PAINT, m=12, kind="paint")
    for c, d, rad in ((up, seat - crank, .0205), (seat, seat - crank, .0195), (top, neck - chin, .0225), (low, neck - chin, .0225), (crank, (0, 1, 0), .0245)):
        d = np.asarray(d, float); d /= np.linalg.norm(d); h = .036 if rad > .024 else .014; k.pole(c - d * h, c + d * h, rad, "#c9973f" if rad < .024 else PAINT, m=18, kind="metal" if rad < .024 else "paint")
    # Chain, ring, cranks and pedals.
    ringc = crank + (0, -.044, 0); cog = rear + (0, -.044, 0); n = 110; R1, R2 = .092, .036
    a = np.linspace(-math.pi / 2, math.pi / 2, 28); b = np.linspace(math.pi / 2, 1.5 * math.pi, 16)
    loop = np.vstack([np.column_stack([ringc[0] + R1 * np.cos(a), a * 0 + ringc[1], ringc[2] + R1 * np.sin(a)]), np.column_stack([cog[0] + R2 * np.cos(b), b * 0 + cog[1], cog[2] + R2 * np.sin(b)])]); loop = np.vstack([loop, loop[:1]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))]; t = np.linspace(0, L[-1], n + 1); C = np.column_stack([np.interp(t, L, loop[:, i]) for i in range(3)])
    for y in (-.0035, .0035): k.beam(C[:-1] + (0, y, 0), C[1:] + (0, y, 0), .0016, .0085, "#3d4246", kind="metal")
    k.pole(C[:-1] - UP * 0 - (0, .0045, 0), C[:-1] + (0, .0045, 0), .0042, "#6c7276", m=6, kind="metal")
    for c, R, teeth in ((ringc, R1, 44), (cog, R2, 17)):
        g = np.linspace(0, math.tau, teeth * 4 + 1); rr = R - .002 + .0052 * (np.sin(g * teeth) > 0); P = np.column_stack([c[0] + rr * np.cos(g), g * 0, c[2] + rr * np.sin(g)]); inner = np.column_stack([c[0] + (R - .016) * np.cos(g), g * 0, c[2] + (R - .016) * np.sin(g)])
        for y in (-.0012, .0012): k.sheet(np.stack([P, inner]) + (0, c[1] + y, 0), STEEL, soft=False, kind="metal")
        for q in np.arange(5) * math.tau / 5: k.beam(c, c + ((R - .01) * math.cos(q), 0, (R - .01) * math.sin(q)), .004, .013, STEEL, kind="metal")
    for y, q in ((-.066, -.62), (.058, -.62 + math.pi)):
        e = crank + (.165 * math.cos(q), y * 1.12, .165 * math.sin(q)); k.beam(crank + (0, y, 0), e, .012, .021, STEEL, kind="metal"); s = np.sign(y); p = e + (0, s * .055, 0); k.pole(e, p + (0, s * .04, 0), .005, STEEL, m=8, kind="metal")
        for dx in (-.03, .03): k.box(p + (dx, 0, 0), (.012, .086, .019), INKY, kind="cloth"); k.box(p + (dx * 1.24, 0, 0), (.003, .05, .012), "#ff9a28", kind="paper", glow=.9 * lit)
        for dy in (-.04, .04): k.box(p + (0, dy, 0), (.062, .005, .012), STEEL, kind="metal")
    # Sprung saddle in waxed hide, brass rivets round the back.
    top_ = seat + (seat - crank) / np.linalg.norm(seat - crank) * .15; k.pole(seat, top_, .0122, STEEL, m=12, kind="metal"); m_ = top_ + (.01, 0, .035)
    u = np.linspace(0, 1, 25); half = np.interp(u, (0, .1, .3, .52, .75, .95, 1.), (.022, .062, .078, .05, .022, .016, .006)); v = np.linspace(-1, 1, 15); x = np.interp(u, (0, 1), (-.13, .155)); crown = np.interp(u, (0, .12, .45, .8, 1.), (.036, .046, .03, .034, .022))
    P = np.stack([np.stack([x, half * q, crown - .052 * abs(q) ** 3.2 * np.interp(u, (0, .3, 1), (1., .8, .75))], -1) for q in v], 1) + m_; k.sheet(P, HIDE, kind="paint"); k.sheet(P - UP * .004, "#2f190d", kind="cloth")
    for q in (-.72, -.36, 0, .36, .72): k.blob(m_ + (-.128 + .012 * abs(q), .058 * q, .036), (.012, .012, .006), GOLD, kind="metal")
    for y in (-.045, .045):
        g = np.linspace(0, 7 * math.tau, 90); k.path(np.column_stack([m_[0] - .085 + .013 * np.cos(g), m_[1] + y + .013 * np.sin(g), m_[2] - .034 + g / g[-1] * .055]), .0027, STEEL, 5, kind="metal"); k.path([m_ + (-.085, y, -.034), m_ + (0, y * .5, -.03), m_ + (.13, y * .2, .012)], .0036, STEEL, 6, kind="metal")
    # Rack, two waxed bags, a rolled cape under straps and a red lamp.
    zr = .745; [k.path([(-.21, y, zr - .01), (-.3, y, zr), (-.74, y, zr), (-.77, y * .6, zr)], .0058, INKY, 7, kind="metal") for y in (-.062, 0., .062)]
    for x_ in (-.32, -.46, -.6, -.73): k.pole((x_, -.064, zr), (x_, .064, zr), .0048, INKY, m=6, kind="metal")
    for y in (-.066, .066): [k.pole(rear + (0, y * .8, .012), (x_, y, zr), .0046, INKY, m=6, kind="metal") for x_ in (-.4, -.66)]
    for y in (-1., 1.):
        c = np.array((-.53, y * .137, .575)); g = np.linspace(0, math.tau, 33); w = np.linspace(0, 1, 13); ex = np.sign(np.cos(g)) * abs(np.cos(g)) ** .42; ey = np.sign(np.sin(g)) * abs(np.sin(g)) ** .5
        P = np.stack([np.column_stack([c[0] + ex * (.15 + .012 * math.sin(q * 5.)) * np.interp(q, (0, .06, .9, 1), (.86, 1., .97, .84)), c[1] + ey * (.062 + .012 * math.sin(q * 3.1)), g * 0 + c[2] - .155 + .31 * q + .004 * np.sin(g * 3)]) for q in w]); k.sheet(P, "#3e4a3a", kind="cloth"); k.sheet(np.stack([P[0], P[0] * 0 + P[0].mean(0)]), "#333d30", kind="cloth")
        flap_ = np.stack([np.column_stack([np.linspace(-.158, .158, 12) + c[0], np.full(12, c[1] + y * d_), c[2] + h_ + .006 * np.sin(np.linspace(0, 9, 12))]) for d_, h_ in ((-.07, .158), (0., .176), (.068, .163), (.082, .1), (.083, .02))]); k.sheet(flap_, "#46543f", kind="cloth")
        for x_ in (-.085, .085): k.path([c + (x_, -y * .062, .165), c + (x_, 0, .182), c + (x_, y * .074, .165), c + (x_, y * .089, .06), c + (x_, y * .086, -.05)], .0095, HIDE, 6, kind="paint"); k.box(c + (x_, y * .093, -.02), (.027, .006, .022), GOLD, kind="metal")
    g = np.linspace(0, 5.5 * math.pi, 100); roll = np.stack([np.column_stack([-.54 + (.02 + .0028 * g) * np.cos(g), g * 0 + q, zr + .078 + (.02 + .0028 * g) * np.sin(g)]) for q in np.linspace(-.2, .2, 9)], 1); k.sheet(roll, "#b8863a", kind="straw")
    for q in (-.1, .1): hoop(np.array((-.54, 0, zr + .078)), .073, .0055, HIDE, "paint", same, 6, y=q)
    k.pole((-.785, 0, zr - .03), (-.8, 0, zr - .03), .026, "#ff1d10", m=18, kind="paper", glow=9. * lit); k.pole((-.76, 0, zr - .03), (-.786, 0, zr - .03), .03, INKY, m=18, kind="metal")
    # Bars, grips, levers, cables, a bell, the lamp and the camera with its ring of light.
    k.pole(bar(neck), bar(neck + (-.02, 0, .085)), .0115, STEEL, m=12, kind="metal"); hold = neck + (.05, 0, .1); k.path(bar([neck + (-.02, 0, .08), neck + (.0, 0, .097), hold]), .0125, STEEL, 10, kind="metal")
    B = [hold + (0, 0, 0), hold + (.018, .09, .012), hold + (-.004, .19, .03), hold + (-.075, .27, .026), hold + (-.155, .305, .018)]; B = np.array(B); M = B * (1, -1, 1); k.path(bar(bend_(np.vstack([M[:0:-1], B]), 46)), .0108, STEEL, 10, kind="metal")
    for s in (-1., 1.):
        q = bend_(B * (1, s, 1), 24); k.path(bar(q[-9:]), .0162, HIDE, 11, kind="paint"); k.pole(bar(q[-1]), bar(q[-1] + (q[-1] - q[-2]) * .4), .0175, GOLD, m=12, kind="metal")
        k.path(bar([q[-10], q[-9] + (.035, s * .012, -.02), q[-6] + (.04, s * .012, -.03), q[-3] + (.036, s * .008, -.034)]), .0046, STEEL, 7, kind="metal"); k.box(bar(q[-10]), (.026, .022, .03), INKY, kind="metal")
        k.path(np.vstack([bend_(np.vstack([bar([q[-10] + (.02, 0, 0), hold + (.1, s * .13, .03), hold + (.085, s * .03, -.08)]), [neck + (.03, s * .024, -.08)], [(chin + crank) / 2 + (0, s * .021, .014)]]), 30)]), .0029, INKY, 5, kind="cloth")
    b_ = hold + (.0, .13, .045); k.turned([(0, .024), (.012, .022), (.02, .013), (.0235, 0), (.0225, -.003), (0, -.004)], bar(b_), GOLD, 20, kind="metal")
    L_ = hold + (.085, 0, -.03); k.pole(bar(hold + (.01, 0, -.004)), bar(L_ + (-.02, 0, .0)), .007, STEEL, m=8, kind="metal")
    P = np.array([(-.052, .012), (-.046, .03), (-.02, .045), (.02, .052), (.04, .054), (.043, .049)]); g = np.linspace(0, math.tau, 29); k.sheet(bar(np.stack([np.column_stack([g * 0 + L_[0] + x_, r_ * np.cos(g), L_[2] + r_ * np.sin(g)]) for x_, r_ in P])), "#c9973f", kind="metal")
    k.pole(bar(L_ + (.034, 0, 0)), bar(L_ + (.039, 0, 0)), .0485, "#fffdf2", m=28, kind="paper", glow=60. * lit)
    c = hold + (.055, 0, .062); k.box(bar(c), (.05, .078, .05), "#1a2024", yaw=steer, kind="lacquer"); k.box(bar(c + (0, 0, .029)), (.04, .066, .008), "#262e33", yaw=steer, kind="metal"); k.pole(bar(c + (.02, 0, .002)), bar(c + (.05, 0, .002)), .021, INKY, m=22, kind="metal"); k.pole(bar(c + (.048, 0, .002)), bar(c + (.052, 0, .002)), .0125, "#0b1b26", m=22, kind="glaze")
    g = np.linspace(0, math.tau, 33); k.path(bar(np.column_stack([g * 0 + c[0] + .051, c[1] + .0175 * np.cos(g), c[2] + .002 + .0175 * np.sin(g)])), .0022, "#5cf2e0", 6, glow=14. * lit, kind="paper")
    # Flask in its cage, pump on the seat tube, a double stand down.
    d = (low - crank); d /= np.linalg.norm(d); e = np.array((-d[2], 0., d[0])); q = crank + d * .17 + e * .056; k.pole(q, q + d * .15, .035, "#234b3c", m=22, kind="paint"); k.pole(q + d * .15, q + d * .17, .035, "#234b3c", .02, 22, kind="paint"); k.pole(q + d * .17, q + d * .19, .02, GOLD, m=16, kind="metal")
    for h_ in (.03, .1): g = np.linspace(0, math.tau, 25); f = np.array((0., 1., 0.)); k.path(q + d * h_ + np.outer(np.cos(g), e) * .0375 + np.outer(np.sin(g), f) * .0375, .0026, STEEL, 5, kind="metal")
    k.pole(crank + (seat - crank) * .2 + (-.028, 0, 0), crank + (seat - crank) * .85 + (-.028, 0, 0), .0095, "#c9973f", m=12, kind="metal")
    for y in (-1., 1.): k.path([crank + (-.1, y * .03, -.02), crank + (-.16, y * .1, -.16), crank + (-.19, y * .13, -.284), crank + (-.25, y * .135, -.284)], .0085, INKY, 7, kind="metal")
    o = k.done(name, at=at, yaw=yaw)
    to = lambda p: np.array(at) + np.array((p[0] * math.cos(yaw) - p[1] * math.sin(yaw), p[0] * math.sin(yaw) + p[1] * math.cos(yaw), p[2]))
    return o, to(bar(L_ + (.06, 0, 0))), to(np.array((-.82, 0, zr - .03)))
