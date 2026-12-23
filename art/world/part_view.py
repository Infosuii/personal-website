import fcntl

# ================================================================ the camera, and what the command line asks for
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 30000; cam.data.clip_start = .1; cam.rotation_mode = "QUATERNION"; cam.data.lens = 28
def look(at, to, lens=None, roll=0., frame=None):
    q = (Vector(at) - Vector(to)).to_track_quat("Z", "Y"); q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    if frame is not None and look.last is not None and q.dot(look.last) < 0: q.negate()
    cam.location = at; cam.rotation_quaternion = q; cam.data.lens = lens or cam.data.lens
    if frame is not None: look.last = q.copy(); cam.keyframe_insert("location", frame=frame); cam.keyframe_insert("rotation_quaternion", frame=frame); cam.data.keyframe_insert("lens", frame=frame)
look.last = None
def flight(keys, every=5, marks=()):
    """keys: (frame, where, looking at, lens, roll). A smooth curve through them all, written down every few frames."""
    f = np.array([k[0] for k in keys], float); v = np.array([[*k[1], *k[2], k[3], k[4] if len(k) > 4 else 0.] for k in keys], float); h = np.diff(f)[:, None]; m = np.zeros_like(v); s = np.diff(v, axis=0) / h
    for i in range(1, len(f) - 1): a, b = s[i - 1], s[i]; m[i] = np.where(a * b > 0, 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / np.where(a == 0, 1, a) + (h[i] + 2 * h[i - 1]) / np.where(b == 0, 1, b)), 0)
    for x in range(int(f[0]), int(f[-1]) + 1, every):
        i = min(max(np.searchsorted(f, x, "right") - 1, 0), len(f) - 2); u = (x - f[i]) / h[i, 0]; g = v[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + v[i + 1] * u * u * (3 - 2 * u) - m[i + 1] * h[i] * u * u * (1 - u); look(tuple(g[:3]), tuple(g[3:6]), g[6], g[7], x)
    S.frame_start, S.frame_end = int(f[0]), int(f[-1])
    for n, x in marks: S.timeline_markers.new(n, frame=x)
corners = {}
def check_flight():
    """Speed, turn and room around the camera all along its flight. Asked for with `path` on the command line."""
    a, b = S.frame_start, S.frame_end; step = max((b - a) // 32, 1); was = None; worst = [0, 0]; near = [1e9, 0]; row = []
    ways = [Vector(v).normalized() for v in ((0, 0, -1), (.5, 0, -1), (-.5, 0, -1), (0, .35, -1), (0, -.35, -1), (1, 0, 0), (-1, 0, 0), (0, -1, 0))]
    for F in range(a, b + 1):
        S.frame_set(F); M = cam.matrix_world; at, q = M.translation.copy(), M.to_quaternion()
        if was:
            turn = math.degrees(q.rotation_difference(was[1]).angle) * FPS; turn = min(turn, 360 * FPS - turn); go = (at - was[0]).length * FPS
            if turn > worst[0]: worst = [turn, F]
            if (F - a) % step == 0:
                dg = bpy.context.evaluated_depsgraph_get(); hits = [S.ray_cast(dg, at, q @ w) for w in ways]; room = min([(h[1] - at).length for h in hits if h[0]] or [9999])
                if room < near[0]: near = [room, F]
                row.append(f"{F}: {go:.0f} m/s {turn:.0f} deg/s {'clear' if room > 9000 else f'{room:.0f} m'}")
        was = (at, q)
    for i in range(0, len(row), 5): print("  " + " | ".join(row[i:i + 5]))
    said(f"fastest turn {worst[0]:.0f} deg/s at frame {worst[1]}, closest thing {near[0]:.1f} m at frame {near[1]}")
def on_screen(points):
    "Where points of the world land in the picture: x from the left, y from the top, both 0 to 1, and how far away."
    from bpy_extras.object_utils import world_to_camera_view as to_view
    return [[round(q.x, 5), round(1 - q.y, 5), round(q.z, 2)] for q in (to_view(S, cam, Vector(p[:3])) for p in np.asarray(points, float).reshape(-1, 3))]
def how_near(path, w=960):
    """Draws how close everything is, white near and black far, so the page can lean a still picture in depth. Returns a function that reads it at a place on screen, and how many metres away white is."""
    r, v, im, c = S.render, S.view_layers[0], S.render.image_settings, S.cycles; was = (S.compositing_node_group, r.resolution_x, r.resolution_y, c.samples, c.use_denoising, r.use_motion_blur, im.file_format, r.filepath)
    t = bpy.data.node_groups.new("Near", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); a = t.nodes.new("CompositorNodeRLayers"); b = t.nodes.new("NodeGroupOutput"); v.use_pass_z = True
    t.links.new(a.outputs["Depth"], b.inputs[0]); S.compositing_node_group = t; r.resolution_x, r.resolution_y = w, w * 9 // 16; c.samples = 1; c.use_denoising = r.use_motion_blur = False; im.file_format = "OPEN_EXR"; im.color_depth = "32"; r.filepath = path + ".exr"
    gone = [o for o in S.objects if o.get("passing") and not o.hide_render]                      # rain, snow, petals and birds have moved on by the time anybody looks
    for o in gone: o.hide_render = True
    bpy.ops.render.render(write_still=True); i = bpy.data.images.load(path + ".exr"); x, y = i.size; q = np.empty(x * y * 4, "f4"); i.pixels.foreach_get(q); k = 1 / np.maximum(q.reshape(y, x, 4)[::-1, :, 0], .05); bpy.data.images.remove(i); os.remove(path + ".exr"); top = np.percentile(k, 99)
    k = np.clip(k / top, 0, 1) ** .5                      # the eye wants more depth in the middle distance than strict perspective gives
    def slide(k, f, n): e = np.pad(k, n, "edge"); return f([e[u:u + y, s:s + x] for u in range(2 * n + 1) for s in range(2 * n + 1)], axis=0)
    k = slide(k, np.max, 2); k = slide(slide(k, np.mean, 2), np.mean, 3)     # edges belong to whatever is in front, and fade softly
    for o in gone: o.hide_render = False
    with open(path + ".pgm", "wb") as f: f.write(b"P5 %d %d 255\n" % (x, y)); f.write((k * 255).astype("u1").tobytes())
    S.compositing_node_group, r.resolution_x, r.resolution_y, c.samples, c.use_denoising, r.use_motion_blur, im.file_format, r.filepath = was; bpy.data.node_groups.remove(t)
    return (lambda sx, sy: round(float(k[min(max(int(sy * y), 0), y - 1), min(max(int(sx * x), 0), x - 1)]), 3)), 1 / float(top)
def calm_way_(region):
    """Flies the camera along its calm way (glide.py, ways_calm.py), and moves everything else that was timed to the old one along with it."""
    import glide
    W = {} if "--old" in args else glide.ways(region) or {}
    if not W: return W
    lo = glide.REST - (len(W["in"]) - 1) * .4 if "in" in W else 1.; hi = glide.LEAVE + (len(W["out"]) - 1) * .4 if "out" in W else 480.; a_, b_ = [1., 44., 150., 330., 436., 480.], [lo, lo + 27., 150., 330., hi - 27., hi]
    if "in" not in W: b_[:2] = a_[:2]
    if "out" not in W: b_[4:] = a_[4:]
    to = lambda w: w + (b_[0] - a_[0] if w < 1 else b_[-1] - a_[-1] if w > 480 else 0) if not 1 <= w <= 480 else float(np.interp(w, a_, b_))
    cam.animation_data_clear(); cam.data.animation_data_clear(); moved = 0
    for act in bpy.data.actions:
        for l_ in act.layers:
            for s_ in l_.strips:
                for bag in s_.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points: k.co.x = to(k.co.x); moved += 1
                        fc.update()
    last = None
    for way, rows in W.items():
        M, _ = glide.turned(rows); z = lo if way == "in" else glide.LEAVE
        for i, (r, m) in enumerate(zip(rows, M)):
            q = Matrix(m.tolist()).to_quaternion()
            if last and q.dot(last) < 0: q.negate()
            last = q; cam.location = r[:3]; cam.rotation_quaternion = q; cam.data.lens = r[6]
            for path in ("location", "rotation_quaternion"): cam.keyframe_insert(path, frame=z + i * .4)
            cam.data.keyframe_insert("lens", frame=z + i * .4)
        focus = glide.plans()["WAYS"][region][way].get("focus")                 # (second, metres to what is sharp, f-number): only where something small is looked at closely
        if focus == "drop": focus = glide.on_drop(glide.plans()["WAYS"][region][way], rows); cam.data.clip_start = .001
        if focus:
            dof = cam.data.dof; dof.use_dof = True; K_f = np.log(np.array([k[1:] for k in focus], float)); sec_ = [k[0] for k in focus]
            for i in range(0, len(rows), 4):
                dof.focus_distance, dof.aperture_fstop = (float(math.exp(np.interp(i / 60., sec_, K_f[:, j]))) for j in (0, 1)); dof.keyframe_insert("focus_distance", frame=z + i * .4); dof.keyframe_insert("aperture_fstop", frame=z + i * .4)
    S.frame_start, S.frame_end = max(0, int(lo)), int(hi) + 1; said("calm way", {k: f"{(len(v) - 1) / 60:.1f} s" for k, v in W.items()}, f"world {lo:.1f} to {hi:.1f}, {moved} keys moved"); gd_guides_(region, W, {"in": lo, "out": glide.LEAVE}); W["zero"] = {"in": lo, "out": glide.LEAVE}; W["clock"] = glide.clocks(region); return W
def slow_(W, zero, F, i):
    """The world's moment for a film frame. Where its clock runs slow or stands still (glide.clock), the camera goes on in film time: its own keys are moved to where the world is, and whatever is in ASK["pace"] hears how fast time runs."""
    import glide
    way = next((k for k in W.get("clock", {}) if W["zero"][k] == zero), None) if W else None
    if not way: return i
    gone, rate = W["clock"][way]; k = min(max(F - 1, 0), len(gone) - 1); w = (glide.LEAVE if way == "out" else glide.REST) + float(gone[k]); by = w - i - ASK.get("late", 0.); ASK["late"] = w - i
    for a_ in {x.animation_data.action for x in (cam, cam.data) if x.animation_data and x.animation_data.action}:
        for l_ in a_.layers:
            for s_ in l_.strips:
                for bag in s_.channelbags:
                    for fc in bag.fcurves:
                        for part in ("co", "handle_left", "handle_right"): v_ = np.empty(2 * len(fc.keyframe_points), "f4"); fc.keyframe_points.foreach_get(part, v_); v_[::2] += by; fc.keyframe_points.foreach_set(part, v_)
                        fc.update()
    for f_ in ASK.get("pace", []): f_(float(rate[k]))
    return w
def moment_(w): S.frame_set(math.floor(w), subframe=w - math.floor(w))
def flow_(W):
    """What the eye gets: how many picture widths a second things slide past, and how much room there is around the camera."""
    skip = ("veil", "cloud", "mist", "vapour", "air |", "scud", "rain", "snow in", "petal", "morning", "aurora", "blossom in", "sky", "stars", "guide")
    def cast(dg, p, d, far=1e9):
        o = p.copy()
        for _ in range(10):
            hit, q, n, i, ob, mw = S.ray_cast(dg, o, d)
            if not hit or (q - p).length > far: return None, None
            if ob.get("passing") or any(w in ob.name.lower() for w in skip): o = q + d * .05; continue
            return q, ob.name
        return None, None
    ways_ = [Vector(v).normalized() for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (.7, 0, -.7), (-.7, 0, -.7), (.7, -.5, -.5), (-.7, -.5, -.5), (0, -.7, -.7), (0, .7, -.7), (.35, 0, -1), (-.35, 0, -1), (0, 0, -1))]
    for way in ("in", "out"):
        if way not in W: continue
        n = len(W[way]); z = W["zero"][way]; rows = []; low = (1e9, 0, "")
        for F in range(1, n - 1, 15):
            w = z + (F - 1) * .4; moment_(w); dg = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world.copy(); lens = cam.data.lens / 18; got = []
            for d in ways_:
                q, who = cast(dg, M.translation, (M.to_3x3() @ d).normalized(), 60)
                if q and (q - M.translation).length < low[0]: low = ((q - M.translation).length, F, who)
            P = []
            for y in np.linspace(-.5, .5, 6):
                for x in np.linspace(-.92, .92, 10):
                    d = M.to_3x3() @ Vector((x / lens, y / lens, -1)).normalized(); q, _ = cast(dg, M.translation, d); P.append((x, y, q or M.translation + d * 3000))
            moment_(w + .4); bpy.context.evaluated_depsgraph_get(); I_ = cam.matrix_world.inverted(); e = cam.data.lens / 18
            for x, y, q in P: v = I_ @ q; got.append(math.hypot(v.x / -v.z * e - x, v.y / -v.z * e - y) / 2 * 60 if v.z < -.01 else 3.)
            rows.append((F, np.median(got), np.percentile(got, 80)))
        r = np.array(rows); said("flow", way, f"usual {r[:, 1].mean():.2f}  faster parts {r[:, 2].mean():.2f}  worst {r[:, 2].max():.2f} at {(r[np.argmax(r[:, 2]), 0] - 1) / 60:.1f} s  nearest {low[0]:.1f} m at {(low[1] - 1) / 60:.1f} s ({low[2]})"); print("   by the half second:", " ".join(f"{v:.2f}" for v in r[::2, 1]), "|", " ".join(f"{v:.2f}" for v in r[::2, 2]))
def finish(region):
    """still F… [--w --cpu --s --at --to --lens --tag --depth], path, save, or nothing."""
    src = open(f"{HERE}/forge_picture.py").read(); exec(compile(src, "forge_picture.py", "exec"), globals()); S.cycles.transparent_max_bounces = ASK["depth"]; w = opt("--w", 1600); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, w * 9 // 16, 100
    tris = 0; dg = bpy.context.evaluated_depsgraph_get(); n_ = 0
    for i in dg.object_instances: n_ += 1; tris += len(i.object.data.polygons) if i.object.type == "MESH" else 0
    said(region, len(S.objects), "objects", f"{n_:,} instances, {tris / 1e6:.0f} M faces drawn")
    if "--cpu" in args: S.cycles.device = "CPU"; S.cycles.denoising_use_gpu = False; S.render.threads_mode = "FIXED"; S.render.threads = opt("--threads", 12)
    W_ = calm_way_(region)
    for f_ in ASK.get("after", []): f_()      # what goes by the calm way's own clock, such as a cloud to fly through (crew/passage/vapour.py)
    if "volume" in ASK: S.cycles.volume_biased = True; S.cycles.volume_step_rate = ASK["volume"]; S.cycles.volume_max_steps = 420
    if "flow" in args: flow_(W_)
    if "probe" in args: probe_(region, W_)
    if "path" in args: check_flight()
    if "track" in args:                                                        # where the camera is in every frame, in the page's own axes: position, turn, lens. A scene with nothing but the camera answers at once
        T = bpy.data.scenes.new("Track"); T.collection.objects.link(cam); T.camera = cam; rows = []; turn_ = Euler((-math.pi / 2, 0, 0)).to_quaternion(); last = None
        for F in range(S.frame_start, S.frame_end + 1):
            T.frame_set(F); o = cam.evaluated_get(T.view_layers[0].depsgraph); M = o.matrix_world; at = M.translation; q = turn_ @ M.to_quaternion(); e = 2 * o.data.lens / o.data.sensor_width
            if last and q.dot(last) < 0: q.negate()
            last = q.copy(); rows.append([round(float(v), 5) for v in (at.x, at.z, -at.y, q.x, q.y, q.z, q.w, e, e * 16 / 9)])
        bpy.data.scenes.remove(T); os.makedirs(f"{SHOP}/out/{region}", exist_ok=True); json.dump(rows, open(f"{SHOP}/out/{region}/track.json", "w")); said("track", len(rows), rows[0][:3], rows[-1][:3])
    if "still" in args:
        tag = opt("--tag", "still"); os.makedirs(f"{SHOP}/out/{region}", exist_ok=True); fr = [int(a) for a in args[args.index("still") + 1:] if a.isdigit() and args[args.index(a) - 1][:2] != "--"] or [240]
        for F in fr[:12]:
            S.frame_set(F)
            if "--at" in args: look([float(v) for v in opt("--at", "0,0,0").split(",")], [float(v) for v in opt("--to", "0,1,0").split(",")], opt("--lens", 28.)); cam.animation_data_clear(); cam.data.animation_data_clear()
            S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93; S.render.filepath = f"{SHOP}/out/{region}/{tag}-{F}.jpg"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
            if door: fcntl.flock(door, fcntl.LOCK_EX)                       # one picture at a time on the card
            k = time.time(); bpy.ops.render.render(write_still=True); said("drawn", F, f"{time.time() - k:.0f}s")
            near, reach = how_near(f"{SHOP}/out/{region}/{tag}-{F}") if "--depth" in args else (None, 1)
            if door: door.close()
            marks = {n: [[*p, near(*p[:2])] if near else p for p in on_screen(q)] for n, q in corners.items()}
            if near:                                                           # the page paints in ink with the same camera, in its own axes: x right, y up, z towards you
                at, q = cam.matrix_world.translation, Euler((-math.pi / 2, 0, 0)).to_quaternion() @ cam.matrix_world.to_quaternion(); e = 2 * cam.data.lens / cam.data.sensor_width
                marks["camera"] = [[round(float(v), 5) for v in (at.x, at.z, -at.y, q.x, q.y, q.z, q.w, e, e * 16 / 9, 0, 0, reach)]]
            if marks: json.dump(marks, open(f"{SHOP}/out/{region}/{tag}-{F}.json", "w"))
    if "--views" in args:                                                      # several looks from one build: "tag|x,y,z|x,y,z|lens|frame;…" (an empty place means the flight's own camera)
        eye = cam.copy(); eye.data = cam.data.copy(); eye.animation_data_clear(); eye.data.animation_data_clear(); S.collection.objects.link(eye); os.makedirs(f"{SHOP}/out/{region}", exist_ok=True)
        for v in opt("--views", "").split(";"):
            tag, a, b, lens, F = (v.split("|") + ["", "", "", ""])[:5]; S.frame_set(int(F or 240)); S.camera = cam
            if b: a = Vector([float(c) for c in a.split(",")]) if a else cam.matrix_world.translation.copy(); d = Vector([float(c) for c in b.split(",")]) - a; eye.matrix_world = Matrix.Translation(a) @ d.to_track_quat("-Z", "Y").to_matrix().to_4x4(); eye.data.lens = float(lens or 28); S.camera = eye
            S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93; S.render.filepath = f"{SHOP}/out/{region}/{tag}.jpg"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
            if door: fcntl.flock(door, fcntl.LOCK_EX)
            k = time.time(); bpy.ops.render.render(write_still=True); said("drawn", tag, f"{time.time() - k:.0f}s"); door and door.close()
        S.camera = cam
    if "film" in args:                                                         # film A B [--step 2 --fps 60 --w 1600 --s 32]: frames A to B of the finished film; frames that exist are skipped, so it can be stopped and started
        a, b = [int(v) for v in args[args.index("film") + 1:args.index("film") + 3]]; gap, rate = opt("--step", 2), opt("--fps", 60); zero = W_["zero"][opt("--way", "in")] if "--way" in args else 1.; folder = f"{SHOP}/" + opt("--out", "film"); os.makedirs(folder, exist_ok=True)
        im = S.render.image_settings; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "8"; im.compression = 30; own = opt("--own", 0); S.render.motion_blur_shutter = opt("--blur", .12) * (1 if own else 24 / rate)      # --own 1: the timeline already counts the film's frames
        for o in bpy.data.objects: o.cycles.use_motion_blur = o.type == "CAMERA" or bool(o.get("guide")); o.cycles.use_deform_motion = o.cycles.use_deform_motion and not o.get("guide")            # only the camera's own movement blurs: for every leaf as well, the card would spend most of its time sorting them
        jobs = [(zero, folder, int(v)) for v in opt("--pick", "").split(",")] if "--pick" in args else [(zero, folder, F) for F in range(a, b + 1, gap)]      # --pick 61,240: only these; --picks "in:1,61;out:1,61": these of the calm ways, each in a folder of its own
        if "--picks" in args: jobs = [(W_["zero"][w_], f"{folder}-{w_}", int(v)) for w_, l_ in (q.split(":") for q in opt("--picks", "").split(";")) for v in l_.split(",")]; [os.makedirs(j[1], exist_ok=True) for j in jobs]
        full = S.cycles.samples      # inside a cloud everything is soft: "thin" says from when to when, and what share of the samples will do
        for zero, folder, F in jobs:
            path = f"{folder}/{F:04d}.png"
            if os.path.exists(path): continue
            i = F if own else slow_(W_, zero, F, zero + (F - 1) * 24 / rate); moment_(i); S.cycles.samples = max(6, round(full * min([k for a_, b_, k in ASK.get("thin", []) if a_ <= i <= b_] + [1.]))); S.render.filepath = f"{folder}/part-{F:04d}.png"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
            if door: fcntl.flock(door, fcntl.LOCK_EX)
            k = time.time(); bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, path); said("film", F, f"{time.time() - k:.1f}s"); door and door.close()
    if "matte" in args:                                                        # matte A B --way out [--step 2 --w 2560 --out matte]: where the pane called "window" can be seen in a film frame, white on black, with everything that passes in front of it (joins.py, tunnel)
        a, b = [int(v) for v in args[args.index("matte") + 1:args.index("matte") + 3]]; zero = W_["zero"][opt("--way", "in")]; folder = f"{SHOP}/" + opt("--out", "matte"); os.makedirs(folder, exist_ok=True); r, v, im, c = S.render, S.view_layers[0], S.render.image_settings, S.cycles; dark_ = bpy.data.materials.new("Nothing"); dark_.use_nodes = True; t_ = dark_.node_tree; t_.nodes.clear(); d_ = t_.nodes.new("ShaderNodeBsdfDiffuse"); d_.inputs[0].default_value = (0, 0, 0, 1); t_.links.new(d_.outputs[0], t_.nodes.new("ShaderNodeOutputMaterial").inputs[0]); v.material_override = dark_
        pane = next(o for o in S.objects if o.get("window")); [setattr(o, "hide_render", True) for o in S.objects if o.type == "LIGHT" or any(k in o.name.lower() for k in ("smoke", "mist", "veil", "breath", "tatter", "fog", "spray"))]; q_ = np.array([pane.matrix_world @ p_.co for p_ in pane.data.vertices]); m_ = q_.mean(0); n_ = np.array(pane.matrix_world.to_3x3() @ pane.data.polygons[0].normal); eye = np.array(cam.matrix_world.translation); L_ = bpy.data.lights.new("Pane", "AREA"); L_.shape = "RECTANGLE"; L_.size, L_.size_y = 7.6, 7.4; L_.energy = 40.; lo = bpy.data.objects.new("Pane", L_); S.collection.objects.link(lo); n_ = n_ if n_ @ (eye - m_) > 0 else -n_; lo.location = m_; lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = Vector(n_.tolist()).to_track_quat("Z", "Y"); lo.visible_camera = True; pane.hide_render = True
        S.world = None; S.compositing_node_group = None; r.use_compositing = False; r.resolution_x, r.resolution_y = w, w * 9 // 16; c.samples = 16; c.use_denoising = False; c.max_bounces = 0; im.file_format = "OPEN_EXR"; im.color_mode = "RGB"; im.color_depth = "16"
        for F in range(a, b + 1, opt("--step", 1)):
            path = f"{folder}/{F:04d}.exr"
            if os.path.exists(path): continue
            moment_(slow_(W_, zero, F, zero + (F - 1) * .4)); r.filepath = f"{folder}/part.exr"; k = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, path); said("matte", F, f"{time.time() - k:.1f}s")
        return
    if "maps" in args:                                                         # maps A B [--way in|out] [--w 960] [--out maps]: where in the world every point of a film frame lies (joins.py lets one place turn into the next street by street)
        a, b = [int(v) for v in args[args.index("maps") + 1:args.index("maps") + 3]]; zero = W_["zero"][opt("--way", "in")]; folder = f"{SHOP}/" + opt("--out", "maps"); os.makedirs(folder, exist_ok=True); r, v, im, c = S.render, S.view_layers[0], S.render.image_settings, S.cycles
        t = bpy.data.node_groups.new("Where", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); n_ = t.nodes.new("CompositorNodeRLayers"); o_ = t.nodes.new("NodeGroupOutput"); v.use_pass_position = True; t.links.new(n_.outputs["Position"], o_.inputs[0]); S.compositing_node_group = t; r.resolution_x, r.resolution_y = w, w * 9 // 16; c.samples = 1; c.use_denoising = r.use_motion_blur = False; cam.data.dof.use_dof = False; im.file_format = "OPEN_EXR"; im.color_mode = "RGB"; im.color_depth = "32"
        for o in S.objects:
            if o.get("passing") or o.get("guide") or any(k in o.name.lower() for k in ("smoke", "mist", "veil", "cloud")): o.hide_render = True; o.animation_data and o.animation_data_clear()
        for F in range(a, b + 1, opt("--step", 1)):
            path = f"{folder}/{F:04d}.exr"
            if os.path.exists(path): continue
            moment_(slow_(W_, zero, F, zero + (F - 1) * .4)); r.filepath = f"{folder}/part.exr"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None; door and fcntl.flock(door, fcntl.LOCK_EX); k = time.time(); bpy.ops.render.render(write_still=True); os.replace(r.filepath, path); said("map", F, f"{time.time() - k:.1f}s"); door and door.close()
    if "tele" in args:                                                         # tele FRAME --way in --lenses 24,60 --telew 3840: the middle of a film frame through longer lenses, for what a drop magnifies (joins.py, drop) -> OUT-24.png, OUT-60.png. --aim azimuth,height: where the longest one looks
        F = int(args[args.index("tele") + 1]); zero = W_["zero"][opt("--way", "in")]; moment_(slow_(W_, zero, F, zero + (F - 1) * .4)); r, im = S.render, S.render.image_settings; cam.animation_data_clear(); cam.data.animation_data_clear(); r.use_motion_blur = False; tw = opt("--telew", 3840); level_ = cam.matrix_world.to_quaternion(); r.resolution_x, r.resolution_y = tw, tw * 9 // 16; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "16"
        for l_ in opt("--lenses", "24,60").split(","):
            aim_ = [float(v) for v in opt("--aim", "").split(",") if v]; cam.rotation_quaternion = level_ if float(l_) < 40 or not aim_ else Vector(heading(*aim_)).to_track_quat("-Z", "Y"); cam.data.lens = float(l_); r.filepath = f"{SHOP}/{opt('--out', 'pano')}-{l_}.png"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None; door and fcntl.flock(door, fcntl.LOCK_EX); k = time.time(); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); said("lens", l_, f"{time.time() - k:.0f}s"); door and door.close()
    if "pano" in args:                                                         # pano FRAME [--way in|out] [--at x,y,z] [--w 4096] [--out pano]: everything there is to see from one spot at the moment of a film frame, all the way round, north in the middle (joins.py, drop)
        F = int(args[args.index("pano") + 1]); zero = W_["zero"][opt("--way", "in")]; moment_(slow_(W_, zero, F, zero + (F - 1) * .4)); at = Vector([float(v) for v in opt("--at", "0,0,0").split(",")]) if "--at" in args else cam.matrix_world.translation.copy(); cam.animation_data_clear(); cam.data.animation_data_clear(); r = S.render
        cam.location = at; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = Euler((math.pi / 2, 0, 0)).to_quaternion(); cam.data.dof.use_dof = False; cam.data.type = "PANO"
        for h_ in (cam.data, getattr(cam.data, "cycles", None)):
            if hasattr(h_, "panorama_type"): h_.panorama_type = "EQUIRECTANGULAR"
        for n_ in S.compositing_node_group.nodes if S.compositing_node_group else []:
            if n_.bl_idname == "CompositorNodeGlare": n_.inputs["Size"].default_value *= .25
        r.use_motion_blur = False; w = opt("--panow", w); r.resolution_x, r.resolution_y = w, w // 2; im = r.image_settings; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "16"; r.filepath = f"{SHOP}/{opt('--out', 'pano')}.png"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None; door and fcntl.flock(door, fcntl.LOCK_EX); k = time.time(); bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); said("pano", [round(v, 2) for v in at], f"{time.time() - k:.0f}s"); door and door.close()
    if "pace" in args:                                                         # pace F: where the time goes in three film frames, with motion blur and without it
        F0 = int(args[args.index("pace") + 1]); S.render.image_settings.file_format = "JPEG"; S.render.motion_blur_shutter = opt("--blur", .12) * 24 / 60; mark = {}
        def note_(k):
            def f(*_): mark[k] = time.time()
            return f
        bpy.app.handlers.render_pre.append(note_("pre")); bpy.app.handlers.render_post.append(note_("post")); bpy.app.handlers.render_stats.append(lambda s, *_: [mark.setdefault(k, time.time()) for k in ("Sample", "Denois", "Building BVH", "Updating") if k in s])
        for blur in ("camera", "none"):
            S.render.use_motion_blur = blur != "none"
            for o in bpy.data.objects: o.cycles.use_motion_blur = blur == "all"
            for F in range(F0, F0 + 8, 2):
                i = 1 + (F - 1) * .4; k = time.time(); S.frame_set(int(i), subframe=i - int(i)); a_ = time.time(); mark.clear(); S.render.filepath = f"{SHOP}/out/{region}/pace-{blur}.jpg"; bpy.ops.render.render(write_still=True); e_ = time.time()
                said("pace", blur, F, f"frame_set {a_ - k:.1f}", *[f"{n}@{t - a_:.1f}" for n, t in sorted(mark.items(), key=lambda q: q[1])], f"all {e_ - a_:.1f}")
    if "near" in args:                                                         # near FRAME: the small things closest to the lens that fill more than a hundredth of the picture's width
        f_ = float(args[args.index("near") + 1]); S.frame_set(int(f_), subframe=f_ - int(f_)); dg = bpy.context.evaluated_depsgraph_get(); c_ = S.camera.evaluated_get(dg); I_ = c_.matrix_world.inverted(); k = c_.data.lens / c_.data.sensor_width; got = []
        for i in dg.object_instances:
            if i.object.type != "MESH": continue
            q = I_ @ i.matrix_world.translation; r = max(i.object.dimensions) / max(max(i.object.scale), 1e-6) * max(i.matrix_world.to_scale()) if i.is_instance else 0.
            if q.z < -.05 and 0 < r < 1.5 and abs(q.x / q.z) * k < .5 and abs(q.y / q.z) * k < .32 and r / -q.z * k > .01: got.append((-q.z, i.object.name, r, .5 - q.x / q.z * k, .5 + q.y / q.z * k * 16 / 9))
        for d_, n_, r_, x_, y_ in sorted(got)[:14]: said("near", f_, f"{d_:.2f} m {n_} {r_ * 100:.1f} cm at {x_:.3f},{y_:.3f}")
    if "pick" in args:                                                         # pick FRAME "x,y;x,y": what is at these places in the picture (0 to 1 from the top left), one thing behind the other
        f_, spots = int(args[args.index("pick") + 1]), args[args.index("pick") + 2]; S.frame_set(f_); dg = bpy.context.evaluated_depsgraph_get(); c_ = S.camera.evaluated_get(dg); M_ = c_.matrix_world; tr, br, bl, tl = [Vector(v) for v in c_.data.view_frame(scene=S)]
        for x, y in [[float(v) for v in q.split(",")] for q in spots.split(";")]:
            d = (M_.to_3x3() @ (tl + (tr - tl) * x + (bl - tl) * y)).normalized(); p = M_.translation.copy(); got = []
            for _ in range(6):
                hit, q, n, i, ob, mw = S.ray_cast(dg, p, d)
                if not hit: got.append("sky"); break
                m = ob.evaluated_get(dg).data.materials if ob.type == "MESH" else []; got.append(f"{ob.name} [{', '.join(k.name for k in m if k)[:36]}] root {[round(v, 1) for v in mw.translation]} hit {[round(v, 1) for v in q]} {(q - M_.translation).length:.1f} m"); p = q + d * .05
            said("pick", f_, (x, y), " > ".join(got))
    if "chart" in args:                                                        # chart X0 Y0 X1 Y1 [--n 170 --top 900]: a map from above, heights and what stands where, for drawing a route on
        x0, y0, x1, y1 = [float(v) for v in args[args.index("chart") + 1:args.index("chart") + 5]]; n_ = opt("--n", 170); top = opt("--top", 900.); step = max(x1 - x0, y1 - y0) / n_; dg = bpy.context.evaluated_depsgraph_get(); X, Y = np.arange(x0, x1, step), np.arange(y0, y1, step); Z = np.full((len(Y), len(X)), np.nan); who = np.zeros((len(Y), len(X)), int); names = {}
        for j, y in enumerate(Y):
            for i, x in enumerate(X):
                p = Vector((x, y, top))
                for _ in range(12):                                            # clouds, mist and rain are not in anybody's way
                    hit, q, n, idx, ob, mw = S.ray_cast(dg, p, Vector((0, 0, -1)))
                    if not hit: break
                    if ob.get("passing") or any(w in ob.name.lower() for w in ("veil", "cloud", "mist", "vapour", "air |", "scud", "rain", "snow in", "petal", "morning", "aurora", "blossom in", "sky", "stars")): p = q - Vector((0, 0, .05)); continue
                    Z[j, i] = q.z; who[j, i] = names.setdefault(ob.name, len(names) + 1); break
        os.makedirs(f"{SHOP}/out/{region}", exist_ok=True); np.savez(f"{SHOP}/out/{region}/chart.npz", x=X, y=Y, z=Z, who=who, names=np.array(list(names))); said("chart", Z.shape, "heights", np.nanmin(Z).round(1), np.nanmax(Z).round(1), len(names), "things")
    if "save" in args:
        os.makedirs(f"{SHOP}/shores", exist_ok=True); S.frame_set(240); json.dump(corners, open(f"{SHOP}/shores/{region}.json", "w"), default=lambda v: [float(q) for q in v] if hasattr(v, "__len__") else float(v)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{SHOP}/shores/{region}.blend", compress=True); said("saved", region)
