"""Reconstruct ordered-tag alternatives with integer losses and rational averaging."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
NAMES = ("centred","mean_gap","raw","reversed")


def table(path,pin):
    data = path.read_bytes()
    if sha256(data).hexdigest()!=pin:
        raise ValueError("Unexpected input hash")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def ticks(row,n):
    out = []
    for j in range(1,n+1):
        try:
            v = Decimal(row["IPI"+str(j)])
        except InvalidOperation:
            return None
        if not v.is_finite() or v<=Decimal("2.72") or v==65535:
            return None
        out.append(int((120*v).to_integral_value(rounding=ROUND_HALF_UP)))
    return tuple(out)


def inventory(raw):
    rows = dict(enumerate(table(raw,S19A),2))
    pools = defaultdict(list)
    counts = defaultdict(Counter)
    for r in table(HERE.parents[1]/"tools/coda-pairs.csv",LINKS):
        if r["table"]!="S19A":
            continue
        i,j = int(r["line"]),int(r["other_line"])
        a,b = rows[i],rows[j]
        p,q = a["Tag"],b["Tag"]
        assert (p,q)==(r["tag"],r["other_tag"]) and p!=q and p[:-1]==q[:-1]
        tally = counts[p[:-1]]
        tally["links"] += 1
        n = int(a["nClicks"])
        if int(r["part"]):
            tally["part"] += 1
        elif r["click_twice"].strip():
            tally["twice"] += 1
        elif len({n,int(b["nClicks"]),int(r["clicks"]),int(r["other_clicks"]),int(r["together"])})!=1:
            tally["unequal"] += 1
        elif n<4:
            tally["short"] += 1
        else:
            x,y = ticks(a,n),ticks(b,n)
            if x is None or y is None:
                tally["invalid"] += 1
                continue
            tally["eligible"] += 1
            pools[p,q].append(({i,j},x,y))
            pools[q,p].append(({i,j},y,x))
    assert sum(c["links"] for c in counts.values())==461
    return pools,counts


def losses(x,y):
    # Factors n or n^2 are constant within each comparison.
    n,d = len(x),sum(x)-sum(y)
    def centred(candidate):
        return sum(abs(n*(a-b)-d) for a,b in zip(x,candidate))
    return centred(y),abs(d),sum(abs(a-b) for a,b in zip(x,y)),centred(reversed(y))


def average(rows):
    return tuple(mean(values) for values in zip(*rows))


def replay(raw):
    pools,counts = inventory(raw)
    dates = defaultdict(list)
    for (p,q),pool in pools.items():
        day = p[:-1]
        tally = counts[day]
        queries = []
        for ids,x,y in pool:
            rivals = [v for other,_,v in pool if ids.isdisjoint(other) and len(v)==len(y)
                      and abs(sum(y)-sum(v))<=12*len(y)]
            if not rivals:
                tally["abstain"] += 1
                continue
            tally["issued"] += 1
            tally["comparisons"] += len(rivals)
            truth = losses(x,y)
            queries.append(average([tuple(Fraction((a<b)+(a<=b),2)
                                          for a,b in zip(truth,losses(x,v))) for v in rivals]))
        if queries:
            tally["directions"] += 1
            dates[day].append(average(queries))
    scores = {day:average(values) for day,values in dates.items()}
    for label,days in ([(d,[d]) for d in sorted(counts)]+[("all",sorted(counts))]+
                       [("omit-"+d,sorted(set(counts)-{d})) for d in sorted(counts)]):
        total = sum((counts[d] for d in days),Counter())
        result = dict(panel=label,dates=sum(d in scores for d in days))
        for field in "links part twice unequal short invalid eligible directions abstain issued comparisons".split():
            result[field] = total[field]
        values = average([scores[d] for d in days if d in scores])
        if values:
            for name,v in zip((*NAMES,"gain"),(*values,values[0]-values[-1])):
                result[name] = f"{float(v):.9f}"
        yield result


if __name__=="__main__":
    rows = list(replay(Path(sys.argv[1])))
    with (HERE/"ind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,next(r for r in rows if r["panel"]=="all").keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
