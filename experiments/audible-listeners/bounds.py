"""Range sensitivity and the opportunity ceiling for the allowed two-track dates."""
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import product
from math import log10
from pathlib import Path


def settings():
    print("km min_level max_level min_margin max_margin viable/36 low median high conclusion")
    for km in (.5,1.,2.,4.,8.):
        levels,margins = [],[]
        for sl,nl,loss,aspect in product((153,161,167),(87,82,73),(0,1),(0,6)):
            r = km*1000
            received = sl-20*log10(r)-km*loss-aspect
            excess = received-nl-4
            if loss==0:
                cutoff = 10**((sl-nl-4-aspect)/20)
                assert (r<=cutoff)==(excess>=0)
            levels.append(received)
            margins.append(excess)
        counts = [sum(v>=0 for v in margins[j:j+12]) for j in (0,12,24)]
        status = "all" if min(margins)>=0 else ("none" if max(margins)<0 else "mixed")
        print(km, *(f"{x:.3f}" for x in (min(levels),max(levels),min(margins),max(margins))),
              sum(counts),*counts,status)


def public_flags():
    path = Path("experiments/two-track-minutes/audit/windows.csv")
    data = path.read_text(encoding="utf-8").strip()
    if sha256(data.encode()).hexdigest()!="7f82bb2a76a9a65d4149f77336d9cbbc710579f9b71e5a42c1069cfdb81e9e6d":
        raise ValueError(path)
    days = ("20191111","20191112")
    header,*rows = data.splitlines()
    lines = [r for r in rows if r.partition(",")[0] in days]
    assert len(lines)==24
    by_day = {d:[] for d in days}
    for r in csv.DictReader([header]+lines):
        t = datetime.fromisoformat(r["start_utc"])
        a,b = r["A"][:8],r["B"][:8]
        assert t.strftime("%Y%m%d")==r["day"]
        assert all(d in days for d in (a,b,(t+timedelta(seconds=59)).strftime("%Y%m%d")))
        loose = r["full"]=="True"
        strict = r["triple10"]=="True" and all(r[k]!="True" for k in ("multi","multiEarly"))
        assert not strict or loose
        by_day[r["day"]].append((r["A"],r["B"],loose,strict))
    print("day pairs minutes loose strict upper_directed_loose upper_directed_strict")
    for day,entries in by_day.items():
        n = sum(a for _,_,a,b in entries)
        m = sum(b for _,_,a,b in entries)
        print(day,len({(a,b) for a,b,_,_ in entries}),len(entries),n,m,2*n,2*m)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("use assertions")
    settings()
    public_flags()
