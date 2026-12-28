"""The coast without the night callers of Virginia canyons. No vote, after #3654 by @codeproger: beside the recorders there something, likely a fish, clicks every 1.5 to
2 s, mostly by night. Our tables take it for a slow whale, which would make hunting whales look faster by day.    python3 callers.py"""
import numpy as np

import daylight as D

SLOW = np.log(1.4)                                       # s, the limit of #3654
d = D.load("Off Virginia to Florida")
s = d["pace"] >= SLOW
vac = np.char.startswith(d["unit"], "vac")
night = (d["solar"] >= 18) | (d["solar"] < 6)
print(f"clicks every 1.4 s or slower: {s.sum()} of {len(s)} whales, {(s & vac).sum()} of them at Virginia canyons, {(s & vac & night).sum()} of these from 18 to 6 hours")
w = {k: v[~s] for k, v in d.items()}
D.say("all, as published", D.contrast(d, D.usual(d), level=98.33))
D.say("without slow ones", D.contrast(w, D.usual(w), level=98.33))
D.say("  every day once", D.contrast(w, D.usual(w), once=True))
v = np.char.startswith(w["unit"], "vac")
D.say("Virginia canyons, as published", D.contrast(d, D.usual(d), vac))
D.say("Virginia canyons, without slow ones", D.contrast(w, D.usual(w), v))
b = np.char.startswith(w["unit"], "ble")
D.say("without Blake Escarpment and slow ones", D.contrast(w, D.usual(w), ~b))
