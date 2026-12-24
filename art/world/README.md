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

Each other project has a folder of its own (`claudhino`, `gambit`, ...) with one scene and three
films: the way in, 7.5 seconds at rest, and the way out.

- `ways_calm.py` says how the camera travels: where it goes, what it looks at and when. `glide.py`
  turns that into one position per frame and prints the speed and the turning of every flight. The
  pace to match is Home to DOOMSDAY, at about 13 metres a second and 20 degrees a second.
- `part_guide.py` builds what the camera follows. It is different on each flight: embers, a paper
  plane, a maple leaf, a river lantern and a paper crane. On the way to Futures there is only one drop
  of rain, and the camera goes into it.
- `joins.py` paints how one place becomes the next, and no two flights do it the same way: an ember
  burns through the picture, the camera climbs out of the clouds, a carved model turns into the real
  city, and so on. What it flies through on the way is filmed separately in `passage/`.
- `passage/plunge.py` films the dive from Jane Avenue's lake to Cysense's pool: the same sky, moon and
  lanterns as in Jane's own scene, waves that the lens cuts through, and a note of where the waterline
  runs in every frame, so that the next place can stand above it.
- A way in `ways_calm.py` can have a `time` of its own. Cysense's clock slows down until every drop of
  rain hangs in the air, and `joins.py` then bends light through one of them, twice, as in a real drop.
  It holds a picture of everything around the first place in Futures (`pano` and `tele` in
  `part_view.py`), so the winter hangs in it upside down, turns over as the camera comes close, and
  is all there is once it is inside.
- `passage/cloudbake.py` works out two banks of cloud once, shape and light, and `passage/vapour.py`
  puts them into Claudhino's and GAMBIT's scenes, so the camera flies through real cloud.
- `draft.sh` draws every eighth frame of a flight, and `draft-cut.sh` makes a moving draft of it
  with its transition. `dense.sh` adds every second frame of a stretch where something small moves
  fast. `draft-page.sh` puts the drafts on the page.
- `weak.py` finds the stretches of a finished film where something passes so close that a guessed
  in-between frame would smear it, and `weak.sh` orders those frames to be drawn as well.
- `try.sh` and `audit.sh` draw quick pictures along a flight and print how fast the camera turns
  and what it passes closest to. `pick.sh` draws single frames of the film at full size while
  the film itself is running, and `strip.sh` lays out the finished ones.
- `films.sh` works through the lists that `plan.py` writes, and picks up where it stopped. It draws
  every other frame at 2560 x 1440. It won't add to a folder whose scripts have changed since its
  first frame, because two versions of a model in one film show as a jump. Only the camera's own
  movement blurs: blurring every leaf made the card re-sort the whole scene for each frame, which
  took longer than drawing it.
- `cut.sh` fills in the other frames with [RIFE](https://github.com/nihui/rife-ncnn-vulkan) and
  cuts every clip twice: a light copy for the repository, and one that is all but indistinguishable
  from the frames. That one, 1.5 GB in parts of 24 MB, is far too large for git. `content/film.json`
  lists its parts, `npm run film -- check` says whether they are all here, and without them the
  site shows the light copy. `legs.mjs` writes down where the camera is during each
  flight, and `publish.sh` puts everything where the site looks for it.
- `cutter.sh` watches the films grow and runs both of those for each clip as soon as every frame it
  needs is there.
- `wound.sh` packs the flights once more from the same frames, for scrolling: every 16 frames start
  with a whole picture, so the page can go to any of them and run the film both ways.
- `near.sh` draws how close everything is, which lets the page lean a picture in depth and paint it in
  ink. Rain, snow, petals and birds stay out of it, because they have moved on by the time anyone looks.
- `skies.mjs` notes how bright the sky is behind the menu all along each flight. The page switches the
  menu between light and dark words by it.

The scripts expect to sit next to `data/`, baked land and models exported from the site, which is
too big for the repository. `npm run dev` opens the site with the filmed clips in place.
