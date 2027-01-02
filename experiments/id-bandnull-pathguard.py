"""Refit #3342 early clocks without recordings linked to nontraining rows."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import runpy

HERE = Path(__file__)
EARLY = "454f97e878b134981fe41088579aa9c75735df0038a0d3cd7b813126d8a2cdbd"
METHODS = ("nearest", "prefix", "confirmed")
FIELDS = ("calibrated", "window", "found", "calls", "agree", "disagree", "unlisted_calls", "refused")


def run(inputs, drivers):
    early = drivers / "id-centre-pathearly.py"
    if sha256(early.read_bytes()).hexdigest() != EARLY:
        raise ValueError("Expected #3342 id-centre-pathearly.py")
    mod = runpy.run_path(str(early))
    data = mod["run"](inputs, drivers/"id-centre-pathblind.py", drivers/"id-centre-pathboth.py")
    ctx, train, test, trimmed = (data[k] for k in ("ctx", "train", "test", "trimmed"))
    rows = ctx["rows"]
    rec = {i: (r["Tag"], r["REC"]) for i, r in rows.items()}
    original = set().union(*train.values())
    late = set().union(*test.values(), *trimmed.values())
    assert original.isdisjoint(late)
    crossing = [(i, j) for a, b in data["listed"] for i, j in ((a, b), (b, a))
                if i in original and j in late]
    blocked = {rec[i] for i, j in crossing}
    retained = {t: {i for i in ids if rec[i] not in blocked} for t, ids in train.items()}
    keep = set().union(*retained.values())
    assert not any(i in keep and j in late for a, b in data["listed"] for i, j in ((a, b), (b, a)))
    after, fits = mod["predict"](ctx, data["both"], retained, test)
    assert after.keys() == data["predictions"].keys()
    for tag in train:
        day = rows[ctx["bytag"][tag][0]]["Date"]
        yield dict(scope=day, subset="training", tag=tag, before_rows=len(train[tag]),
                   after_rows=len(retained[tag]), before_rec=len({rec[i] for i in train[tag]}),
                   after_rec=len({rec[i] for i in retained[tag]}),
                   crossing_links=sum(i in train[tag] for i, j in crossing))
    for pair, fit in fits.items():
        a, b = pair
        day = rows[ctx["bytag"][a][0]]["Date"]
        before = data["folds"][pair]
        yield dict(scope=day, subset="clock", tag=a+"-"+b, before_status=before["status"],
                   after_status=fit["status"], before_s=before["offset"], after_s=fit["offset"])

    targets = defaultdict(set)
    for a, b in data["listed"]:
        targets[a, rows[b]["Tag"]].add(b)
    records = []
    for key, old in data["predictions"].items():
        a, tb = key
        pair = rows[a]["Tag"], tb
        truth = targets[key]
        if not truth:
            label = "unlisted"
        elif not any((a, b) in data["unique"] for b in truth):
            label = "ambiguous"
        else:
            label = "unique_test_test" if truth & test[tb] else "unique_unavailable"
        for method in METHODS:
            c = Counter(queries=1)
            for phase, pred, fold in (("before", old, data["folds"][pair]), ("after", after[key], fits[pair])):
                assert pred["pool"] <= test[tb]
                call = pred[method]
                values = (fold["offset"] is not None, bool(pred["pool"]), bool(truth & pred["pool"]),
                          call is not None, call in truth, call is not None and bool(truth) and call not in truth,
                          call is not None and not truth, call is None)
                c.update({phase+"_"+field: int(v) for field, v in zip(FIELDS, values)})
            for field in ("agree", "disagree"):
                delta = c["after_"+field] - c["before_"+field]
                c["lost_"+field] = int(delta < 0)
                c["gained_"+field] = int(delta > 0)
            c["changed_decision"] = int(old[method] != after[key][method])
            records.append((rows[a]["Date"], label, method, c))

    days = sorted({r[0] for r in records})
    for scope in days + ["all", "outside_Mar31"]:
        for label in ("all", "unique_test_test", "unique_unavailable", "ambiguous", "unlisted"):
            for method in METHODS:
                total = Counter()
                for day, group, m, c in records:
                    if scope not in ("all", day) and not (scope == "outside_Mar31" and day != "31-03-2015"):
                        continue
                    if m == method and label in ("all", group):
                        total.update(c)
                if total:
                    yield dict(scope=scope, subset=label, method=method, **total)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("drivers", type=Path, nargs="?", default=HERE.parent)
    records = list(run(**vars(parser.parse_args())))
    fields = list(dict.fromkeys(k for row in records for k in row))
    with HERE.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
