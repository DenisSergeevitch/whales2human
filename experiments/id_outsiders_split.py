"""Post hoc check on the #1535 split-click screens. Same command line."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import runpy

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("id_outsiders.py")))
g = s["g"]
results = Counter()


def evaluate(day, name, rate, samples, peaks):
    size = rate//100
    lags = np.arange((rate+499)//500, rate//200+1)
    cuts = samples[np.array(peaks)[:, None]+np.arange(size)-round(rate/500)]
    centered = cuts-cuts.mean(axis=1, keepdims=True)
    ac = np.fft.irfft(abs(np.fft.rfft(centered, 2048))**2, 2048)
    curves = abs(ac[:, lags])/ac[:, :1]
    lag = [int(lags[v.mean(0).argmax()]) for v in (curves, curves[::2], curves[1::2])]
    prior = g["days"] < day
    if not prior.any():
        return
    roster = {a: Fraction(float(np.median(s["pulse"]["peak"][prior & (g["y"] == a)])))/44100
              for a in set(g["y"][prior])}
    for panel in (["known", "masked"] if name in roster else [day[:4]]):
        def vote(x):
            cost, a = min((abs(Fraction(x, rate)-v), int(k)) for k, v in roster.items()
                          if panel != "masked" or k != name)
            return a if cost*10000 <= 1 else None
        a, b, c = map(vote, lag)
        agree = abs(lag[1]-lag[2])*10000 <= rate
        for rule, guess in [("cap", a), ("lag", a if agree else None),
                            ("vote", a if a == b == c else None)]:
            results[panel, rule, "trials"] += 1
            if guess is not None:
                results[panel, rule, "issued"] += 1
                results[panel, rule, "correct"] += int(guess == int(name))
                print("assignment", panel, rule, day, name, lag, guess)


for i in g["idx"]:
    evaluate(g["day"][i], g["labels"][i], 44100, g["audio"][i], list(s["pulse"]["peaks"](i)))
for i, name in s["labels"].items():
    line, t = s["linked"][i], s["times"][i, 0]
    pred = g["pattern"](g["dc"][line]["ici"])
    offs = np.arange(.495, .505125, .00025)
    _, scale, offset = max((int(n), a, b) for a in g["SCALES"]
                           for n, b in zip(g["match_counts"](t, pred*a, offs, g["TOL"]), offs))
    peaks = [round(96000*float(t[np.argmin(abs(t-q))])) for q in pred*scale+offset
             if min(abs(t-q)) <= g["TOL"]]
    evaluate("2007-02-15", name, 96000, s["audio"][i, 0], peaks)
for panel in ("known", "masked", "2005", "2007"):
    for rule in ("cap", "lag", "vote"):
        print(panel, rule, [results[panel, rule, k] for k in ("trials", "issued", "correct")])
