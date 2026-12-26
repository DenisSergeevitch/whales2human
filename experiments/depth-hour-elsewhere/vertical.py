"""The planned score on the depths placed again with another person's shape and vertical of the recorders (#3016, merged after our score).
No vote. The lines to contradict stay those of the plan.   python3 vertical.py"""
import csv
import hashlib
from datetime import datetime

import numpy as np

import hour as H

PATH = H.HERE.parent / "upright" / "elsewhere.csv"
SHA = "94dfd9e822010e491e3b4721f71786f9c065814fff42c561b521128c7d169fb4"


def whales():
    if hashlib.sha256(PATH.read_bytes()).hexdigest() != SHA:
        raise SystemExit("elsewhere.csv: input digest differs")
    W = H.E.load(PATH)
    W.hour = np.array([(datetime.strptime(r["file"], "%Y%m%dT%H%M%S") - datetime(2017, 1, 1)).total_seconds() / 3600 for r in csv.DictReader(open(PATH))])
    d = W.plain()
    W.d = {"plain": d, "against the place": W.strangers(d)}
    return W


W = whales()
print(f"{len(W.z)} whales")
for name, pairs in (("0.2 to 1.5 hours, too far to be one", H.partners(W)), ("0.2 to 1.5 hours, no far rule", H.partners(W, far=False))):
    for t in H.VERSIONS:
        H.say(f"{name}, {t}", W, W.d[t], pairs)
