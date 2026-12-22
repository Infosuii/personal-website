"""places.py: every place of the world in one list. In Blender: press N over the 3D view, tab "World".

    import sys; sys.path.insert(0, "<this folder>"); import places; places.register()

A click opens that place's own file, so only one of them is ever in memory. The buttons below it play the camera's
arrival, rest and departure. It asks first if the open file has unsaved changes.
"""
import bpy, os
from bpy.app.handlers import persistent
HERE = os.path.dirname(os.path.abspath(__file__))
PLACES = [("intro", "Home to DOOMSDAY"), ("claudhino", "Claudhino"), ("gambit", "GAMBIT"), ("jane", "Jane Avenue"), ("cysense", "Cysense"),
          ("futures", "Futures Trading"), ("more", "More"), ("about", "About")]
def file_(n): return os.path.join(HERE, "shores", n + ".blend")
def here_():
    n = os.path.splitext(os.path.basename(bpy.data.filepath))[0]; return n if any(n == p for p, _ in PLACES) else ""
def marks(S):
    "Frames where the camera has arrived, and where it leaves again."
    m = {k.name.lower(): k.frame for k in S.timeline_markers}; a = m.get("rest", m.get("arrived", 150)); return S.frame_start, a, m.get("leave", 330), S.frame_end
def views():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == "VIEW_3D": yield w, a, a.spaces.active
def dress(rendered=False):
    "Looks through the film camera with the place's own light and sky, and no editing marks on top."
    for w, a, v in views():
        v.shading.type = "RENDERED" if rendered else "MATERIAL"; v.overlay.show_overlays = False; v.show_gizmo = False; v.region_3d.view_perspective = "CAMERA"
        if not rendered: v.shading.use_scene_lights = v.shading.use_scene_world = True
@persistent
def opened(*_):
    S = bpy.context.scene
    if here_():
        S.frame_set(marks(S)[1] + 30); bpy.app.timers.register(lambda: dress(), first_interval=.3)
class WORLD_OT_open(bpy.types.Operator):
    bl_idname = "world.open_place"; bl_label = "Open this place"; bl_description = "Open this place's own file"
    name: bpy.props.StringProperty()
    def invoke(self, context, event):
        if bpy.data.is_dirty and not here_(): return context.window_manager.invoke_confirm(self, event, title="Unsaved changes", message="Changes in the open file will be lost. Open anyway?", confirm_text="Open")
        return self.execute(context)
    def execute(self, context):
        f = file_(self.name)
        if not os.path.exists(f): self.report({"WARNING"}, "This place isn't built yet"); return {"CANCELLED"}
        def go(): bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
        bpy.app.timers.register(go, first_interval=.1); return {"FINISHED"}
class WORLD_OT_play(bpy.types.Operator):
    bl_idname = "world.play"; bl_label = "Play"; bl_description = "Play this part of the camera's flight"
    part: bpy.props.IntProperty()
    def execute(self, context):
        S = context.scene; m = marks(S); S.use_preview_range = True; S.frame_preview_start, S.frame_preview_end = m[self.part], max(m[self.part] + 1, m[self.part + 1]); S.frame_set(m[self.part])
        if not context.screen.is_animation_playing: bpy.ops.screen.animation_play()
        return {"FINISHED"}
class WORLD_OT_look(bpy.types.Operator):
    bl_idname = "world.look"; bl_label = "Look"; bl_description = "Switch between quick shading and the full picture"
    full: bpy.props.BoolProperty()
    def execute(self, context): dress(self.full); return {"FINISHED"}
class WORLD_PT_places(bpy.types.Panel):
    bl_idname = "WORLD_PT_places"; bl_label = "Places"; bl_space_type = "VIEW_3D"; bl_region_type = "UI"; bl_category = "World"
    def draw(self, context):
        l = self.layout; now = here_(); c = l.column(align=True); c.scale_y = 1.3
        for n, title in PLACES:
            r = c.row(align=True); r.enabled = os.path.exists(file_(n)); r.operator("world.open_place", text=title, depress=n == now, icon="WORLD" if n == now else "SCENE_DATA").name = n
        l.separator(); l.label(text="The flight"); r = l.row(align=True)
        for i, t in enumerate(("Arrive", "Rest", "Leave")): r.operator("world.play", text=t).part = i
        r = l.row(align=True); r.operator("world.look", text="Quick view").full = False; r.operator("world.look", text="Full light").full = True
KINDS = (WORLD_OT_open, WORLD_OT_play, WORLD_OT_look, WORLD_PT_places)
def register():
    D = bpy.app.driver_namespace
    for k in D.get("places", ()):
        if k.is_registered: bpy.utils.unregister_class(k)
    for k in KINDS: bpy.utils.register_class(k)
    D["places"] = KINDS; H = bpy.app.handlers.load_post; H[:] = [h for h in H if h.__name__ != "opened"]; H.append(opened)
