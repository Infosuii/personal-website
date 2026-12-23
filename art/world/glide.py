"""glide.py: calm flights. One line through a few places, every corner ironed out, a speed that suits how close things are, and a view that holds on to what is worth seeing.
WAYS (ways_calm.py) says where each one goes. forge.py flies the camera along it, legs.mjs reads it for the page, and `glide.py PLACE` prints how it moves.
World time runs at 24 a second and the film at 60. A place rests from world frame 150.2 to 330.2; its way in ends there and its way out begins there, however long they are."""
import json, math, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
REST, LEAVE, RATE = 150.2, 330.2, 60.
def heading(az, el=0.): a, e = np.radians(az), np.radians(el); return np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e) + 0 * a], -1)
def soft(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (t * (t * 6 - 15) + 10)
def iron(a, reach, passes=3):
    """Averages over `reach` neighbours either side. Past an end the row goes on as its own reflection, which holds the end still and still rounds the corner next to it."""
    a = np.asarray(a, float); one = a.ndim == 1; a = a[:, None] if one else a; r = int(min(reach, len(a) - 1))
    for _ in range(passes if r > 0 else 0):
        p = np.concatenate([2 * a[0] - a[r:0:-1], a, 2 * a[-1] - a[-2:-r - 2:-1]]); c = np.concatenate([np.zeros((1, a.shape[1])), np.cumsum(p, 0)]); a = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
    return a[:, 0] if one else a
def through(P, n=3000):
    """A smooth curve through all places, sampled evenly along its length."""
    P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; m = len(P)
    if m == 2: Q = P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    else:
        h = np.diff(u); A = np.eye(m); b = np.zeros_like(P)                     # a natural cubic spline
        for i in range(1, m - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
        M = np.linalg.solve(A, b); x = np.linspace(0, u[-1], n); i = np.clip(np.searchsorted(u, x, "right") - 1, 0, m - 2); a, c, k = (u[i + 1] - x)[:, None], (x - u[i])[:, None], h[i][:, None]
        Q = M[i] * a ** 3 / (6 * k) + M[i + 1] * c ** 3 / (6 * k) + (P[i] / k - M[i] * k / 6) * a + (P[i + 1] / k - M[i + 1] * k / 6) * c
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; e = np.linspace(0, s[-1], n); return np.column_stack([np.interp(e, s, Q[:, j]) for j in range(3)]), s[-1]
def fly(way, rest, out):
    """way: dict(sec, via, look, lens, quick, ease). `via` are the places on the way without the resting one, `look` what to look at: (share of the way, azimuth, elevation) or (share, x, y, z).
    `quick`: (share, relative speed), `ease`: seconds it takes to gather speed or to settle. rest: (place, azimuth, elevation, lens). Returns one row a film frame: place, azimuth, elevation, roll, lens."""
    (at, az0, el0, lens0) = rest; n = int(round(way["sec"] * RATE)) + 1; via = [np.array(v, float) for v in way["via"]]; pts = [np.array(at, float)] + via if out else via + [np.array(at, float)]
    P, L = through(pts); m = len(P); gap = L / (m - 1); P = iron(P, way.get("iron", .06 * L) / gap); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]; k = s / L
    q = np.exp(np.interp(k, *np.log(np.array(way.get("quick", ((0, 1), (1, 1))), float) + [[1e-12, 0]]).T[[0, 1]])) if False else np.interp(k, *np.array(way.get("quick", ((0, 1.), (1, 1.))), float).T); q = iron(q, .07 * m)
    clock = np.r_[0, np.cumsum(np.diff(s) / ((q[1:] + q[:-1]) / 2))]; t = np.arange(n) / RATE; T = t[-1]; e = way.get("ease", 2.6 if out else 4.2)
    v = soft(-.04 * e, e, t) if out else (1 - soft(T - e, T + .04 * e, t)) * (soft(-.03 * way["from0"], way["from0"], t) if "from0" in way else 1); pace = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; pace /= pace[-1]
    far = iron(np.interp(pace * clock[-1], clock, s), 5, 2); pos = np.column_stack([np.interp(far, s, P[:, j]) for j in range(3)]); g = far / L
    # where to look: every wish turned into an angle from where the camera is, then one flowing into the next
    keys = [(0., az0, el0)] + list(way["look"]) if out else list(way["look"]) + [(1., az0, el0)]; K = np.array([w[0] for w in keys], float); A = []
    for w in keys:
        if len(w) == 3: A.append(np.tile([w[1], w[2]], (n, 1)))
        else: d = np.array(w[1:4], float) - pos; A.append(np.column_stack([np.degrees(np.arctan2(d[:, 0], d[:, 1])), np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])))]))
    A = np.array(A, float); base = az0 if out else A[-1][0, 0]
    for i in (range(len(keys)) if out else range(len(keys) - 1, -1, -1)):                     # never the long way round
        a = np.degrees(np.unwrap(np.radians(A[i][:, 0]))); ref = base; j = 0 if out else -1; a += 360 * np.round((ref - a[j]) / 360); A[i][:, 0] = a; base = a[-1 if out else 0]
    i = np.clip(np.searchsorted(K, g, "right") - 1, 0, len(K) - 2); f = np.clip((g - K[i]) / np.maximum(K[i + 1] - K[i], 1e-6), 0, 1); f = f * f * (3 - 2 * f); r = np.arange(n); face = A[i, r] * (1 - f)[:, None] + A[i + 1, r] * f[:, None]
    lens = np.array(way.get("lens", ((0, 25.), (1, 25.))), float); lens = np.vstack([[0, lens0], lens]) if out else np.vstack([lens, [1, lens0]]); zoom = np.interp(g, lens[:, 0], lens[:, 1]); w = int(way.get("calm", .5) * RATE)
    face = iron(face, w); zoom = iron(zoom, w)
    turn = np.gradient(np.radians(face[:, 0])) * RATE; go = np.r_[0, np.linalg.norm(np.diff(pos, axis=0), axis=1)] * RATE; roll = np.clip(np.degrees(np.arctan(turn * np.minimum(go, 16.) / 9.8)) * -way.get("bank", .3), -9.5, 9.5); roll = iron(roll * (soft(0, 1.6, t) if out else 1 - soft(T - 2.2, T - .2, t)), int(.45 * RATE))
    if out: roll[0] = 0
    else: roll[-1] = 0
    return np.column_stack([pos, face, roll, zoom])
def sink(way, rest):
    """Down into a small likeness of the next place that stands in this one. The last `hold` frames fly the first ones of that place's way in on a small scale, so the two pictures lie exactly over each other.
    keys: (seconds, how far from there, azimuth and height of where the camera is as seen from there); look: (seconds, azimuth, elevation, lens). onto: place, at (where the likeness has its origin), turn (degrees to the left), scale."""
    (at, az0, el0, lens0) = rest; on = way["onto"]; n = int(round(way["sec"] * RATE)) + 1; hold = on["hold"]; m = n - hold; w = plans()["WAYS"][on["place"]]; B = fly(w["in"], w["rest"], False); t = np.arange(n) / RATE; i = np.arange(n) - m; j = np.clip(i, 0, None)
    back = np.minimum(i, 0)[:, None]; L = B[j].copy(); L[:, :3] += (B[1, :3] - B[0, :3]) * back; c, q = math.cos(math.radians(on["turn"])), math.sin(math.radians(on["turn"])); p = L[:, :3] * on["scale"]; home = np.array(on["at"], float) + np.column_stack([p[:, 0] * c - p[:, 1] * q, p[:, 0] * q + p[:, 1] * c, p[:, 2]]); L[:, 3] -= on["turn"]
    e = way.get("ease", 2.4); v = soft(-.04 * e, e, t); run = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; run = run / run[m] * m / RATE; d0 = np.array(at, float) - home[0]; far = np.linalg.norm(d0); a0 = math.degrees(math.atan2(d0[0], d0[1])); e0 = math.degrees(math.asin(d0[2] / far)); K = np.array([(0, far, a0, e0)] + [(k[0], k[1], a0 + (k[2] - a0 + 180) % 360 - 180, k[3]) for k in way["keys"]], float)
    D = np.column_stack([np.log(K[:, 1]), K[:, 2], K[:, 3]]); D = iron(np.column_stack([np.interp(run, K[:, 0], D[:, k]) for k in range(3)]), 38, 3); off = heading(D[:, 1], D[:, 2]) * (np.exp(D[:, 0]) * (1 - soft(m / RATE - way.get("settle", 2.), m / RATE, t)))[:, None]
    G = np.array([(0, az0, el0, lens0)] + [tuple(k) for k in way["look"]], float); face = iron(np.column_stack([np.interp(run, G[:, 0], G[:, k]) for k in (1, 2, 3)]), 38, 3); k = soft(m / RATE - way.get("turn", 3.2), m / RATE - .2, t)[:, None]; own = np.column_stack([L[:, 3], L[:, 4], L[:, 6]]); own[:, 0] += 360 * np.round((face[m, 0] - own[m, 0]) / 360); face = face * (1 - k) + own * k
    return np.column_stack([home + off, face[:, 0], face[:, 1], L[:, 5] * k[:, 0], face[:, 2]])
def bead(way, rest):
    """Up to a drop of rain that hangs in the air, and nearer still, until it fills the picture. The camera goes where `keys` say: (seconds, metres from the drop, azimuth and height of where the camera is as seen from there);
    `look`: (seconds, azimuth, elevation, lens) until `aim` (from, to: seconds), when it looks straight at the drop. Metres run through their logarithm, so the drop grows at an even pace."""
    (at, az0, el0, lens0) = rest; C = np.array(way["drop"], float); n = int(round(way["sec"] * RATE)) + 1; t = np.arange(n) / RATE; d0 = np.array(at, float) - C; far = np.linalg.norm(d0); a0, e0 = math.degrees(math.atan2(d0[0], d0[1])), math.degrees(math.asin(d0[2] / far))
    e = way.get("ease", 2.); v = soft(-.04 * e, e, t); run = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)] / RATE; run = run * t[-1] / run[-1]; K = np.array([(0, far, a0, e0)] + [(k[0], k[1], a0 + (k[2] - a0 + 180) % 360 - 180, k[3]) for k in way["keys"]], float)
    D = iron(np.column_stack([np.interp(run, K[:, 0], c) for c in (np.log(K[:, 1]), K[:, 2], K[:, 3])]), 32, 3); pos = C + heading(D[:, 1], D[:, 2]) * np.exp(D[:, 0])[:, None]; pos += (np.array(at, float) - pos[0]) * (1 - soft(0, 2., t))[:, None]
    G = np.array([(0, az0, el0, lens0)] + [tuple(k) for k in way["look"]], float); face = iron(np.column_stack([np.interp(run, G[:, 0], G[:, k]) for k in (1, 2, 3)]), 32, 3); q = C - pos; own = np.column_stack([np.degrees(np.arctan2(q[:, 0], q[:, 1])), np.degrees(np.arcsin(q[:, 2] / np.linalg.norm(q, axis=1)))]); k = soft(*way["aim"], t)[:, None]; own[:, 0] += 360 * np.round((face[:, 0] - own[:, 0]) / 360); look = face[:, :2] * (1 - k) + own * k
    turn = np.gradient(np.radians(look[:, 0])) * RATE; roll = iron(np.clip(np.degrees(turn) * way.get("bank", .1), -5, 5) * (soft(0, 1.6, t) * (1 - soft(way["aim"][1] - 1., way["aim"][1] + .6, t))), 27); return np.column_stack([pos, look, roll, face[:, 2]])
def on_drop(way, rows):
    """(second, metres to what is sharp, f-number) on the way to a drop: always sharp on it, with a lens opening that shrinks with the last few inches, so that the lights behind grow into discs but never into fog."""
    D = np.linalg.norm(rows[:, :3] - np.array(way["drop"], float), axis=1); wide = np.interp(np.log(D), np.log([.0072, .0165, .055, .24, 1., 3.6]), [.0011, .0016, .0032, .0065, .009, .009]); i = np.arange(0, len(rows), 4); return [(k / RATE, float(D[k]), float(rows[k, 6] / 1000 / wide[k])) for k in i]
def clock(way, n, out):
    """The world's own time, for a way that has `time`: (seconds, how fast it goes: 1 as ever, 0 stands still). One value a film frame: how many world frames have gone by since the way out began, or are still to come before a way in ends (a minus); and how fast it goes just then."""
    t = np.arange(n) / RATE; K = np.array(way["time"], float); i = np.clip(np.searchsorted(K[:, 0], t, "right") - 1, 0, len(K) - 2); f = np.clip((t - K[i, 0]) / (K[i + 1, 0] - K[i, 0]), 0, 1); f = f * f * (3 - 2 * f); rate = K[i, 1] * (1 - f) + K[i + 1, 1] * f
    gone = np.r_[0, np.cumsum((rate[1:] + rate[:-1]) / 2)] * 24 / RATE; return (gone if out else gone - gone[-1]), rate
def clocks(place): w = plans()["WAYS"].get(place, {}); return {k: clock(w[k], int(round(w[k]["sec"] * RATE)) + 1, k == "out") for k in ("in", "out") if "time" in w.get(k, {})}
def turned(rows):
    """Quaternions (x y z w) in the page's own axes: x right, y up, z towards you. In Blender north is y and up is z."""
    f = heading(rows[:, 3], rows[:, 4]); r = np.stack([f[:, 1], -f[:, 0], 0 * f[:, 0]], 1); r /= np.linalg.norm(r, axis=1)[:, None]; u = np.cross(r, f); a = np.radians(rows[:, 5])[:, None]; x, y = r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a); z = -f
    M = np.stack([x, y, z], 2); to = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]); return M, to @ M
def quats(M):
    q = []
    for m in M:
        t = np.trace(m)
        if t > 0: s = math.sqrt(t + 1) * 2; v = np.array([(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4])
        else: i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2; v = np.zeros(4); v[i] = s / 4; v[j] = (m[j, i] + m[i, j]) / s; v[k] = (m[k, i] + m[i, k]) / s; v[3] = (m[k, j] - m[j, k]) / s
        if q and v @ q[-1] < 0: v = -v
        q.append(v)
    return np.array(q)
def paged(rows): _, M = turned(rows); e = 2 * rows[:, 6] / 36; return np.column_stack([rows[:, 0], rows[:, 2], -rows[:, 1], quats(M), e, e * 16 / 9])
def how(rows):
    """Speed and turning, and how often it changes its mind."""
    v = np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1) * RATE; f = heading(rows[:, 3], rows[:, 4]); w = np.degrees(np.arccos(np.clip((f[1:] * f[:-1]).sum(1), -1, 1))) * RATE; yaw = np.diff(rows[:, 3]) * RATE; big = np.sign(yaw[np.abs(yaw) > 4]); push = np.linalg.norm(np.diff(rows[:, :3], 2, axis=0), axis=1) * RATE ** 2
    return dict(sec=(len(rows) - 1) / RATE, metres=v.sum() / RATE, speed=v.mean(), top=v.max(), turn=w.mean(), most=w.max(), swings=int((np.diff(big) != 0).sum()), push=push.max(), lean=np.abs(rows[:, 5]).max())
def plans(): env = {}; exec(compile(open(os.path.join(HERE, "ways_calm.py")).read(), "ways_calm.py", "exec"), env); return env
def guides(place): return plans().get("GUIDES", {}).get(place, {})
def shared(rows, on):
    """The last `hold` frames look exactly where the first ones of the next place's way in look, so that both skies lie over each other. turn: seconds it takes to come round to that. swing: degrees by which this place is turned against the other one; they only have to move alike."""
    w = plans()["WAYS"][on["place"]]; B = fly(w["in"], w["rest"], False); n, h = len(rows), on["hold"]; t = (np.arange(n) - (n - h)) / RATE; k = soft(-on.get("turn", 1.6), .0, t)[:, None]; i = np.clip(np.arange(n) - (n - h), 0, None); own = B[i][:, 3:7].copy(); back = np.minimum(np.arange(n) - (n - h), 0)[:, None]; own += (B[1, 3:7] - B[0, 3:7]) * back; own[:, 0] += on.get("swing", 0.); own[:, 0] += 360 * np.round((rows[n - h, 3] - own[n - h, 0]) / 360); rows = rows.copy(); rows[:, 3:7] = rows[:, 3:7] * (1 - k) + own * k; return rows
def ways(place):
    w = plans()["WAYS"].get(place)
    if not w: return None
    return {k: sink(w[k], w["rest"]) if "onto" in w[k] else bead(w[k], w["rest"]) if "drop" in w[k] else shared(fly(w[k], w["rest"], True), w[k]["share"]) if "share" in w[k] else fly(w[k], w["rest"], k == "out") for k in ("in", "out") if k in w}
def joins():
    """How every two neighbours are joined, with how long their ways are: out/joins.json, which legs.mjs and the cutting scripts read. The film of a flight is the first way up to `long`'s start, the join, the rest of the second way, a second of rest."""
    out = {}
    for name, j in plans()["JOINS"].items():
        a, b = name.split("-"); na = 378 if a == "intro" else len(ways(a)["out"]); out[name] = {**j, "a": j.get("a", j["long"]), "b": j.get("b", 0), "out": na, "in": len(ways(b)["in"])}
    os.makedirs(f"{HERE}/out", exist_ok=True); json.dump(out, open(f"{HERE}/out/joins.json", "w"), indent=1); return out
if __name__ == "__main__":
    joins()
    for place in sys.argv[1:]:
        got = ways(place)
        for k, rows in got.items():
            m = how(rows); print(f"{place:10s} {k:3s} {m['sec']:4.1f} s {m['metres']:5.0f} m  {m['speed']:5.1f} m/s (top {m['top']:5.1f})  turns {m['turn']:4.1f} deg/s (top {m['most']:4.1f})  swings {m['swings']}  push {m['push']:4.1f}  lean {m['lean']:3.1f}")
            d = f"{HERE}/crew/{place}/out/{place}"
            if os.path.isdir(d): json.dump(np.round(paged(rows), 5).tolist(), open(f"{d}/{'into' if k == 'in' else 'away'}.json", "w"))
