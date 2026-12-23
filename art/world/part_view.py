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
def finish(region):
    """still F… [--w --cpu --s --at --to --lens --tag --depth], path, save, or nothing."""
    src = open(f"{HERE}/forge_picture.py").read(); exec(compile(src, "forge_picture.py", "exec"), globals()); S.cycles.transparent_max_bounces = ASK["depth"]; w = opt("--w", 1600); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, w * 9 // 16, 100
    tris = 0; dg = bpy.context.evaluated_depsgraph_get(); n_ = 0
    for i in dg.object_instances: n_ += 1; tris += len(i.object.data.polygons) if i.object.type == "MESH" else 0
    said(region, len(S.objects), "objects", f"{n_:,} instances, {tris / 1e6:.0f} M faces drawn")
    if "--cpu" in args: S.cycles.device = "CPU"; S.cycles.denoising_use_gpu = False; S.render.threads_mode = "FIXED"; S.render.threads = opt("--threads", 12)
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
        a, b = [int(v) for v in args[args.index("film") + 1:args.index("film") + 3]]; gap, rate = opt("--step", 2), opt("--fps", 60); folder = f"{SHOP}/" + opt("--out", "film"); os.makedirs(folder, exist_ok=True)
        im = S.render.image_settings; im.file_format = "PNG"; im.color_mode = "RGB"; im.color_depth = "8"; im.compression = 30; own = opt("--own", 0); S.render.motion_blur_shutter = opt("--blur", .12) * (1 if own else 24 / rate)      # --own 1: the timeline already counts the film's frames
        for o in bpy.data.objects: o.cycles.use_motion_blur = o.type == "CAMERA"            # only the camera's own movement blurs: for every leaf as well, the card would spend most of its time sorting them
        for F in [int(v) for v in opt("--pick", "").split(",")] if "--pick" in args else range(a, b + 1, gap):      # --pick 61,240: only these
            path = f"{folder}/{F:04d}.png"
            if os.path.exists(path): continue
            i = F if own else 1 + (F - 1) * 24 / rate; S.frame_set(int(i), subframe=i - int(i)); S.render.filepath = f"{folder}/part-{F:04d}.png"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
            if door: fcntl.flock(door, fcntl.LOCK_EX)
            k = time.time(); bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, path); said("film", F, f"{time.time() - k:.1f}s"); door and door.close()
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
    if "save" in args:
        os.makedirs(f"{SHOP}/shores", exist_ok=True); S.frame_set(240); json.dump(corners, open(f"{SHOP}/shores/{region}.json", "w"), default=lambda v: [float(q) for q in v] if hasattr(v, "__len__") else float(v)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{SHOP}/shores/{region}.blend", compress=True); said("saved", region)
