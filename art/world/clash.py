"""python3 clash.py FILE...: names that two parts of the kit both define at the top level. They all share one namespace, so the later one would quietly replace the earlier."""
import ast, sys
from collections import defaultdict

seen = defaultdict(list)
for f in sys.argv[1:]:
    tree = ast.parse(open(f).read())
    def names(body):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): yield n.name, n.lineno
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    for x in ast.walk(t):
                        if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store): yield x.id, n.lineno
                if isinstance(n, ast.For): yield from names(n.body)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names: yield (a.asname or a.name).split(".")[0], -1
            elif isinstance(n, (ast.If, ast.With, ast.Try)): yield from names(n.body + getattr(n, "orelse", []))
    for name, line in set(names(tree.body)):
        if line >= 0: seen[name].append(f"{f.split('/')[-1]}:{line}")
for name, at in sorted(seen.items()):
    if len({a.split(":")[0] for a in at}) > 1: print(name, *at)
