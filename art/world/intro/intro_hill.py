# Runs inside intro.py. The hill between Home and DOOMSDAY: the flight brushes over it for almost four seconds, a few metres up, so it is a meadow of its own.
WAY_ = eyes[90:186]; TOP_ = np.array((50., -290.)); red_, near_red, far_red = old["heroes"], old["lilies"], old["liliesfar"]; hr = np.random.default_rng(202); Q_ = lambda c: np.array(C_(c), float)
def acre(per, lo, hi):
    """Jittered spots between lo and hi metres from the flight over the hill, off the paths and out of the farms, with how near they are."""
    step = per ** -.5; a, b = WAY_.min(0)[:2] - hi, WAY_.max(0)[:2] + hi; X, Y = np.meshgrid(np.arange(a[0], b[0], step), np.arange(a[1], b[1], step)); p = np.stack([X.ravel(), Y.ravel()], 1) + hr.random((X.size, 2)) * step; p = p[np.min([np.hypot(*(p - e[:2]).T) for e in WAY_[::6]], 0) < hi + 5]
    q = np.column_stack([p, hz(p[:, 0], p[:, 1])]); d = np.min([np.linalg.norm(q - e, axis=1) for e in WAY_[::2]], 0); ok = (d >= lo) & (d < hi) & (d > 1.5) & (q[:, 2] > 5.5) & (np.hypot(q[:, 0] - 88., q[:, 1] + 231.6) > 38) & (np.hypot(*(q[:, :2] - TOP_).T) < 66); q, d = q[ok], d[ok]; k = np.asarray(old["clear_"](q), float) * np.clip((q[:, 2] - 5.5) / 2.5, 0, 1); ok = hr.random(len(q)) < k; return q[ok], d[ok]
bed = lambda p: np.clip((drift_(p, 8.5, 61) * .62 + drift_(p, 3.2, 62) * .38 - .40) * 7, 0, 1)                  # where the lilies crowd together
def turf_(name, per, lo, hi, kind, high, wide, share=lambda p: 1., green=1.):
    p, d = acre(per, lo, hi); p = p[hr.random(len(p)) < share(p)]; n = len(p); a, b = drift_(p, 14., 63)[:, None], drift_(p, 5., 64)[:, None]; tip = Q_("#5f7a2c") * (1 - a) + Q_("#b08c3c") * a; tip = tip * (1 - .5 * b) + Q_("#8a5a2c") * .5 * b; tip = tip * hr.uniform(.75, 1.2, (n, 1)); s = high * hr.uniform(.75, 1.25, n) * (.8 + .4 * a[:, 0]); w = wide * hr.uniform(.85, 1.25, n)
    set_(name, p, kind, np.column_stack([w, w, s]), tip, tip * (.3, .42, .26), .1, .03, .09); return n
grass_ = [turf_("Hill sod", 15., 0, 11, sod, 1.05, 1.35), turf_("Hill sod out", 6., 11, 24, sod, 1.15, 1.6), turf_("Hill fine", 7., 0, 13, fine, .74, 1.1), turf_("Hill broad", 2.6, 0, 15, broadleaf_, .7, 1.05, lambda p: .35 + .65 * (drift_(p, 6., 66) > .5)), turf_("Hill dry", 1.6, 0, 15, dry, .8, 1.1, lambda p: 1. - .7 * bed(p)), turf_("Hill mids", 4.2, 13, 46, mids, .72, 1.2)]
def lilies_(name, per, lo, hi, kind, size, thin=.1):
    p, d = acre(per, lo, hi); p = p[hr.random(len(p)) < thin + (1 - thin) * bed(p)]; n = len(p); set_(name, p, kind, size * hr.uniform(.72, 1.18, n), lean=.1, shiver=.03, tilt=.09); return n
red_n = [lilies_("Hill lilies near", 5.2, 0, 8.5, red_, 1.), lilies_("Hill lilies", 8., 8.5, 27, near_red, 1.02), lilies_("Hill lilies far", 4.4, 27, 60, far_red, 1.3)]
p, d = acre(.62, 0, 34); p = p[hr.random(len(p)) < np.clip((drift_(p, 7., 67) - .55) * 6, 0, 1) * (1 - .8 * bed(p))]; n = len(p); set_("Hill plumes", p, prime, 1.02 * hr.uniform(.8, 1.15, n), SILVER * hr.uniform(.85, 1.1, (n, 1)), GOLDEN * .75 * hr.uniform(.85, 1.1, (n, 1)), .13, .03, .06, .5)
for name, per, kind, tint, seed in (("Hill asters", 1.7, "aster", ("#efe9f6", "#cfc4ea"), 68), ("Hill bellflowers", 1.2, "bellflower", ("#8f7fd6", "#a894e0", "#7a68c4"), 70), ("Hill lace", 1.3, "valerian", ("#f2c21c", "#ffd84a"), 72)):
    p, d = acre(per, 0, 20); p = p[hr.random(len(p)) < np.clip((drift_(p, 4.5, seed) * .7 + drift_(p, 1.6, seed + 1) * .3 - .6) * 9, 0, 1)]; set_(name, p, wild[kind], 1.05 * hr.uniform(.8, 1.2, len(p)), hue(len(p), *tint), lean=.12, shiver=.04)
said("hill", grass_, red_n, n, "plumes")
# Its near side lies in its own shadow. The open sky behind the eye fills that in, until the day goes.
fill_ = spot("Sky on the hill", (36, -226, 62), (46, -286, 12), 105000., "#fff0dc", 70.); fill_.visible_camera = fill_.visible_glossy = False
for f, k in ((1, .75), (200, 1.), (380, 1.), (470, 0.)): fill_.data.energy = 105000. * k; fill_.data.keyframe_insert("energy", frame=f)
