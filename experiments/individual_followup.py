"""Cross-deployment shape and within-coda follow-ups to individual_sound.py."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import individual_sound as study  # noqa: E402

ORDER = "106 114 119 061 078 085 090 091 097 100 133 134".split()


def day(x):
    return x.call.tag[:3]


def baseline_data(data):
    paths, labels, bands, calls = data
    valid = {}
    for tag in calls:
        motion = loadmat(paths[tag], squeeze_me=True, variable_names=["fs", "pitch", "p", "roll"])
        for a in calls[tag]:
            if a.focal:
                x = study.sound(a, motion, labels, bands)
                if isinstance(x, study.Sound):
                    valid[a.code] = x
    # More recent matches first to resolve exact ties.
    return sorted(valid.values(), key=lambda p: (ORDER.index(day(p)), p.call.start), reverse=True)


def exchange(valid, scored, out):
    table = []
    for x in valid:
        if x.call.code not in scored:
            continue
        earlier = [v for v in valid if ORDER.index(day(v)) < ORDER.index(day(x))]
        own = [v for v in earlier if v.call.name == x.call.name]
        others = [v for v in earlier if v.call.name != x.call.name]
        if min(len(own), len(others)) < 5:
            continue
        for scope in ("all", "latest"):
            if scope == "latest":
                ref = day(own[0])
                own = [v for v in own if day(v) == ref]
                others = [v for v in others if day(v) == ref]
                earlier = [v for v in earlier if day(v) == ref]
            if min(len(own), len(others)) < 5:
                continue
            row = dict(history=scope, tag=x.call.tag, name=x.call.name, anchor=x.call.code)
            for k, pool in (("same", own), ("other", others), ("all", earlier)):
                stats, ids = study.project(x, pool)
                row[k] = stats["personal"]
                row[k+"_ids"] = ids
            table.append(row)
    study.dump(out, "exchange.csv", table)
    for scope in ("all", "latest"):
        per = defaultdict(list)
        for r in table:
            if r["history"] == scope:
                per[r["tag"][:3]].append([r[k] for k in ("same", "other", "all")])
        print("previous instruments", scope, "same / other / pooled")
        for d, group in per.items():
            print(d, len(group), np.mean(group, axis=0))
        if per:
            print("equal date", np.mean([np.mean(g, axis=0) for g in per.values()], axis=0))


def contour(bands, x):
    y = np.array([bands[x.call.code][k] for k in range(1, 6)])
    return np.diff(y - y.mean(axis=1, keepdims=True), axis=0).ravel()


def forecasts(valid, trials, bands, out):
    sounds = {v.call.code: v for v in valid if len(v.call.gaps) == 4}
    rows, matrices = [], []
    for trial in trials:
        x = sounds.get(trial[0]["anchor"])
        if x is None:
            continue
        past = [v for v in sounds.values() if v.call.tag == x.call.tag
                and v.call.end <= x.call.start - 10*study.NS]
        if len(past) < 3:
            continue
        best = sorted(past, key=lambda v: np.sum((v.context-x.context)**2) + (v.kind != x.kind))
        raw = contour(bands, x)
        diff = raw - np.mean([contour(bands, v) for v in best[:3]], axis=0)
        matrices.append([raw, diff, raw - contour(bands, past[0])])
        rows.append(trial)
    info, features, kinds, previous, _ = zip(*rows)
    days = np.array([r["tag"][:3] for r in info])
    y = np.array([r["other"] for r in info], float)
    keys = ["base", "raw", "raw_plus_personal", "personal", "raw_plus_last"]
    preds = np.empty((len(rows), len(keys)))
    error = []
    for d in sorted(set(days)):
        te = days == d
        tr = ~te & np.isin(days, list(study.DEV))
        columns = [np.ones(len(rows)), study.standard(np.array(features), tr)]
        for field in (kinds, previous):
            v = np.array(field)
            columns.extend(v == k for k in np.unique(v[tr]))
        base = np.column_stack(columns)
        # Scale blocks down to give their slopes ten times the baseline penalty.
        raw, diff, last = (study.standard(b, tr) / np.sqrt(10)
                           for b in np.array(matrices).transpose(1, 0, 2))
        for k, blocks in enumerate([[], [raw], [raw, diff], [diff], [raw, last]]):
            preds[te, k], _ = study.fit(np.column_stack([base, *blocks]), y, tr, te)
        values = np.mean((y[te, None] - preds[te])**2, axis=0)
        print(d, int(te.sum()), int(y[te].sum()), values)
        error.append((d, values))
    study.dump(out, "trajectory.csv", [dict(anchor=r["anchor"], target=r["target"],
               tag=r["tag"], other=r["other"], **dict(zip(keys, p))) for r, p in zip(info, preds)])
    for early in (True, False):
        group = np.array([v for d, v in error if (d in study.DEV) == early])
        print("early" if early else "late", sum((d in study.DEV) == early for d in days),
              "equal date", keys, group.mean(0))
        for k in (0, 1):
            gains = group[:, k]-group[:, 2]
            print("wins over", keys[k], sum(gains > 0), "/", len(group))
            if len(group) > 1:
                omit = (gains.sum()-gains)/(len(group)-1)
                print("omit one date", omit.min(), omit.max())


if __name__ == "__main__":
    root, dest = map(Path, sys.argv[1:])
    dest.mkdir(parents=True, exist_ok=True)
    data = study.sources(root)
    trials, ledger, _ = study.select(data, 10)
    valid = baseline_data(data)
    exchange(valid, {r["anchor"] for r in ledger}, dest)
    forecasts(valid, trials, data[2], dest)
