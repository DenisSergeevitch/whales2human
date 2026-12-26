"""Direction of the wearer at its five-click calls, by shape. Standard library only.
python3 depth.py S19A.csv ../galapagos-ocean/extensions/dominica/retag_context.csv
Depth and vertical speed come from that table of this repository, made from S06. Calls credited to two tags are dropped, and so are calls without a good depth.
Going down: sinking faster than the limit. Slow five: the first four gaps add up to .5 s or more."""
import sys, csv
from count import exact, gaps, num
X = {r["row"]: r for r in csv.DictReader(open(sys.argv[2]))}; O = []
for i, r in enumerate(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", errors="replace")), 2):
    x = X.get(str(i)); g = gaps(r)
    if not x or not g or num(r["nClicks"]) != 5 or num(r["Focal"]) != 1 or num(x["dual_credit"]) or x["motion"] != "ok" or x["vertical_ms"] == "": continue
    even = exact(g, 9); O.append(("exact" if exact(g) else "other quick even five" if even else "slow five" if sum(g) >= .5 else "other fast five", float(x["vertical_ms"]), x.get("tag") or r.get("Tag")))
for limit in (.2, .5):
    print("going down = faster than", limit, "m/s")
    for k in ("exact", "other quick even five", "other fast five", "slow five"):
        v = [o for o in O if o[0] == k]; print(f"  {k:22s} {sum(o[1] > limit for o in v):4d} of {len(v):4d}   tags {len({o[2] for o in v})}")
