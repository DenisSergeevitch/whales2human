"""Non-overlap phase diagnostics for frozen held-mixture clean flags."""
import csv
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean
import sys

PAIRS = range(1,7)
PHASES = range(6)


def add(*rows):
    return tuple(map(sum,zip(*rows)))


def read(path):
    counts = {(i,s,p):(0,0,0,0) for i in PAIRS for s in "AB" for p in PHASES}
    seen = set()
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            i,s,j = int(r["pair"]),r["side"],int(r["start"])
            assert j >= 0 and (i,s,j) not in seen
            seen.add((i,s,j))
            flags = [int(r[k]) for k in ("base","recent","level")]
            assert set(flags) <= {0,1}
            key = i,s,j%6
            counts[key] = add(counts[key],(1,*flags))
    parent = Path(__file__).resolve().parents[1]/"weaker-arrivals"/"held-results.csv"
    with parent.open(newline="") as stream:
        for r in csv.DictReader(stream):
            i = int(r["id"])
            total = add(*(counts[i,s,p] for s,p in product("AB",PHASES)))
            # Found can include interrupted histories. Compare clean totals.
            base = int(r["clean"])
            clean = [base+int(r[k+"_restored"])-int(r[k+"_spoiled"])
                     for k in ("recent_past","loud_past")]
            assert total == (int(r["histories"]),base,*clean)
    assert len(seen)==749
    return counts


def fmt(x):
    return f"{100*float(x):+.5f}"


def main(path):
    c = read(path)
    print("empty clip phases",sum(v[0]==0 for v in c.values()))
    print("phase pair windows standard recent level recent-standard recent-level")
    for p in PHASES:
        cells = [add(c[i,"A",p],c[i,"B",p]) for i in PAIRS]
        for i,(n,b,r,l) in enumerate(cells+[add(*cells)],1):
            print(p,i if i<=6 else "pool",n,b,r,l,r-b,r-l)
        eligible = [row for row in cells if row[0]]
        print("equal mixture pp",len(eligible),
              *(fmt(mean(Fraction(row[2]-row[j],row[0]) for row in eligible))
                if eligible else "NA" for j in (1,3)))
    for j,name in [(1,"standard"),(3,"level")]:
        print("against",name,"pair min_net max_net defined_combinations min_pp max_pp")
        bounds = []
        for i in PAIRS:
            cells = [add(c[i,"A",a],c[i,"B",b]) for a,b in product(PHASES,repeat=2)]
            net = [x[2]-x[j] for x in cells]
            rates = [Fraction(d,x[0]) for x,d in zip(cells,net) if x[0]]
            assert rates
            lo,hi = [sum(op(c[i,s,p][2]-c[i,s,p][j] for p in PHASES)
                         for s in "AB") for op in (min,max)]
            assert (lo,hi)==(min(net),max(net))
            print(name,i,lo,hi,len(rates),fmt(min(rates)),fmt(max(rates)))
            bounds.append((lo,hi,min(rates),max(rates)))
        low,high,lower,upper = zip(*bounds)
        print(name,"pooled net",sum(low),sum(high),"equal mixture pp",fmt(mean(lower)),fmt(mean(upper)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
