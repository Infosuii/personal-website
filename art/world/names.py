# names.py REGION: finds names a scene uses that neither the workshop nor the scene defines, so a typo is caught before Blender starts.
import ast, builtins, glob, sys, re
r = sys.argv[1]; files = sorted(glob.glob(f"crew/{r}/{r}*.py")); src = open("forge.py").read(); tree = ast.parse(src); known = set(dir(builtins)) | {"__file__", "args"}
def bound(t):
    out = set()
    for n in ast.walk(t):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)): out.add(n.id)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)): out.add(n.name)
        elif isinstance(n, ast.arg): out.add(n.arg)
        elif isinstance(n, (ast.Import, ast.ImportFrom)): out |= {(a.asname or a.name).split(".")[0] for a in n.names}
        elif isinstance(n, ast.ExceptHandler) and n.name: out.add(n.name)
    return out
def top(t):
    out = set()
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)): out.add(n.name)
        else: out |= bound(n)
    return out
known |= top(ast.parse(open("world.py").read())) | top(tree) | set(re.findall(r'globals\(\)\["(\w+)"\]', src)); trees = {f: ast.parse(open(f).read(), f) for f in files}
for t in trees.values(): known |= top(t)
for f, t in trees.items():
    for d in t.body:
        local = bound(d)
        for n in ast.walk(d):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in known and n.id not in local: print(f"{f}:{n.lineno} {n.id}")
# props set down by name must be registered (kit-names.txt is written by crew/names.sh)
props = set(open("kit-names.txt").read().split())
for f in files: props |= set(re.findall(r'KIT\.update\((\w+)=', open(f).read())) | set(re.findall(r'@prop\s*\ndef (\w+)', open(f).read()))
for f in files:
    for i, l in enumerate(open(f), 1):
        for p in re.findall(r'(?:k\.set\(|add\(k, ?)"(\w+)"', l):
            if p not in props: print(f"{f}:{i} prop {p}?")
