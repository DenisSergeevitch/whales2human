"""Compare the absolute neighbor difference to its conditional exchange mean."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster


def removals(path):
    links = Path("tools/coda-pairs.csv")
    assert sha256(links.read_bytes()).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    with Path(path).open(encoding="utf-8-sig") as f:
        focal = {i for i, r in enumerate(csv.DictReader(f), 2) if r["Focal"].strip() in {"1", "1.0"}}
    all_links, double = set(), set()
    with links.open() as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                pair = {int(r["line"]), int(r["other_line"])}
                all_links.update(pair)
                if pair <= focal:
                    double.update(pair)
    return all_links, double


def eligible(panel, exclude):
    for (date, tag), (rows, edges) in sorted(panel.items()):
        pools = defaultdict(list)
        for row in rows:
            if row.line not in exclude:
                pools[int(row.time // 60), row.n].append(row)
        for i, j in edges:
            a, b = rows[i], rows[j]
            if a.line in exclude or b.line in exclude or a.time // 60 != b.time // 60:
                continue
            minute = int(a.time // 60)
            x, y = pools[minute, a.n], pools[minute, b.n]
            choices = len(x)*(len(x)-1)//2 if x is y else len(x)*len(y)
            if choices >= 2:
                yield date, tag, minute, a, b, x, y


def means(data):
    return [mean(col) for col in zip(*data)]


def report(label, panel, exclude, primary=False):
    edges = list(eligible(panel, exclude))
    dates = {e[0] for e in edges}
    bins = {e[:3] for e in edges}
    donors = {r.line for e in edges for pool in e[-2:] if len(pool)>1 for r in pool}
    endpoints = {r.line for e in edges for r in e[3:5]}
    print(label, "edges dates tags bins donors endpoints", len(edges), len(dates),
          len({e[:2] for e in edges}), len(bins), len(donors), len(endpoints))
    if primary and (len(edges)<100 or len(dates)<5):
        raise SystemExit("insufficient support")
    if not edges:
        return
    by_tag, totals, unrestricted = defaultdict(list), defaultdict(int), {}
    variable = 0
    for date, tag, _, a, b, x, y in edges:
        key = date, tag
        if key not in unrestricted:
            vals = sorted(r.ipi for r in panel[key][0] if r.line not in exclude)
            n = len(vals)
            # Each ordered rank contributes once per smaller value and loses once per larger.
            unrestricted[key] = sum((2*i-n+1)*v for i,v in enumerate(vals))/(n*(n-1)/2)
        gaps = [abs(u.ipi-v.ipi) for u in x for v in y if u.line != v.line]
        variable += max(gaps) > min(gaps)
        by_tag[key].append((abs(a.ipi-b.ipi), mean(gaps), unrestricted[key]))
        totals[date] += 1
    print("variable differences", variable)
    days = defaultdict(list)
    for (date, tag), values in by_tag.items():
        days[date].append(means(values))
    daily = {date: means(v) for date, v in days.items()}
    observed, local, whole = means(daily.values())
    reduction = 1-observed/local if local else float("nan")
    print("observed local whole relative", "%.9f %.9f %.9f %.6f" % (observed,local,whole,reduction))
    if len(days) < 2:
        return
    omitted = {}
    if primary:
        print("date edges tags observed local whole omission_local_minus_observed_ms")
    for d, vals in daily.items():
        o, l, _ = means(v for date,v in daily.items() if date != d)
        omitted[d] = l-o
        if primary:
            print(d, totals[d], len(days[d]), "%.9f %.9f %.9f %.9f" % (*vals,l-o))
    print("omission range %.9f %.9f" % (min(omitted.values()),max(omitted.values())))
    if primary:
        print("pass", reduction >= .05 and min(omitted.values())>0)


if __name__ == "__main__":
    panel = roster.build(*sys.argv[1:])
    assert (sum(len(e) for r,e in panel.values()), len(panel), len({d for d,t in panel})) == (1180,19,13)
    report("primary", panel, set(), True)
    report("omit three tags", {k:v for k,v in panel.items()
                               if k[1] not in {"sw103a","sw106a","sw119a"}}, set())
    linked, both = removals(sys.argv[1])
    report("omit all linked", panel, linked)
    report("omit doubly focal", panel, both)
