"""vapour.py: a bank of real cloud for the camera to fly through, inside the scene itself. claudhino.py leaves through one and gambit.py comes out of the other (joins.py, clouds).
Its shape and its light were worked out beforehand (cloudbake.py), so it shines by itself: nothing has to be sampled, no grain is left, and only the camera sees it."""
def vp_glow(t, p, name, reach):
    """How close to an object a spot is: 1 at it, fading over reach metres."""
    n = t.nodes.new("ShaderNodeTexCoord"); n.object = bpy.data.objects[name]; d = E(t, n.outputs["Object"], True); return (d.dot(d) / -(reach * reach)).exp()
def vapour(side, show, look, dense=.11, drift=(0., 0., 0.), wisps=.8, deep=None):
    """look(t, p, q, g) -> the colour of a spot, from g: how much of the sun, sky, low (the light from beneath) and lamp gets there. show: (first, last) world frame it is there. drift: metres a second. wisps: how torn it is close by. deep: (first, last) world frame the camera is inside it, where half the samples will do."""
    name = f"Cloud {side}"; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new("ShaderNodeOutputMaterial"); q = now(t); p = node(t, "ShaderNodeNewGeometry", "Position", True)
    g = {k: attr(t, k, out="Fac") for k in ("density", "sun", "sky", "low", "lamp")}; D = g["density"] * dense * (.3 + smooth(t, .3, .7, noise(t, p - q["time"] * .6 + 31., 1 / 12., 5, .62)) * (1.4 * wisps + .28)); c = look(t, p, q, g)
    # what sits in the way of the light behind it, and what shines instead
    a = t.nodes.new("ShaderNodeVolumeAbsorption"); a.inputs["Color"].default_value = (0, 0, 0, 1); put(t, a.inputs["Density"], D); e = t.nodes.new("ShaderNodeEmission"); put(t, e.inputs["Color"], c); put(t, e.inputs["Strength"], D); s = t.nodes.new("ShaderNodeAddShader"); t.links.new(a.outputs[0], s.inputs[0]); t.links.new(e.outputs[0], s.inputs[1]); t.links.new(s.outputs[0], out.inputs["Volume"])
    v = bpy.data.volumes.new(name); v.filepath = f"{FORGE}/crew/passage/cloud-{side}.vdb"; v.materials.append(m); o = bpy.data.objects.new(name, v); S.collection.objects.link(o); v.render.space = "WORLD"; v.render.step_size = 0.
    o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = o.visible_shadow = False
    for f, away in ((show[0] - 1, True), (show[0], False), (show[1], False), (show[1] + 1, True)): o.hide_render = away; o.keyframe_insert("hide_render", frame=f)
    for f in show: o.location = np.array(drift) * (f - sum(show) / 2) / 24; o.keyframe_insert("location", frame=f)
    for l_ in o.animation_data.action.layers:
        for s_ in l_.strips:
            for b_ in s_.channelbags:
                for fc in b_.fcurves:
                    if fc.data_path == "location": fc.extrapolation = "LINEAR"; [setattr(k, "interpolation", "LINEAR") for k in fc.keyframe_points]
    if deep: ASK.setdefault("thin", []).append((*deep, .5))
    ASK["volume"] = 1.; said(name, "from", round(show[0], 1), "to", round(show[1], 1)); return o
