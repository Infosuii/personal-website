# Runs inside intro.py. Loads the old world: the recording, its land, its light, its clock and everything that stood in it.
# It keeps its own names (old[...]) because many of them mean something else in the kit. Hour, sky, air and camera are shared.
RATE = opt("--fps", 60); S.render.fps = RATE; dial["time"].outputs[0].driver_remove("default_value"); check_ = check_flight
def check_flight():
    """The recording runs at 24 a second and the film at RATE, so speeds are counted in the film's frames."""
    global FPS; FPS = RATE; check_(); FPS = 24
def source():
    """world.py without the pieces forge.py already took from it, without its own camera and without its picture settings."""
    l = open(FORGE + "/world.py").read().split("\n"); at_ = lambda s: next(i for i, x in enumerate(l) if x.startswith(s))
    cut = lambda a, b: l.__setitem__(slice(at_(a), at_(b)), [""] * (at_(b) - at_(a)))
    cut("# ---------------------------------------------------------------- the hour", "# ---------------------------------------------------------------- meshes")
    del l[at_("# ---------------------------------------------------------------- picture"):]; t = "\n".join(l)
    for a, b in (("bpy.ops.wm.read_factory_settings(use_empty=True)\n", "\n"), ('opt("--fps", 24)', 'opt("--fps", 60)'), ('kit = bpy.data.collections.new("Kit"); S.collection.children.link(kit); kit.hide_render = kit.hide_viewport = True', ""),
                 ('cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam;', ""),
                 ("{ROOT}/src/island/files/kit/", OWN.replace("{", "") + "/oldkit/")):          # copies of the few old models the desk's box cannot see
        assert a in t, a; t = t.replace(a, b)
    return t
old = {k: globals()[k] for k in ("kit", "tree", "hour", "dial", "now", "sky", "skyat", "air", "material", "surface", "W", "sun", "cam")}
old.update(__name__="old", __file__=FORGE + "/world.py"); exec(compile(source(), "world.py", "exec"), old); REST = old["REST"]
def follow(sc, *_):
    """The old film's own clock, run by the timeline: S.frame_set(f) is all it takes. The fire was simulated in steps of a 30th of a second."""
    if sc != S or sc.frame_subframe: return
    f = sc.frame_current
    for v in bpy.data.volumes:
        if "from" in v: v.frame_offset = 30 + (v["from"] - 30 + int((f - 1) * min(30, RATE) / RATE + 1e-6)) % 100 - (f - 1) % 100
    old["clock"](f)
bpy.app.handlers.frame_change_pre.append(follow)
def lean_finish():
    """The kit's finish() counts faces through every single copy, which takes 3 GB with 300,000 of them. Here it only counts copies, and it reports the card's memory."""
    s = open(FORGE + "/forge.py").read(); s = s[s.index("def finish(region):"):]; a = s.index("    for i in dg.object_instances:"); b = s.index("\n", a); return s[:a] + "    n_ = sum(1 for i in dg.object_instances); tris = sum(len(m.polygons) for m in bpy.data.meshes if m.users)" + s[b:].replace("faces drawn", "faces kept", 1)
exec(lean_finish(), globals()); card = [0]
def weighing(s, *_):
    m = s.split("Mem: ")[-1].split("M")[0]; card[0] = max(card[0], int(float(m))) if "Mem: " in s and m.replace(".", "").isdigit() else card[0]
    if "Finished" in s: said(f"{card[0]} MB on the card")
bpy.app.handlers.render_stats.append(weighing)
