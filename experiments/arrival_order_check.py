"""T-902 independent check (standard library only; does not import arrival_order.py).
Recounts O_H, O_M, the core and exclusions with plain loops and recomputes the
null means with Python's own random stream. Counts must match exactly and
null means within 2%.

    python3 -I experiments/arrival_order_check.py "$D/S19A/retag.csv"
"""
import csv
import hashlib
import random
import sys

EXPECT = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
       "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}


def count(pairs_w, pairs_o):
    h = m = c = 0
    for w in pairs_w:
        for o in pairs_o:
            d = o - w
            if -0.5 <= d < -0.05:
                h += 1
            elif 0.05 < d <= 0.5:
                m += 1
            if abs(d) < 0.05:
                c += 1
    return h, m, c


def main():
    blob = open(sys.argv[1], "rb").read()
    assert hashlib.sha256(blob).hexdigest() == EXPECT
    g = {}
    for r in csv.DictReader(blob.decode().splitlines()):
        if r["Tag"] not in DEV or r["Focal"] not in ("0.0", "1.0"):
            continue
        n = int(float(r["nClicks"]))
        gaps = [float(r["ICI%d" % i]) for i in range(1, min(n, 41))]
        t = float(r["TsTo"])
        full = n - 1 <= 40 and all(x > 0 for x in gaps)
        end = t + (sum(gaps) if full else float(r["Duration"]))
        e = g.setdefault((r["Tag"], r["REC"]), {"w": [], "o": [], "lo": t, "hi": end})
        e["lo"] = min(e["lo"], t)
        e["hi"] = max(e["hi"], end)
        e["w" if r["Focal"] == "1.0" else "o"].append((t, n, gaps))
    recs, excl = [], 0
    for e in g.values():
        if not e["w"]:
            continue
        o_keep = []
        for o in e["o"]:
            twin = False
            for w in e["w"]:
                if o[1] == w[1] and abs(o[0] - w[0]) <= 2.0 and len(o[2]) == len(w[2]) and \
                        all(abs(a - b) <= 0.010 for a, b in zip(o[2], w[2])):
                    twin = True
            if twin:
                excl += 1
            else:
                o_keep.append(o[0])
        recs.append(([w[0] for w in e["w"]], o_keep, e["lo"], e["hi"] - e["lo"]))
    H = M = C = 0
    for w, o, _, _ in recs:
        h, m, c = count(w, o)
        H, M, C = H + h, M + m, C + c
    print(f"exclusions {excl}; observed H {H}, M {M}, core {C}")
    rnd = random.Random(20261221)
    reps = 300
    sh = sm = 0
    for _ in range(reps):
        for w, o, lo, span in recs:
            if not o or span <= 0:
                h, m, _ = count(w, o)
            else:
                off = rnd.uniform(2.0, 10.0) * rnd.choice((-1, 1))
                h, m, _ = count(w, [(x - lo + off) % span + lo for x in o])
            sh += h
            sm += m
    print(f"null means ({reps} reps, own stream): H {sh / reps:.1f}, M {sm / reps:.1f}")


if __name__ == "__main__":
    main()
