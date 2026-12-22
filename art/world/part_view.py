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
def finish(region):
    """still F… [--w --cpu --s --at --to --lens --tag], path, save, or nothing."""
    src = open(f"{HERE}/forge_picture.py").read(); exec(compile(src, "forge_picture.py", "exec"), globals()); S.cycles.transparent_max_bounces = ASK["depth"]; w = opt("--w", 1600); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, w * 9 // 16, 100
    tris = 0; dg = bpy.context.evaluated_depsgraph_get(); n_ = 0
    for i in dg.object_instances: n_ += 1; tris += len(i.object.data.polygons) if i.object.type == "MESH" else 0
    said(region, len(S.objects), "objects", f"{n_:,} instances, {tris / 1e6:.0f} M faces drawn")
    if "--cpu" in args: S.cycles.device = "CPU"; S.cycles.denoising_use_gpu = False; S.render.threads_mode = "FIXED"; S.render.threads = opt("--threads", 12)
    if "path" in args: check_flight()
    if "still" in args:
        tag = opt("--tag", "still"); os.makedirs(f"{SHOP}/out/{region}", exist_ok=True); fr = [int(a) for a in args[args.index("still") + 1:] if a.isdigit() and args[args.index(a) - 1][:2] != "--"] or [240]
        for F in fr[:12]:
            S.frame_set(F)
            if "--at" in args: look([float(v) for v in opt("--at", "0,0,0").split(",")], [float(v) for v in opt("--to", "0,1,0").split(",")], opt("--lens", 28.)); cam.animation_data_clear(); cam.data.animation_data_clear()
            S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93; S.render.filepath = f"{SHOP}/out/{region}/{tag}-{F}.jpg"; door = open(os.environ["GPU_LOCK"]) if "GPU_LOCK" in os.environ else None
            if door: fcntl.flock(door, fcntl.LOCK_EX)                       # one picture at a time on the card
            k = time.time(); bpy.ops.render.render(write_still=True); said("drawn", F, f"{time.time() - k:.0f}s")
            if door: door.close()
    if "save" in args:
        os.makedirs(f"{SHOP}/shores", exist_ok=True); S.frame_set(240); json.dump(corners, open(f"{SHOP}/shores/{region}.json", "w"), default=float); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f"{SHOP}/shores/{region}.blend", compress=True); said("saved", region)
