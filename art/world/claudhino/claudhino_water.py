"""Water that finds its own way down a cliff: it drops, lands on a ledge, runs along it and drops again."""
def cascade(name, wall, lip, foot, width, out, seed=0, drops=4, throw=3.):
    r = np.random.default_rng(seed + 70); o = np.array((*out, 0.)); o /= np.linalg.norm(o); s = np.array((-o[1], o[0], 0.)); lip = np.asarray(lip, float); q = np.linspace(1, 0, drops + 1); q[1:-1] += r.uniform(-.34, .34, drops - 1) / drops; z = foot + (lip[2] - foot) * q; side = 0.; way = r.choice((-1, 1))
    for i in range(drops):
        p = lip + s * side; p[2] = z[i]; h = wall.hit(p + o * 70 + UP * .5, -o, 170.) if i else None; at = np.array(h) + o * .5 if h is not None else p; at[2] = z[i]
        strands = 1 if i == 0 else int(r.integers(1, 4)); w = width * (.8 + .32 * i)
        for j in range(strands): off = (j - (strands - 1) / 2) * w * .62; fall(f"{name} {i + 1}.{j + 1}", at + s * (off + r.uniform(-.1, .1) * w), z[i + 1] - r.uniform(0, 1.5) * (i < drops - 1), w / strands * r.uniform(.7, 1.15), out, seed * 40 + i * 5 + j, throw * r.uniform(.55, 1.), 3, 1. if strands == 1 else .85, j == 0, i == drops - 1)
        side += way * r.uniform(.35, .9) * width; way = -way if r.random() < .7 else way
