S.render.engine = "CYCLES"; cy = S.cycles; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
for d_ in p.devices: d_.use = d_.type == "OPTIX"
cy.device = "GPU"; cy.samples = opt("--s", 48); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.adaptive_min_samples = 12; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"; cy.denoising_prefilter = "ACCURATE"; cy.denoising_quality = "HIGH"; cy.denoising_use_gpu = True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 5, 3, 2, 4, 0, 6; cy.sample_clamp_indirect = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.volume_step_rate = 1.5 if hasattr(cy, "volume_step_rate") else None

if "--lamps" not in args:                                              # leaves and petals glow a little when lit from behind: seen, but never sampled as four million lamps
    heavy = {}
    for d in bpy.data.meshes:
        for m in d.materials:
            if m: heavy[m] = max(heavy.get(m, 0), len(d.polygons) * (d.users > 0))
    for m, k in heavy.items():
        if k and m.name not in ("Town", "Spark"): m.cycles.emission_sampling = "NONE"
S.render.use_persistent_data = True; S.render.use_motion_blur = True; S.render.motion_blur_shutter = opt("--blur", .12) * RATE / FPS
S.view_settings.view_transform = "ACES 1.3"; looks = [l.identifier for l in S.view_settings.bl_rna.properties["look"].enum_items]
def bloom_():
    """A soft glow round whatever is truly bright, the one effect added after the render."""
    t = bpy.data.node_groups.new("Glow", "CompositorNodeTree"); t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); r = t.nodes.new("CompositorNodeRLayers"); g = t.nodes.new("CompositorNodeGlare"); o = t.nodes.new("NodeGroupOutput")
    for n, v in (("Type", "Bloom"), ("Threshold", 1.3), ("Strength", .35), ("Size", .7), ("Smoothness", .5)):
        try: g.inputs[n].default_value = v
        except Exception as e: print("glare", n, e)
    h = t.nodes.new("CompositorNodeHueSat"); h.inputs["Saturation"].default_value = opt("--sat", 1.1)
    t.links.new(r.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], h.inputs["Image"]); t.links.new(h.outputs[0], o.inputs[0]); S.compositing_node_group = t; S.render.use_compositing = True
bloom_()
