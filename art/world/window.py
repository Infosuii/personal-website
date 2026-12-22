"""Saves the newest scene as an ordinary Blender file (island.blend), and beside it (data/clock.pkl) everything its clock needs.
The clock is taken from the running script itself, so what the open window shows can't drift from the film.  live.py reads it back."""
import marshal, pickle, types
exec(compile(open(__file__.replace("window.py", "world.py")).read(), "world.py", "exec"), globals())
G = globals()
def inside(code):
    """Every name a function mentions, the functions written inside it included."""
    out = set(code.co_names)
    for c in code.co_consts:
        if isinstance(c, types.CodeType): out |= inside(c)
    return out
def reach(*names):
    """Those names, and whatever they lead to."""
    todo, got = list(names), {}
    while todo:
        n = todo.pop()
        if n in got or n not in G: continue
        got[n] = G[n]; more = G[n] if isinstance(G[n], (list, tuple)) else [G[n]]
        for f in more:
            if isinstance(f, types.FunctionType) and f.__globals__ is G: todo += inside(f.__code__)
    return got
class Out(pickle.Pickler):
    def persistent_id(s, o):
        if isinstance(o, bpy.types.bpy_struct): return "bpy", repr(o)
        if isinstance(o, types.ModuleType): return "module", o.__name__
        if isinstance(o, type) and hasattr(__import__("mathutils"), o.__name__): return "maths", o.__name__
        if isinstance(o, types.FunctionType) and o.__globals__ is G: return "function", marshal.dumps(o.__code__), o.__name__, o.__defaults__
need = reach("clock", "hooks"); Out(open(D + "clock.pkl", "wb"), 5).dump(need)
print("clock needs", len(need), "things:", " ".join(sorted(need))); print("saved", os.path.getsize(HERE + "/island.blend") >> 20, "MB,", os.path.getsize(D + "clock.pkl") >> 20, "MB beside it", mem())
