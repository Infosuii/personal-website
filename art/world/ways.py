# Runs inside world.py before planting: the way up to the shrine, kept clear of grass.   (x, z) in three's axes
WAY = np.array([(-2, 258), (1, 266), (5, 277), (8, 288), (10, 299), (11, 310), (13, 321), (15, 332), (16, 340)], float)
def along(pts, step):
    """Even spots along a smooth line through pts, with the direction at each."""
    k = np.arange(len(pts)); u = np.linspace(0, len(pts) - 1, 60 * len(pts)); i = np.clip(u.astype(int), 0, len(pts) - 2); f = (u - i)[:, None]; g = lambda j: pts[np.clip(i + j, 0, len(pts) - 1)]; p0, p1, p2, p3 = g(-1), g(0), g(1), g(2); c = .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); t = np.arange(0, s[-1], step); q = np.column_stack([np.interp(t, s, c[:, k]) for k in (0, 1)]); d = np.gradient(q, axis=0); return q, d / np.linalg.norm(d, axis=1)[:, None]
way, _ = along(WAY, .5)
YARDS = [(16, 352, 11.), (-7, 351, 9.)]          # swept ground: x, z, radius
def clear_(p):
    """0 where feet or brooms keep the ground bare, 1 in the open."""
    x, z = p[:, 0], -p[:, 1]; out = np.ones(len(p)); ok = (x > -25) & (x < 40) & (z > 250) & (z < 370)
    if ok.any():
        a = np.column_stack([x[ok], z[ok]]); d_ = np.min(np.linalg.norm(a[:, None] - way[None], axis=2), 1); wob = np.sin(a[:, 0] * 2.1) * np.cos(a[:, 1] * 1.7) * .22; k = np.clip((d_ + wob - .75) / .5, 0, 1)
        for cx, cz, r in YARDS: k = np.minimum(k, np.clip((np.hypot(a[:, 0] - cx, a[:, 1] - cz) + wob * 3 - r) / 2, 0, 1))
        out[ok] = k
    return out

def hill_(p):
    """Spider lilies spilling over the crest the flight climbs past."""
    x, z = p[:, 0], -p[:, 1]; n = np.sin(x * .19 + 1.) * np.cos(z * .23) * .5 + np.sin(x * .47 - z * .31) * .3; r = np.minimum(np.hypot((x - 40) / 17, (z - 292) / 15), np.hypot((x - 27) / 9, (z - 309) / 8)); return np.clip((1.12 - r + n * .4) * 4., 0, 1.6)
def shade_(p, tip, root):
    """Drifts of colour through the grass: straw, russet and a little green, instead of one tone."""
    from mathutils import noise as mn; a = np.array([mn.noise((float(x) * .045, float(y) * .045, 2.)) + .4 * mn.noise((float(x) * .19, float(y) * .19, 5.)) for x, y in p[:, :2]]); g = np.clip(a * 1.9, 0, 1)[:, None]; r = np.clip(-a * 1.9, 0, 1)[:, None]; tip = tip * (1.12, 1.02, .8)
    return tip * (1 - g) * (1 - r) + tip.mean(1)[:, None] * (np.array([1.12, 1.1, .26]) * g + np.array([1.85, .72, .2]) * r), root * (1.1, 1.05, .8)
