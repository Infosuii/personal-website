import bpy, os
H = os.path.dirname(os.path.abspath(__file__))
import openvdb as v
import numpy as np
for n in (40, 100):
    p = H + f"/data/fire/data/fluid_data_{n:04d}.vdb"
    for g in v.readAllGridMetadata(p):
        if g.name not in ("flame", "density"): continue
        g = v.read(p, g.name); lo, hi = g.evalActiveVoxelBoundingBox(); a = np.zeros([b - c + 1 for b, c in zip(hi, lo)], "f4"); g.copyToArray(a, ijk=lo)
        w = np.argwhere(a > .1 * a.max()) + lo; tw = g.transform.indexToWorld
        print(n, g.name, "max", round(float(a.max()), 2), "box", [round(x, 2) for x in tw(lo)], [round(x, 2) for x in tw(hi)], "hot", [round(x, 2) for x in tw(tuple(map(int, w.min(0))))], [round(x, 2) for x in tw(tuple(map(int, w.max(0))))])
