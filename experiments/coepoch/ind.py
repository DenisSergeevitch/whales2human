"""Recount synchronized shared controls with #3130's alternative matching code."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from runpy import run_path

prior = run_path(str(Path(__file__).resolve().parents[1] / "recheck-company-identity/check.py"))
rows = prior["rows"]


def triple(t):
    return bool(t & {s-30 for s in t} & {s-60 for s in t})


def classify(x, y):
    common = x.keys() & y.keys()
    if not common:
        return "missing"
    if not triple(common):
        return "incomplete"
    far = {s for s in common if 15 <= abs(x[s]-y[s]) % 360 <= 345}
    return "supported" if triple(far) else "close"


def group_data(group, station, prefix):
    matches, disputed, n, _, _, hours = prior["recount"](group, station, prefix)
    paths = defaultdict(dict)
    dates = {}
    base = "experiments/aeon/" + prefix
    for r in rows(base + "tracks.csv.gz"):
        if r["station_day"][:-8] == station and r["tilt"] == "0":
            key = r["recording"], int(r["whale"])
            t = Decimal(r["second"])
            assert t not in paths[key]
            paths[key][t] = Decimal(r["bearing"])
            assert dates.setdefault(key, r["station_day"]) == r["station_day"]
    pace = {}
    checked = Counter()
    for r in rows(base + "pace.csv"):
        if r["station_day"][:-8] != station:
            continue
        key = r["recording"], int(r["whale"])
        assert key not in pace and str(key[1]) == r["whale"]
        pace[key] = r
        checked["pace"] += 1
        if key not in paths:
            checked["missing"] += 1
        else:
            assert dates[key] == r["station_day"]
            series = paths[key]
            if not (r["start"] and r["end"]):
                checked["blank_span"] += 1
            elif (min(series), max(series)) != (Decimal(r["start"]), Decimal(r["end"])):
                checked["span_mismatch"] += 1
    links, cases = {}, {}
    controls = defaultdict(set)
    for a, lone in matches:
        rec, w = a
        controls[a].add(lone)
        day = pace[rec,int(w)]["station_day"][-8:]
        links[group,a,lone] = (group,int(hours[a]//168)), day
    incident = set()
    for a,b in combinations(sorted(controls),2):
        if a[0] != b[0]:
            continue
        x,y = [(rec,int(w)) for rec,w in (a,b)]
        u,v = pace[x],pace[y]
        if not 15 <= abs(Decimal(u["bearing"])-Decimal(v["bearing"])) % 360 <= 345:
            continue
        if min(Decimal(r["end"]) for r in (u,v))-max(Decimal(r["start"]) for r in (u,v)) < 60:
            continue
        for lone in controls[a] & controls[b]:
            incident.update(((a,lone),(b,lone)))
            assert links[group,a,lone] == links[group,b,lone]
            cases[group,a,b,lone] = classify(paths[x],paths[y])
    assert incident == disputed and len(cases) == n
    return links, cases, checked


def summarize(links, cases, omit=None):
    seen = {e for e in links if links[e][0] != omit}
    current = {c for c in cases if (c[0],c[1],c[3]) in seen}
    good = {c for c in current if cases[c] == "supported"}
    removed = {(g,x,l) for g,a,b,l in good for x in (a,b)}
    out = {}
    for name,subset in (("before",seen),("removed",removed),("after",seen-removed)):
        out[name] = len(subset)
        out[name+"_appearances"] = len({e[:2] for e in subset})
        out[name+"_dates"] = len({links[e][1] for e in subset})
        out[name+"_group_dates"] = len({(e[0],links[e][1]) for e in subset})
        out[name+"_weeks"] = len({links[e][0] for e in subset})
    for name,subset in (("all",current),("supported",good)):
        out[name] = len(subset)
        out[name+"_pairs"] = len({c[:3] for c in subset})
        out[name+"_recordings"] = len({(g,a[0]) for g,a,b,l in subset})
        out[name+"_groups"] = len({c[0] for c in subset})
    for k in ("missing","incomplete","close"):
        out[k] = sum(cases[c]==k for c in current)
    out["fraction"] = Fraction(len(good),len(current)) if current else None
    return out


if __name__ == "__main__":
    links, cases, audit = {}, {}, Counter()
    for args in prior["GROUPS"]:
        edges, witnesses, checked = group_data(*args)
        audit.update(checked)
        if args[0] == "2022":
            print("development", summarize(edges,witnesses))
        else:
            links.update(edges)
            cases.update(witnesses)
    print("mapping",audit)
    print("test",summarize(links,cases))
    omitted = [summarize(links,cases,w) for w in {v[0] for v in links.values()}]
    assert len(omitted)==57
    for key in omitted[0]:
        vals = [o[key] for o in omitted]
        print(key, min(vals),max(vals))
