"""Plans the way into the drop: where it goes, how fast it turns, how near anything comes. try_bead.py"""
import sys, numpy as np; sys.path.insert(0, "."); import glide
R = .005; W = glide.plans()["WAYS"]["cysense"]; way = W["out"]; rows = glide.bead(way, W["rest"]); C = np.array(way["drop"]); n = len(rows); D = np.linalg.norm(rows[:, :3] - C, axis=1); az, el = np.unwrap(np.radians(rows[:, 3])), np.radians(rows[:, 4]); turn = np.degrees(np.hypot(np.gradient(az) * np.cos(el), np.gradient(el))) * 60; v = np.linalg.norm(np.gradient(rows[:, :3], axis=0), axis=1) * 60
F = "out/from-tmp/"; p, w, names = np.load(F + "room_p.npy", mmap_mode="r"), np.load(F + "room_w.npy"), np.load(F + "room_names.npy"); bad = np.array([str(q).startswith(("flake", "Drop", "Splash", "Fog", "Wind")) for q in names]); p = np.asarray(p); k = ~bad[w]; p, w = p[k], w[k]
print(" s     x     y     z     az    el  lens  metres-to-drop  speed turn  room  nearest thing")
for i in list(range(0, n, 30)) + [n - 1]:
    q = rows[i, :3]; near = (np.abs(p - q) < 5).all(1); e = np.linalg.norm(p[near] - q, axis=1); j = int(np.argmin(e)) if len(e) else -1; print(f"{i / 60:4.1f} {q[0]:6.2f} {q[1]:6.2f} {q[2]:5.2f} {rows[i, 3]:6.1f} {rows[i, 4]:5.1f} {rows[i, 6]:4.1f} {D[i]:9.4f} {v[i]:6.2f} {turn[i]:5.1f} {(f'{e[j]:.1f}' if j >= 0 else '>5'):>5} {names[w[near][j]] if j >= 0 else ''}")
print("fastest turn", round(float(turn.max()), 1), "fastest", round(float(v.max()), 1), "frames", n, "ends at", round(float(D[-1] / R), 2), "radii")
