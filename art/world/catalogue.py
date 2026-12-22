"""python3 catalogue.py part.py...: every model and helper a kit part offers, with its arguments and what it says about itself. Used to write KIT.md."""
import ast, sys
for path in sys.argv[1:]:
    tree = ast.parse(open(path).read()); name = path.split("/")[-1]; rows = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_") and not n.name.endswith("_"):
            f = n if isinstance(n, ast.FunctionDef) else next((m for m in n.body if isinstance(m, ast.FunctionDef) and m.name == "__init__"), None)
            doc = " ".join((ast.get_docstring(n) or "").split())
            if doc: rows.append(f"- `{n.name}({ast.unparse(f.args) if f else ''})` {doc[:int(230)]}")
    print(f"\n## {name}: {len(rows)}\n" + "\n".join(rows))
