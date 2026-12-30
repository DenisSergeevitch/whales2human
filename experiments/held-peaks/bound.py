"""Post hoc sensitivity to file selection before measuring the last four FLACs."""
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from sys import argv


def lower_bound(table):
    raw = table.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest() == "7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d"
    rows = sorted(csv.DictReader(raw.decode().splitlines()),
                  key=lambda r: (int(r["pair"]), r["reference"] != "E"))
    # Recovered / total among passes and then failures from results.txt.
    primary = {"20191101": (614,678,2,16), "20191102": (216,241,0,1),
               "20191105": (231,267,0,3), "20191111": (53,66,0,2)}
    omitted = [r for r in rows if int(r["pair"]) in (37,38,39,40,66,67)]
    assert {r["day"] for r in omitted} == {"20191102","20191111"}
    total = F(0)
    for day, (a,n,b,m) in primary.items():
        reach, fixed = {}, set()
        for row in omitted:
            if row["day"] != day:
                continue
            for u,v in zip("abcd","cdab"):
                file = row["file384" if u in "ab" else "file705"]
                x,y = [[int(row[f"table_{k}_{j}"]) for j in range(3)] for k in (u,v)]
                for j,t in enumerate(x):
                    if row[f"raw_{u}_{j}"]:
                        fixed.add((file,t))
                    l,h = sorted({0,1,2} - {j})
                    p = x[l] + F((x[h]-x[l])*(y[j]-y[l]), y[h]-y[l])
                    reach.setdefault((file,t), abs(round(p)-t)<=64)
        possible = set(reach)-fixed
        cap = sum(reach[key] for key in possible)
        extra = len(reach)
        # Assume every added pass misses and as many failures as possible hit.
        lower = min(F(a,n+extra-f)-F(b+min(f,cap),m+f) for f in range(len(possible)+1))
        print(day, "additional, possible failures, reachable", extra,len(possible),cap)
        total += lower
    print("Full-panel equal-date D lower bound", total/4, float(total/4))


if __name__ == "__main__":
    lower_bound(Path(argv[1])/"echo-pairs.csv")
