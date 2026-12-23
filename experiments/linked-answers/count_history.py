"""#298. python3 -IB count_history.py INPUTS PATH_TO_OTHER_COUNT.PY"""
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import ceil, floor, fsum
from pathlib import Path
from statistics import fmean
import sys

import numpy as np

PIN = "9a13197937bbb01f34657a97bc2de3c072c22a821c81d9c88fa1c4f16c5498ee"
# #298 other_count_release.py, recorder seconds. Unlisted tags have no limit.
LIMITS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
              sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


def screen(path, records, margin):
    # Verify independently that no alternate view is lost before reusing credit flags.
    if margin is None:
        return records
    dropped = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag in LIMITS:
                end = Decimal(r["TsTo"]) + sum(Decimal(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
                if end >= LIMITS[tag]-margin:
                    assert tag == "sw106a"
                    dropped.add(i)
    assert len(dropped) == {0: 56, 30: 59}[margin]
    return [(k, [m for m in v if m.row not in dropped], dispute-dropped) for k, v, dispute in records]


def checked_tail(rows, locked, params, models, oc):
    """Evaluate original reporter at a simultaneous maximizer of every date."""
    dates = sorted({r['day'] for r in rows})
    maxima = [detail([r for r in rows if r['day']==date], locked) for date in dates]
    # Flip hits are exactly subsets with 2*their gain sum <= tolerance.
    hits = []
    for pattern in product((0,1),repeat=len(dates)):
        subset = [i for i,f in enumerate(pattern) if f]
        if 2*fsum(maxima[i] for i in subset) <= oc.TOL:
            hits.append([dates[i] for i in subset])
    # Direct cross-check with the original #298 sign-flip implementation.
    best = []
    for r in rows:
        value = r['b_count'] if r['b'] in locked else (ceil(r['F']) if r['F']>r['C'] else floor(r['F']))
        assert 1<=value<=29
        err = {'error_'+k:abs(r[k]-value) for k in models}
        best.append(dict(r, **err, b_count=value,gain=err['error_C']-err['error_F']))
    report = oc.report(best,params,models)
    assert report['flips']['hits'] == len(hits)
    assert report['positive_days']==sum(x>0 for x in maxima)
    assert abs(report['equal_date']['gain']-fmean(maxima))<1e-12
    print(fmean(maxima), report['positive_days'],len(hits),report['flips']['fraction'],hits)


def detail(block, locked):
    # For integer y, an integer on the far side of F from C attains |F-C|.
    def gain(r):
        f, c = r["F"], r["C"]
        y = ceil(f) if f > c else floor(f)
        assert 1 <= y <= 29 and abs((abs(c-y)-abs(f-y))-abs(f-c)) < 1e-10
        return abs(c-y)-abs(f-y)
    fixed = sum(r["gain"] for r in block if r["b"] in locked)
    free = [r for r in block if r["b"] not in locked]
    return (fixed + sum(map(gain, free)))/len(block)


def report(rows):
    # Transfer has just one date. It contributes no training data.
    target = {r["b"]: r for r in rows}
    p = {r["p"]: r for r in rows}
    assert len(target) == len(rows)
    assert all(target[k]["b_count"] == p[k]["p_count"] for k in target.keys() & p.keys())
    locked = target.keys() & p.keys()
    dates = sorted({r["day"] for r in rows})
    print("cases linked", len(target), len(locked))
    print("date n links observed free history")
    values = []
    for day in dates:
        g = [r for r in rows if r["day"] == day]
        values.append([fmean(r["gain"] for r in g), detail(g, set()), detail(g, locked)])
        print(day, len(g), sum(r["b"] in locked for r in g), *map(float, values[-1]))
    print("mean", *map(fmean, zip(*values)))
    if len(dates) > 1:
        omit = (np.sum(values, axis=0)-values)/(len(dates)-1)
        print("omit ranges", *zip(omit.min(0).tolist(), omit.max(0).tolist()))
    hit = max(locked, key=lambda k: abs(target[k]["C"]-target[k]["F"])-target[k]["gain"])
    r = target[hit]
    print("example B, next B, count, C, F, saving", hit, p[hit]["b"], r["b_count"], r["C"], r["F"], r["gain"])


def main(root, path):
    if path.name != 'other_count.py' or sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong #298 scorer revision")
    sys.path.insert(0, str(path.resolve().parent))
    import other_count as oc
    s = root/"S01/sperm-whale-dialogues.csv"
    records = oc.load(s, oc.S01)
    april = oc.load(root/"S19A/dswp-2014-2016-retagged-maor-2025.csv", oc.S19A)
    for margin in [None, 0, 30]:
        rows, _ = oc.extract(screen(s, records, margin)+april, 10)
        pred, params, models = oc.forecast(rows, "main")
        main = [r for r in pred if r["day"] != oc.EXTRA]
        print("release margin", margin)
        if margin is None:
            original = {r["b"] for r in main}
            assert len(main) == 264
        else:
            assert original - {r["b"] for r in main} == {3214, 3234, 3236} and len(main) == 261
        report(main)
        checked_tail(main, set(), params, models, oc)
        prior = {r["p"] for r in main}
        checked_tail(main, prior, params, models, oc)
        if margin is not None:
            # One inconsistent answer is enough to bypass the sign-flip floor.
            assert any(r["b"] == 3317 and r["p"] == 3315 and r["p_count"] == 5 for r in main)
            checked_tail(main, prior - {3315}, params, models, oc)
        # Synthetic matrix challenge after inspecting outcomes. No P changes.
        if margin == 30:
            edits = {1366: 10, 1316: 9, 1704: 10, 1691: 10, 1707: 10}
            assert prior.isdisjoint(edits) and sum(r["b"] in edits for r in main) == len(edits)
            alt = [dict(r, b_count=edits.get(r["b"], r["b_count"]))
                   if r["day"] != oc.EXTRA else r for r in rows]
            after, config, models_alt = oc.forecast(alt, "main")
            test = oc.report([r for r in after if r["day"] != oc.EXTRA], config, models_alt)
            extra = oc.summary([r for r in after if r["day"] == oc.EXTRA], models_alt)
            print("synthetic refit, scores, sign hits, transfer", test["equal_date"],
                  test["flips"]["hits"], extra["equal_date"]["gain"])
        report([r for r in pred if r["day"] == oc.EXTRA])
        # Refit after deleting one date on the actual labels, then freeze.
        if margin == 0:
            continue
        for day in sorted({r["day"] for r in main}):
            kept = [r for r in rows if r["day"] not in (day, oc.EXTRA)]
            items = oc.forecast(kept, "main")[0]
            prior = {r["p"] for r in items}
            groups = [[r for r in items if r["day"] == d] for d in sorted({r["day"] for r in items})]
            print("omit and refit", day, "free, history",
                  *(fmean(detail(g, locks) for g in groups) for locks in (set(), prior)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
