"""Replays both readings of the two-end rule of T-2848 from the scores of each end, and compares the scores with the tables published before.

per_end.csv.gz has one row for each group of 6 to 10 clicks from one direction. `rear` and `front` hold the scores
above 3.5 of that end, times 10,000: `100:35488 41256` is 3.5488 at delay bin 100 and 4.1256 at bin 101, `;` starts a new stretch. A bin is 1/24 ms. The window is bins 60 to 228 (2.5 to 9.5 ms). Bins 58, 59, 229 and 230 are kept too,
because the common-centre rule reaches two bins past the window.

  common centre  each end within two bins of one centre in the window (the rule that was locked and scored)
  pairwise       both ends inside the window and at most two bins apart; the rear end gives the delay of the group

A line passes with two or more groups that pass, click no faster than one in .2 s and have delays within .2 ms (4 bins).
Python alone, no input, a few seconds: python3 -I experiments/head-and-direction/per_end.py"""
import collections, csv, gzip, pathlib

HERE = pathlib.Path(__file__).resolve().parent
LOW, HIGH, REACH, SLOW, APART = 60, 228, 2, 0.2, 4


def read(name):
    with gzip.open(HERE / name, "rt", newline="") as f: return list(csv.DictReader(f))


def curve(text):
    out = {}
    for part in filter(None, text.split(";")):
        first, scores = part.split(":")
        for k, v in enumerate(scores.split(), int(first)): out[k] = int(v) / 10000
    return out


def centre(rear, front):
    """The locked rule: best centre and its score, None if an end is missing everywhere"""
    best = None
    for c in range(LOW, HIGH + 1):
        a, b = ([e[k] for k in range(c - REACH, c + REACH + 1) if k in e] for e in (rear, front))
        if a and b and (best is None or min(max(a), max(b)) > best[1]): best = c, min(max(a), max(b))
    return best


def pair(rear, front):
    """The pairwise reading: best pair of bins, named by its rear bin"""
    best = None
    for r in range(LOW, HIGH + 1):
        b = [front[k] for k in range(max(LOW, r - REACH), min(HIGH, r + REACH) + 1) if k in front]
        if r in rear and b and (best is None or min(rear[r], max(b)) > best[1]): best = r, min(rear[r], max(b))
    return best


def passes(groups, n):
    at = [g[n][0] for g in groups if g[n] and g[0] >= SLOW]
    return any(sum(abs(a - b) <= APART for b in at) >= 2 for a in at)


rows = read("per_end.csv.gz"); lines = collections.defaultdict(list); lost = collections.Counter()
old = [(r["minute"], r["line"], r["head_score"], r["head_ms"]) for t in ("groups.csv.gz", "closed_groups.csv.gz") for r in read(t) if r.get("mixed_directions") != "1"]   # without the control groups of mixed directions
mine = collections.defaultdict(list); theirs = collections.defaultdict(list)
for r in rows:
    a, b = curve(r["rear"]), curve(r["front"]); c, p = centre(a, b), pair(a, b); what = "sperm whale" if r["kind"].startswith("whale") else "others"
    lines[r["run"], what, r["key"], r["line"]].append((float(r["gap_s"]), c, p)); mine[r["key"], r["line"]].append(c); lost[r["run"], what] += bool(c) and not p
for minute, line, score, ms in old: theirs[minute, line].append((float(score), round(float(ms) * 24)))
agree = above = 0
for k, groups in theirs.items():
    assert len(groups) == len(mine[k]), k
    for (score, at), c in zip(groups, mine[k]):
        if score > 3.5: above += 1; agree += c is not None and abs(c[1] - score) < 1e-3 and c[0] == at
        else: assert c is None, k
print(f"{len(rows)} groups; {above} above the bar in the tables published before, {agree} of them with the same score and delay here")
total = collections.defaultdict(collections.Counter)
for (run, what, *_), groups in lines.items():
    c, p = passes(groups, 1), passes(groups, 2); t = total[run, what]
    t["can"] += sum(g[0] >= SLOW for g in groups) >= 2; t["centre"] += c; t["pair"] += p; t["lost"] += c and not p; t["won"] += p and not c
for (run, what), t in sorted(total.items(), reverse=True):
    print(f"{run:6s} {what:11s} lines that can pass {t['can']:5d} | common centre {t['centre']:5d} | pairwise {t['pair']:5d} | lost {t['lost']:4d} | won {t['won']:3d} | groups lost {lost[run, what]:4d}")
