# The upper river comes through a canyon from the great fall. Its walls are split stone, block by block, with moss, bushes and small cherries on every ledge. more_paths.py has the line they follow.
own_ = dict(globals()); exec(compile(open(os.path.join(SHOP, "..", "claudhino", "claudhino_land.py")).read(), "claudhino_land.py", "exec"), own_); Bluff, crag, shelves_ = own_["Bluff"], own_["crag"], own_["ledges"]
canyon = crag("Canyon stone", "#15211f", "#4c5449", "#938d74", "#3f6f24", "#64912e", "#2e2718", .7, .58)
def canyon_walls():
    L = rimlong[-1]; gap = lambda a, y, west: np.hypot(np.interp(a, rimlong, rim_[:, 0]) - (-24.4 if west else -11.9), np.interp(a, rimlong, rim_[:, 1]) - y); lip_ = rimlong[np.argmin(np.hypot(*(rim_ - (-30, 257.4)).T))]
    # as high as the hill behind it, closed round the pool, and low where the water comes over
    hill_ = land.sample(uncut, *(rim_ + rimleft * 5.4).T); k = np.hanning(17); hill_ = np.convolve(np.pad(hill_, 8, "edge"), k / k.sum(), "valid"); closed_ = ss(lip_ - 34, lip_ - 24, rimlong) * ss(lip_ + 40, lip_ + 26, rimlong); hill_ = np.maximum(hill_, closed_ * 29.)
    held = lambda a: np.minimum(ss(3.5, 9, gap(a, 184, True)), ss(3.5, 9, gap(a, 184, False))) * ss(5, 13, a) * ss(L - 4, L - 12, a)
    def high(a): lip = ss(10.5, 7.5, np.abs(a - lip_)); return (np.interp(a, rimlong, hill_) + .3 + 5.5 * np.maximum(fbm2(a / 13, 0 * a, 3, 5) + .12, 0) * held(a)) * (1 - lip) + 30.75 * lip
    rows = [(z, lambda a, d=d: d(a) * held(a) * ss(8, 13, np.abs(a - lip_))) for z, d in shelves_(0, 27, 4, 21, (0., 1.5), 4.)]
    b = Bluff(rim_, high, rows, du=.5 if quick else .21, ds=.5 if quick else .21, z0=-4., seed=11, lean=.045, big=(.8, 30.), blocks=((1.25, 7., 12.), (.7, 2.7, 4.4), (.27, .95, 1.6)), grain=.34, back=7., rise=-.3, bed=(.45, 4.6))
    b.build("Canyon", canyon); r = np.random.default_rng(5); dry_ = lambda x, y, z: (z > 1.2) & (np.hypot(x + 30, (y - 256) * .6) > 6.5)
    s, o = b.spots(760, dry_, 5, .62); grow("Canyon | green", s - UP * .12, bushes, ["#4f9a30", "#a4c23a", "#6d9438", "#3d7f38"], "#193923", (.2, .8), seed=5)
    s, o = b.spots(95, lambda x, y, z: dry_(x, y, z) & (z > 4), 25, .7); s = s[clear(s, 5.4, 4.5)]; t = np.array([C_(c) for c in ("#ffd3df", "#ffb7cb", "#ffeef1", "#f79fbc")])[r.integers(0, 4, len(s))]; plant("Canyon | cherries", s - UP * .2, treecol('sakura', 'forest' if quick else 'hero', 2, 5), np.column_stack([r.normal(0, .07, (len(s), 2)), r.uniform(0, 6.28, len(s))]), r.uniform(.26, .52, len(s)), .02, .02, seed=5, tip=t, root=t * .55)
    p = b.P.reshape(-1, 3)[::3]; q = np.array([(np.interp(f, F_, route_[:, i])) for i in range(3) for f in np.arange(396, 481, 2)]).reshape(3, -1).T; near = min(np.linalg.norm(p - e, axis=1).min() for e in q); said("canyon", b.P.shape, len(s), "cherries, walls at least %.1f m from the eye" % near)
F_ = [1, 11, 25, 40, 51, 63, 72, 82, 94, 105, 117, 130, 150, 240, 330, 344, 355, 369, 380, 396, 410, 422, 434, 445, 459, 471, 480]
canyon_walls()
