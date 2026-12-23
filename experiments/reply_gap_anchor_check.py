"""Independent recount for T-138. Brute-force loops, own parser, no code shared with reply_gap_anchor.py.

Recomputes observed and rotation-expected counts in the end and start windows, per date.
Usage: python3 -I experiments/reply_gap_anchor_check.py "$D" [--sample dev|later|birth]
"""
import csv
import sys
from pathlib import Path

DEV_TAGS = {"sw106a": "20140416", "sw114b": "20140424", "sw119b": "20140429", "sw061b": "20150302",
            "sw078a": "20150319", "sw085a": "20150326", "sw090b": "20150331"}
LATER_TAGS = {"sw091b": "20150401", "sw097a": "20150407", "sw100b": "20150410",
              "sw115b": "20160424", "sw133b": "20160512", "sw134a": "20160513"}


def rows(root, sample):
    if sample == "birth":
        with open(root / "S05" / "Haifa_annotations.csv", newline="") as f:
            rd = csv.reader(f)
            head = next(rd)
            ici = [head.index(f"ICI{k}") for k in range(1, 40)]
            for r in rd:
                g = []
                for i in ici:
                    try:
                        g.append(float(r[i]))
                    except ValueError:
                        g.append(0.0)
                yield "20230708", r[0], r[1], float(r[head.index("TfS")]), g
        return
    tags = {"dev": DEV_TAGS, "later": LATER_TAGS, "s01": {**DEV_TAGS, **LATER_TAGS}}[sample]
    with open(root / "S01" / "sperm-whale-dialogues.csv", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        for r in rd:
            if r[0][:6] not in tags:
                continue
            n = int(r[1])
            g = [float(r[3 + k]) for k in range(n - 1)]
            yield tags[r[0][:6]], r[0], r[head.index("Whale")], float(r[head.index("TsTo")]), g


def main():
    root = Path(sys.argv[1])
    sample = sys.argv[sys.argv.index("--sample") + 1] if "--sample" in sys.argv else "dev"
    recs = {}
    for day, rec, who, start, g in rows(root, sample):
        while g and g[-1] == 0:
            g = g[:-1]
        if g:
            recs.setdefault((day, rec), []).append((who, start, start + sum(g)))
    good = {}
    for k, c in recs.items():
        lo = min(x[1] for x in c) - 1.0
        hi = max(x[2] for x in c) + 1.0
        if len({x[0] for x in c}) >= 2 and hi - lo >= 30.0:
            good[k] = (c, lo, hi - lo)
    durs = sorted(x[2] - x[1] for c, _, _ in good.values() for x in c)
    n = len(durs)
    m = durs[n // 2] if n % 2 else (durs[n // 2 - 1] + durs[n // 2]) / 2
    tot = {}
    for (day, rec), (c, t0, span) in good.items():
        acc = tot.setdefault(day, [0, 0.0, 0, 0.0, 0, 0.0])
        for whob in sorted({x[0] for x in c}):
            bst = [x[1] for x in c if x[0] == whob]
            offs = [5.0 + k * (span - 10.0) / 200 for k in range(200)]
            rot = [[t0 + (t - t0 + d) % span for t in bst] for d in offs]
            for who, s, e in c:
                if who == whob:
                    continue
                a1, b1 = e + 0.25, e + 2.0
                a2, b2 = max(s + m + 0.25, e + 0.25), s + m + 2.0
                acc[0] += sum(1 for t in bst if a1 < t <= b1)
                acc[1] += sum(1 for rr in rot for t in rr if a1 < t <= b1) / 200
                if b2 > a2:
                    acc[2] += sum(1 for t in bst if a2 < t <= b2)
                    acc[3] += sum(1 for rr in rot for t in rr if a2 < t <= b2) / 200
                    a3, b3 = max(a1, a2), min(b1, b2)
                    if b3 > a3:  # shared part of the two windows, removed in v2
                        acc[4] += sum(1 for t in bst if a3 < t <= b3)
                        acc[5] += sum(1 for rr in rot for t in rr if a3 < t <= b3) / 200
    print(f"check {sample}: {len(good)} RECs, m = {m:.4f}")
    S = [0, 0.0, 0, 0.0, 0, 0.0]
    for day in sorted(tot):
        v = tot[day]
        S = [a + b for a, b in zip(S, v)]
        print(f"date {day}: end {v[0]}/{v[1]:.2f}, start {v[2]}/{v[3]:.2f}")
    print(f"total: end {S[0]}/{S[1]:.2f} = {S[0] / S[1]:.3f}, start {S[2]}/{S[3]:.2f} = {S[2] / S[3]:.3f}, "
          f"D {S[2] / S[3] - S[0] / S[1]:+.3f}")
    oe, ee, os_, es = S[0] - S[4], S[1] - S[5], S[2] - S[4], S[3] - S[5]
    print(f"v2 differing parts: end {oe}/{ee:.2f} = {oe / ee:.3f}, start {os_}/{es:.2f} = {os_ / es:.3f}, "
          f"D {os_ / es - oe / ee:+.3f}")


if __name__ == "__main__":
    main()
