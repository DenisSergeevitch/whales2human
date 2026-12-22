"""Audit whether W01 anticipates the annotated end by one or two clicks.

Requires Python >=3.11. No packages, network, random seeds or redistributed
annotations. This module imports the reviewed pinned W01 data loader by path so
the documented isolated (-I) entry point works from any directory.
"""
import argparse
import importlib.util
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb
from pathlib import Path
from statistics import mean

ENTRY = Path(__file__).with_name("closing.py")
LABELS = ("advance", "terminal", "early", "never")
POLICIES = ("W01", "count", "place")


def score_class(n, k):
    if k is None:
        return "never"
    left = n - k
    if left < 0:
        raise ValueError("alarm after end")
    return "terminal" if left == 0 else "advance" if left <= 2 else "early"


@dataclass(frozen=True)
class Mark:
    n: int                         # observed total length, used ONLY for scoring/at-risk reach
    first: int | None              # click number, 1-based
    slow_after_nine: int


def load_calls(source, path):
    spec = importlib.util.spec_from_file_location("w01_datain", ENTRY)
    w01 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w01)
    out = defaultdict(list)
    for day, gaps, _ in w01.calls(source, path):
        # Gap i (zero-based) ends on click i+2. The eighth gap ends on click 9.
        hits = [k for k, g in enumerate(gaps[7:], 9) if g >= 0.100]
        out[day].append(Mark(len(gaps)+1, next(iter(hits), None), sum(k>9 for k in hits)))
    if not out:
        raise ValueError("no eligible codas")
    return dict(out)


def learn(train):
    """Other dates only. At risk up to last heard click or first alarm."""
    risk, alarms = Counter(), Counter()
    for marks in train:
        for x in marks:
            risk.update(range(9, (x.first if x.first is not None else x.n)+1))
            if x.first is not None:
                alarms[x.first] += 1
    return {k: F(alarms[k], v) for k, v in risk.items()}


def count_dist(n, hazards):
    """Probability of first alarm at each heard click; unsupported = h0.

    unsupported stores probability of reaching a first unsupported click (once
    per coda), not a sum of the same mass once per problematic position.
    """
    dist, free, unsupported, positions = Counter(), F(1), None, []
    for k in range(9, n+1):
        if k not in hazards and free:
            positions.append(k)
            if unsupported is None:
                unsupported = free
        hazard = hazards.get(k, 0)
        dist[score_class(n, k)] += free * hazard
        free *= (1-hazard)
    dist["never"] = free
    return dist, (unsupported or F(0)), set(positions)


def placement_dist(x):
    """Uniform placement among post-click-nine gap slots; not a live forecast."""
    if x.first is None or x.first == 9:
        return Counter({score_class(x.n, x.first): F(1)})
    m, s = x.n-9, x.slow_after_nine
    if not 1 <= s <= m:
        raise ValueError("invalid post-nine slowdown count")
    total = comb(m,s)
    dist = Counter()
    for j in range(1, m-s+2):
        # First of s marked slots occurs at j, leaving m-j eligible slots.
        dist[score_class(x.n, 9+j)] += F(comb(m-j, s-1), total)
    return dist


def by_date(groups):
    days = {}
    for d, group in sorted(groups.items()):
        h = learn(v for key,v in groups.items() if key != d)
        mass = {pol: Counter() for pol in POLICIES}
        uncertain = Counter()
        unseen, pos = F(0), set()
        for x in group:
            a = score_class(x.n, x.first)
            mass["W01"][a] += 1
            q,p,k = count_dist(x.n, h)
            alt = placement_dist(x)
            mass["count"].update(q)
            mass["place"].update(alt)
            uncertain["count"] += 0 < q["advance"] < 1
            uncertain["place"] += 0 < alt["advance"] < 1
            unseen += p
            pos.update(k)
        assert all(sum(vec.values()) == len(group) for vec in mass.values())
        assert mass['W01']['never'] == mass['place']['never']
        days[d] = (len(group),mass,uncertain,unseen,sorted(pos))
    return days


def rows_and_summary(groups):
    scores = by_date(groups)
    rates = {p: [F(m[p]["advance"],n) for n,m,_,_,_ in scores.values()] for p in POLICIES}
    def rate(m,n,p,label):
        return float(F(m[p][label],n))
    def totals(p, label):
        return sum(m[p][label] for n,m,u,v,k in scores.values())
    def numbers(v):
        return [float(p) for p in v]
    def rng(values):
        return numbers([min(values),max(values)]) if values else None
    compared = {}
    for z in ("count","place"):
        diffs = [a-b for a,b in zip(rates["W01"],rates[z])]
        nontrivial = sum(u[z] > 0 for n,m,u,v,k in scores.values())
        deletes = ([mean(diffs[:i]+diffs[i+1:]) for i in range(len(diffs))]
                   if len(diffs) > 1 else [])
        compared[z] = dict(mean_delta=float(mean(diffs)),
                           eval_day_deletion_range=rng(deletes),
                           positive_tie_negative=[sum(t>0 for t in diffs),sum(t==0 for t in diffs),sum(t<0 for t in diffs)],
                           informative_days=nontrivial,
                           informative_calls=sum(u[z] for n,m,u,v,k in scores.values()),
                           passes=bool(nontrivial>=3 and mean(diffs)>0 and deletes and min(deletes)>0))
    n_total=sum(s[0] for s in scores.values())
    data={"eligible":n_total,"dates":len(scores),"policies":{},"comparisons":compared,
          "passes_both":all(c["passes"] for c in compared.values()),
          "unsupported_coda_equivalents":float(sum(s[3] for s in scores.values()))}
    for p in POLICIES:
        alarms=n_total-totals(p,"never")
        data["policies"][p]=dict(outcome_mass={k:float(totals(p,k)) for k in LABELS},
                                  equal_date_advance=float(mean(rates[p])),
                                  micro_advance=float(totals(p,"advance")/F(n_total)),
                                  micro_alert_rate=float(alarms/F(n_total)),
                                  advance_given_alarm=float(totals(p,"advance")/F(alarms)) if alarms else None)
    data["by_date"] = {d:{"n":n,"outcome_mass":{p:[float(m[p][k]) for k in LABELS] for p in POLICIES},
                        "advance_rate":{p:rate(m,n,p,"advance") for p in POLICIES},
                        "informative":{p:u[p] for p in ("count","place")},
                        "unsupported_positions":positions, "unsupported_mass":float(unseen)}
                       for d,(n,m,u,unseen,positions) in scores.items()}
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",choices=["dominica","pacific","galapagos"])
    parser.add_argument("csv",type=Path)
    parser.add_argument("--pacific-count-training",type=Path,metavar="S02_CSV",
                        help="additional S02-trained count policy on S03 only")
    args=parser.parse_args()
    groups=load_calls(args.source,args.csv)
    out=rows_and_summary(groups)
    if args.pacific_count_training:
        if args.source!="galapagos": parser.error("transfer comparison is defined only for S03")
        tr=learn(load_calls("pacific",args.pacific_count_training).values())
        per_day={}
        for d,cs in sorted(groups.items()):
            v=[count_dist(c.n,tr)[0] for c in cs]
            per_day[d]=dict(eligible=len(cs),advance=float(sum(p["advance"] for p in v)),
                            alarms=float(sum(1-p["never"] for p in v)))
        out["S02_count_transfer"]={"by_date":per_day,"equal_date_advance":
            mean(v["advance"]/v["eligible"] for v in per_day.values())}
    print(json.dumps(out,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
