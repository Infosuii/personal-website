# The filmed island

These scripts build the island as Blender 5.3 scenes and film the flights between projects.
Nothing is downloaded or painted by hand: land, buildings, boats, plants and surfaces all come
from Python.

- `forge.sh` joins `forge_head.py`, blocks of `world.py` and every `part_*.py` into one file,
  `forge.py`, that each scene loads. `TOOLKIT.md` lists what it can build.
- `t_*.py` draw one family of models each, for checking them on their own.
- `world.py` is the first filmed flight, from Home to DOOMSDAY. `r.sh` renders on the graphics
  card, one scene at a time. `cpu.sh` and `draw.sh` draw quick previews on the processor.
- `fill.sh`, `join60.sh` and `web.sh` made the clips of that first flight.

Each other project has a folder of its own (`claudhino`, `gambit`, ...) with one scene and one
flight: it arrives, rests for 7.5 seconds and leaves into the weather the next place begins in.

- `try.sh` and `audit.sh` draw quick pictures along a flight and print how fast the camera turns
  and what it passes closest to. `pick.sh` draws single frames of the film at full size while
  the film itself is running, and `strip.sh` lays out the finished ones.
- `films.sh` works through the list in `films.txt`, and picks up where it stopped. It draws every
  other frame at 1920 x 1080. Only the camera's own movement blurs: blurring every leaf made the
  card re-sort the whole scene for each frame, which took longer than drawing it.
- `cut.sh` fills in the other frames with [RIFE](https://github.com/nihui/rife-ncnn-vulkan) and
  cuts the loops and flights. `legs.mjs` writes down where the camera is during each flight, and
  `publish.sh` puts everything where the site looks for it. `follow.sh` does all three by itself
  as soon as a clip has its frames.
- `near.sh` draws how close everything is, which lets the page lean a picture in depth and paint it in
  ink. Rain, snow, petals and birds stay out of it, because they have moved on by the time anyone looks.
- `skies.mjs` notes how bright the sky is behind the menu all along each flight. The page switches the
  menu between light and dark words by it.
- `apple.sh` makes a second copy of every clip in HEVC, for Safari on Macs that can't play AV1.

The scripts expect to sit next to `data/`, baked land and models exported from the site, which is
too big for the repository. `npm run dev:film` opens the site with the filmed clips in place.
