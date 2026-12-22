"""The workshop every new shore is built in: light, air, leaves, buildings, rock, water, cloud, people, birds and wind.
Assembled by forge.sh out of the finished parts of world.py and realm.py plus forge_tail.py; edit those, not forge.py."""
import bpy, sys, json, gzip, math, os, struct, time, numpy as np
from mathutils import Matrix, Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
sys.path.insert(0, HERE); SHOP = os.environ.get("SHOP", HERE)      # where pictures and scenes are written
from nodes import *
from mem import mem
from relief import perlin2, perlin3, fbm2, fbm3, ridge3, cells2, hashed, unit as unit01, erode
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
rng = np.random.default_rng(7); rr_ = np.random.default_rng(11); START = time.time()
def said(*a): print(f"[{time.time() - START:5.1f}s {mem()}]", *a, flush=True)
def lin(h):
    h = h.lstrip("#"); return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))
bpy.ops.wm.read_factory_settings(use_empty=True)
FPS = 24; RATE = opt("--fps", 24); S = bpy.context.scene; S.render.fps = RATE; S.name = REGION if "REGION" in globals() else "Forge"
WIND = np.array(globals().get("WIND", (.94, .34, 0.)), float); WIND /= np.linalg.norm(WIND)
kit = bpy.data.collections.new("Kit"); S.collection.children.link(kit); kit.hide_render = kit.hide_viewport = True
grid = lambda n, m: np.stack([a.ravel() for a in (lambda k: (k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]))(np.arange(n * m).reshape(n, m))], 1)
def ss(a, b, x): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
emit = lambda t, c, k: (lambda e: (put(t, e.inputs[0], c), put(t, e.inputs[1], k), e.outputs[0])[2])(t.nodes.new("ShaderNodeEmission"))
def starry_(t, d, dz):
    """Stars as pinpricks, few of them bright, and a pale river of dust between them."""
    global starlight
    starlight = t.nodes.new("ShaderNodeValue"); starlight.outputs[0].default_value = 0.; out = 0.
    for k, r, p in ((70., .075, 5.), (150., .1, 3.)):
        v = t.nodes.new("ShaderNodeTexVoronoi"); put(t, v.inputs["Vector"], d); v.inputs["Scale"].default_value = k; w = E(t, v.outputs["Color"], True).split(); out = out + (1. - smooth(t, 0., r, E(t, v.outputs["Distance"]))) * w[0] ** p * (1.8 if k < 100 else .6)
    band = d.dot((.42, -.3, .86)).abs(); river = (1. - smooth(t, .0, .42, band)) * noise(t, d, 3.2, 8, .62) ** 3. * .5
    k = E(t, starlight.outputs[0]) * smooth(t, .0, .22, dz); return vec(t, (out * .8 + river * .32) * k, (out * .88 + river * .4) * k, (out + river * .62) * k)
