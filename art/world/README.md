# The filmed island

These scripts build the island as Blender 5.3 scenes and film the flights between projects.
Nothing is downloaded or painted by hand: land, buildings, boats, plants and surfaces all come
from Python.

- `forge.sh` joins `forge_head.py`, blocks of `world.py` and every `part_*.py` into one file,
  `forge.py`, that each scene loads. `TOOLKIT.md` lists what it can build.
- `t_*.py` draw one family of models each, for checking them on their own.
- `world.py` is the first filmed flight, from Home to DOOMSDAY. `r.sh` renders on the graphics
  card, one scene at a time. `cpu.sh` and `draw.sh` draw quick previews on the processor.
- `fill.sh`, `join60.sh` and `web.sh` turn rendered frames into 60 fps clips for the site.

The scripts expect to sit next to `data/`, baked land and models exported from the site, which is
too big for the repository. `npm run dev:film` opens the site with the filmed clips in place.
