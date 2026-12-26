"""Single-date training deletions and fixed-flag May clip influence."""

from __future__ import annotations
import argparse

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import transfer as t
from baseline import DOMINANT


def bank_for(train, dates, omit):
    return {
        d: t.Estimate(g for day, g, _ in train if day not in (d, omit))
        for d in [None] + dates
    }


def fit_models(x, history):
    tr = t.pack(history)
    params = {}
    for mode in t.MODES:
        params[mode] = {}
        for m, j in (
            ("base", list(range(5, 9))),
            ("full", list(range(9))),
            ("shift", list(range(9, 14)) + list(range(5, 9))),
        ):
            b, _ = t.fit(x[mode][:, j], tr, verify=False)
            params[mode][m] = b.tolist()
    return params


def compare(y, test, params):
    score = {}
    te = t.pack(test)
    for mode in t.MODES:
        score[mode] = {}
        for m, j in (
            ("base", list(range(5, 9))),
            ("full", list(range(9))),
            ("shift", list(range(9, 14)) + list(range(5, 9))),
        ):
            score[mode][m] = t.scores(y[mode][:, j], te, params[mode][m])
    result = {}
    for day in t.DAYS:
        ix = [i for i, (d, n, pos) in enumerate(test) if d == day]
        full = score["count"]["full"][ix]
        gains = {
            k: float(np.mean(full - score[mode][key][ix]))
            for k, mode, key in (
                ("own", "count", "base"),
                ("shift", "count", "shift"),
                ("hard", "hard", "full"),
                ("pooled", "pooled", "full"),
            )
        }
        result[day] = {**gains, "pass": min(gains.values()) > 0, "n": len(ix)}
    return result


def run(bench, data, cache, previous):
    cu, may, oc = t.load_forecast(bench, data)
    groups, own, clip_of = cu.cohorts(may, oc, data)
    train = t.inputs(cache)["S19A"]
    dates = sorted(set(d for d, g, z in train))
    deletion = {}
    for omitted in dates:
        p = bank_for(train, dates, omitted)
        x, h, _ = t.make(groups["S19A"], own, oc, p, omitted)
        y, test, _ = t.make(groups["S04"], own, oc, p, omitted)
        params = fit_models(x, h)
        deletion[omitted] = compare(y, test, params)
        print("completed", omitted, len(h), file=sys.stderr, flush=True)
        if omitted == DOMINANT:
            for d in t.DAYS:
                for key, v in previous["omit"]["criteria"][d].items():
                    assert abs(v - deletion[omitted][d][key]) < 1e-9
    all_model = previous["all"]["weights"]
    bank = bank_for(train, dates, None)
    g = groups["S04"]
    names = sorted({clip_of[r["line"]] for m in g[4].values() for r in m["group"]})
    assert len(names) == 19

    def one_clip(keep):
        waits = [row for row in g[2] if keep(clip_of[row["line"]])]
        y, te, _ = t.make((*g[:2], waits, *g[3:]), own, oc, bank, None)
        return compare(y, te, all_model)

    removed = {}
    for tag, num in names:
        excluded = (tag, num)
        day = may.DATES[tag]
        stats = one_clip(lambda s: s != excluded)
        assert all(stats[other]["pass"] for other in t.DAYS if other != day)
        removed[tag + "_" + str(num)] = {"day": day, **stats[day]}
    single = {}
    for tag, num in names:
        wanted = (tag, num)
        if not any(w["event"] and clip_of[w["line"]] == wanted for w in g[2]):
            continue
        only = (*g[:2], [v for v in g[2] if clip_of[v["line"]] == wanted], *g[3:])
        y, te, _ = t.make(only, own, oc, bank, None)
        tr = t.pack(te)
        z = y["count"]
        gain = t.scores(z[:, :9], tr, all_model["count"]["full"]) - t.scores(
            z[:, 5:9], tr, all_model["count"]["base"]
        )
        single[tag + "_" + str(num)] = dict(
            n=len(gain), day=may.DATES[tag], gain=float(gain.mean())
        )
    return {"training": deletion, "remove_clip": removed, "within_clip": single}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for k in ("bench", "data", "gaps", "previous"):
        cli.add_argument(k, type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            run(a.bench.resolve(), a.data, a.gaps, json.loads(a.previous.read_text())),
            indent=2,
            allow_nan=False,
        )
    )
