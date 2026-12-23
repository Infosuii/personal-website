# Where the rain stops. On the way out this place's clock runs slower and slower until every drop hangs in the air (glide.clock); then the camera goes up to one of them, which holds the winter (joins.py, drop).
def hanging(n=3800, close=40):
    import glide
    way = glide.plans()["WAYS"]["cysense"]["out"]; W = glide.ways("cysense")["out"]; gone, _ = glide.clock(way, len(W), True); end = (glide.LEAVE + float(gone[-1])) / 24; M = glide.turned(W)[0]; at = W[:, :3]; C = np.array(way["drop"], float); r = np.random.default_rng(31)
    # as many in every part of the picture, from arm's length to where they are only glints; a drop further from the camera's line is a little larger
    m = n * 3; k = r.integers(110, 470, m); z = .5 + 14. * r.random(m) ** 1.25; f = 18 / W[k, 6]; v = np.column_stack([r.uniform(-1.12, 1.12, m) * f * z, r.uniform(-1.12, 1.12, m) * f * z * 9 / 16, -z]); P = at[k] + np.einsum("nij,nj->ni", M[k], v)
    # and a few round the one the camera is going to, close enough to go past the glass as large as moons
    a = r.uniform(0, math.tau, close * 6); s = r.uniform(-.55, .5, close * 6); out = .014 + .02 * np.abs(s) + .26 * r.random(close * 6) ** 1.6; F = M[-1]; Q = C + (F @ np.stack([np.cos(a) * out, np.sin(a) * out * .8, s])).T
    def room(P, R, lim, gap):
        """Nothing in the camera's way, and nothing between it and the one drop."""
        ok = np.ones(len(P), bool)
        for i in range(90, len(W), 6):
            d = P - at[i]; l = np.linalg.norm(d, axis=1); ok &= l > lim + 3 * R; g = C - at[i]; L = np.linalg.norm(g)
            if i > 230: g = g / L; own = np.degrees(np.arcsin(np.minimum(R / np.maximum(l, R), 1.))); c = np.degrees(np.arccos(np.clip((d @ g) / np.maximum(l, 1e-9), -1, 1))) - own - math.degrees(math.asin(min(.0052 / L, 1.))); h_ = math.degrees(math.asin(min(.0052 / L, 1.))); ok &= (l > L + R) & (c > (.15 if L > .3 else -99)) | (c > (max(gap, .5 * h_) if L > .3 else 2.5))
        return ok
    far = np.full(len(P), 1e9)
    for i in range(90, len(W), 6): far = np.minimum(far, np.linalg.norm(P - at[i], axis=1))
    R = (.55 + 2. * r.random(len(P)) ** 2.6) * (.0056 + .0036 * far); g_ = room(P, R, .16, 2.2); P, R = P[g_][:n], R[g_][:n]; q = r.uniform(.0021, .0043, len(Q)); g_ = room(Q, q, .004, .16); Q, q = Q[g_][:close], q[g_][:close]; said("hanging", len(P), "far", len(Q), "near")
    P, R = np.r_[P, Q], np.r_[R, q]; o = dots("Rain that stops", P); o["passing"] = 1; tag(o, "size", R); tag(o, "slow", r.uniform(.8, 1.15, len(P)))
    # water: clear glass, with the light of the storm on its shoulder and of the lamps on its belly. Both are drawn on: a glint this small would only flicker if the card had to find it
    def make(t):
        b = t.nodes.new("ShaderNodeBsdfGlass"); b.inputs["IOR"].default_value = 1.333; b.inputs["Roughness"].default_value = 0.; g_ = t.nodes.new("ShaderNodeNewGeometry"); N, I = E(t, g_.outputs["Normal"], True), E(t, g_.outputs["Incoming"], True); c_ = N.dot(I); back = N * (c_ * 2.) - I
        spot_ = lambda az, el, wide: smooth(t, math.cos(math.radians(wide)), math.cos(math.radians(wide * .35)), back.dot(vec(t, *map(float, heading(az, el))))); rim = (1. - c_.sat()) ** 3.
        cool, warm = spot_(-96, 42, 27), spot_(120, -34, 27); x = t.nodes.new("ShaderNodeAddShader"); t.links.new(b.outputs[0], x.inputs[0]); t.links.new(emit(t, vec(t, .72, .95, 1.) * (cool * 1.7 + rim * .14) + vec(t, 1., .5, .16) * (warm * 2.4), 1.), x.inputs[1]); return x.outputs[0]
    c = collection("Hanging drops"); b, f_ = ball_(24, 32); mesh("Hanging drop", b, f_, material("Clear water", make), True, where=c)
    fall = np.array((-2.6, -1.2, -10.8)); g = Geo("Rain that stops"); g.move(offset=vec(g.t, *map(float, fall)) * ((g.T - end) * g.at("slow"))); n1 = g.t.nodes.new("ShaderNodeValue"); n2 = g.t.nodes.new("ShaderNodeValue"); there, long = E(g.t, n1.outputs[0]), E(g.t, n2.outputs[0]); n1.outputs[0].default_value = 1.; n2.outputs[0].default_value = 0.
    s_ = g.at("size") * there; g.dress(c, g.at("size") * 0., tuple(Vector(fall).to_track_quat("-Z", "Y").to_euler()), vec(g.t, s_, s_, s_ * (long + 1.))); g.on(o); o.hide_render = True; o.visible_shadow = False
    def at_(rate): n1.outputs[0].default_value = float(np.clip((.7 - rate) / .3, 0, 1)) * (1 - .45 * min(rate / .4, 1.)); n2.outputs[0].default_value = rate * 17.; o.hide_render = rate >= .7
    ASK.setdefault("pace", []).append(at_)
hanging()
said("Rain that hangs in the air")
