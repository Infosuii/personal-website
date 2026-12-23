# A likeness of this town for the council table on the pass. `jane.py carve --quick` writes out/jane/model.blend (the shapes, bare of their surfaces) and out/jane/model.npz (where they all stand).
def carve(reach=(-440., 440., -410., 480.)):
    import re
    S.frame_set(100); dg = bpy.context.evaluated_depsgraph_get(); keep = []; places, trees, willows, lights = {}, [], [], []
    def bare_(o, name, faces=0):
        """The shape of a thing without its colours; faces: about how many of them are left."""
        m = None
        if faces and len(o.data.polygons) > faces: m = o.modifiers.new("Fewer", "DECIMATE"); m.ratio = faces / len(o.data.polygons); dg.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.name = "wood " + name; me.materials.clear()
        for a in [a.name for a in me.attributes if a.name not in ("tint", "glow", "own", "loc", "half", "sharp_face", "position") and not a.name.startswith(".") and not a.is_required]: me.attributes.remove(me.attributes[a])
        if m: o.modifiers.remove(m)
        keep.append(me); said("carved", name, len(o.data.polygons), "->", len(me.polygons)); return me
    for i in range(len(wide_)): bare_(bpy.data.objects[f"H{i:02d}"], f"H{i:02d}")
    for o in S.objects:
        if o.type != "MESH": continue
        n = o.name
        if re.fullmatch(r"Bridge \d|Gate|Treasury|Tea house|Rice barge|Party boat|Pleasure boat \d", n): bare_(o, n)
        elif re.fullmatch(r"Barge \d|Skiff.*|Sampan.*|Moored.*", n): bare_(o, n, 5000)
        else: continue
        places[n] = np.array(o.matrix_world)[:3]
    for i in dg.object_instances:
        if i.object.type != "MESH" or not i.is_instance: continue
        n = i.object.data.name; m = np.array(i.matrix_world); x, y = m[0, 3], m[1, 3]
        if not (reach[0] < x < reach[1] and reach[2] < y < reach[3]): continue
        if re.match(r"(matsu|sugi) far", n): trees.append((*m[:3, 3], np.linalg.norm(m[:3, 2]), 0. if n.startswith("matsu") else 1.))
        elif n.startswith("willow"): willows.append((*m[:3, 3], np.linalg.norm(m[:3, 2])))
        elif re.match(r"light \d", n): lights.append(m[:3, 3])
    x, y = np.arange(reach[0], reach[1] + 1, 4.), np.arange(reach[2], reach[3] + 1, 4.); gx, gy = np.meshgrid(x, y); yy = np.linspace(reach[2], MOUTH, 700)
    os.makedirs(f"{SHOP}/out/jane", exist_ok=True); near = (np.abs(H[:, 0]) < reach[1]) & (H[:, 1] > reach[2]) & (H[:, 1] < reach[3])
    np.savez_compressed(f"{SHOP}/out/jane/model.npz", houses=H[near], names=np.array(list(places)), at=np.array(list(places.values())), trees=np.array(trees), willows=np.array(willows), lights=np.array(lights), land=lie(gx, gy), land_x=x, land_y=y, edge=np.abs(gx - mid(gy)) - half(gy), coast=coast(gx), left=np.column_stack([bank(yy, -1), yy]), right=np.column_stack([bank(yy, 1), yy]), quay=QUAY, mouth=MOUTH, town=TOWN, moon=np.array((*MOON, R_MOON, VOLC)))
    bpy.data.libraries.write(f"{SHOP}/out/jane/model.blend", set(keep), fake_user=True, compress=True); said("carved in all", len(keep), "shapes", sum(len(m.polygons) for m in keep), "faces", int(near.sum()), "houses", len(places), "places", len(trees), "trees", len(willows), "willows", len(lights), "lanterns", f"{os.path.getsize(f'{SHOP}/out/jane/model.blend') / 1e6:.0f} MB")
