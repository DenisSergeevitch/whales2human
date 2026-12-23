"""T-866 post hoc diagnostic (not in the frozen plan). Describes the other-voice
codas that start within 0.5 s of a wearer coda start on the same tag and REC,
the codas the planned sensitivity removed. Standard library only.

    python3 -I experiments/omnibus_near_onsets.py "$D/S19A/retag.csv"
"""
import csv
import hashlib
import sys
from collections import Counter

EXPECT = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
       "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}
REUSED = {"sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw103a", "sw115b", "sw133a", "sw134a"}


def main():
    raw = open(sys.argv[1], "rb").read()
    assert hashlib.sha256(raw).hexdigest() == EXPECT
    recs = {}
    for r in csv.DictReader(raw.decode().splitlines()):
        if r["Focal"] not in ("0.0", "1.0") or r["Tag"] not in DEV | REUSED:
            continue
        n = int(float(r["nClicks"]))
        ici = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]
        recs.setdefault((r["Tag"], r["REC"]), []).append((float(r["TsTo"]), n, ici, r["Focal"] == "1.0"))
    for label, tags in (("development", DEV), ("reused", REUSED)):
        c = Counter()
        offs = []
        for (tag, _), cs in recs.items():
            if tag not in tags:
                continue
            wear = [x for x in cs if x[3]]
            for a in (x for x in cs if not x[3]):
                c["other-voice codas"] += 1
                if not wear:
                    continue
                b = min(wear, key=lambda w: abs(w[0] - a[0]))
                d = a[0] - b[0]
                if abs(d) >= 0.5:
                    continue
                c["start within 0.5 s of a wearer start"] += 1
                c["  other voice first" if d < 0 else "  wearer first or same time"] += 1
                offs.append(d)
                if a[1] == b[1]:
                    c["  same click count"] += 1
                    m = max((abs(p - q) for p, q in zip(a[2], b[2])), default=0.0)
                    if m <= 0.002:
                        c["    every gap within 2 ms (same coda credited twice?)"] += 1
                    elif m <= 0.010:
                        c["    every gap within 10 ms"] += 1
        offs.sort()
        print(f"== {label}")
        for k, v in c.items():
            print(f"{k}: {v}")
        if offs:
            q = lambda p: offs[min(len(offs) - 1, int(p * len(offs)))]
            print(f"offset other minus wearer start, s: 10% {q(.1):+.3f}, median {q(.5):+.3f}, 90% {q(.9):+.3f}")
            print("abs offset < 10 ms:", sum(abs(x) < 0.01 for x in offs),
                  "| 10-100 ms:", sum(0.01 <= abs(x) < 0.1 for x in offs),
                  "| 100-500 ms:", sum(abs(x) >= 0.1 for x in offs))


if __name__ == "__main__":
    main()
