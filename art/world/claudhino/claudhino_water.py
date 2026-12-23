"""Water that keeps to its cliff: it leaves every ledge in the air, frays on the way down and gathers again on the next."""
def ribbon_(t):
    q = now(t); u, v, _ = node(t, "ShaderNodeUVMap", 0, True).split(); f, w = attr(t, "a", out="Fac"), attr(t, "foam", out="Fac"); run = v - q["time"] * 13.
    a = noise(t, vec(t, u * .62, run * .034, 0.), 1., 5, .6); b = noise(t, vec(t, u * 2.7, run * .085, 4.), 1., 5, .68); c = noise(t, vec(t, u * .46, v * .022 + 7., 0.), 1., 3, .5)
    k = a * .3 + b * .34 + c * .5; al = smooth(t, .5, .72, k + (f - .66) * .42 + w * .16) * smooth(t, 0., .3, f); lit = mix(t, smooth(t, .42, .68, b * .6 + a * .4 + w * .25), (.2, .42, .56), (.88, .96, 1.))
    b_ = t.nodes.new("ShaderNodeBsdfDiffuse"); put(t, b_.inputs[0], lit); l = t.nodes.new("ShaderNodeBsdfTranslucent"); put(t, l.inputs[0], lit); x = t.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = .45; t.links.new(b_.outputs[0], x.inputs[1]); t.links.new(l.outputs[0], x.inputs[2])
    e = t.nodes.new("ShaderNodeAddShader"); t.links.new(x.outputs[0], e.inputs[0]); t.links.new(emit(t, lit * vec(t, .5, .72, 1.) * (.1 + w * .1), 1.), e.inputs[1]); y = t.nodes.new("ShaderNodeMixShader"); put(t, y.inputs[0], al.sat()); t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], y.inputs[1]); t.links.new(e.outputs[0], y.inputs[2]); return y.outputs[0]
silver = material("Falling water", ribbon_)
def cascade(name, wall, lip, foot, width, out, seed=0, drops=4, throw=3.):
    r = np.random.default_rng(seed + 300); o = np.array((*out, 0.)); o /= np.linalg.norm(o); s = np.array((-o[1], o[0], 0.)); lip = np.asarray(lip, float); H = lip[2] - foot; n = int(np.clip(H * 1.1, 90, 260)); v = np.linspace(0, 1, n); z = lip[2] - H * v
    even = lambda a, k: np.convolve(np.pad(a, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid"); q = np.linspace(0, 1, drops + 1)[1:-1] + r.uniform(-.3, .3, drops - 1) / drops
    drift_ = np.r_[0, np.cumsum(r.uniform(-.4, .4, len(q)))]                                    # it steps sideways on every ledge
    mid = even(np.interp(v, np.concatenate([[0.], *[(a - .012, a + .012) for a in q], [1.]]), np.repeat(drift_, 2)) * width, max(2, n // 60))
    d = np.full(n, np.nan)
    for i in range(n):
        p = lip + s * mid[i]; p[2] = z[i]; got = [wall.hit(p + s * side * width * (1.05 + 1.05 * v[i] ** .6) + o * 70, -o, 170.) for side in ((-.4, -.2, 0., .2, .4) if width < 7 else (0.,))]      # a narrow fall runs over whatever stands out furthest below it, or the rock swallows it
        got = [float((np.array(h) - lip) @ o) for h in got if h is not None]; d[i] = max(got) if got else np.nan
    ok = ~np.isnan(d); d = np.interp(v, v[ok], d[ok]) if ok.any() else v * 0; far_ = d.copy()
    for i in range(1, n): far_[i] = max(d[i], far_[i - 1] - .06)                               # once it is in the air it stays there until the rock comes out to meet it
    hop = sum(np.where(v > a, np.minimum(np.sqrt(np.maximum(v - a, 0) * H) * .32, throw * .45) * ss(a + .3, a + .12, v), 0) for a in np.r_[0, q]); foam = np.clip(sum(np.exp(-((v - a) / .011) ** 2) for a in q) + ss(.965, 1., v), 0, 1); m = 41
    u = np.linspace(-1, 1, m)[None]; V = v[:, None]; wide = width * (1.05 + 1.05 * V ** .6 + .3 * even(foam, max(1, n // 80))[:, None]); ph = r.uniform(0, 90); wave = fbm2(u * 2.1 + ph, V * H / 14., 3, seed)
    P = lip * (1, 1, 0) + s * (mid[:, None] + u * wide / 2)[..., None] + o * (even(far_, 2)[:, None] + hop[:, None] + .7 + wave * width * .12)[..., None] + UP * z[:, None, None]
    a = (1 - np.abs(u) ** 2.2) * ss(0, .03, V) * (1. - .25 * V); uv = np.stack([np.broadcast_to(u * wide / 2 + ph, P.shape[:2]), np.broadcast_to(V * H, P.shape[:2])], -1).reshape(-1, 2)
    o_ = mesh(name, P.reshape(-1, 3), grid(n, m), silver, True, uv, {"a": np.broadcast_to(a, P.shape[:2]).ravel(), "foam": np.broadcast_to(foam[:, None], P.shape[:2]).ravel()}); o_.visible_shadow = False
    C, R, A = [], [], []
    for a_, much in [(1., 1.7)]:
        j = min(int(a_ * (n - 1)), n - 1); c = P[j, m // 2]
        for _ in range(9): e = width * much * r.uniform(.7, 1.5); C.append(c + s * r.normal(0, width * .5 * much) + o * r.uniform(.1, .4) * e + UP * r.uniform(-.2, .5) * e); R.append((e, e * r.uniform(.45, .7))); A.append(r.uniform(.035, .1))
    _air_heaps(name + " | spray", np.array(C), np.array(R), .5, np.array(A), seed + 40, "#8fc6da", "#3a7a90", .12, .5, 2.2)
