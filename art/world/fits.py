"""python3 fits.py NEW_PART.py [forge.py]: before a new part joins the kit, says which of its names already exist there and whether every call written for the old version still works."""
import ast, sys

def shape(f):
    a = f.args; names = [x.arg for x in a.posonlyargs + a.args]; need = len(names) - len(a.defaults)
    return {"order": names, "need": names[:need], "all": set(names) | {x.arg for x in a.kwonlyargs}, "star": a.vararg is not None, "any": a.kwarg is not None,
            "defaults": dict(zip(names[need:], map(ast.unparse, a.defaults))) | {k.arg: ast.unparse(d) for k, d in zip(a.kwonlyargs, a.kw_defaults) if d}}

def tops(path):
    out = {}
    for n in ast.parse(open(path).read()).body:
        if isinstance(n, ast.FunctionDef): out[n.name] = shape(n)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): out[x.id] = None
    return out

new, old = tops(sys.argv[1]), tops(sys.argv[2] if len(sys.argv) > 2 else "forge.py")
for name in sorted(new.keys() & old.keys()):
    a, b = old[name], new[name]
    if not a or not b: print(f"  {name}: {'a value' if not a else 'a function'} becomes {'a value' if not b else 'a function'}"); continue
    faults = []
    if a["order"][: len(b["order"])] != b["order"][: len(a["order"])]: faults.append(f"order {a['order']} -> {b['order']}")
    if (lost := a["all"] - b["all"]) and not b["any"]: faults.append(f"lost {sorted(lost)}")
    if more := [n for n in b["need"] if n not in a["need"]]: faults.append(f"now needs {more}")
    changed = {k: (v, b["defaults"][k]) for k, v in a["defaults"].items() if k in b["defaults"] and b["defaults"][k] != v}
    print(("X " if faults else "  ") + name + (": " + "; ".join(faults) if faults else ": fits") + (f" | new defaults {changed}" if changed else ""))
