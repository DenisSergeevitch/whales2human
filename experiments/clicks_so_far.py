"""A timing sensitivity on the same conditional risk sets as #866."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import numpy as np

PARENT = "e434258cf25c865da8b45574994206a825e8b55208196839acfde3c5b81cf0b5"
TIME = [0, .25, 1, 2, 4, 8]


def parent(path):
    code = path.read_bytes()
    if sha256(code).hexdigest() != PARENT:
        raise ValueError("Expected omnibus_granger.py at 1bafb719")
    # Execute exactly the reviewed bytes, without invoking the parent CLI.
    module = {"__name__": "omnibus_granger"}
    exec(compile(code, "omnibus_granger.py", "exec"), module)
    return SimpleNamespace(**module)


def read(base, path):
    rows = base.read(path)
    selected = {r["row"]: r for r in rows}
    with path.open(encoding="utf-8", newline="") as f:
        for i, raw in enumerate(csv.DictReader(f), 2):
            if i not in selected:
                continue
            r = selected[i]
            delta = [0.]
            for k in range(1, min(r["n"], 41)):
                gap = float(raw[f"ICI{k}"] or 0)
                if gap <= 0:
                    break
                delta.append(delta[-1]+gap)
            r["delta"] = np.array(delta)
    return rows


def bands(age, edges):
    return [(age >= lo) & (age < hi) for lo, hi in zip(edges, edges[1:])]


def age(t, points, cutoff):
    seen = np.sort(np.r_[-np.inf, points])
    return t - seen[np.searchsorted(seen, cutoff, "left")-1]


def visible(t, starts, rows):
    """Last strictly earlier mark for each started row and risk tick."""
    last = np.full((len(rows), len(t)), -np.inf)
    for j, (s, r) in enumerate(zip(starts, rows)):
        clicks = np.r_[-np.inf, s+r["delta"]]
        last[j] = clicks[np.searchsorted(clicks, t, "left")-1]
    return last


def prefix(t, last, wait):
    fresh = t-last < wait
    expired = np.max(np.where(fresh, -np.inf, last), axis=0, initial=-np.inf)
    return np.column_stack([fresh.any(0), *bands(t-expired, [0, 1, 2, 4, 8])])


def evidence(t, target, rows):
    """Post-score audit. First further click in any truly active row."""
    active = np.zeros(len(t), bool)
    unknown = np.zeros(len(t), bool)
    next_mark = np.full(len(t), np.inf)
    line = np.zeros(len(t), int)
    for r in rows:
        on = (r["start"] < t) & (t < r["end"])
        active |= on
        if len(r["delta"]) < r["n"]:
            unknown |= on
            continue
        clicks = np.r_[r["start"]+r["delta"], np.inf]
        nxt = clicks[np.searchsorted(clicks, t, "right")]
        earlier = on & (nxt < next_mark)
        next_mark[earlier] = nxt[earlier]
        line[earlier] = r["row"]
    late = active & ~unknown & (next_mark >= target)
    return active, late, unknown, line, next_mark


def designs(base, records, opps, bf, rng=None, delay=0.):
    """Group ticks by recording in the original order. Never move B."""
    by_rec = {}
    for p in opps:
        by_rec.setdefault(p["key"], []).append(p)
    full = rng is None
    names = ["M1", "Prefix"]
    if full:
        names.append("Start")
        if not delay:
            names.extend(["Click", "P500", "P600", "M2"])
    out = {k: [] for k in names}
    checks = []
    for key, rec in records.items():
        rows = rec["a"]
        s = np.array([r["start"] for r in rows], float)
        if not full and len(s):
            offset = rng.uniform(.25, .75)*rec["span"]
            if rec["span"] > 0:
                s = (s-rec["lo"]+offset) % rec["span"]+rec["lo"]
        if key not in by_rec:
            continue
        ps = by_rec[key]
        t = np.concatenate([p["t"] for p in ps])
        ordered = np.sort(s)
        cutoff = t-delay
        n = np.searchsorted(ordered, cutoff) - np.searchsorted(ordered, t-30.)
        out["M1"].append(np.column_stack([np.log1p(n), n == 0]))
        last = visible(cutoff, s, rows)
        current = prefix(t, last, .25)
        out["Prefix"].append(current)
        if full:
            out["Start"].append(np.column_stack(bands(age(t, s, cutoff), TIME)))
            if delay:
                continue
            most_recent = np.max(last, axis=0, initial=-np.inf)
            out["Click"].append(np.column_stack(bands(t-most_recent, TIME)))
            for k in ("P500", "P600"):
                out[k].append(prefix(t, last, int(k[1:])/1000))
            oracle = base.AStream(rows).features(t)
            fine = np.column_stack([oracle[k] for k in base.FINE])
            out["M2"].append(fine)
            q = np.concatenate([np.full(len(p["t"]), p["target"]) for p in ps])
            active, late, unknown, line, nxt = evidence(t, q, rows)
            assert np.array_equal(active, fine[:, 0])
            checks.append(np.column_stack([active, late, unknown, active != current[:, 0],
                                           (fine != current).any(1), late & current[:, 0],
                                           line, nxt-q]))
    slow = np.column_stack([bf, np.vstack(out.pop("M1"))])
    x = {"M1": slow}
    x.update({k: np.column_stack([slow, np.vstack(v)]) for k, v in out.items()})
    if full:
        x["M0"] = bf
    return x, np.vstack(checks) if checks else None


def opportunities(base, rows, mode, dev):
    data = [r for r in rows if r["tag"] in (base.DEV if dev else base.REUSED)]
    if mode == "one":
        all_opps = base.build(data)[0]
        counts = Counter(p["key"][0] for p in all_opps)
        best = {d: min({r["tag"] for r in data if r["date"] == d},
                       key=lambda tag: (-counts[tag], tag)) for d in {r["date"] for r in data}}
        data = [r for r in data if r["tag"] == best[r["date"]]]
        print("retained", sorted(best.values()))
    before = sum(not r["focal"] for r in data)
    if mode == "past":
        clean = []
        for series in base.streams(data).values():
            b = [r["start"] for r in series if r["focal"]]
            clean += [r for r in series if r["focal"] or
                      not any(0 < r["start"]-s < .5 for s in b)]
        data = clean
    opps, recs, excl = base.build(data, drop_near=(mode == "both"))
    by_id = {r["row"]: r for r in data}
    for p in opps:
        p["target"] = by_id[p["row"]]["start"]
    count = sum(len(r["a"]) for r in recs.values())
    print(mode, "dev" if dev else "reuse", "tags rec B A kept/total", len({k[0] for k in recs}),
          len(recs), sum(r["focal"] for r in data), count, before,
          "incomplete A", sum(len(r["delta"]) != r["n"] for v in recs.values() for r in v["a"]),
          "gaps bins", len(opps), sum(len(p["y"]) for p in opps), excl)
    return opps, recs


def predict(base, x, h, y, folds):
    scores = {}
    for name, matrix in x.items():
        bits = np.empty(len(y))
        for tr, te in folds:
            fit = base.fit(h[tr], matrix[tr], y[tr])
            bits[te] = base.loglik_bits(*fit, h[te], matrix[te], y[te])
        scores[name] = bits
    return scores


def means(bits, ticks, dates, group):
    return np.array([bits[ticks == d].sum() / np.sum(dates == d) for d in group])


def report(scores, dates, ticks, group, tests, y, checks, gid, opps, details):
    print("gain vs M1 in bits/gap", *[m for m in scores if m != "M1"])

    def avg(x):
        return means(x, ticks, dates, group)

    values = {m: avg(v-scores["M1"]) for m, v in scores.items() if m != "M1"}
    for j, date in enumerate(group):
        print(date, sum(dates == date), *(f"{v[j]:+.6f}" for v in values.values()))
    for k, v in values.items():
        print(k, f"{v.mean():+.6f}", "positive", int(sum(v > 0)))
    for name in ("Prefix", "M2"):
        gain = scores[name]-scores["M1"]
        split = [avg(gain*(y == hit)).mean() for hit in (1, 0)]
        print(name, "event/wait", *(f"{v:+.6f}" for v in split))
    for k in ("M1", "M0", "Start", "Click"):
        v = avg(scores["Prefix"]-scores[k])
        print("Prefix vs", k, f"{v.mean():+.6f}", "omit",
              *(f"{np.delete(v, j).mean():+.6f}" for j in range(len(group))))
    for mask in (tests, tests & (y == 1)):
        print("bins active late incomplete activity-change any-change late-guessed-active",
              int(mask.sum()), *checks[mask, :6].sum(0).astype(int))
    if details:
        for j in np.flatnonzero(tests & (y == 1) & (checks[:, 1] == 1)):
            p = opps[gid[j]]
            print("late", p["key"][0], p["prev_row"], p["row"], "A", int(checks[j, 6]),
                  "next minus B ms", round(1000*checks[j, 7], 5),
                  "Prefix active", int(checks[j, 5]))
        d = np.bincount(gid, weights=scores["Prefix"]-scores["M1"])
        for i in sorted(np.flatnonzero(np.isin(dates, group)), key=d.__getitem__):
            p = opps[i]
            print("gap", p["date"], p["key"][0], p["prev_row"], p["row"], f"{d[i]:+.8f}")
    return values


def sensitivity(base, x, h, y, dates, ticks, first, last, train, delayed):
    """Delete a whole date before fitting. The detection margin uses the full split."""
    def contrast(label, a, kept):
        ins = train & np.isin(ticks, kept)
        panel = {k: a[k] for k in ("Prefix", "M1", "M0", "Start")}
        folds = [(ins & (ticks != d), ticks == d) for d in kept] + [(ins, ~train)]
        # predict expects every test row to be populated, so subset to the retained data.
        ok = ins | ~train
        scores = predict(base, {k: v[ok] for k, v in panel.items()}, h[ok], y[ok],
                         [(tr[ok], te[ok]) for tr, te in folds])
        for tag, group in (("dev", kept), ("reuse", last)):
            diffs = [means(scores["Prefix"]-scores[k], ticks[ok], dates, group).mean()
                     for k in ("M1", "M0", "Start")]
            print(label, tag, *(f"{v:+.6f}" for v in diffs))

    print("sensitivity Prefix vs M1 M0 Start")
    for day in first:
        contrast("refit-"+day, x, [d for d in first if d != day])
    contrast("delay100", delayed, first)


def run(base, rows, mode, args):
    dev, recs = opportunities(base, rows, mode, True)
    reuse, later = opportunities(base, rows, mode, False)
    opps = dev + reuse
    h, bf, y, gid = base.assemble(opps)
    dates = np.array([p["date"] for p in opps])
    ticks = dates[gid]
    train = gid < len(dev)
    first, last = sorted(set(dates[:len(dev)])), sorted(set(dates[len(dev):]))
    if mode == "all" and (len(dev), int(sum(train)), len(reuse)) != (991, 17417, 256):
        raise ValueError("Different risk set")
    folds = [(train & (ticks != d), ticks == d) for d in first]
    x, checks = designs(base, {**recs, **later}, opps, bf)
    # Guard against a row-order error between pooled B history and per-stream marks.
    original = base.a_matrix(opps, {**recs, **later})
    assert np.array_equal(x["M2"], np.column_stack([bf, original[:, :7]]))
    scores = predict(base, x, h, y, folds + [(train, ~train)])
    panels = []
    for group, mask in [(first, train), (last, ~train)]:
        panels.append(report(scores, dates, ticks, group, mask, y, checks, gid, opps,
                             mode == "all" and args.details))
    ref = panels[0]["M2"].mean()
    if mode == "all" and abs(ref-.0219) > .001:
        raise ValueError("Different parent timing score")
    if mode == "all":
        delayed, _ = designs(base, {**recs, **later}, opps, bf, delay=.1)
        sensitivity(base, x, h, y, dates, ticks, first, last, train, delayed)
    if mode != "all" or not args.nulls:
        return
    rng = np.random.default_rng(86636)
    null = []
    small = [(tr[train], te[train]) for tr, te in folds]
    for i in range(199):
        xx, _ = designs(base, recs, dev, bf[train], rng)
        s = predict(base, xx, h[train], y[train], small)
        null.append(means(s["Prefix"]-s["M1"], ticks[train], dates, first).mean())
        if args.details or i < 5:
            print("shift", i+1, f"{null[-1]:+.8f}", flush=True)
    obs = panels[0]["Prefix"].mean()
    ge = sum(v >= obs for v in null)
    print("199 shifts, q95, at least observed, corrected tail", np.quantile(null, .95), ge, (ge+1)/200)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--nulls", action="store_true")
    args = parser.parse_args()
    base = parent(args.source)
    rows = read(base, args.csv)
    for mode in ("all", "one", "both", "past"):
        run(base, rows, mode, args)
