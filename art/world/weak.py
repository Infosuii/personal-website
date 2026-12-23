"""weak.py FOLDER A B [--w 960 --limit .42]: where RIFE would bend things. Of the drawn frames (every second one) it guesses each from its two neighbours and compares that with the real one.
A guess over that distance is worse than the ones the film needs, so what passes here is safe. Prints the stretches where every frame has to be drawn: "FIRST LAST" lines, and how many frames that adds."""
import os, subprocess, sys, tempfile, numpy as np, OpenImageIO as oiio
from multiprocessing import Pool
def arg(n, d): return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
folder, A, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); W, LIMIT = arg("--w", 960), arg("--limit", .42); RIFE = os.path.expanduser("~/.local/opt/rife-ncnn-vulkan/rife-ncnn-vulkan-20221029-ubuntu")
def small(job): src, dst = job; b = oiio.ImageBuf(src); h = round(W * b.spec().height / b.spec().width); oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, W, 0, h, 0, 1, 0, 3)).write(dst, "uint8")
def worst(job):
    """The mean difference of the worst half percent of 16-pixel squares, once a shift of a pixel no longer counts."""
    k, real, guess = job; a, b = (oiio.ImageBufAlgo.blur(oiio.ImageBuf(f), "gaussian", 3., 3.) if hasattr(oiio.ImageBufAlgo, "blur") else oiio.ImageBufAlgo.convolve(oiio.ImageBuf(f), oiio.ImageBufAlgo.make_kernel("gaussian", 5, 5)) for f in (real, guess)); d = np.abs(a.get_pixels(oiio.FLOAT)[..., :3] - b.get_pixels(oiio.FLOAT)[..., :3]).max(-1); h, w = (s // 16 for s in d.shape); q = np.sort(d[:h * 16, :w * 16].reshape(h, 16, w, 16).mean((1, 3)).ravel()); return k, float(q[-max(4, len(q) // 200):].mean())
if __name__ == "__main__":
    K = [k for k in range(A, B + 1, 2) if os.path.exists(f"{folder}/{k:04d}.png")]
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(folder))) as T, Pool(6) as pool:
        [os.makedirs(f"{T}/{d}") for d in ("s0", "s1", "g0", "g1")]; place = {}
        for i, k in enumerate(K): place[k] = (i % 2, i // 2 + 1)
        pool.map(small, [(f"{folder}/{k:04d}.png", f"{T}/s{place[k][0]}/{place[k][1]:08d}.png") for k in K]); n = [len(os.listdir(f"{T}/s{i}")) for i in (0, 1)]
        for i in (0, 1):
            for _ in range(6):
                subprocess.run(["./rife-ncnn-vulkan", "-i", f"{T}/s{i}", "-o", f"{T}/g{i}", "-m", "rife-v2.3", "-j", "2:2:3"], cwd=RIFE, capture_output=True)
                if len(os.listdir(f"{T}/g{i}")) >= n[i] * 2 - 1: break
        # frame i sits between i - 1 and i + 1, which are neighbours in the other half
        jobs = []
        for i in range(1, len(K) - 1):
            half, at = place[K[i - 1]]; g = f"{T}/g{half}/{at * 2:08d}.png"
            if os.path.exists(g) and K[i + 1] - K[i - 1] == 4: jobs.append((K[i], f"{T}/s{place[K[i]][0]}/{place[K[i]][1]:08d}.png", g))
        e = dict(pool.map(worst, jobs, chunksize=4))
    np.save(f"{folder}-weak.npy", np.array(sorted(e.items())))
    bad = sorted(k for k, v in e.items() if v > LIMIT); runs = []
    for k in bad:
        if runs and k - runs[-1][1] <= 8: runs[-1][1] = k + 2
        else: runs.append([k - 2, k + 2])
    v = np.array(list(e.values())); print(f"# {folder}: {len(e)} checked, typical {np.median(v):.3f}, ninth tenth {np.quantile(v, .9):.3f}, worst {v.max():.3f} at frame {max(e, key=e.get)}; {sum((b - a) // 2 for a, b in runs)} more frames to draw")
    for a, b in runs: print(max(a, A), min(b, B))
