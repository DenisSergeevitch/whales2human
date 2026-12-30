# Method after @sergey-nechaev's comment of 2026-12-29 (PR #4476): a coda that tools/coda-pairs.csv lists on two tags of one day leaves one of them,
# then the double entries leave as in both-sides.py, and every start gets a random place inside its own 2-second block (seed 4476, 1000 draws).
# @stghoul ran this verbatim on 2026-12-29 against the pinned S01 CSV and tools/coda-pairs.csv from origin/main: all four rows of his comment's table reproduced exactly (60/45.0/2, 52/41.1/17, 50/40.3/21, 43/37.081/118 for the single-view run), including the leave-one-day-out spread (58 of 1000 without sw133).
"""The 2-second control with every coda counted once: a coda that tools/coda-pairs.csv lists on two tags of one day leaves one of them.
Then the double entries leave as in both-sides.py, and every start gets a random place inside its own block of 2 s.

    python3 -I once.py sperm-whale-dialogues.csv tools/coda-pairs.csv"""
import bisect, collections, csv, itertools, random, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
size = collections.Counter(r["REC"][:6] for r in rows)
pairs = [((p["tag"], int(p["line"])), (p["other_tag"], int(p["other_line"]))) for p in csv.DictReader(open(sys.argv[2])) if p["table"] == "dialogues"]
assert all(rows[n - 2]["REC"].startswith(t) for p in pairs for t, n in p)
print(len(pairs), "pairs of rows stand on two tags:", dict(collections.Counter(" ".join(sorted((a[0], b[0]))) for a, b in pairs)))
small = {min(p, key=lambda x: size[x[0]])[1] for p in pairs}; large = {max(p, key=lambda x: size[x[0]])[1] for p in pairs}
both = lambda c, d: any(abs(u - v) < .0002 for u in c for v in d)
near = lambda x, y: min(abs(v - y[j]) for v in x for j in (bisect.bisect(y, v) - 1, bisect.bisect(y, v)) if 0 <= j < len(y)) < .1
def table(drop):
    G, clean = collections.defaultdict(lambda: collections.defaultdict(list)), {}
    for i, r in enumerate(rows, 2):
        if i not in drop: G[r["REC"]][r["Whale"]].append(tuple(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=float(r["TsTo"]))))
    for rec, W in G.items():
        out = {max((c[0], a, c), (d[0], b, d))[1:] for a, b in itertools.combinations(sorted(W), 2) for c in W[a] for d in W[b] if c[0] <= d[-1] and d[0] <= c[-1] and both(c, d)}
        clean[rec] = {w: s for w in W if (s := sorted(c[0] for c in W[w] if (w, c) not in out))}
    return clean
def days(data):
    n = collections.Counter()
    for rec, W in data.items(): n[rec[:5]] += sum(near(W[a], W[b]) for a, b in itertools.combinations(sorted(W), 2))
    return n
def say(name, data, width=2, draws=1000, by_day=False):
    rng, seen = random.Random(4476), days(data)
    D = [days({rec: {w: sorted((t // width + rng.random()) * width for t in s) for w, s in W.items()} for rec, W in data.items()}) for _ in range(draws)]
    def line(what, part):
        n, o = sorted(part(d) for d in D), part(seen)
        print(f"{what}: {o} pairs, by chance {sum(n) / draws:.1f} ({n[draws // 40]} to {n[draws - 1 - draws // 40]}), as many or more in {sum(v >= o for v in n)} of {draws}")
    line(name, lambda d: sum(d.values()))
    if by_day:
        for day in sorted(seen): line(f"    without {day}", lambda d: sum(d.values()) - d[day])
say("every row", table(set()))
say("a shared coda leaves the tag with fewer rows", table(small), by_day=True)
say("a shared coda leaves the tag with more rows", table(large))
