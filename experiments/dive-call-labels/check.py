"""Checks calls.csv. Python only.   python3 -I check.py [--s19a table.csv] [--s04 folder of the S04 worksheets]
Tag labels are recomputed from retag_context.csv of this repository.
--s19a: clicks and fast starts of the tag rows too. --s04: the wearer (Focal = 1), the order, the clicks and the label of every echo row, from the worksheets and second.csv of T-2054."""
import argparse, collections, csv, hashlib, os, sys
H = os.path.dirname(os.path.abspath(__file__)); A = argparse.ArgumentParser(); A.add_argument("--s19a"); A.add_argument("--s04"); A = A.parse_args()
rows = lambda p: list(csv.DictReader(open(os.path.join(H, p), encoding="utf-8")))
C = rows("calls.csv"); D = {r["row"]: r for r in rows("../galapagos-ocean/extensions/dominica/retag_context.csv")}
print("calls", len(C)); n = collections.Counter((r["source"], r["how"] or "no label", r["label"] or "not known") for r in C)
for k in sorted(n): print(f"  {k[0]:7s}{k[1]:12s}{k[2]:12s}{n[k]}")
print("measured by a tag as diving", sum(r["how"] == "tag" and r["label"] == "diving" for r in C))
T = [r for r in C if r["how"] == "tag"]; assert len({r["row"] for r in T}) == len(T)
bad = [r["row"] for r in T if (float(D[r["row"]]["vertical_ms"]) > .2) != (r["label"] == "diving") or D[r["row"]]["tag"] != r["file"] or D[r["row"]]["dual_credit"] != "0"]
print("tag labels that differ from sinking faster than .2 m/s in retag_context.csv:", len(bad), "of", len(T))
R = [r for r in C if r["how"] == "rule"]; print("rule labels that break the rule:", sum(float(r["chance"]) < .9 or r["fast_start"] != "1" for r in R), "of", len(R))
f = [r for r in T if r["fast_start"] == "1"]; print("tag calls with a fast start:", len(f), "of them diving", sum(r["label"] == "diving" for r in f), "| diving tag calls without one:", sum(r["label"] == "diving" and r["fast_start"] == "0" for r in T))
O = [(r["file"], r["order"]) for r in C if r["order"]]; print("order numbers used twice in a recording:", len(O)-len(set(O)), "of", len(O))
print("rows of S04 and S62R marked by the source that hold a time:", sum(bool(r["found_s"]) for r in C if r["source"] in ("S04", "S62R") and r["marked_by"] == "source"))
if A.s19a:
    b = open(A.s19a, "rb").read(); assert hashlib.sha256(b).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "another version of the S19A table"
    X = list(csv.DictReader(b.decode("utf-8-sig").splitlines())); w = 0
    for r in T:
        x = X[int(r["row"])-2]; k = int(float(x["nClicks"])); fast = 4 < k <= 12 and sum(float(x[f"ICI{i}"]) for i in range(1, 5)) < .5
        w += k != int(r["clicks"]) or fast != (r["fast_start"] == "1") or x["Tag"] != r["file"]
    print("rows that differ from the S19A table:", w)
if A.s04:
    sys.path.insert(0, os.path.join(H, "..")); from s04_biff import read_first_sheet
    sec = collections.defaultdict(list); want = {}; files = {r["file"] for r in C if r["source"] == "S04"}
    for r in rows("../fast-call-deeper/second.csv"): sec[r["clip"]].append(r)
    for c in sorted(files & set(sec)):
        X = read_first_sheet(os.path.join(A.s04, c+".xls")); L = []
        for i in range(1, max(a for a, _ in X)+1):
            t = sorted(v for (a, b), v in X.items() if a == i and b >= 4 and isinstance(v, float) and v > 0)
            if t: L.append((t, X.get((i, 1))))
        L.sort(key=lambda q: q[0][0]); F = sorted((t[0], j+1, t) for j, (t, w) in enumerate(L) if w == 1 and len(t) >= 5)[:len(sec[c])]
        assert ["fast" if t[4]-t[0] < .5 else "slower" for _, _, t in F] == [r["start"] for r in sec[c]], c
        for (_, j, t), r in zip(F, sec[c]):
            v = float(r["rate_m_per_s"]) if r["state"] in ("deeper", "not deeper") else None
            if v is not None and not .2 < v < .5: want[c, str(j)] = ("diving" if v >= .5 else "not diving", str(len(t)))
    have = {(r["file"], r["order"]): (r["label"], r["clicks"]) for r in C if r["how"] == "echo depth"}
    print("echo rows that differ from the wearer's calls in the worksheets:", len(set(want.items()) ^ set(have.items())), "of", len(have))
