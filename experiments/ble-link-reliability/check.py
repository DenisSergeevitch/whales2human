"""Retrospective BLE selection audit on frozen tables. No sound needed."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from math import fsum
from pathlib import Path

import numpy as np

PINS = {
    "windows.csv": "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49",
    "decisions.csv": "b66c666d5729c4b6f2b5a76f3235f9ffaa980175749de8ca4ad6b1d015878d46",
    "shortlist.csv": "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4",
    "exchange.csv": "d6e9da4e33ef8d7473e3acee2057bc0d2a2ded5f16f5d93ce2b01ac97d31fbf5",
}
# SHA-256 of the unbroken 228 digits in T-3063 issuecomment-8090296658.
LABELS = "a96d864813942699a4498a8e98824dd0843f9072483bded76ffabe621b22aa47"


def key(r):
    return r["A"], r["B"], int(r.get("m", r.get("minute")))


def table(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError("input version: " + name)
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    result = {key(r): r for r in rows}
    assert len(result) == len(rows)
    return result


def load(root):
    original, regroup, short, exchange = [table(root, name) for name in PINS]
    candidates = {k for k, r in original.items() if r["cand"] == "True"}
    linked = {k for k, r in original.items() if r["full"] == "True"}
    assert len(original) == 570 and len(candidates) == 228 and len(linked) == 143
    assert set(regroup) == candidates and list(regroup) == list(exchange)
    assert set(short) <= linked and len(short) == 17
    labels = [int(r["raw"]) for r in regroup.values()]
    second = labels.copy()
    # T-3238 issuecomment-8088535749. First data row = 1.
    for value, indices in [(1, [60, 67, 117, 159, 183]), (0, [100, 106, 128, 170, 171, 208, 210])]:
        for i in indices:
            assert second[i-1] == 1-value
            second[i-1] = value
    assert hashlib.sha256("".join(map(str, second)).encode("ascii")).hexdigest() == LABELS
    assert sum(second) == 94 + 59 and sum(v for k, v in zip(regroup, second) if k in linked) == 94
    result, file_day = [], {}
    for (k, decision), alt in zip(regroup.items(), second):
        r = original[k]
        a, b, m = k
        dt = datetime.strptime(a, "%Y%m%dT%H%M%SZ") + timedelta(seconds=m*60-51)
        assert dt.strftime("%Y-%m-%dT%H:%M:%SZ") == r["start_utc"] == decision["utc"] == exchange[k]["utc"]
        assert dt.strftime("%Y%m%d") == r["day"]
        assert int(decision["original"]) == int(k in linked)
        assert exchange[k]["raw_old"] == decision["raw"]
        if k in short:
            assert short[k]["utc"] == r["start_utc"]
        if not r["d_ms"]:
            continue
        for pair in [("A", a), ("B", b)]:
            assert file_day.setdefault(pair, r["day"]) == r["day"]
        assert k in linked and r["multi"] in ("True", "False")
        unique = r["multi"] == "False"
        raw, tab = [decision[name] == "1" for name in ("raw", "regrouped_table")]
        result.append(dict(day=r["day"], pair=(a, b), utc=r["start_utc"],
                           old=abs(float(r["d_ms"])-float(r["pred_fit"])),
                           x=float(r["local_x"]), y=float(r["local_y"]), z=1.5*float(r["d_ms"]),
                           primary=unique and raw and tab, other=bool(unique and alt and tab),
                           unique=unique, raw=raw, table=tab, shortlist=k in short))
    assert len(result) == sum(bool(r["d_ms"]) for r in original.values()) == 141
    return result


def errors(rows):
    counts = Counter(r["day"] for r in rows)
    x = np.array([[r["x"], r["y"]] for r in rows])
    z = np.array([r["z"] for r in rows])
    w = np.array([1/counts[r["day"]] for r in rows])
    residual = np.empty(len(rows))
    for day in sorted(counts):
        train = np.array([r["day"] != day for r in rows])
        scale = np.sqrt(w[train])
        fit, _, rank, _ = np.linalg.lstsq(x[train]*scale[:, None], z[train]*scale, rcond=None)
        if rank < 2:
            raise SystemExit("Inconclusive: rank below two")
        # Independent normal equations in scalars.
        def dot(a, b):
            return fsum(r[a]*r[b]/counts[r["day"]] for r in rows if r["day"] != day)
        xx, xy, yy, xz, yz = [dot(a, b) for a, b in ["xx", "xy", "yy", "xz", "yz"]]
        direct = np.array([xz*yy-yz*xy, yz*xx-xz*xy]) / (xx*yy-xy**2)
        np.testing.assert_allclose(fit, direct, rtol=0, atol=1e-8)
        residual[~train] = abs(x[~train] @ fit - z[~train])
    return residual


def score(rows, err, flag, verbose=False):
    # Every mixed file pair gets one difference. Average per date first.
    by_day = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rows):
        by_day[r["day"]][r["pair"]].append(i)
    p = np.array([r[flag] for r in rows])
    miss = err > 43
    loss = np.column_stack([miss, err/1.5])
    daily, mixed = [], 0
    if verbose:
        print(flag, "date pairs mixed pass_miss/n reject_miss/n mixed_pass mixed_reject gap gap_ms")
    for day, pairs in sorted(by_day.items()):
        pairscores = []
        idx = np.array([i for group in pairs.values() for i in group])
        for group in pairs.values():
            if 0 < p[group].sum() < len(group):
                pairscores.append(np.r_[loss[group][p[group]].mean(0), loss[group][~p[group]].mean(0)])
        shown = "-"
        if pairscores:
            keep, a, reject, b = np.mean(pairscores, axis=0)
            gap = reject - keep
            daily.append([keep, reject, gap, b-a])
            mixed += len(pairscores)
            shown = f"{keep:.4f} {reject:.4f} {gap:+.4f} {b-a:+.3f}"
        if verbose:
            print(day, len(pairs), len(pairscores), ratio(miss[idx], p[idx]),
                  ratio(miss[idx], ~p[idx]), shown)
    avg = np.mean(daily, axis=0) if daily else [float("nan")]*4
    wins = sum(d[2] > 0 for d in daily)
    totals = (ratio(miss, p), ratio(miss, ~p), mixed, len(daily), wins)
    return (*totals, *avg)


def ratio(miss, keep):
    return f"{sum(miss & keep)}/{sum(keep)}"


def coverage(rows, err, flag):
    # Post-score breakdown. The original published predictions are used
    # only to check the nominal replay, never as predictors or screens.
    np.testing.assert_allclose(err/1.5, [r["old"] for r in rows], rtol=0, atol=1e-7)
    groups = defaultdict(lambda: [[], []])
    for r, e in zip(rows, err):
        groups[r["pair"]][int(r[flag])].append(e > 43)
    mixed = [pair for pair in groups.values() if all(pair)]
    differ = sum(sum(a)*len(b) != sum(b)*len(a) for a, b in mixed)
    print(flag, "unmatched pairs", len(groups)-len(mixed), "mixed pairs with unequal rates", differ)
    for cls in (1, 0):
        subset = [m for pair in mixed for m in pair[cls]]
        print("  mixed only", "pass" if cls else "reject", f"{sum(subset)}/{len(subset)}")


def show(label, values):
    print(label, *values[:5], *(f"{v:.5f}" for v in values[5:]))


def synthetic():
    # Within day one, two mixed pairs with gaps +1 and 0. Day two gives -1.
    rows, err = [], []
    for day, pair, good, bad in [(1, 1, [0]*3, [60]), (1, 2, [0], [0]),
                                 (1, 3, [60], []), (2, 4, [60], [0, 0])]:
        for flag, values in [(True, good), (False, bad)]:
            for value in values:
                rows.append(dict(day=day, pair=pair, primary=flag))
                err.append(value)
    out = score(rows, np.array(err), "primary")
    assert out == ("2/6", "1/4", 3, 2, 1, .5, .25, -.25, -10.)


def run(root):
    synthetic()
    rows = load(root)
    days = sorted({r["day"] for r in rows})
    print("570 windows, 228 candidates, 143 linked, 141 contrasts",
          len({r["pair"] for r in rows}), "file pairs", len(days), "dates")
    print("Second list checked. Changed memberships", sum(r["primary"] != r["other"] for r in rows))
    err = errors(rows)
    mae = np.mean([np.mean([e/1.5 for r, e in zip(rows, err) if r["day"] == d]) for d in days])
    assert round(mae, 3) == 21.658
    print(f"Equal-date held error {mae:.3f} ms")
    summaries = {}
    for f in ["primary", "other", "unique", "raw", "table", "shortlist"]:
        summaries[f] = score(rows, err, f, f in ("primary", "other"))
    print("flag pass_miss/n reject_miss/n mixed_pairs dates positive mixed_pass mixed_reject gap gap_ms")
    for f, stats in summaries.items():
        show(f, stats)
    for f in ["primary", "other"]:
        omitted = []
        print(f, "remove date, same columns")
        for day in days:
            sub = [r for r in rows if r["day"] != day]
            omitted.append(score(sub, errors(sub), f))
            show(day, omitted[-1])
        _, _, pairs, dates, wins, _, _, gap, _ = summaries[f]
        enough = pairs >= 5 and dates >= 3 and min(s[3] for s in omitted) >= 2
        success = gap >= .10 and 2*wins > dates and min(s[7] for s in omitted) > 0
        print(f, "inconclusive" if not enough else "passed" if success else "failed")
        worst = sorted((-e/1.5, r["utc"]) for r, e in zip(rows, err) if r[f])
        if worst:
            print(f, "largest pass error", worst[0][1], f"{-worst[0][0]:.3f} ms")
    print("Post-score coverage and pred_fit cross-check")
    for f in ["primary", "other"]:
        coverage(rows, err, f)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
