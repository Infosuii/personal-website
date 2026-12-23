# Runs last inside intro.py, in the kit's own names. On the way out of DOOMSDAY embers rise from the camp fire and go ahead of the camera, on to Claudhino.
def ember_out():
    C = np.array(OUT_["cam"], float).reshape(-1, 4, 4); to = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); n = int(round((len(C) - 1) / 24 * 60)) + 1; x = np.linspace(0, len(C) - 1, n)
    each = lambda v: np.column_stack([np.interp(x, np.arange(len(C)), v[:, j]) for j in range(3)]); pos, r, f = (glide.iron(each(to(v)), 4, 2) for v in (C[:, 3, :3], C[:, 0, :3], -C[:, 2, :3])); f /= np.linalg.norm(f, axis=1)[:, None]
    az, el = np.degrees(np.arctan2(f[:, 0], f[:, 1])), np.degrees(np.arcsin(f[:, 2])); r0 = np.stack([f[:, 1], -f[:, 0], 0 * f[:, 0]], 1); r0 /= np.linalg.norm(r0, axis=1)[:, None]; u0 = np.cross(r0, f); roll = np.degrees(np.arctan2((r * u0).sum(1), (r * r0).sum(1))); p = np.array(OUT_["proj"], float)
    rows = np.column_stack([pos, az, el, roll, np.full(n, 18 * p[0])]); T = (n - 1) / 60; dx, dy = p[8] / 2, -p[9] / 2; hand = [GD_HAND[0] + dx, GD_HAND[1] + dy, GD_HAND[2]]; fire = np.array(old["hearth"], float) + (0, 0, 1.3)
    GD.update(step=1., rate=60); gd_ember(rows, 989, [[k[0], k[1] + dx, k[2] + dy, k[3]] for k in ((0., .56, .6, 18), (2.2, .6, .56, 13), (3.8, .5, .48, 11))] + [[T - .6, *hand], [T, *hand]], start=(fire, .5, 2.7)); GD.update(step=.4, rate=24); said("embers", n, "from", fire.round(1), "seen from", pos[0].round(1))
if opt("--rest", "") == "leave" and "--noguide" not in args: import glide; ember_out()
