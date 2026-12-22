# The workshop handbook

We are building one continuous world in Blender 5.3 (Cycles), entirely from Python. A portfolio
website flies a camera through it, one stop per software project. The spirit is *Ghost of
Tsushima* and *Ghost of Yotei*: painterly, saturated, windswept, enormous, and alive. It is our own
world: take the mood and the ambition from those games, never their characters, logos or exact places.

## The bar

Every model is finished the way a top studio would finish it. Not a plain shape with a good texture,
but a thing made of smaller things: a fishing boat carries rods, nets, floats and buckets of fish, a
workshop has its tools out. The world should feel huge, busy and alive wherever you look, and nothing
in it should look cheaper than its neighbour. Frames may take a minute each to render, so geometry is
spent freely where the camera can see it.

House rules:

1. **No people.** Nothing human-shaped that a viewer could make out. If life needs hinting at, use
   specks of lantern light moving far away. No statues of people near the camera either.
2. **No complex animals.** Birds, koi, fireflies and butterflies are fine. No horses, dogs, cats,
   deer, foxes, wolves.
3. Show life through **work left mid-task** (a half-sawn beam with sawdust under it, a kettle
   steaming, a net half mended), moving boats, cranes, lamps, smoke, birds, wind.
4. Everything is modelled here in code. **No downloads, no asset libraries, no image generators.**

What separates a finished model from a plain one, at every distance:

- **Far (silhouette):** a clear, bold outline with big, medium and small shapes. Nothing perfectly
  straight, level, evenly spaced or repeated in step.
- **Middle (construction):** it is built the way the real thing is built. Posts carry beams, beams
  carry rafters, boards have thickness and ends, rope goes round things and is tied off.
- **Near (life):** the small belongings somebody left there, wear where hands and feet and rain go,
  repairs, moss in the damp corner, one odd item that tells a story.
- Everything touches something. Nothing floats, nothing sinks, nothing passes through anything else.
- Colour: a quiet, dark base and one or two saturated accents per place. Strong light against dark.

## How the code is put together

`forge.sh` glues `forge_head.py`, a few blocks of older code and every `part_*.py` into **`forge.py`**.
A scene file runs `forge.py` with `exec` and then builds. Everything lives in one namespace, so a
later part may redefine a function from an earlier one, and callers pick up the new one.
Read `forge.py` freely; it is the truth when this page is out of date.

```python
REGION = "boats"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
exec(compile(open("part_boats.py").read(), "part_boats.py", "exec"))          # your own part, in your own folder
light((-52, 20), "#ffd08a", 3.3, "#2f7cae", "#d8e3da", "#ffe0a0", exposure=.9)
...build things...
look((0, -14, 5), (0, 0, 1.6), 32); finish("boats")
```

Axes: x right, y forward (into the picture), z up, metres. Time is `frame / 24` seconds, 240 is the
usual still. Wind blows along `WIND`.

### Drawing a picture

```sh
./draw.sh t_boats.py still 240 --w 900 --s 24                                   # → out/boats/still-240.jpg
./draw.sh t_boats.py still 240 --w 900 --s 24 --at 6,-9,3 --to 0,0,1 --lens 45 --tag bow
```

`--at/--to/--lens` move the camera without touching the file, `--tag` names the picture, several frame
numbers may follow `still`. It draws on the processor. The machine is shared with other builders and
has 30 GB of memory, so: one picture at a time, 700 to 1000 px wide, 16 to 32 samples, and never run
`blender` directly. `draw.sh` waits its turn and stops anything that grows past its memory limit.
Look at every picture you draw before you decide what to do next.

`path` instead of (or before) `still` prints the camera's speed, turn and clearance along its `flight`. Between 25 and
60 degrees a second at the fastest feels right; under 3 m to the closest thing is a near miss.
`"$FORGE/sheet.sh" out/sheet.jpg 4 480 out/x/a-*.jpg` puts several pictures on one sheet, to judge a flight at a glance.

### Keeping it light

A finished stop must fit in 12 GB of graphics memory. Detail comes from **instances**: model a thing
once as a collection and stand a thousand copies. Unique geometry: up to about 1.5 million faces for a
hero, 100 to 400 thousand for a building seen at 30 m, 20 to 80 thousand for a boat or a tree. Print the
face count of what you make.

## Words for shapes and places

```python
C_(c)                       # hex or tuple → linear TUPLE (not an array: write tuple(v * .5 for v in C_(c)))
heading(az, el)             # unit vector, azimuth clockwise from +y, degrees
said(...)                   # timed log line
grid(n, m) ; ss(a, b, x) smoothstep ; UP ; math, np, bpy, Vector are loaded
mesh(name, v, f, mat, smooth_=True, uv=None, attrs={}, where=None, corner=None)     # one face size per mesh; attrs 1-D → FLOAT, else FLOAT_VECTOR
skin(name, P(rows, cols, 3), mat, attrs={}, flip=False, where=None, smooth_=True)   # a grid of points as a surface
collection(name)            # hidden child of the kit, for things that will be instanced
inst(target, n) ; own(t) ; rnd(t) ; join(a, b)
relief: hashed(x,y,z,s) unit(h) perlin2(x,y,s) perlin3(x,y,z,s) fbm2(x,y,oct,s) fbm3(x,y,z,oct,s) ridge3(...) cells2(x,y,s,jitter)
```

**Light, sky, camera**

```python
light(sky=(az, el), key, power, zenith, horizon, glow, above, below, fog, lit, dark, disc=(radius, "#hex", strength),
      shape=(2.2, 2., .8), mist=(density per m .0006, falloff per m .012, ref z 0.), cloud=(cover .45, softness .5, opacity .7),
      haze=0., exposure=1.2, stars=0., lamps=0. (lit windows 0–1), soft=.9 (sun size °), gain=1.)
spot(name, at, to, power, color="#ffb060", size=2., cone=None, tall=None) ; glowball(name, at, power, color, r=.4)
look(at, to, lens=None, roll=0., frame=None) ; flight([(frame, at, to, lens, roll)…], every=5, marks=((name, frame),…))
corners[name] = four picture corners the website reads ; finish(region)
```

**Land**

```python
rock(name, dark="#2b2a2c", mid="#5b5850", pale="#8d8676", grass="#4d5a24", grow=.6, moss="#3d4a1c", snow=0., line=0., scale=1., wet=0., band=.5, rough=.88, soil="#4a3b28")   # material by position
cliff(name, path(n,2), z0, z1 (numbers or f(u)), mat, nu=1400, nv=360, seed=0, side=1, buttress=(12.,60.), joint=(2.4,11.), ledge=(3.2,26.), rough_=.9, prof=None, closed=False, bench=.8) → object, P(nu,nv,3), normals
cap(name, P, mat, high=6., rings=60, seed=0, flat=0., wob=14.) → object, Q          # the top of a closed cliff
Land((x0,x1,y0,y1), step, f(X,Y))  .X .Y .Z .at(x,y) .steep(x,y) .points(x,y,up=0.) .build(name, mat, attrs={}, keep=mask)
scatter(n, (x0,x1,y0,y1), ok(x,y) → bool or chance, seed=0) → x, y
mass(name, relief ("volcano" "range0" "range1" "range2"), at, unit_ (m per map unit), high, mat, yaw=0., step=2) ; massif(name, forest, stone, snow, line=.45, blend=.12, blush=None, side=(0,1,0)) → material
```

**Copies, life, air**

```python
dots(name, at) ; copy(ob, at, yaw=0. or (rx,ry,rz), k=1., name=None)                # one linked copy
stand(name, at, col, yaw=None (random), size=None, kind=None (random child), to=None, pace=None, tilt=None, tip=None, root=None, light_=None, seed=0)
        # many copies on points; with to + pace they travel there and loop
plant(name, at, collection, rot(n,3), scale, lean=.12, shiver=.03, tip=, root=, light=)          # copies that bend in the wind
grow(name, at, col, tip, root=None, size=(.75,1.25), vary=.22, lean=.06, shiver=.02, seed=0)      # trees in the wind
water(name, deep="#0b2a30", ripple=.5, size=1., flow=(0.,0.), rough=.05, foam="#cfe0dc", calm=0., glint=.5) → material (optional point attribute "foam")
fall(name, lip(3), down, width, out=(0,-1), seed=0, throw=6., layers=3, strength=1.)              # waterfall
veils(name, [(centre, width, height, strength)…], bare("Veil", veil_(color=None, lit=None, scale=1., drift=.35)), eye=(0,0))      # sheets of mist
cloudsea(name, (x0,x1,y0,y1), step, z, high, material("Cloud", cloud_(lit=, dark=, glow=.25)), holes=[(x,y,r)…], seed=0, size=240.) → object, Land
shafts(name, spots, down, length, width, color="#ffe9b8", power=.22, eye=(0,0,0)) ; cone_of_light(name, at, to, r0, r1, color, power)
gusts(name, paths, width=.5, speed=.16, color="#ffffff", power=1.1, alpha=.55, window=.34)        # white strokes of wind
bit("petal"|"leaf"|"fan"|"flake"|"streak"|"spark", mote_(name, glow=0.), size=1.) → collection
drifting(name, n, bitcol, velocity, box=(60,60,36), tints=("#..",…), size=(.6,1.3), wobble=.5, spin=1.6, near=(1.2,3.), floor=None, ahead=.35, follow=None)
birds(name, n, at, heading_deg, speed=9., span=1.1, form="vee"|"flock", color, dark, beat=9., spread=(14,5,5), lap=60., glide=0.)
Geo(name): geometry-node helper  .n(kind, {input: value|socket}, **props) .at(name, kind) .T (seconds) .pos .move(position=|offset=) .dress(collection, kindE, rotE, sizeE) .on(object)
tag(object, name, array, kind="FLOAT"|"INT"|"FLOAT_VECTOR"|"FLOAT_COLOR")
```

**Trees** (collections to stand or grow; each also has a maker with the arguments in brackets)

```python
matsu(name, h=12., seed, lean=.35, pads=13, col, fine, spread, bark_, mat, down=0.) → pines ; sugi(name, at, size, seed, crown, tip, root) giant cedars 62 m
fir(name, h, wide, col, mat=snowed|leafage, tiers=17) → firs, greenfirs ; culm(name, col, h=14., n=1, leaves=420, …, near=False) → clumps, stems (bamboo)
weeper(name, h=14., wide=11., strands=560, col=None, bloom=.2, low=.6, limbs=11) → (flowers, wood), colour with flowers["tip"]=(r,g,b) ; sakura (3 cherries)
broad(name, h, wide, col, slim_=False, leaves=7200, leaf=.215) → groves, slim ; HUES gold amber crimson scarlet moss olive ; conifer(...) → crowns ; sprays tufts bushes
leaves_(P, D, N, L, W, fold) ; leafmesh(name, Q, deep, mat, seed, col) ; materials leafage snowed blossom (point attributes own, deep; per-copy tip/root)
```

**Surfaces.** `material(name, make)` builds a material and adds the air (fog) by itself; `bare(name, make)` does not. `make(t)` returns a shader socket.

```python
surface(t, color, rough=.8, bump=None, strength=.5, dist=.05, spec=.3, through=0., emit=None, thin=None)
pbr(t, c, rough, h=None (height in METRES → bump), metal=0., coat=0., spec=.45, emit=None, sheen=0., strength=1.) ; emit(t, color, strength)
SKINS: wood planks lacquer stone plaster tile metal bamboo rope cloth paper lantern bark glaze straw
       # finished materials with grain, wear, grime, moss; they read point attributes tint, glow, own, loc, half, so they only work on meshes made by Works
weather(wet=0., snow=0., moss=.35)       # sets the climate of every surface in the scene, 0–1
where_(t) → world position E, true normal z ; aged(t, c, rough, h, moss, grime, porous) → c, rough, h ; cellular(t, p, scale, feature, out, rand)
nodes.py: class E(t, socket) with + - * / ** and .sin .exp .abs .fract .max .min .sat .gt .dot .len .unit .split ; val put vec mix smooth(t,a,b,x)
          noise(t, p, scale=1., detail=3., rough=.55, out=0) ; attr(t, name, kind="GEOMETRY", out="Color"|"Fac"|"Vector") ("INSTANCER" for per-copy values) ; now(t) time and fog
```

**Building with `Works`.** A heap of parts that becomes one mesh with one material slot per kind. Every part takes `kind=` (a SKINS name, guessed from the colour if left out) and `own=` (its own shade, 0–1).

```python
k = Works(seed)
k.beam(A, B, w, h, tint) .pole(A, B, r, tint, r1=None, m=6) .box(C, size, tint, yaw=0.) .path(P, r, tint, m=6, r1=None)
k.sheet(P(rows, cols, 3), tint, soft=True) .tube(P, R, tint, m=10) .turned([(r, z)…], at, tint, m=12)
k.stamp(V0, quads, C(n,3), size, tint, yaw, pitch, roll, kind)      # one small shape set down many times ; BALL = (verts, quads) of a unit sphere
k.blob(C, size, tint, yaw, pitch, roll, kind) ; k.put(otherWorks, at (3 or (n,3)), yaw, size, tilt, roll)        # sub-models, once or many times
k._add(V(n parts, k verts, 3), quads, tint, glow, soft, loc, half, kind, own)     # the raw way in, tint may be per vertex
k.done(name, col=None, mat=None, at=None, yaw=0.) → object ; fuse(name, objects, col=None) → one object with all materials ; len(k) unknown: count polygons on the object
sag(a, b, drop, n=24) hanging path ; tints PINE_ OLD BAMB ROPE IRON RED ; glow=… makes a part shine (lamps 6–12)
lamps(name, kind="round"|"box", color, core, power) → collection ; string_of(name, runs [(from, to, drop)…], lampcol, gap=1.6, size=1.) → object, points
cloth(name, P, loose, mat, amp=.4, wave=1.2, speed=3.2) moving cloth ; material("Silk", crest_(ground, mark, n=5, trim, glow))
picture(name, file in public/work, at, yaw, w, lean=0., bow=.02, glow=.35, frame=OLD|None, hang=0., sway=0.)      # a project picture in the world, records corners[name]
```

**Buildings and boats** (existing makers, whose names and arguments other people's scenes rely on)

```python
pagoda(name, w0=46., w1=26., floors=9, built=6, tall0=9.6, tall1=6.6, over=6.4, seed, spire, glow, tile, dark, base, wall, rail, bay) → object, log of storeys
scaffold(works, half, z0, z1, gap, lift, deep, sides, seed) → standing places ; crane(name, mast, reach, pitch, wheel, line, load="beams"|"ring") → object, load position
keep(name, w=30., d=25., floors=5, base=14., tall=6.4, shrink=.84, wall, tile, trim, accent, glow, seed) castle ; kura(name, w=16., d=11., h=9., glow) storehouse
arch(name, L=40., wide=5., rise=5., tint, bays, cap) → object, z(x) bridge along x ; hanging(name, a, b, drop, wide) rope bridge ; torii(name, w=14., h=13.)
toro(k, at, s) stone lantern ; stairs(k, P, wide) ; palisade(k, P, h) ; sign(k, at, arms) ; stall(name, w, d, h, cloth_, cloth2, glow)
hull(k, L, wide, deep, tint, sheer, flat, stern, inside) → f(x) rail height ; sampan(name) 7.4 m ; yakata(name, L=17.) lit pleasure boat ; raft(name, L=15.) ; junk(name, L=30., sails) → object, sail grids
house(name, w, d, floors, col, tone=None, thatch=False) → fills houses / halls / turrets / minka
b = Build(): older heap; b.roof(centre, w, d, rise, over, kind=1 tiles laid one by one | 5 thatch) b.pitch b.fish b.rafter b.bells ; b.heap() → a Works for extra parts ; b.done(name, col)
masonry(k, P(rows, cols, 3), size=1.1) fitted stones ; stonebase(b, w, d, z0, z1) castle foot ; ridge_ oni shachi gegyo bell sweep_
```

**Props.** `KIT[name](k, r)` with `@prop` to register; `add(k, name, at, yaw, size, seed)` sets one into a heap; `kitcol(name, seeds=3)` makes a collection to stand many. `glyph`, `write(k, text, at, size, tint, yaw, down=True)` real lettering, `ring loft tub weave strew fishy netted` shape helpers. `print(list(KIT))` shows what exists.

## Traps

- `E` has no `.cos()`: use `(x + 1.57).sin()`. A scalar `E` times a colour tuple fails: use `vec(t, r, g, b)` or `mix`. A vector `E` times a tuple works.
- `node(t, kind, out, vector=False, **props)`: the keywords are node *properties*, not inputs.
- `where=False` in helpers means "do not link into the scene"; pass a collection to file an object there.
- A mesh made with `mesh` needs one face size per call. Use `Works`, `Heap` or `fuse` for mixtures.
- Do not use `Land`, `cliff` or `cloudsea` with a fine step over a huge area: check `rows × cols` first.
- Transparent layers cost time: keep leaves and cloud sheets to what the picture needs.
