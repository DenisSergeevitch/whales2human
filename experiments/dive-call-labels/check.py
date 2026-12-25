"""Checks calls.csv. Python only.   python3 -I check.py [S19A table.csv]
Tag labels are recomputed from retag_context.csv of this repository. With the S19A table the clicks and fast starts of its rows are recomputed too."""
import collections, csv, hashlib, os, sys
H = os.path.dirname(os.path.abspath(__file__)); C = list(csv.DictReader(open(os.path.join(H, "calls.csv"), encoding="utf-8")))
D = {r["row"]: r for r in csv.DictReader(open(os.path.join(H, "../galapagos-ocean/extensions/dominica/retag_context.csv"), encoding="utf-8"))}
print("calls", len(C)); n = collections.Counter((r["source"], r["how"] or "no label", r["label"] or "not known") for r in C)
for k in sorted(n): print(f"  {k[0]:7s}{k[1]:12s}{k[2]:12s}{n[k]}")
print("labelled diving", sum(r["label"].startswith("diving") for r in C))
T = [r for r in C if r["how"] == "tag"]; assert len({r["row"] for r in T}) == len(T)
bad = [r["row"] for r in T if (float(D[r["row"]]["vertical_ms"]) > .2) != (r["label"] == "diving") or D[r["row"]]["tag"] != r["file"] or D[r["row"]]["dual_credit"] != "0"]
print("tag labels that differ from sinking faster than .2 m/s in retag_context.csv:", len(bad), "of", len(T))
R = [r for r in C if r["how"] == "rule"]; print("rule labels that break the rule:", sum(float(r["chance"]) < .9 or r["fast_start"] != "1" for r in R), "of", len(R))
f = [r for r in T if r["fast_start"] == "1"]; print("tag calls with a fast start:", len(f), "of them diving", sum(r["label"] == "diving" for r in f), "| diving tag calls without one:", sum(r["label"] == "diving" and r["fast_start"] == "0" for r in T))
if len(sys.argv) > 1:
    b = open(sys.argv[1], "rb").read(); assert hashlib.sha256(b).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "another version of the S19A table"
    X = list(csv.DictReader(b.decode("utf-8-sig").splitlines())); w = 0
    for r in T:
        x = X[int(r["row"])-2]; k = int(float(x["nClicks"])); fast = 4 < k <= 12 and sum(float(x[f"ICI{i}"]) for i in range(1, 5)) < .5
        w += k != int(r["clicks"]) or fast != (r["fast_start"] == "1") or x["Tag"] != r["file"]
    print("rows that differ from the S19A table:", w)
