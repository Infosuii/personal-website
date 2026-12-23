#!/usr/bin/env python3
"""polite.py: while someone uses the page on 5180 the filming holds still, so that the page has the graphics card to itself. It goes on ten seconds after they stop.
The page touches out/here every second and a half while it is in front and in use (.preview/film/vite.film.ts). Only the big films are held, never a preview."""
import os, signal, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); MARK = HERE + "/out/here"; held = set()
def films():
    out = subprocess.run(["pgrep", "-x", "blender"], capture_output=True, text=True).stdout.split(); r = []
    for p in out:
        try: a = open(f"/proc/{p}/cmdline").read().split("\0")
        except OSError: continue
        if "--w" in a and int(a[a.index("--w") + 1]) >= 2560: r.append(int(p))
    return r
def send(pids, what):
    for p in pids:
        try: os.kill(p, what)
        except OSError: pass
def cutter(what): subprocess.run(["systemctl", "--user", what, "blender-cut.service"], capture_output=True)          # the cutting room: freeze or thaw
def stop(*_): raise SystemExit
signal.signal(signal.SIGTERM, stop); since = 0
try:
    while True:
        try: busy = time.time() - os.path.getmtime(MARK) < (10 if held else 5)
        except OSError: busy = False
        if busy:
            new = [p for p in films() if p not in held]; send(new, signal.SIGSTOP)
            if new and not held: since = time.time(); cutter("freeze"); print(time.strftime("%H:%M:%S"), "holding", new, flush=True)
            held |= set(new)
        elif held: send(held, signal.SIGCONT); cutter("thaw"); print(time.strftime("%H:%M:%S"), f"going on after {time.time() - since:.0f} s", flush=True); held = set()
        time.sleep(.5)
finally: send(held, signal.SIGCONT); cutter("thaw")
