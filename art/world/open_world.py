"open_world.py: run by open-world.sh once the file is open. Adds the World tab and looks through the film camera."
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import places
places.register(); places.opened()
def tab():
    for w, a, v in places.views():
        v.show_region_ui = True
        for r in a.regions:
            if r.type == "UI":
                try: r.active_panel_category = "World"
                except (AttributeError, TypeError): pass
        a.tag_redraw()
bpy.app.timers.register(tab, first_interval=1.)
