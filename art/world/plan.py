"""plan.py [HELD ...]: writes the two filming lists for the calm ways: every way in, rest and way out, with its own length. films.sh skips frames that exist, so it can be written again at any time.
HELD: films that have to wait for a decision, such as claudhino/way-out ("none" lets all of them go). They are remembered in held.txt until the next time some are named."""
import glide, os, sys
CAP = dict(claudhino=14, gambit=11, jane=13, cysense=12, futures=9, more=11, about=11); 
if len(sys.argv) > 1: open("held.txt", "w").write(" ".join(a for a in sys.argv[1:] if a != "none"))
held = set(open("held.txt").read().split()) if os.path.exists("held.txt") else set()
def job(p, what):
    W = glide.ways(p)
    if f"{p}/{what}" in held or (what == "way-in" and "in" not in W) or (what == "way-out" and "out" not in W): return []
    return [f"{p} 373 823 {CAP[p]} film" if what == "film" else f"{p} 1 {len(W[what[4:]])} {CAP[p]} {what} --way {what[4:]}"]
# the intro counts its own frames: the way away from DOOMSDAY, Home to DOOMSDAY, and both at rest
two = ["intro 1 989 8 film-flight --fps 60 --own 1 --blur .3", "intro 989 1367 8 film-leave --rest leave --fps 60 --own 1 --blur .3", "intro 91 631 8 film-home --rest home --fps 60 --own 1 --blur .3", "intro 989 1589 8 film-beacons --rest beacons --fps 60 --own 1 --blur .3"]; one = []
first = ("claudhino", "gambit", "jane", "cysense")                    # about as many frames in each list, and in the order in which the flights follow one another
for p in first: one += job(p, "way-in") + job(p, "film") + job(p, "way-out")
for p in ("futures", "more", "about"): two += job(p, "way-in") + job(p, "film") + job(p, "way-out")
for l in open("extra.txt").read().split("\n") if os.path.exists("extra.txt") else []:                    # frames between the odd ones, where something brushes past too close for RIFE (weak.sh). They come first: a film can be cut once it has them
    if l and f"{l.split()[0]}/{l.split()[4]}" not in held: (one if l.split()[0] in first else two).insert(0, l)
head = "# NAME FIRST LAST MEMORY FOLDER ARGS, written by plan.py. 2560x1440, odd frames only. Way in: the last frame is the resting place. Rest: 373 to 823. Way out: the first frame is the resting place.\n"
open("films.txt", "w").write(head + "\n".join(one) + "\n"); open("films2.txt", "w").write(head + "\n".join(two) + "\n")
n = lambda l: sum((int(j.split()[2]) - int(j.split()[1])) // (1 if "--step 1" in j else 2) + 1 for j in l); print("lane 1:", n(one), "frames; lane 2:", n(two), "frames; held:", *held)
