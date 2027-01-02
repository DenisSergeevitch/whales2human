#!/usr/bin/env python3
"""Rebuilds the dive-state test F04 from the text of theories/failed/dive-state.md, with tag 133a on the late clock and on the right one.

    python3 -I experiments/dive-state-clock/rebuild.py D       D holds S01/sperm-whale-dialogues.csv, S01/DominicaCodas.csv and S06/*.mat

The original program is not public. What the page leaves open and how it was settled stands in README.md beside this file.
Needs numpy and scipy. Prints counts and scores, no rows of the tables."""
import csv
import datetime
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS.parent / "tools"))
import s06  # noqa: E402  (only the second at which each tag came off)

LATE = {"sw133a": 7446.3355}                 # known fault dialogue-133a-clock, @HiGal #79 and @antonakulov #295
YEAR = {"106": 2014, "114": 2014, "119": 2014, "115": 2016, "133": 2016, "134": 2016}       # all others 2015
STATES = ("descent", "ascent", "surface")
FEW, SAME, TYPED, DRAWS = 20, .005, .015, 2000


def day(tag):
    """The number in a tag's name is the day of the year."""
    return datetime.date(YEAR.get(tag[2:5], 2015), 1, 1) + datetime.timedelta(int(tag[2:5]) - 1)


def checked(path, known):
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != known[path.name]:
        sys.exit(f"{path.name}: another version, SHA-256 {got}")
    return path


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            yield line, n, np.array([float(r.get(f"ICI{k}") or "nan") for k in range(1, min(n - 1, 28) + 1)]), r


def alike(a, b):
    return len(a) == len(b) and len(a) > 0 and np.max(np.abs(a - b)) < SAME


def twice(calls):
    """Lines of wearer calls that two tags of one day both credit to their own wearer, at one steady offset between the two clocks."""
    out, days = set(), defaultdict(lambda: defaultdict(list))
    for c in calls:
        days[c["tag"][:5]][c["tag"]].append(c)
    for tags in days.values():
        for a, b in itertools.combinations(sorted(tags), 2):
            pairs = [(x, y, x["t"] - y["t"]) for x in tags[a] for y in tags[b] if x["n"] == y["n"] >= 3 and alike(x["gaps"], y["gaps"])]
            if not pairs:
                continue
            near = Counter(round(d) for *_, d in pairs).most_common(1)[0][0]
            close = [d for *_, d in pairs if abs(d - near) <= 2]
            if len(close) >= 3:
                out |= {c["line"] for x, y, d in pairs if abs(d - np.median(close)) <= 2 and x["wearer"] and y["wearer"] for c in (x, y)}
    return out


def dives(path, end=None):
    """State and number of the dive at every sample. A dive is below 20 m and reaches 300 m, smoothed over 5 s, split at its deepest point."""
    m = loadmat(path)
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    p = p[:round(end * fs)] if end else p
    half, total, i = round(5 * fs) // 2, np.r_[0, np.cumsum(p)], np.arange(len(p))
    lo, hi = np.maximum(i - half, 0), np.minimum(i + half + 1, len(p))
    smooth = (total[hi] - total[lo]) / (hi - lo)
    state, number = np.full(len(p), 2), np.full(len(p), -1)
    edge = np.flatnonzero(np.diff(np.r_[0, (smooth > 20).astype(int), 0]))
    for k, (a, b) in enumerate(zip(edge[::2], edge[1::2])):
        if smooth[a:b].max() >= 300:
            deepest = a + int(np.argmax(smooth[a:b]))
            state[a:deepest + 1], state[deepest + 1:b], number[a:b] = 0, 1, k
    return fs, state, number


def place(calls, records, late):
    """Each call with its state and its episode: one descent, one ascent, or calls near the surface at most 60 s apart."""
    out, last, episode = [], None, -1
    for c in sorted(calls, key=lambda c: (c["tag"], c["t"], c["line"])):
        fs, state, number = records[c["tag"]]
        t = c["t"] - (0 if late else LATE.get(c["tag"], 0))
        k = round(t * fs)
        if k >= len(state):
            continue                                            # after the end of the record
        here = (c["tag"], state[k], number[k])
        if last is None or here != last[0] or (state[k] == 2 and t - last[1] > 60):
            episode += 1
        last = (here, t)
        out.append({**c, "state": int(state[k]), "episode": episode})
    return out


def bits(tables):
    """Mutual information of state and type for a stack of tables of counts."""
    p = tables / tables.sum((1, 2), keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = p * np.log2(p / (p.sum(1, keepdims=True) * p.sum(2, keepdims=True)))
    return np.nan_to_num(x).sum((1, 2))


def score(calls, every):
    """Information in bits beside that of whole episodes dealt out anew within each tag: every way to deal them, or 2,000 draws."""
    count = Counter(c["type"] for c in calls)
    name = [c["type"] if count[c["type"]] >= FEW else "other" for c in calls]
    column = {t: i for i, t in enumerate(sorted(set(name)))}
    tags = defaultdict(dict)
    for c, t in zip(calls, name):
        tags[c["tag"]].setdefault(c["episode"], [c["state"], np.zeros(len(column), int)])[1][column[t]] += 1

    def table(states, rows):
        x = np.zeros((3, len(column)), int)
        np.add.at(x, list(states), rows)
        return x

    sets = [([s for s, _ in e.values()], np.array([r for _, r in e.values()])) for e in tags.values()]
    seen = bits(sum(table(s, r) for s, r in sets)[None])[0]
    if every:
        ways = [np.array([table(s, r) for s in sorted(set(itertools.permutations(states)))]) for states, r in sets]
        ways.sort(key=len)
        first, rest = np.zeros((1, 3, len(column)), int), ways
        while rest and len(first) * len(rest[0]) <= 2000:
            first, rest = (first[:, None] + rest[0]).reshape(-1, 3, len(column)), rest[1:]
        second = np.zeros((1, 3, len(column)), int)
        for w in rest:
            second = (second[:, None] + w).reshape(-1, 3, len(column))
        null = np.concatenate([bits(first + s) for s in second])
    else:
        rng = np.random.default_rng(0)
        null = bits(np.array([sum(table(rng.permutation(s), r) for s, r in sets) for _ in range(DRAWS)]))
    far = np.abs(null - null.mean()) >= abs(seen - null.mean()) - 1e-12
    upper = np.mean(null >= seen - 1e-12)
    p, upper = (far.mean(), upper) if every else ((1 + far.sum()) / (DRAWS + 1), (1 + (null >= seen - 1e-12).sum()) / (DRAWS + 1))
    return dict(calls=len(calls), episodes=sum(len(e) for e in tags.values()), seen=seen, mean=null.mean(), sd=null.std(), p=p,
                doubled=min(1, 2 * upper), ways=len(null))


def line(label, r):
    above = r["seen"] - r["mean"]
    meets = "meets the rule" if above >= .10 and max(r["p"], r["doubled"]) < .01 else \
        "misses the rule" if above < .10 or min(r["p"], r["doubled"]) >= .01 else "depends on the two-sided p"
    print(f"{label:<44}{r['calls']:>5} /{r['episodes']:>3}   {r['seen']:.3f}   {r['mean']:.3f} +- {r['sd']:.3f}   {above:.3f}   "
          f"{r['p']:.4f}  {r['doubled']:.4f}   {meets}")


def main(d):
    known = {}
    for manifest in ("inputs.sha256", "w02-later.sha256"):
        for row in (EXPERIMENTS / manifest).read_text().splitlines():
            if row and not row.startswith("#"):
                known[Path(row.split()[1]).name] = row.split()[0]
    historic = defaultdict(list)
    for _, n, gaps, r in read(checked(d / "S01" / "DominicaCodas.csv", known)):
        historic[tuple(int(x) for x in reversed(r["Date"].replace("/", "-").split("-"))), n].append((gaps, r["CodaType"]))
    calls = [dict(line=i, tag=r["REC"][:6], t=float(r["TsTo"]), n=n, gaps=gaps, wearer=int(r["Whale"]) == 1)
             for i, n, gaps, r in read(checked(d / "S01" / "sperm-whale-dialogues.csv", known))]
    copies = twice(calls)
    calls = [c for c in calls if c["wearer"] and c["line"] not in copies]
    for c in calls:
        when = day(c["tag"])
        near = [(np.max(np.abs(g - c["gaps"])), t) for g, t in historic[(when.year, when.month, when.day), c["n"]] if 1 < c["n"] <= 10]
        c["type"] = min(near)[1] if near and min(near)[0] < TYPED else "no match"
    files = {t: checked(next((d / "S06").glob(f"sw??_{t[2:]}prh*.mat")), known) for t in sorted({c["tag"] for c in calls})}
    whole = {t: dives(f) for t, f in files.items()}
    later = [c for c in calls if day(c["tag"]) >= datetime.date(2015, 4, 1)]
    early = [c for c in calls if day(c["tag"]) < datetime.date(2015, 4, 1)]

    print(f"{'':<44}calls/episodes  bits   dealt anew        above   p       doubled tail")
    line("seven early dates, 2,000 draws", score(place(early, whole, True), False))
    cut = {t: dives(files[t], s06.END["sw" + str(YEAR.get(t[2:5], 2015))[2:] + "_" + t[2:]]) for t in {c["tag"] for c in later}}
    for late in (True, False):
        print(f"\nsix later dates, 133a on the {'late clock, as in the table' if late else 'right clock'}")
        at = Counter(STATES[c["state"]] for c in place(later, whole, late) if c["tag"] == "sw133a")
        print("  its calls: " + ", ".join(f"{s} {at[s]}" for s in STATES))
        line("  the test", score(place(later, whole, late), True))
        line("  records end where the tag came off", score(place(later, cut, late), True))
        line("  without 5R1", score(place([c for c in later if c["type"] != "5R1"], whole, late), True))
        line("  without 1 April 2015", score(place([c for c in later if c["tag"][2:5] != "091"], whole, late), True))
        line("  without 12 May 2016", score(place([c for c in later if c["tag"][2:5] != "133"], whole, late), True))
        spread = Counter(STATES[c["state"]] for c in place(later, whole, late) if c["type"] == "5R1")
        print("  5R1: " + ", ".join(f"{s} {spread[s]}" for s in STATES))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
