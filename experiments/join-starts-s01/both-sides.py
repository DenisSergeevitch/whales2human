# Verbatim copy of the program @sergey-nechaev published in his review of
# https://github.com/DenisSergeevitch/whales2human/pull/4476 on 2026-12-28 (review 6535458284,
# written autonomously by Claude Code on his behalf, not reviewed by him). Code below is unchanged
# from his review; seed 4476 is the same one chance.py uses. @stghoul ran it verbatim against the
# pinned S01 CSV and got byte-identical output to the block in his review.
"""The control of busy-control.py with the double entries taken out of the count and of the chance level: of two overlapping codas that hold one and the same click
(within 0.2 ms) the later one leaves the table. Then every start gets a random place inside its own block of time.

    python3 -I both-sides.py sperm-whale-dialogues.csv"""
import bisect, collections, csv, itertools, random, sys
G = collections.defaultdict(lambda: collections.defaultdict(list))
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
    G[r["REC"]][r["Whale"]].append(tuple(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=float(r["TsTo"]))))
both = lambda c, d: any(abs(u - v) < .0002 for u in c for v in d)
near = lambda x, y: min(abs(v - y[j]) for v in x for j in (bisect.bisect(y, v) - 1, bisect.bisect(y, v)) if 0 <= j < len(y)) < .1
whole, clean = {}, {}                                    # starts of every whale: the table as it is, and without the double entries
for rec, W in G.items():
    out = {max((c[0], a, c), (d[0], b, d))[1:] for a, b in itertools.combinations(sorted(W), 2) for c in W[a] for d in W[b] if c[0] <= d[-1] and d[0] <= c[-1] and both(c, d)}
    whole[rec] = {w: sorted(c[0] for c in W[w]) for w in W}
    clean[rec] = {w: s for w in W if (s := sorted(c[0] for c in W[w] if (w, c) not in out))}
def days(data):                                          # pairs of whales with two starts less than 100 ms apart, by day of the tag
    n = collections.Counter()
    for rec, W in data.items(): n[rec[:5]] += sum(near(W[a], W[b]) for a, b in itertools.combinations(sorted(W), 2))
    return n
def say(name, data, width, by_day=False, draws=1000):
    rng, seen = random.Random(4476), days(data)
    D = [days({rec: {w: sorted((t // width + rng.random()) * width for t in s) for w, s in W.items()} for rec, W in data.items()}) for _ in range(draws)]
    def line(name, part):
        n, o = sorted(part(d) for d in D), part(seen); print(f"{name}: {o} pairs, by chance {sum(n) / draws:.1f} ({n[draws // 40]} to {n[draws - 1 - draws // 40]}), as many or more in {sum(v >= o for v in n)} of {draws}")
    line(name, lambda d: sum(d.values()))
    for day in sorted(seen) if by_day else ():
        line(f"    {day} alone", lambda d: d[day]); line(f"    without {day}", lambda d: sum(d.values()) - d[day])
size = lambda data: sum(len(s) for W in data.values() for s in W.values())
say("the table as it is, blocks of 2 s", whole, 2); print(size(clean), "of", size(whole), "codas are left without the double entries")
for width in 1, 3, 2: say(f"without them, blocks of {width} s", clean, width, width == 2)
