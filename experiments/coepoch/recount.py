"""Recount alternate track extraction using strict row and column dominance."""
from collections import defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction as F
import gzip
from hashlib import sha1
from pathlib import Path
from runpy import run_path
import subprocess

HERE = Path(__file__).resolve().parent
OLD = run_path(str(HERE.parent / "recheck-company-identity/score.py"))
REV = "a22abeee7232d81ccc30833fad54fabc93708b8d"
assert OLD["REVISION"] == "8d2b836245a5619f098f2ba48526efda2dee8cf8"


def table(file):
    ref = REV + ":experiments/whale-minutes/" + file
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=HERE)
    data = git("show",ref)
    digest = sha1(b"blob %d\0" % len(data) + data).hexdigest()
    if digest != git("rev-parse",ref).decode().strip():
        raise ValueError("Unexpected Git blob")
    if file.endswith(".gz"):
        data = gzip.decompress(data)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def records():
    days = {}
    for d in table("days.csv"):
        key = d["recorder"],d["day"]
        assert key not in days
        days[key] = d["kind"]
    catalog = defaultdict(list)
    for device in table("recorders.csv"):
        name = device["recorder"]
        tracks = defaultdict(dict)
        for r in table(f"whales/{name}.csv.gz"):
            pool = tracks[r["recording"]]
            assert r["whale"] not in pool
            pool[r["whale"]] = dict(r, angles={})
        for r in table(f"minutes/{name}.csv.gz"):
            path = tracks[r["recording"]][r["whale"]]["angles"]
            assert r["minute"] not in path
            if r["bearing"]:
                path[r["minute"]] = D(r["bearing"])
        for r in table(f"recordings/{name}.csv.gz"):
            stamp = r["recording"]
            key = device["amar"] + "." + stamp
            kind = days.get((name,stamp[:8]),"")
            catalog[key].append((name, D(r["fit"] or 0), kind, tracks[stamp]))
    return catalog


def align(older, newer):
    viable = {}
    for i, a in older.items():
        for j, b in newer.items():
            span = a["start"],a["end"],b["first"],b["last"]
            if not all(span):
                continue
            x,y,u,v = map(F,span)
            overlap = min(y,v)-max(x,u)+60
            length = max(y,v)-min(x,u)+60
            if overlap*5 >= length*4:
                viable[i,j] = overlap/length
    # For viable cells only, any rival at least as good is also viable.
    return {i:newer[j] for (i,j),q in viable.items()
            if all(q>z for (k,l),z in viable.items() if (k==i) != (j==l))}


def recount(group, station, prefix, catalog):
    edges, _, cases, *_ = OLD["audit"](group,station,prefix)
    pace = defaultdict(dict)
    for r in OLD["rows"](f"experiments/aeon/{prefix}pace.csv"):
        if r["station_day"][:-8] == station:
            pace[r["recording"]][r["whale"]] = r
    covered = {}
    for recording, old in pace.items():
        options = catalog.get(recording,[])
        if len(options)==1:
            name, fit, kind, pool = options[0]
            if fit>=70 and kind!="other":
                covered[recording] = name,kind,len(pool),align(old,pool)

    result = []
    for unit,items in (("edges",edges),("cases",cases)):
        for item in items:
            a, lone = item[0],item[-1]
            pair = frozenset(item[:-1])
            row = dict(group=group,unit=unit,pair=pair,day=(group,a.date),total=True)
            result.append(row)
            if any(t.recording not in covered for t in item):
                continue
            info = [covered[t.recording] for t in item]
            row.update(covered=True,unknown=any(not i[1] for i in info),deployment=info[0][0])
            tracks = [i[3].get(t.whale) for i,t in zip(info,item)]
            if not all(tracks):
                continue
            row.update(mapped=True)
            if info[-1][2]!=1:
                continue
            assert len({t["whale"] for t in tracks[:-1]})==len(pair)
            row.update(retrieved=True)
            if len(pair)==2:
                p,q = (t["angles"] for t in tracks[:-1])
                row["apart"] = any(15 <= abs(p[m]-q[m])%360 <= 345 for m in p.keys() & q.keys())
            if not all(t["pulses"] for t in tracks):
                continue
            row.update(measured=True)
            *pulses,control = [D(t["pulses"]) for t in tracks]
            if all(abs(x-control)<D("0.1") for x in pulses):
                row.update(compatible=True,passed=row.get("apart",True))
    return result


def summary(items):
    for group in [g for g,_,_ in OLD["GROUPS"]] + ["test"]:
        for unit in ("edges","cases"):
            rows = [r for r in items if r["unit"]==unit and
                    (r["group"]==group or group=="test" and r["group"]!="2022")]
            if group in ("test","2022"):
                expected = (407,21) if group=="test" else (196,29)
                assert len(rows) == expected[unit=="cases"]
            result = dict(group=group,unit=unit)
            for k in "total covered unknown mapped retrieved apart measured compatible passed".split():
                result[k] = sum(bool(r.get(k)) for r in rows) if unit=="cases" or k!="apart" else ""
            for k in ("total","passed"):
                subset = [r for r in rows if r.get(k)]
                for field in ("pair","day","deployment","unknown"):
                    if k=="total" and field in ("deployment","unknown"):
                        continue
                    result[k+"_"+field] = (sum(r[field] for r in subset) if field=="unknown"
                                            else len({r[field] for r in subset}))
            yield result


if __name__ == "__main__":
    catalog = records()
    items = [item for g in OLD["GROUPS"] for item in recount(*g,catalog)]
    report = list(summary(items))
    with (HERE/"recount.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,report[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(report)
