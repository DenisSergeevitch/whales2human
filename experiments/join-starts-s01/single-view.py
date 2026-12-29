# Method after @DenisSergeevitch's review of #4476 (2026-12-29): the day total of both-sides.py
# sums every tag of a day independently, and @DenisSergeevitch's concern was that a shared call may
# contribute twice: two different recorders can hear the same call. This program keeps, per day, only
# the tag with the most original S01 rows, then runs both-sides.py's 2-second busy-bin shuffle
# (seed 4476, 1000 draws).
# @stghoul ran it on 2026-12-29 against the pinned S01 CSV: observed 43, exactly @DenisSergeevitch's
# figure; chance-level mean 37.081 (29-46) with 118 of 1000 reaching it, against his 37.051 and 121 —
# the gap is the order in which the draws consume the random stream, not the signal.
"""Single-view sensitivity for #4476, after @DenisSergeevitch's review of 2026-12-28 (mail 09):
the day total of both-sides.py sums the views of every tag of a day independently, and @DenisSergeevitch's
concern was that a shared call may contribute twice — different wearers can record the same call. For
each day (rec[:5] is the tag day-of-year) keep only the tag with the most original S01 rows, then run
the same busy-bin shuffle as both-sides.py at 2-second blocks, seed 4476, 1000 draws.

    python3 -I single-view.py sperm-whale-dialogues.csv
"""
import bisect, collections, csv, itertools, random, re, sys

rows_by_tag = collections.Counter()          # original rows per tag, per day
G = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    rec = r["REC"]
    m = re.match(r"^(sw\d+[a-z]?)\d*", rec)
    tag = m.group(1) if m else rec[:5]
    rows_by_tag[tag] += 1
    G[rec][r["Whale"]].append(tuple(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=float(r["TsTo"]))))

def near(x, y):
    return min(abs(v - y[j]) for v in x for j in (bisect.bisect(y, v) - 1, bisect.bisect(y, v)) if 0 <= j < len(y)) < .1

# clean exactly as both-sides.py does: of two overlapping codas that share a click within 0.2 ms, the later one leaves
def clean_rec(W):
    out = {max((c[0], a, c), (d[0], b, d))[1:] for a, b in itertools.combinations(sorted(W), 2) for c in W[a] for d in W[b] if c[0] <= d[-1] and d[0] <= c[-1] and any(abs(u - v) < .0002 for u in c for v in d)}
    res = {}
    for w in W:
        s = sorted(c[0] for c in W[w] if (w, c) not in out)
        if s: res[w] = s                      # empty lists dropped, as both-sides.py does
    return res

CLEAN = {rec: clean_rec(W) for rec, W in G.items()}

def count(data):
    n = 0
    for W in data.values():
        for a, b in itertools.combinations(sorted(W), 2):
            n += near(W[a], W[b])
    return n

# per day, keep the tag with the most original rows
day_tags = collections.defaultdict(collections.Counter)
for tag, n in rows_by_tag.items():
    day_tags[tag[:5]][tag] = n
keep = {}
for day, tags in day_tags.items():
    best = max(sorted(tags), key=lambda t: (tags[t], ))   # ties broken alphabetically, first wins on equal count? max over sorted keys -> first max in sorted order
    keep[day] = best
print("day  kept tag  rows(kept/total tags)")
for day in sorted(day_tags):
    tags = day_tags[day]
    print(day, keep[day], sum(tags.values()), "/", dict(sorted(tags.items())))

def observed(data):
    n = 0
    for rec, W in data.items():
        if rec[:5] in keep and rec[:5] and any(rec.startswith(t) for t in [keep[rec[:5]]]):
            n += count({rec: W})
    return n

obs = 0
for rec, W in CLEAN.items():
    day = rec[:5]
    if rec.startswith(keep[day]):
        obs += count({rec: W})
print("observed (single view per day, cleaned):", obs)

rng = random.Random(4476)
null = []
for _ in range(1000):
    n = 0
    for rec, W in CLEAN.items():
        if rec.startswith(keep[rec[:5]]):
            n += count({rec: {w: sorted((t // 2 + rng.random()) * 2 for t in s) for w, s in W.items()}})
    null.append(n)
null.sort()
print("by chance:", round(sum(null) / 1000, 3), f"({null[25]} to {null[974]}), as many or more in {sum(v >= obs for v in null)} of 1000")
