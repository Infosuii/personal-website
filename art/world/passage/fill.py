"""fill.py split|merge FOLDER TMP: a film with a clear ground as two films without one (colour over black, and how much is there), and back. fill.sh fills in the frames between with RIFE."""
import os, sys, numpy as np, OpenImageIO as oiio
from multiprocessing import Pool
how, folder, tmp = sys.argv[1:4]; FIRST = min(int(f[:4]) for f in os.listdir(folder) if f[:4].isdigit())
def out(f, a): b = oiio.ImageBuf(np.ascontiguousarray(a.astype("f4"))); b.write(f, "uint8" if how == "split" else "uint16")
def split(job): i, f = job; a = oiio.ImageBuf(f"{folder}/{f}").get_pixels(oiio.FLOAT); k = a[..., 3:4] if a.shape[2] > 3 else np.ones_like(a[..., :1]); out(f"{tmp}/c0/{i:08d}.png", np.clip(a[..., :3] * k, 0, 1)); out(f"{tmp}/a0/{i:08d}.png", np.repeat(k, 3, 2))
def merge(job): i, f = job; c = oiio.ImageBuf(f"{tmp}/c/{f}").get_pixels(oiio.FLOAT)[..., :3]; k = oiio.ImageBuf(f"{tmp}/a/{f}").get_pixels(oiio.FLOAT)[..., :1]; out(f"{folder}-all/{FIRST + i - 1:04d}.png", np.concatenate([np.where(k > .004, c / np.maximum(k, .004), 0).clip(0, 1), k], 2))
if __name__ == "__main__":
    if how == "split": [os.makedirs(f"{tmp}/{d}", exist_ok=True) for d in ("c0", "a0")]; fs = sorted(f for f in os.listdir(folder) if f[:4].isdigit())
    else: os.makedirs(f"{folder}-all", exist_ok=True); fs = sorted(os.listdir(f"{tmp}/c"))[: int(sys.argv[4])]
    with Pool(6) as p: p.map(split if how == "split" else merge, list(enumerate(fs, 1)), chunksize=2)
