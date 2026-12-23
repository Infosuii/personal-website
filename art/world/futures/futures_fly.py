# futures.py with its flight, for trying the camera while the place itself is still being worked on.
import os; s = open(os.environ["SHOP"] + "/futures.py").read(); a = 'finish("futures")'; assert a in s
if "futures_flight" not in s: s = s.replace(a, 'exec(compile(open(f"{SHOP}/futures_flight.py").read(), "futures_flight.py", "exec"), globals()); ' + a)
exec(compile(s, "futures.py", "exec"))
