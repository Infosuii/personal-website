# Runs inside world.py, just after the recording is read. `--rest home` or `--rest beacons` swaps it for one that holds the
# camera still while the world carries on, so each stop has a film that can go round and round.
#   home:    its own clock. The loop is 8 s from frame 91, plus 1 s to dissolve: frames 91 to 631.
#   beacons: carries straight on from the film's last frame. 10 s round: frame f + 600 finds the eagle where frame f did, for f in 947..989.
FILM = F; REST = args[args.index("--rest") + 1] if "--rest" in args else ""
def spline(ts, ps, v0, v1):
    """A smooth curve through points at given times, leaving and arriving at given speeds."""
    ts, ps = np.array(ts, float), np.array(ps, float); n = len(ts); h = np.diff(ts)[:, None]; A = np.zeros((n, n)); b = np.zeros_like(ps); A[0, 0] = A[-1, -1] = 1; b[0], b[-1] = v0, v1
    for i in range(1, n - 1): a_, c_ = h[i - 1, 0], h[i, 0]; A[i, i - 1:i + 2] = c_, 2 * (a_ + c_), a_; b[i] = 3 * (c_ * (ps[i] - ps[i - 1]) / a_ + a_ * (ps[i + 1] - ps[i]) / c_)
    m = np.linalg.solve(A, b)
    def f(t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(ts, t, "right") - 1, 0, n - 2); k = h[i]; u = ((t - ts[i]) / k[..., 0])[..., None]
        return (2 * u ** 3 - 3 * u ** 2 + 1) * ps[i] + (u ** 3 - 2 * u ** 2 + u) * k * m[i] + (3 * u ** 2 - 2 * u ** 3) * ps[i + 1] + (u ** 3 - u ** 2) * k * m[i + 1]
    return f
ease = lambda x: (lambda k: k * k * (3 - 2 * k))(np.clip(x, 0, 1))
def stance(v, a):
    """Which way a bird faces at this speed, leaning into this turn. Columns: across, up, ahead."""
    z = v / np.linalg.norm(v); u = np.array([a[0], 9.8 + a[1] * .3, a[2]]); u -= z * (u @ z); u /= np.linalg.norm(u); return np.stack([np.cross(u, z), u, z], 1)
def tidy(m): a, _, b = np.linalg.svd(m); return a @ b
seen = lambda i: np.array(F[i]["eagle"], float).reshape(4, 4).T
def frame_(base, p, R, wing, tail): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = p; return {**base, "eagle": m.T.ravel().tolist(), "wing": list(wing), "tail": list(tail)}
def beat(cycles):
    """One recorded wingbeat, 25 frames long, joined end to end."""
    x = (cycles % 1) * 25; W = np.array([f["wing"] for f in F[352:383]], float); i = int(x); u = x - i; w = W[i] * (1 - u) + W[i + 1] * u
    if x > 21: k = (x - 21) / 4; j = x - 25 + 3; w = w * (1 - ease(k)) + (W[0] + (W[1] - W[0]) * (x - 25)) * ease(k)
    return w
GLIDE = np.array([.2, .12, 0., .34])
if REST == "home":
    HOLD, P_, LEAD = 12, 8., 1.5; n = int((LEAD + P_ + 1.4) * FPS) + 1; s = np.arange(-2, n + 2) / FPS - LEAD; th = math.tau * s / P_
    r = 7.2 + .9 * np.sin(2 * th + .6); c = np.array([4.3 - 6.7, 24.5, 292.3 - 3.2]); a0 = math.atan2(3.2, 6.7)
    pos = np.stack([c[0] + r * np.cos(a0 + th), c[1] + .9 * np.sin(th) + .25 * np.sin(2 * th), c[2] + r * np.sin(a0 + th) * .9], 1); vel = np.gradient(pos, axis=0) * FPS; acc = np.gradient(vel, axis=0) * FPS; home = []
    for k in range(n):
        t = s[k + 2]; q = (t / P_) % 1; g = ease((q - .1) / .08) * (1 - ease((q - .42) / .08)) + ease((q - .62) / .06) * (1 - ease((q - .9) / .06))      # two rests on open wings each time round
        home.append(frame_(F[HOLD], pos[k + 2], stance(vel[k + 2], acc[k + 2]), beat(t / P_ * 8) * (1 - g) + (GLIDE + (.03 * math.sin(t * math.tau / P_ * 3), 0, 0, 0)) * g, np.array(F[HOLD]["tail"]) + np.array([0, .06 * math.sin(math.tau * q * 2), .05 * g, 0])))
    F = home
elif REST in ("beacons", "leave"):
    END = len(F) - 1; BACK = 16.8; P_ = 10.; n = int((P_ + .7 + .3) * FPS); T1 = P_ - BACK / FPS
    where = lambda i: (lambda j, u: seen(j) * (1 - u) + seen(min(END, j + 1)) * u)(int(i), i - int(i)); go = lambda i: (seen(i)[:3, 3] - seen(i - 2)[:3, 3]) / 2 * FPS
    A_, B_ = seen(END), where(END - BACK)
    path = spline([0, 1.72, 3.74, 5., 6.19, 7.79, T1], [A_[:3, 3], (94.9, 33., 309.), (87.1, 34., 306.8), (85.8, 28.8, 296.5), (89.2, 25., 284.9), (97.9, 24.9, 282.7), B_[:3, 3]], go(END), go(int(END - BACK)))
    kc = np.exp(-(np.arange(-8, 9) / 5.) ** 2); kc /= kc.sum(); s = np.arange(n + 1) / FPS; e = 1e-2; more = []; back = lambda t: END - BACK + (t - T1) * FPS
    turn_ = lambda t: (path(t + e) - 2 * path(t) + path(t - e)) / e ** 2
    for t in s[1:]:
        if t >= T1: i = min(END - 1e-6, back(t)); j = int(i); u = i - j; m = where(i); w, tl = [np.array(F[j][k_]) * (1 - u) + np.array(F[j + 1][k_]) * u for k_ in ("wing", "tail")]; m = where(i) if back(t) <= END else where(END); more.append(frame_(F[END], m[:3, 3], tidy(m[:3, :3]), w, tl)); continue
        near = np.clip(t + np.arange(-8, 9) / 24, .02, T1 - .02); a = (np.array([turn_(x) for x in near]) * kc[:, None]).sum(0); x = np.clip(t, .02, T1 - .02); R = stance((path(x + e) - path(x - e)) / (2 * e), a); k0, k1 = 1 - ease(t / 1.1), 1 - ease((T1 - t) / 2.2)
        R = tidy(R * (1 - k0 - k1) + tidy(A_[:3, :3]) * k0 + tidy(B_[:3, :3]) * k1); g = ease((t - 1.6) / .5) * (1 - ease((t - 3.6) / .4)) + ease((t - 4.9) / .4) * (1 - ease((t - 6.9) / .4)); w = beat((END - 352) / 25 + t * (9 - BACK / 25) / T1)
        w = w * (1 - g) + GLIDE * g; w = w * (1 - k0) + np.array(F[END]["wing"]) * k0; tl = np.array(F[END]["tail"]) * (1 - ease(t / T1)) + np.array(F[int(END - BACK)]["tail"]) * ease(t / T1); more.append(frame_(F[END], path(t), R, w, tl))
    F = F + more
    if REST == "leave":      # `--rest leave`: out of DOOMSDAY. Past the fire basket, up between the signal towers and into their smoke. Frames 989 to 1367.
        LEAVE = 6.3; ts_ = [0, 1., 2.1, 3.2, 4.2, 5.2, LEAVE]; p0 = np.array(F[END]["cam"][12:15], float)
        way = spline(ts_, [p0, (87.6, 7.2, 236.4), (86.6, 9.3, 252.), (90.2, 15.8, 273.), (94.6, 26., 291.), (94., 38.5, 310.), (88.5, 53., 331.)], np.zeros(3), np.array((-5., 13., 19.)))
        turn3 = spline(ts_, [(8.285, 7.007, 0.), (9., 6.6, 0.), (18., 7.6, -3.), (21., 9.6, -4.4), (9., 4.6, 2.6), (-3., 3., 3.4), (5., 8.5, 0.)], np.zeros(3), np.zeros(3)); F = F[: END + 2 + int(LEAVE * FPS)]
        for k in range(END + 1, len(F)):
            t = min((k - END) / FPS, LEAVE); y_, p_, q_ = np.radians(turn3(t)); f_ = np.array((math.sin(y_) * math.cos(p_), math.sin(p_), math.cos(y_) * math.cos(p_))); r_ = np.array((-f_[2], 0., f_[0])); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, f_)
            r_, u_ = r_ * math.cos(q_) + u_ * math.sin(q_), u_ * math.cos(q_) - r_ * math.sin(q_); p = way(t); F[k] = {**F[k], "cam": [*r_, 0, *u_, 0, *-f_, 0, *p, 1]}
        json.dump({"cam": [[round(float(v), 5) for v in F[k]["cam"]] for k in range(END, len(F))], "proj": [round(float(v), 5) for v in F[END]["proj"]], "fps": FPS}, open(os.environ.get("SHOP", HERE) + "/out/leave.json", "w"))      # the page wants to know where the camera goes
if REST != "home":      # high over the towers the bird is a speck, so it is drawn larger the further it climbs away
    for i in range(335, len(F)): m = np.array(F[i]["eagle"], float).reshape(4, 4); m[:3, :3] *= 1 + .6 * ease((i - 334) / 50); F[i] = {**F[i], "eagle": m.ravel().tolist()}
def rehang(h):
    """The banners' recorded swing, carried on past the end of the recording without a jump."""
    if REST == "home": k = np.arange(len(F)) / FPS - LEAD; x = 40 + 30 * (1 - np.cos(math.tau * k / P_)) + 5 * np.sin(math.tau * k * 3 / P_); i = x.astype(int); u = (x - i)[:, None, None].astype("f4"); return h[i] * (1 - u) + h[i + 1] * u
    v = h[END] - h[END - 1]; j = min(range(40, 165), key=lambda j: float(((h[j] - h[END]) ** 2).sum() + 6 * ((h[j] - h[j - 1] - v) ** 2).sum())); off = h[END] - h[j]; out = []; print("banners carry on from", j)
    for k in range(1, len(F) - END):
        t = k / FPS; p = h[min(END, j + k)] + off * (1 - ease(t / 1.6)); q = back(t)
        if q > END - BACK - 30: z = min(END, q); a = int(z); r_ = h[a] * (1 - (z - a)) + h[min(END, a + 1)] * (z - a); w = ease((q - (END - BACK - 30)) / 30); p = p * (1 - w) + r_ * w
        out.append(p.astype("f4"))
    return np.concatenate([h, np.array(out)])
