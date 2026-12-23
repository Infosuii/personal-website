"""Intro: from Home to DOOMSDAY, rebuilt with the new kit.
The old film is the truth for camera, timing, light and where everything stands. Its source runs unchanged in a namespace of its own (`old`),
then every family of models is swapped for a finer one standing on the same spots.
--plain leaves the old models alone, --parts a,b runs only those parts, --without a,b leaves parts out."""
REGION = "intro"; WIND = (-.94, -.34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE); OWN = os.environ.get("SHOP", os.getcwd())
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
QUICK = bool(os.environ.get("QUICK")); PARTS = ("grass", "field", "hill", "farm", "maple", "shrine", "camp", "bird")
want = () if "--plain" in args else [p for p in PARTS if p in opt("--parts", ",".join(PARTS)).split(",") and p not in opt("--without", "").split(",")]
exec(compile(open(f"{OWN}/intro_old.py").read(), "intro_old.py", "exec")); said("old"); mine = dict(globals())       # my names stay out of the kit's way, whatever it grows
# Every shot must show the same world or the joins jump. So it is sown around the whole way, the flight there and the way out of DOOMSDAY (leave.json), whichever part is drawn.
OUT_ = json.load(open(f"{OWN}/leave.json")); old["course"](old["FILM"] + [{"cam": c, "proj": OUT_["proj"]} for c in OUT_["cam"]])
for part in want: exec(compile(open(f"{OWN}/intro_{part}.py").read(), f"intro_{part}.py", "exec"), mine); said(part)
old["course"](old["F"])
exec(compile(open(f"{OWN}/intro_guide.py").read(), "intro_guide.py", "exec"), mine if False else globals())
finish("intro")
