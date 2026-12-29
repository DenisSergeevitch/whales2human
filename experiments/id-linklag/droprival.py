"""One query mark removed, on a frozen timing-rival cohort."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations
from pathlib import Path
import csv
import runpy
import sys

N = runpy.run_path(str(Path(__file__).with_name("near.py")))


def matches(q, offers, side, params):
    t0, offset, rate = params

    def aligned(y):
        a,b = (y,q[0]) if side else (q[0],y)
        return abs(a-b-offset-rate*(a-t0)/1000000) <= D(".100")

    observed, matched = set(),set()
    for k, stamps in offers.items():
        base = aligned(stamps[0])
        for alt in combinations(stamps,4):
            same = aligned(alt[0])
            if not (base or same):
                continue
            lags = [x-y for x,y in zip(q,alt)]
            if max(lags)-min(lags) <= D(".001"):
                if base:
                    observed.add(k)
                if same:
                    matched.add(k)
    return observed, matched


def main(path):
    rows, refs = N["catalog"](path)
    marks = {i:tuple(accumulate(r.gaps,initial=N["elapsed"](r))) for i,r in rows.items()}
    counts = defaultdict(Counter)
    for day, (tag, line) in enumerate(N["clock"].items(),1):
        params = tuple(map(D,line))
        for side in (0,1):
            offers = {i:x for i,x in marks.items() if rows[i].tag==tag+"ba"[side]}
            for pair in sorted(refs):
                q,partner = pair[side],pair[1-side]
                if rows[q].tag[:-1]!=tag:
                    continue
                old = {i for i in offers if N["timing"](*((rows[i],rows[q]) if side else (rows[q],rows[i])))}
                assert partner in old
                if len(old)<2:
                    continue
                each = defaultdict(list)
                for pos in range(5):
                    reduced = marks[q][:pos]+marks[q][pos+1:]
                    for rule,hits in zip(("observed","matched"),matches(reduced,offers,side,params)):
                        rivals = hits-{partner}
                        each[rule].append(dict(n=1, correct=hits=={partner},
                            wrong=len(hits)==1 and partner not in hits, abstain=len(hits)!=1,
                            substitute=len(rivals)==1, rival=bool(rivals), new_rival=bool(hits-old)))
                for rule,trials in each.items():
                    across = {key:(all if key=="correct" else any)(r[key] for r in trials)
                              for key in trials[0]}
                    for label in (str(day),"pool"):
                        for pos,r in zip(["1","2","3","4","5","across"],trials+[across]):
                            counts[label,"AB"[side],rule,pos].update(r)
    for side in "AB":
        assert counts["pool",side,"matched","across"]["n"] == 33
    out = csv.writer(sys.stdout,lineterminator="\n")
    fields = "n correct wrong abstain substitute rival new_rival".split()
    out.writerow(["date_ordinal","side","gate","loss",*fields])
    for key,c in sorted(counts.items()):
        out.writerow([*key,*(c[k] for k in fields)])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
