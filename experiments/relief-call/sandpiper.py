"""Second species: does a sandpiper's reply foretell how long she then stays away? See plan.md.

  sandpiper.py counts DIR     rows and bouts, replies are not set against bouts
  sandpiper.py power DIR      planted differences on shuffled bouts
  sandpiper.py score DIR      the planned score
DIR holds observations.csv and exclusions.csv of Bulla et al. 2022.
"""
import collections
import csv
import hashlib
import math
import os
import re
import sys
from datetime import datetime

import numpy as np

SHA = {"observations.csv": "61793f7d433263a405107726579c94dcba51d70dfaea5f1504da87a514c0128c",
       "exclusions.csv": "e2cf6795a324992b34be325e111d6a56770afa81ced68383003880dd9fa6ff6e"}
SAME = 90.0      # min: two entries of one bird that start this close are one sitting
DRAWS = 10000
# the seven kinds of calling the paper set against the next sitting (its table A7)
KINDS = ["with_calling", "reply", "call_c_int", "call_o_int", "call_left", "call_int_c2", "call_int_c3"]


def read(folder, name):
    p = os.path.join(folder, name)
    if hashlib.sha256(open(p, "rb").read()).hexdigest() != SHA[name]:
        sys.exit(name + " is not the version named in plan.md")
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def num(s):
    return {"y": 1.0, "n": 0.0, "": None, "NA": None}[s] if s in ("y", "n", "", "NA") else float(s)


def when(s):
    s = s.strip()
    if s in ("", "NA"):
        return None
    m = re.fullmatch(r"(\d{4}-[A-Z][a-z]{2}-\d\d) ?(\d{1,2}:\d\d:\d\d)", s)   # one date lacks its space
    return datetime.strptime(m.group(1) + " " + m.group(2), "%Y-%b-%d %H:%M:%S").timestamp() / 60


def load(folder):
    ex = {r["obs_ID"]: r for r in read(folder, "exclusions.csv")}
    rows = []
    for r in read(folder, "observations.csv"):
        e = ex.get(r["obs_ID"], {})
        if r["type"] != "ex" or r["obs_ID"] in ("", "NA") or "y" in (e.get("total_exclusion"), e.get("close_to_exchange")):
            continue
        shift = (when(r["reality_dt"]) or 0) - (when(r["video_dt"]) or 0) if r["reality_dt"] not in ("", "NA") else 0
        left, on, arrive, seen = (when(r[k]) for k in ("dt_left", "dt_on", "dt_arrive", "dt_1st_presence"))
        q = dict(nest=(r["year"], r["nest"].lower()), sitter=r["sex"], comer="m" if r["sex"] == "f" else "f",
                 left=left + shift if left else None, on=on + shift if on else None,
                 after=bool(left and arrive and left >= arrive and not (seen and left < seen)),
                 current=num(r["current_bout"]), next=num(r["next_bout"]), id=r["obs_ID"])
        for k in KINDS:
            q[k] = num(r[k]) if k != "reply" else (num(r["o_replies"]) if r["with_calling"] == "y" else None)
        rows.append(q)
    return rows


def habits(rows):
    """For each row: this sitting minus what the same bird's other sittings in the table lead one to expect."""
    bouts = collections.defaultdict(list)
    for i, r in enumerate(rows):
        if r["next"] and r["on"]:
            bouts[r["nest"], r["comer"]].append((r["on"], r["next"], i, "next"))
        if r["current"] and r["left"]:
            bouts[r["nest"], r["sitter"]].append((r["left"] - r["current"], r["current"], i, "current"))
    merged = {}
    for bird, b in bouts.items():
        groups = []
        for x in sorted(b):
            if groups and x[0] - groups[-1][0][0] < SAME:
                groups[-1].append(x)
            else:
                groups.append([x])
        merged[bird] = groups
    sexmean = {s: np.mean([np.mean([x[1] for x in g]) for (n, sx), gs in merged.items() if sx == s for g in gs]) for s in "fm"}
    known = 0
    for (nest, sex), groups in merged.items():
        vals = [np.mean([x[1] for x in g]) for g in groups]
        for j, g in enumerate(groups):
            rest = vals[:j] + vals[j + 1:]
            expect = (sum(rest) + sexmean[sex]) / (len(rest) + 1)      # one pseudo-sitting of the average bird
            for start, length, i, which in g:
                rows[i]["x" + which] = length - expect
                rows[i]["others" + which] = len(rest)
    return rows


def gap(v, c):
    return v[c == 1].mean() - v[c == 0].mean()


def tstat(v, c):
    c = c - c.mean()
    if len(v) < 6 or c.std() == 0:
        return 0.0
    r = (c * (v - v.mean())).sum() / math.sqrt((c ** 2).sum() * ((v - v.mean()) ** 2).sum())
    return r * math.sqrt((len(v) - 2) / max(1 - r * r, 1e-9))


def shuffle(rng, sex):
    p = np.arange(len(sex))
    for s in np.unique(sex):
        k = np.flatnonzero(sex == s)
        p[k] = rng.permutation(k)
    return p


def take(rows, value):
    k = [r for r in rows if r["after"] and r["reply"] is not None and r.get(value) is not None]
    return (np.array([r[value] for r in k]), np.array([r["reply"] for r in k]), np.array([r["sitter"] for r in k]), k)


def test(rng, v, c, sex, draws=DRAWS):
    d = gap(v, c)
    null = np.array([gap(v[shuffle(rng, sex)], c) for _ in range(draws)])
    return d, (1 + (np.abs(null) >= abs(d)).sum()) / (draws + 1), null.std()


def counts(folder):
    rows = habits(load(folder))
    a = [r for r in rows if r["after"]]
    print("changes of duty", len(rows), "nests", len({r["nest"] for r in rows}), "| sitter left only after the partner set out for the nest", len(a))
    rep = [r for r in a if r["reply"] is not None]
    print("comer called and reply could be scored", len(rep), "replies", int(sum(r["reply"] for r in rep)))
    v, c, s, k = take(rows, "next")
    print("... and next sitting known", len(v), "replies", int(c.sum()), "nests", len({r["nest"] for r in k}))
    v, c, s, k = take(rows, "xnext")
    print("... other sittings of the same bird known: none in %d rows, median %g" % (sum(r["othersnext"] == 0 for r in k), np.median([r["othersnext"] for r in k])))
    print("... just finished sitting known", len(take(rows, "xcurrent")[0]))


def power(folder):
    rows = habits(load(folder))
    v, c, s, k = take(rows, "xnext")
    rng = np.random.default_rng(11)
    for plant in (0, 60, 120, 170, 250):
        hit = 0
        for _ in range(400):
            w = v[shuffle(rng, s)] + plant * c
            hit += test(rng, w, c, s, 400)[1] < .05
        print("planted %3d min: p < .05 in %.0f%% of 400" % (plant, hit / 4))


def score(folder):
    rows = habits(load(folder))
    rng = np.random.default_rng(20261224)
    for name, value in (("next sitting, as measured", "next"), ("next sitting, beyond the bird's own habit", "xnext"),
                        ("MIRROR: the sitting just finished, beyond habit", "xcurrent")):
        v, c, s, k = take(rows, value)
        d, p, sd = test(rng, v, c, s)
        print("%-50s n=%d, replies %d: %+.0f min after a reply, chance spread %.0f, p=%.4f" % (name, len(v), c.sum(), d, sd, p))
        if value == "xnext":
            one = [gap(np.delete(v, i), np.delete(c, i)) for i in range(len(v))]
            print("   leaving out one row at a time: %+.0f to %+.0f" % (min(one), max(one)))
            main = p
    # all seven kinds of calling at once
    use = [r for r in rows if r["after"] and r.get("xnext") is not None]
    y, sex = np.array([r["xnext"] for r in use]), np.array([r["sitter"] for r in use])
    cols = {kd: (np.array([r[kd] is not None for r in use]), np.array([r[kd] or 0.0 for r in use])) for kd in KINDS}
    real = {kd: tstat(y[m], x[m]) for kd, (m, x) in cols.items()}
    best = []
    for _ in range(DRAWS):
        z = y[shuffle(rng, sex)]
        best.append(max(abs(tstat(z[m], x[m])) for m, x in cols.values()))
    best = np.array(best)
    print("all seven kinds of calling, t and p allowing for seven looks:")
    for kd, t in real.items():
        print("   %-13s n=%3d t=%+.2f p=%.3f" % (kd, cols[kd][0].sum(), t, (1 + (best >= abs(t)).sum()) / (DRAWS + 1)))
    fam = (1 + (best >= abs(real["reply"])).sum()) / (DRAWS + 1)
    print("SANDPIPER", "holds" if main < .05 and fam < .05 else "holds alone, not among seven looks" if main < .05 else "not confirmed")


if __name__ == "__main__":
    {"counts": counts, "power": power, "score": score}[sys.argv[1]](sys.argv[2])
