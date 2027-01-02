"""Type deletion and sample-size-matched controls on three spent catalogues."""
from collections import Counter
import csv
from datetime import datetime, date
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist

PINS = {
    "dom": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "idcall": "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4",
    "med": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
}
COPIES = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039)}


def read(root, key):
    f = root/(key+".csv")
    if sha256(f.read_bytes()).hexdigest() != PINS[key]:
        raise ValueError(f"wrong input {key}")
    with f.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def bal(archive, labels):
    rows = [r for r in archive if r["recloc"] == "BAL"]
    source = [r for r in labels if r["loc"] == "BAL"]
    by_id = {r["codanum"]: r for r in source}
    assert len(by_id) == len(source)
    assert len({r["codanum"] for r in rows}) == len(rows) == 1749
    for r in rows:
        v = by_id[r["codanum"]]
        assert v["date"] == r["date"] and v["nclicks"] == r["nclicks"]
        fields = ["ICI"+str(i) for i in range(1, int(r["nclicks"]))]
        r["type"] = v["codatype"]
        r["disagree"] = any(abs(float(r[k])-float(v[k])) > .001+1e-12 for k in fields)
    print("BAL rows, labels, joins, >1ms", len(rows), len(source), len(rows),
          sum(r["disagree"] for r in rows))
    return rows


def coarse(day, row):
    if not date(1992, 6, 1) <= day <= date(1993, 4, 30):
        return False
    v = [float(x)*1000 for k, x in row.items() if k.startswith("ICI")
         and x not in ("", "NA") and float(x) > 0]
    return bool(v and all(abs(x-5*round(x/5)) < .051 for x in v))


def panel(rows, source, variant):
    counts = Counter()
    out = {}
    for r in rows:
        if source == "dom":
            day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
            n, label = int(r["nClicks"]), r["CodaType"]
        elif source == "pacific":
            if len(r["date"]) == 4:
                counts["year_only"] += 1
                continue
            day = date.fromisoformat(r["date"])
            if variant != "retain" and coarse(day, r):
                counts["coarse"] += 1
                continue
            n, label = int(r["nclicks"]), r["coda_type"]
        else:
            day = datetime.strptime(r["date"], "%m/%d/%Y").date()
            if variant != "retain" and int(r["codanum"]) in COPIES:
                counts["repeat"] += 1
                continue
            if variant == "close" and r["disagree"]:
                counts["mismatch"] += 1
                continue
            n, label = int(r["nclicks"]), r["type"]
        if not 3 <= n <= 10 or label in ("", "NA", "#N/A") or "NOISE" in label:
            counts["untyped_or_size"] += 1
            continue
        try:
            x = tuple(float(r["ICI"+str(i)]) for i in range(1, n))
        except ValueError:
            x = ()
        if not x or not all(v > 0 and math.isfinite(v) for v in x):
            counts["interval"] += 1
            continue
        key = day, n, x
        if key in out:
            counts["equal"] += 1
            counts["conflict"] += int(out[key] != label)
            continue
        out[key] = label
    print(source, variant, "raw kept", len(rows), len(out), dict(counts))
    assert len(rows) == len(out)+sum(counts.values())-counts["conflict"]
    return [(day, n, x, y) for (day, n, x), y in out.items()]


def blocks(rows):
    days = sorted({r[0] for r in rows})
    units = []
    previous = None
    for d in days:
        if previous is None or (previous.year != d.year and (d-previous).days > 7):
            units.append(set())
        units[-1].add(d.year)
        previous = d
    result = [sorted(set.union(*(units[i] for i in part)))
              for part in np.array_split(np.arange(len(units)), 3)]
    print("years", *[",".join(map(str, v)) for v in result])
    return result


def scores(x, y, test, method):
    order = np.argsort(y, kind="stable")
    labels = y[order]
    reference = x[order]
    if method == 0:
        labels = np.unique(labels)
        reference = np.stack([x[y == label].mean(axis=0) for label in labels])
    out = []
    for first in range(0, len(test), 256):
        matrix = cdist(test[first:first+256], reference)
        k = matrix.argmin(axis=1)
        out.append((matrix[np.arange(len(k)), k], labels[k]))
    dist, pred = map(np.concatenate, zip(*out))
    # An independently computed Euclidean distance on the first case of each fit.
    assert abs(np.linalg.norm(reference-test[0], axis=1).min()-dist[0]) < 1e-10
    return dist, pred


def one(x, train, y, cal, obs, focal, method):
    # Observations include only the fixed known set plus the omitted label.
    valid = np.isin(y[cal], y[train]) & (y[cal] != focal)
    cal = cal[valid]
    ix = np.r_[obs, cal]
    d, assigned = scores(x[train], y[train], x[ix], method)
    probe = y[obs] == focal
    hit = assigned[:len(obs)] == y[obs]
    eval_d = d[:len(obs)]
    ordered = np.sort(eval_d[~probe])
    goal = .8*len(ordered)
    cut = ordered[math.ceil(goal)-1]
    tie = (goal-np.sum(ordered < cut))/np.sum(ordered == cut)
    w = (eval_d < cut)+tie*(eval_d == cut)
    assert abs(w[~probe].mean()-.8) < 1e-10
    if len(cal):
        cutoff = np.sort(d[len(obs):])[math.ceil(.8*len(cal))-1]
        take = eval_d <= cutoff
        applied = [take[~probe].mean(), take[probe].mean()]
    else:
        applied = [np.nan, np.nan]
    return np.array([w[probe].mean(), (w[~probe]*hit[~probe]).mean()/.8,
                     (w[probe]*hit[probe]).mean(), *applied])


def tasks(rows):
    dates = blocks(rows)
    out = []
    for block in range(3):
        gates = Counter()
        for n in range(3, 11):
            part = [(d.year, x, label) for d, size, x, label in rows if size == n]
            if not part:
                continue
            year, raw, names = zip(*part)
            x = np.log(np.array(raw))
            y = np.array(names)
            test, cal, train = [np.where(np.isin(year, dates[(block+i) % 3]))[0] for i in range(3)]
            assert len(train)+len(cal)+len(test) == len(y)
            for idx, focal in enumerate(np.unique(y[test])):
                target = y == focal
                fit = train[~target[train]]
                if target[train].sum() < 3 or target[test].sum() < 3:
                    gates["support"] += 1
                    continue
                known = np.unique(y[fit])
                if len(known) < 2:
                    gates["rivals"] += 1
                    continue
                retained = np.isin(y, known)
                if retained[cal].sum() < 20 or retained[test].sum() < 20:
                    gates["known"] += 1
                    continue
                gates["tasks"] += 1
                gates["omitted_rows"] += target[test].sum().item()
                obs = test[retained[test] | target[test]]
                calibration = cal[~target[cal]]
                rng = np.random.default_rng(12900+1000*block+100*n+idx)
                controls = []
                for _ in range(8):
                    keep = np.sort(rng.permutation(len(train))[:len(fit)])
                    check = np.sort(rng.permutation(len(cal))[:len(calibration)])
                    controls.append((train[keep], cal[check]))
                results = []
                for method in range(2):
                    base = one(x, fit, y, calibration, obs, focal, method)
                    control = np.array([one(x, a, y, b, obs, focal, method) for a, b in controls])
                    avg = np.nanmean(control, axis=0)
                    results.append([base[0], base[1], base[3], base[4], avg[0], avg[2],
                                    avg[3], avg[4], np.mean([not target[a].any()
                                                            for a, _ in controls]),
                                    np.isnan(control[:, 3]).sum()])
                out.append((block, np.array(results)))
        print("block", block, dict(gates))
    return out


def report(results):
    print("model false known_acc cal_known cal_false random_accept random_correct "
          "random_cal_known random_cal_focal lost invalid_draws")
    if not results:
        print("no tasks")
        return
    for i in [0, 1, 2, None]:
        subset = [r for block, r in results if i is None or block == i]
        if not subset:
            continue
        mean = np.nanmean(subset, axis=0)
        for m, method in enumerate(("mean", "example")):
            print("all" if i is None else i, method, len(subset),
                  *(f"{v:.4f}" for v in mean[m, :-1]), int(sum(r[m, -1] for r in subset)))
    if len(results) < 3 or len({b for b, _ in results}) < 2:
        print("abstain")
        return
    center, example = mean
    print("pass", bool(example[0] <= .20 and example[4] >= .60 and
                       center[0]-example[0] >= .10 and example[1] >= .75))


def main(root):
    data = {k: read(root, k) for k in PINS}
    data["idcall"] = bal(data["idcall"], data["med"])
    for source, options in [("dom", ["primary"]), ("pacific", ["primary", "retain"]),
                            ("idcall", ["primary", "close", "retain"])]:
        for option in options:
            report(tasks(panel(data[source], source, option)))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input validation requires assertions")
    main(Path(sys.argv[1]))
