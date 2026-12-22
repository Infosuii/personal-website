"""Brings the scene into an open Blender a group at a time, and lets its timeline drive the light."""
import bpy, ast, json, math, os, sys, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + "/data/"
def bring(*starts):
    S = bpy.data.scenes["Island"]; have = {o.name for o in S.objects}
    with bpy.data.libraries.load(HERE + "/island.blend") as (a, b): b.objects = [n for n in a.objects if n.startswith(starts) and n not in have]
    for o in b.objects:
        if o.name not in S.collection.objects: S.collection.objects.link(o)
    return len(b.objects)
def driver():
    "The film's own clock, as window.py left it beside the file."
    import importlib, marshal, mathutils, pickle, types
    ns = {"__builtins__": __builtins__}
    class In(pickle.Unpickler):
        def persistent_load(s, x):
            if x[0] == "bpy": return eval(x[1], {"bpy": bpy})
            if x[0] == "module": return importlib.import_module(x[1])
            if x[0] == "maths": return getattr(mathutils, x[1])
            return types.FunctionType(marshal.loads(x[1]), ns, x[2], x[3])
    ns.update(In(open(D + "clock.pkl", "rb")).load()); return ns
def follow():
    "Moving along the timeline moves the light, the eagle, the banners, the wind and the birds with it."
    ns = driver(); S = ns["S"]; put = [b for a in ns["blaze"] for b in a[:2] if b] + [ns[n] for n in ("eagle", "fall", "ember", "threads", "small", "rim", "cool", "fill")]
    def island(sc, *_):
        if sc != S: return
        ns["clock"](sc.frame_current)
        for o in put:
            if o.hide_viewport != o.hide_render: o.hide_viewport = o.hide_render
    H = bpy.app.handlers.frame_change_pre; H[:] = [h for h in H if h.__name__ != "island"]; H.append(island); island(S); return island
