"""Audit likely shared receptions and changes in body axes. Run with assertions."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from math import ceil, degrees, acos, asin, dist
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

RETAG = "dswp-2014-2016-retagged-maor-2025.csv"
ORIGINAL = "S01/sperm-whale-dialogues.csv"
HASH = {
    RETAG: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
}
for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
    digest, filename = line.split()
    if filename.startswith("S06/") or filename == ORIGINAL:
        HASH[filename] = digest


def checked(path):
    if hashlib.sha256((root / path).read_bytes()).hexdigest() != HASH[path]:
        raise ValueError(f"Incorrect version of {path}")
    return root / path


def rows(path):
    with checked(path).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(path, records):
    with (out / path).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def tag(r):
    return r["REC"][2:6]


def ts(r):
    return float(r["TsTo"])


def gaps(r):
    return np.array([float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))])


def ident(r):
    return r["codaNUM2018"]


def gap_ms(a, b):
    u, v = gaps(a), gaps(b)
    if len(u) == len(v) and len(u):
        return 1000 * max(abs(u - v))
    return float("inf")


def onset_pairs(left, right, offset):
    # No timing template, click count or spectral content in this step.
    links = [(a, b) for a in left for b in right if abs(ts(a)-ts(b)-offset) < .5]
    ac, bc = (Counter(ident(link[i]) for link in links) for i in range(2))
    unique = [(a, b) for a, b in links if ac[ident(a)] == bc[ident(b)] == 1]
    matches = [(a, b) for a, b in unique if int(a["nClicks"]) >= 5 and gap_ms(a, b) <= 2]
    return len(links), len(unique), sorted(matches, key=lambda pair: ts(pair[0]))


def separation(u, v):
    angle = degrees(acos(np.clip(u @ v, -1, 1)))
    assert abs(angle - 2*degrees(asin(min(1., dist(u, v)/2)))) < 1e-6
    return angle


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def sensors(t):
    year = "14" if t.startswith("119") else "15"
    m = loadmat(checked(f"S06/sw{year}_{t}prh10.mat"), squeeze_me=True,
                variable_names=["head", "pitch", "Aw", "Mw", "fs"])
    assert m["fs"] == 10
    p, h = m["pitch"], m["head"]
    axis = np.column_stack([np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)])
    # Second calculation from the authors' wearer-frame accelerometer and magnetometer.
    up = unit(m["Aw"])
    east = unit(np.cross(up, m["Mw"]))
    north = np.cross(east, up)
    check = np.column_stack([v[:, 0] for v in (north, east, up)])
    valid = np.isfinite(axis).all(axis=1) & np.isfinite(check).all(axis=1)
    if not valid.all():
        print(t, "unusable sensor ticks", sum(~valid))
    assert np.allclose(axis[valid], check[valid], rtol=0, atol=1e-9)
    axis[~valid] = np.nan
    matrices[t] = np.stack([north, east, up], axis=1)
    matrices[t][~valid] = np.nan
    return axis


def frames(r, shift=0):
    """Mean of five rotations ending just before onset. Accept a vector of clock shifts."""
    m = matrices[tag(r)]
    end = ceil(10*ts(r)) + np.asarray(shift)
    assert np.min(end) >= 5 and np.max(end) <= len(m)
    samples = m[end[..., None] + np.arange(-5, 0)]
    assert np.isfinite(samples).all()
    left, _, right = np.linalg.svd(samples.mean(axis=-3))
    left[..., :, -1] *= np.sign(np.linalg.det(left @ right))[..., None]
    return left @ right


def relative(a, b):
    return np.swapaxes(a, -2, -1) @ b


def rotation(u, v):
    cosine = (np.sum(u*v, axis=(-2, -1))-1)/2
    return np.degrees(np.arccos(np.clip(cosine, -1, 1)))


def sensitivity(old, new):
    now, earlier, grid = [], [], []
    shifts = np.arange(-20, 21)
    for a, b in (old, new):
        now.append(relative(frames(a), frames(b)))
        earlier.append(relative(frames(a, -300), frames(b, -300)))
        grid.append(relative(frames(a, shifts)[:, None], frames(b, shifts)[None]))
    changes = rotation(*grid)
    assert abs(changes[20, 20] - rotation(*now)) < 1e-6
    return dict(rotation=rotation(*now), prior_rotation=rotation(*earlier),
                min_rotation=changes.min(), max_rotation=changes.max())


def forward(r, shift=0):
    end = ceil(10*ts(r)) + shift  # sample zero at t=0, omit onset itself
    data = axes[tag(r)]
    assert 5 <= end <= len(data)
    assert np.isfinite(data[end-5:end]).all()
    return unit(data[end-5:end].mean(axis=0))


def competition(r):
    own, = [v for v in marks[tag(r)] if ts(v) == ts(r) and gap_ms(r, v) <= 2]
    def clicks(v):
        return ts(v) + np.cumsum(np.r_[0., gaps(v)])

    times = clicks(own)
    return 1000 * min(np.min(abs(times[:, None]-clicks(v))) for v in marks[tag(r)]
                      if v is not own)


BANDS = [(3000, 20000), (1000, 20000), (3000, 12000), (3000, 30000)]


def centroids():
    values = {lohi: defaultdict(list) for lohi in BANDS}
    centers = values[BANDS[0]]
    indexed = set()
    with checked("clickspec.csv").open(newline="") as f:
        reader = csv.reader(f)
        freq = np.array(next(reader)[2:], float)
        masks = {b: (freq >= b[0]) & (freq < b[1]) for b in BANDS}
        for n, i, *s in reader:
            indexed.add(n)
            if n not in selected:
                continue
            power = np.array(s, float)
            assert int(i) == len(centers[n])+1 and power.min() >= 0
            for band, keep in masks.items():
                values[band][n].append(np.average(freq[keep], weights=power[keep]))
    # Retain short spectral rows for onset search. Require complete pairs before scoring.
    assert indexed == set(labels)
    assert set(centers) == set(selected)
    print("incomplete spectra", sorted(n for n, r in selected.items()
                                      if len(centers[n]) != int(r["nClicks"])))
    return values


def event(a, b):
    i, j = ident(a), ident(b)
    assert all(labels[k]["focal"] == "True" and float(selected[k]["Focal"]) == 1
               for k in (i, j))
    assert len(center[j]) == len(center[i]) == int(a["nClicks"]) == int(b["nClicks"])
    diff = np.subtract(center[j], center[i])
    u, v = forward(a), forward(b)
    return dict(day=tag(a)[:3], a=i, b=j, time_a=ts(a), time_b=ts(b),
                clicks=len(diff), gap_error_us=1000*gap_ms(a, b),
                other_mark_ms=min(competition(a), competition(b)),
                type_a=labels[i]["codatype"], type_b=labels[j]["codatype"],
                hand_a=labels[i]["handv"], hand_b=labels[j]["handv"],
                auto_a=labels[i]["autovbycoda"], auto_b=labels[j]["autovbycoda"],
                hz=median(diff), b_lower=sum(diff < 0), angle=separation(u, v),
                **{f"hz_{lo//1000}_{hi//1000}": median(np.subtract(data[j], data[i]))
                   for (lo, hi), data in by_band.items()},
                prior=separation(forward(a, -300), forward(b, -300)),
                s10=8516 <= int(i) <= 8532 and int(j)-int(i) == 94)


def same_type(x, y):
    return (x["clicks"] == y["clicks"] and x["type_a"] and
            x["type_a"] == x["type_b"] == y["type_a"] == y["type_b"])


def compare(x, y, adjacent):
    old, new = ([selected[e[k]] for k in "ab"] for e in (x, y))
    same = all(r["REC"] == s["REC"] for r, s in zip(old, new))
    elapsed = [ts(s)-ts(r) for r, s in zip(old, new)]
    assert min(elapsed) > 0
    turn = [separation(forward(r), forward(s)) for r, s in zip(old, new)]
    return dict(**sensitivity(old, new), day=x["day"], first=x["a"], second=y["a"], adjacent=adjacent,
                same_REC=same, seconds=max(elapsed), local=adjacent and same and max(elapsed) <= 10,
                same_type=bool(same_type(x, y)),
                gap_ms=max(gap_ms(r, s) for r, s in zip(old, new)),
                turn_a=turn[0], turn_b=turn[1], change=abs(x["angle"]-y["angle"]),
                earlier=abs(x["prior"]-y["prior"]), hz1=x["hz"], hz2=y["hz"],
                flip=x["hz"]*y["hz"] < 0, margin=min(abs(x["hz"]), abs(y["hz"])),
                s10=x["s10"] and y["s10"], clean=min(x["other_mark_ms"], y["other_mark_ms"]) > 2)


def tally(transitions):
    counts = [sum(t["flip"] and t["margin"] >= m for t in transitions)
              for m in (0, 100, 234.375)]
    return "/".join(map(str, [*counts, len(transitions)]))


def report(local, name, key="change", control="earlier"):
    print(name, key, "gap-ms, n, flips raw/100/bin/total for stable, >=15, >=30, >=45, prior>=30")
    for ms in (10, 20, 40):
        good = [t for t in local if t["same_type"] and t["gap_ms"] <= ms]
        print(ms, len(good), tally([t for t in good if t[key] <= 10]),
              *(tally([t for t in good if t[key] >= a]) for a in (15, 30, 45)),
              tally([t for t in good if t[control] >= 30]))


def summarize(events):
    for k in ("hand", "auto"):
        defined = [(e[k+"_a"], e[k+"_b"]) for e in events
                   if e[k+"_a"] in ("a", "i") and e[k+"_b"] in ("a", "i")]
        print(k, "disagreements, both definite", sum(a != b for a, b in defined), len(defined))
    print("b lower / clicks", sum(e["b_lower"] for e in events), sum(e["clicks"] for e in events))


def rounded(records):
    return [{k: round(float(v), 6) if isinstance(v, (float, np.floating)) else v
             for k, v in r.items()} for r in records]


def trio(retagged):
    # Revisit the previously seen alignment, including short S01 rows.
    tags3 = ["078"+s for s in "abc"]
    offsets = [2466.8866, 1242.6157, 0]
    for t in tags3:
        axes[t] = sensors(t)
    shifted = [[(ts(r)-off, r) for r in marks[t]] for t, off in zip(tags3, offsets)]
    starts = [tuple(r for _, r in group) for group in product(*shifted)
              if np.ptp([s for s, _ in group]) <= .005]
    starts.sort(key=lambda triple: ts(triple[2]))
    assert len(starts) == 5
    output = []
    for i, group in enumerate(starts):
        for j, r in enumerate(group):
            # B and C join events 4 and 5 in the retagging. Include internal clicks.
            matches = [v for v in retagged if tag(v) == tag(r) and
                       min(abs(ts(v)+np.cumsum(np.r_[0., gaps(v)])-ts(r))) < .00001]
            v, = matches
            assert v["Name"] == ("FORK", "NALGENE", "TWEAK")[j]
            assert int(r["Whale"]) == 2 and int(v["Whale"]) == 2
            assert ident(v) not in labels
            output.append(dict(event=i+1, tag=tag(r), time_s=ts(r), count=r["nClicks"],
                               id=ident(v), spectral=ident(v) in labels,
                               from_first=separation(forward(starts[0][j]), forward(r))))
    write("trio.csv", rounded(output))
    print("078 common starts / views with spectra", len(starts), sum(r["spectral"] for r in output))
    for j in range(3):
        first, last = starts[0][j], starts[-1][j]
        before = dict(first, TsTo=str(2*ts(first)-ts(last)))
        print(tag(first), "prior and span turns", round(separation(forward(before), forward(first)), 2),
              round(separation(forward(first), forward(last)), 2),
              "events 2 to 3 max gap change ms", round(gap_ms(starts[1][j], starts[2][j]), 4))
    angles = np.array([[separation(forward(a), forward(b)) for a, b in combinations(g, 2)]
                       for g in starts])
    print("078 maximal adjacent change, 2 to 3 by pair", round(abs(np.diff(angles, axis=0)).max(), 2),
          abs(angles[2]-angles[1]).round(2))
    a, b, c = starts[3]
    assert [int(r["nClicks"]) for r in (a, b, c)] == [5, 6, 6]
    estimates = [ts(r)+sum(gaps(r))+offsets[0]-off for r, off in zip((b, c), offsets[1:])]
    print("078 sixth click projected on A, seconds", np.round(estimates, 6),
          "terminal gap difference us", round(abs(gaps(b)[-1]-gaps(c)[-1])*1e6, 2))


root, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
labels = {r["codanum"]: r for r in rows("codasp.csv")}
marks = defaultdict(list)
for row in rows(ORIGINAL):
    marks[tag(row)].append(row)
tags = [d+s for d in ("119", "090") for s in "ab"]
matrices = {}
axes = {t: sensors(t) for t in tags}
retagged = rows(RETAG)
selected = {ident(r): r for r in retagged if tag(r) in tags and ident(r) in labels}
by_band = centroids()
center = by_band[BANDS[0]]
all_events, all_transitions, extended = [], [], []
for day, offset in (("119", 1870), ("090", 1450)):
    sides = [[r for r in selected.values() if tag(r) == day+s] for s in "ab"]
    n, m, matches = onset_pairs(*sides, offset)
    displaced = [len(onset_pairs(*sides, offset+i)[2]) for i in range(-10, 11) if i]
    print(day, "spectral rows a,b / candidates, unique, verified / decoy sum, max",
          *map(len, sides), n, m, len(matches), sum(displaced), max(displaced))
    events = [event(a, b) for a, b in matches]
    all_events.extend(events)
    print("other mark within 2 ms", [e["a"] for e in events if e["other_mark_ms"] <= 2])
    summarize(events)
    if any(e["other_mark_ms"] <= 2 for e in events):
        print("after exclusion")
        summarize([e for e in events if e["other_mark_ms"] > 2])
    transitions = [compare(x, y, True) for x, y in zip(events, events[1:])]
    local = [t for t in transitions if t["local"]]
    print("adjacent, local, also same count and type", len(transitions), len(local),
          sum(t["same_type"] for t in local))
    report(local, day)
    report(local, day, "rotation", "prior_rotation")
    block = [e for e in events if e["s10"]]
    if block:
        assert len(block) == 17 and sum(e["clicks"] for e in block) == 92
        summarize(block)
        report([t for t in local if t["s10"]], "S10 candidate block")
    # Augment with next matching count and type even over an intervening event.
    extra = []
    for i, x in enumerate(events[:-1]):
        nxt = next((y for y in events[i+1:] if same_type(x, y)), None)
        if nxt:
            t = compare(x, nxt, nxt is events[i+1])
            if t["seconds"] <= 120:
                extra.append(t)
                if not t["adjacent"]:
                    transitions.append(t)
    report(extra, "next same type up to 120 s")
    all_transitions.extend(transitions)
    within = []
    for x, y in combinations(events, 2):
        if same_type(x, y) and y["time_a"]-x["time_a"] <= 120:
            t = compare(x, y, events.index(y) == events.index(x)+1)
            if t["same_REC"] and t["seconds"] <= 120:
                within.append(t)
    report(within, "all within REC")
    report(within, "all within REC", "rotation", "prior_rotation")
    extended.extend(within)
write("pairs.csv", rounded(all_events))
write("transitions.csv", rounded(all_transitions))
write("within.csv", rounded(extended))

for name, series in [("local", [t for t in all_transitions if t["local"]]), ("within", extended)]:
    rhythmic = [t for t in series if t["same_type"] and t["gap_ms"] <= 20]
    robust = [t for t in rhythmic if t["min_rotation"] >= 30]
    print(name, "robust full turns", [(t["first"], t["second"], bool(t["flip"])) for t in robust])
    moving = [t for t in rhythmic if t["rotation"] >= 30]
    quiet = [t for t in rhythmic if t["rotation"] <= 10]
    print(name, "rotation >=30 and <=10", tally(moving), tally(quiet))
    print(name, "excluding candidate block", tally([t for t in moving if not t["s10"]]),
          tally([t for t in quiet if not t["s10"]]))
    expected = {"local": (25, "0/0/0/2", "2/0/0/10"), "within": (99, "12/0/0/31", "11/0/0/26")}
    assert (len(rhythmic), tally(moving), tally(quiet)) == expected[name]
trio(retagged)
