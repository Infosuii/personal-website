"""plan.py: writes the two filming lists for the calm ways: every way in, rest and way out, with its own length. films.sh skips frames that exist, so it can be written again at any time."""
import glide
CAP = dict(claudhino=14, gambit=11, jane=13, cysense=12, futures=9, more=11, about=11)
def jobs(p):
    W = glide.ways(p); out = [f"{p} 1 {len(W['in'])} {CAP[p]} way-in --way in"] if "in" in W else []
    return out + [f"{p} 373 823 {CAP[p]} film"] + ([f"{p} 1 {len(W['out'])} {CAP[p]} way-out --way out"] if "out" in W else [])
intro = ["intro 989 1367 8 film-leave --rest leave --fps 60 --own 1 --blur .3", "intro 1 989 8 film-flight --fps 60 --own 1 --blur .3", "intro 91 631 8 film-home --rest home --fps 60 --own 1 --blur .3", "intro 989 1589 8 film-beacons --rest beacons --fps 60 --own 1 --blur .3"]
import sys
# first what no transition can change any more: the intro and the places at rest. The ways follow with `plan.py all`.
rest = lambda p: [f"{p} 373 823 {CAP[p]} film"]; every = "all" in sys.argv
two = intro + rest("futures") + rest("more") + rest("about"); one = rest("claudhino") + rest("jane")
if every: one += [j for p in ("claudhino", "jane", "cysense") for j in jobs(p) if j not in one]; two += [j for p in ("gambit", "futures", "more", "about") for j in jobs(p) if j not in two]
head = "# NAME FIRST LAST MEMORY FOLDER ARGS, written by plan.py. 2560x1440, odd frames only. Way in: the last frame is the resting place. Rest: 373 to 823. Way out: the first frame is the resting place.\n"
open("films.txt", "w").write(head + "\n".join(one) + "\n"); open("films2.txt", "w").write(head + "\n".join(two) + "\n")
n = lambda l: sum((int(j.split()[2]) - int(j.split()[1])) // 2 + 1 for j in l); print("lane 1:", n(one), "frames; lane 2:", n(two), "frames")
