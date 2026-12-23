import os
exec(compile(open(f"{os.environ['SHOP']}/gambit.py").read(), "gambit.py", "exec"), globals())
def pick(f, spots):
    """What is under these places in the picture (x, y from the top left, 0 to 1), one thing behind the other."""
    S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); c = S.camera.evaluated_get(dg); M = c.matrix_world; fr = [Vector(v) for v in c.data.view_frame(scene=S)]; tr, br, bl, tl = fr
    for x, y in spots:
        d = (M.to_3x3() @ (tl + (tr - tl) * x + (bl - tl) * y)).normalized(); p = M.translation.copy(); got = []
        for _ in range(5):
            hit, q, n, i, ob, _m = S.ray_cast(dg, p, d)
            if not hit: got.append("sky"); break
            m = ob.evaluated_get(dg).data.materials if ob.type == "MESH" else []; got.append(f"{ob.name} [{', '.join(k.name for k in m if k)[:40]}] at {[round(v) for v in q]} {(q - M.translation).length:.0f} m"); p = q + d * .05
        said("pick", f, (x, y), " > ".join(got))
r_ = S.render; r_.resolution_x, r_.resolution_y = 800, 450; S.cycles.samples = 16; r_.image_settings.file_format = "JPEG"
said("materials", [m.name for m in bpy.data.materials if any(k in m.name for k in ("loud", "Air", "sea", "vapour", "hollow", "Peach"))])
for f in (451, 457, 463, 469, 475, 480): S.frame_set(f); r_.filepath = f"{SHOP}/out/gambit/p{f}.jpg"; bpy.ops.render.render(write_still=True); said("drawn", f)
