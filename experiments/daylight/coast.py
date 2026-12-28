"""How much of the coast from Virginia to Florida is Blake Escarpment? Asked for in review, no vote.    python3 coast.py"""
import numpy as np

import daylight as D

d = D.load("Off Virginia to Florida")
y = D.usual(d)
ble, ok = np.char.startswith(d["unit"], "ble"), np.isfinite(y) & (((d["solar"] >= 6) & (d["solar"] < 15)) | (d["solar"] >= 18))
print(f"{(ok & ble).sum()} of {ok.sum()} whales from Blake Escarpment")
for name, k in (("all", ok), ("Blake Escarpment", ble), ("without Blake Escarpment", ~ble), ("without Blake Escarpment and Wilmington", ~ble & ~np.char.startswith(d["unit"], "wil"))):
    D.say(name, D.contrast(d, y, k))
    D.say("  every day once", D.contrast(d, y, k, once=True))
