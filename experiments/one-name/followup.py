"""Checks made after the review of T-2595.   python3 -I experiments/one-name/followup.py S01 S19A   (standard library)

1. How often does one number of a whale without the tag agree with itself INSIDE one conversation?
2. What the pulse interval of numbers 2 and 3 looks like in the pooled file sw100b003.
3. Are the calls that one_name.py could not match by time really missing from S19A?
"""
import csv, statistics as st, sys
from collections import Counter, defaultdict

s01, s19 = (list(csv.DictReader(open(p, encoding="utf-8-sig"))) for p in sys.argv[1:3])
clicks = lambda r: int(float(r["nClicks"]))
D = defaultdict(list)
for r in s19:
    x = [v for v in (float(r[f"IPI{k}"] or 0) for k in range(1, min(clicks(r), 40) + 1)) if 1 < v < 10]
    if len(x) >= 3:
        D[r["Tag"].lower(), r["Bout"], int(float(r["Whale"]))].append((float(r["TsTo"]), st.median(x)))

print("1. One other number inside one conversation, 6 codas or more, medians of its two halves within 0.10 ms")
for name, on in (("sw061b", lambda t: t == "sw061b"), ("other tags", lambda t: t != "sw061b")):
    mixed, order = [], []
    for (t, b, w), v in D.items():
        if on(t) and w != 1 and len(v) >= 6:
            x = [a for _, a in sorted(v)]
            h = len(x) // 2
            mixed.append(abs(st.median(x[::2]) - st.median(x[1::2])) <= .1)
            order.append(abs(st.median(x[:h]) - st.median(x[h:])) <= .1)
    print(f"  {name}: every second coda {sum(mixed)}/{len(mixed)} ({sum(mixed) / len(mixed):.0%}); earlier half against later half {sum(order)}/{len(order)} ({sum(order) / len(order):.0%})")

print("2. sw100b003, median pulse interval by conversation and number (3 codas or more)")
here = {(r["REC"][:6], round(float(r["TsTo"]), 3)) for r in s01 if r["REC"] == "sw100b003"}
E = {k: [a for t, a in v if (k[0], round(t, 3)) in here] for k, v in D.items() if k[0] == "sw100b"}
print("  " + "; ".join(f"conversation {b} number {w}: {st.median(v):.2f} ms from {len(v)}" for (_, b, w), v in sorted(E.items()) if len(v) >= 3))

print("3. Rows of S01 with no row of S19A on the same tag within 2 ms (all rows, before double views are removed)")
by = defaultdict(list)
for r in s19:
    by[r["Tag"].lower()].append(r)
lost, shift = Counter(), Counter()
for r in s01:
    tag, t, n = r["REC"][:6], float(r["TsTo"]), clicks(r)
    if any(abs(float(q["TsTo"]) - t) < .002 for q in by[tag]):
        continue
    same = [q for q in by[tag] if n > 2 and q["REC"] == r["REC"] and clicks(q) == n and all(abs(float(q[f"ICI{k}"]) - float(r[f"ICI{k}"])) < .0005 for k in range(1, n))]
    if same:
        shift[tag, round(t - float(same[0]["TsTo"]), 1)] += 1
    else:
        lost[tag] += 1
print(f"  found under another time: {dict(shift)}; all rows of sw133a in S01: {sum(r['REC'][:6] == 'sw133a' for r in s01)}; not found: {sum(lost.values())}")
