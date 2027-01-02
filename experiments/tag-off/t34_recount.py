"""The onset forecast of T-34 written again from the words of its plan, with and without the late codas of sw14_106a.

  python3 -I t34_recount.py S01/sperm-whale-dialogues.csv

A case is a start T of a voice B. P is the last start of B in the 60 s before, H the latest call of another voice with the click count of P that
begins after P and ends 0.3 to 10 s before T. History model: log length of P, seconds since P and since H, clicks of P, marked starts in 10 s.
The richer model adds log length of H. Each date is forecast from the others, dates count equally. Needs numpy. No code of T-34 is used."""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

DATES = {"sw106a": "2014-04-16", "sw114a": "2014-04-24", "sw119a": "2014-04-29", "sw061b": "2015-03-02", "sw078a": "2015-03-19",
         "sw085a": "2015-03-26", "sw090a": "2015-03-31"}
OFF = 30625


def cases(rows, late, lead=.3):
    files = defaultdict(list)
    for r in rows:
        if r["REC"][:6] in DATES:
            files[r["REC"]].append(r)
    for name, calls in files.items():
        calls.sort(key=lambda r: (r["t"], r["line"]))
        for T in calls:
            past = [c for c in calls if c["t"] < T["t"]]
            own = [c for c in past if c["Whale"] == T["Whale"] and c["t"] >= T["t"] - 60]
            if not own or own[-1]["n"] < 3 or own[-1]["d"] <= 0 or own[-1]["t"] + own[-1]["d"] >= T["t"] or T["d"] <= 0:
                continue
            P = own[-1]
            cues = [c for c in past if c["Whale"] != T["Whale"] and c["n"] == P["n"] and c["d"] > 0 and c["t"] > P["t"]
                    and T["t"] - 10 <= c["t"] + c["d"] <= T["t"] - lead]
            if not cues:
                continue
            H = max(cues, key=lambda c: c["t"] + c["d"])
            if not late & {T["line"], P["line"], H["line"]}:
                active = sum(c["t"] >= T["t"] - 10 for c in past)
                yield DATES[name[:6]], [1, math.log(P["d"]), T["t"] - P["t"], T["t"] - H["t"], P["n"], active], math.log(H["d"]), math.log(T["d"])


def gains(found):
    out = {}
    for day in sorted({c[0] for c in found}):
        train, test, loss = [c for c in found if c[0] != day], [c for c in found if c[0] == day], []
        for with_h in (False, True):
            x = lambda c: c[1] + [c[2]] * with_h
            b = np.linalg.lstsq(np.array([x(c) for c in train]), np.array([c[3] for c in train]), rcond=None)[0]
            loss.append(mean((c[3] - float(np.dot(x(c), b))) ** 2 for c in test))
        out[day] = len(test), loss[0] - loss[1]
    return out


if __name__ == "__main__":
    raw = Path(sys.argv[1]).read_bytes()
    assert hashlib.sha256(raw).hexdigest().startswith("1856c8bf915cc5ae"), "not the version in SOURCES.md"
    rows = [dict(r, line=n, t=float(r["TsTo"]), n=int(float(r["nClicks"])), d=float(r["Duration"]))
            for n, r in enumerate(csv.DictReader(raw.decode().splitlines()), 2)]
    after = [r for r in rows if r["REC"].startswith("sw106a") and r["t"] >= OFF]
    for name, late in (("as published", set()), ("without the 25", {r["line"] for r in after if r["Whale"] == "1"}), ("tag ended", {r["line"] for r in after})):
        g = gains(list(cases(rows, late)))
        others = mean(v for d, (_, v) in g.items() if d != "2014-04-16")
        print(f"{name}: {len(late)} calls not used, {sum(n for n, _ in g.values())} starts, {sum(v > 0 for _, v in g.values())} of {len(g)} dates improved, "
              f"mean gain {mean(v for _, v in g.values()):+.6f}, the other five dates {others:+.6f}")
        print("   " + ", ".join(f"{d} {n} {v:+.6f}" for d, (n, v) in g.items()))
