REGION = "gambit"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE)
__file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
# How high GAMBIT's sea of cloud stands, written down for ../passage/cloudbake.py.
QUICK = False; SUN = -18.6, 8.25; exec(compile(open(f"{SHOP}/gambit_sea.py").read(), "gambit_sea.py", "exec")); L = swell(); np.savez(f"{SHOP}/sea-height.npz", Z=L.Z.astype("f4"), sea=np.array(SEA)); said("sea height", L.Z.shape)
