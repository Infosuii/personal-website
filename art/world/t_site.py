REGION = "t_site"; WIND = (.94, .34, 0.); import os, sys
FORGE = os.environ["FORGE"]; sys.path.insert(0, FORGE); __file__ = FORGE + "/forge.py"; exec(compile(open(FORGE + "/forge.py").read(), "forge.py", "exec"))
def dusk(e=1.): light((-70, 16), "#7ea2e0", .32, "#0a1c44", "#35568c", "#d98a62", above="#24406e", below="#141a2c", fog="#27406a", lit="#5a6fa0", dark="#1a2848", mist=(.0003, .01, 0.), cloud=(.35, .5, .6), exposure=e, stars=.7, lamps=1.); weather(moss=.12)
dusk(1.1); mesh("Floor", [(-400, -400, 0), (400, -400, 0), (400, 900, 0), (-400, 900, 0)], [(0, 1, 2, 3)], material("Floor", lambda t: surface(t, (.12, .13, .12), .9)))
root, log, place = greatwork(); said("built"); print("place", {k_: (np.round(v, 1).tolist() if hasattr(v, "tolist") or isinstance(v, (tuple, list)) and len(v) and not isinstance(v[0], (tuple, list, dict)) else type(v).__name__) for k_, v in (place.items() if isinstance(place, dict) else [("value", place)])}.__repr__()[:700])
look((60, -150, 40), (0, 0, 66), 30); finish("t_site")
