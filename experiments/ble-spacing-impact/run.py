import csv, hashlib, sys
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.optimize import linprog
from datetime import datetime, timedelta
from statistics import median

root = Path(sys.argv[1])


def pinned(name, digest):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


def records(name, digest):
    with pinned(name, digest).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


panel = records(
    "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
)
assert len(panel) == 570

DECISIONS = records(
    "decisions.csv", "42b62ce693707a4fa57bc169dad157447312f6acb6849683758b0c4390d4bd43"
)
SHORT = records(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
TILT = records(
    "vertical.csv", "0ca596154dc99b459938bbad3167e38e8910067aa5306f90eecb2e97e2b68d02"
)
ALIAS = pinned(
    "november-aliases.txt",
    "52a5080615954f7ad09d21874ca07acbbf960f666057ae004981b7198907e82a",
)
CUT = "20191105"
SUSPECT = ("20191105T184618Z", "20191105T183956Z")
# Horizontal lengths and B-frame positions from T-3617, rounded to mm.
main = {
    "reference": (280, 280),
    "rounded": (281, 281),
    "simple": (277.441, 319.391),
    "both": (275.679, 302.209),
}
turns = {
    "simple": ((122.830, 248.770), (151.257, 281.304)),
    "both": ((124.322, 246.055), (138.649, 268.527)),
}
W = {r["start_utc"]: r for r in panel}
D = {r["utc"]: r for r in DECISIONS}
S = {r["utc"] for r in SHORT}
assert len(W) == len(TILT) == len({r["utc"] for r in TILT}) == 570
assert (
    set(D) == {t for t, r in W.items() if r["cand"] == "True"}
    and len(D) == len(DECISIONS) == 228
)
assert len(S) == len(SHORT) == 17
for r in TILT + DECISIONS + SHORT:
    v = W[r["utc"]]
    assert (r["A"], r["B"], r["m"]) == (v["A"], v["B"], v["minute"])
for t, v in W.items():
    dt = datetime.strptime(v["A"], "%Y%m%dT%H%M%SZ") + timedelta(
        seconds=int(v["minute"]) * 60 - 51
    )
    assert (
        dt.strftime("%Y%m%d") == v["day"] == v["A"][:8]
        and dt.strftime("%Y-%m-%dT%H:%M:%SZ") == t
    )


def required(d):
    return max(0, 0.75 * (abs(float(d)) - 10))


def passing(d, L):
    return abs(float(d)) <= 2 * L / 1.5 + 10


def late(t):
    return W[t]["day"] >= CUT


def anomaly_bins():
    bins = {}
    for line in ALIAS.read_text().splitlines():
        bits = line.split()
        if line.startswith("2019-"):
            t = bits[0]
            assert (W[t]["A"], W[t]["B"]) == SUSPECT
            bins[t] = []
        elif len(bits) == 4 and bits[0].isdigit():
            assert abs(required(bits[1]) - float(bits[2])) <= 0.000501
            bins[t].append(float(bits[1]))
    assert len(bins) == 2 and all(
        len(v) == 5 and abs(median(v) - float(W[k]["d_ms"])) < 1e-7
        for k, v in bins.items()
    )
    return bins


def filters():
    bins = anomaly_bins()
    for t, v in bins.items():
        print(
            "anomaly",
            t,
            "min L from minute, easiest and hardest bin (m)",
            *[
                f"{x:.4f}"
                for x in (
                    required(W[t]["d_ms"]),
                    min(map(required, v)),
                    max(map(required, v)),
                )
            ],
        )
    flags = ["bounded", "pre_veto", "accepted", "depth"]
    fields = ["old_ms", "new_ms", "raw_old_ms", "raw_new_ms"]
    numeric = {t: r["d_ms"] for t, r in W.items() if r["d_ms"]}
    print(
        "linked numeric missing",
        sum(bool(r["group"]) for r in panel),
        len(numeric),
        sum(bool(r["group"]) and not r["d_ms"] for r in panel),
    )
    print("T-3239 numeric counts", *[sum(bool(r[k]) for r in TILT) for k in fields])
    print("scenario early late", *flags, "numeric", *fields, "bins")
    scenarios = dict(main)
    for shift in [-43, 43, -75, 75]:
        scenarios[f"edge{shift:+d}"] = (277.441, 277.441 + shift)
    out = []
    for tag, L in scenarios.items():
        scores = {k: set() for k in flags + ["numeric"] + fields + ["bins"]}
        for t, r in D.items():
            w = W[t]
            full = w["triple10"] == "True"
            assert full == bool(int(r["triple10"]))
            bound = full and passing(w["d_ms"], L[late(t)])
            pre = bound and r["agreement"] == "1"
            accepted = pre and r["tail_clear"] == "1"
            for name, b in zip(
                flags, (bound, pre, accepted, accepted and w["order"] == "True")
            ):
                if tag == "reference":
                    assert int(b) == int(r[name]), (name, t)
                if b:
                    scores[name].add(t)
        scores["numeric"] = {t for t, d in numeric.items() if passing(d, L[late(t)])}
        for k in fields:
            scores[k] = {
                v["utc"] for v in TILT if v[k] and passing(v[k], L[late(v["utc"])])
            }
        scores["bins"] = {
            f"{t}/eligible{j + 1}"
            for t, v in bins.items()
            for j, d in enumerate(v)
            if passing(d, L[1])
        }
        print(tag, *[f"{v:.3f}" for v in L], *map(len, scores.values()))
        if tag == "reference":
            assert scores["accepted"] == S
            assert {r["utc"] for r in SHORT if r["depth_order_pass"] == "1"} == scores[
                "depth"
            ]
            reference = scores
        for k, group in scores.items():
            for t in sorted(group ^ reference[k]):
                out.append([tag, k, t, int(t in group)])
    with (root / "changes.csv").open("w") as h:
        w = csv.writer(h, lineterminator="\n")
        w.writerow(["scenario", "gate", "UTC_or_eligible_bin_in_time_order", "passes"])
        w.writerows(out)
    for era in (False, True):
        needs = [(required(numeric[t]), t) for t in S if late(t) == era]
        m, t = max(needs)
        print(
            "late",
            era,
            "shortlisted",
            len(needs),
            "binding UTC",
            t,
            "min spacing m",
            f"{m:.6f}",
        )


rows = sorted(
    (r for r in panel if r["d_ms"]), key=lambda r: (r["A"], r["B"], int(r["minute"]))
)
for r in rows:
    dt = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ") + timedelta(
        seconds=int(r["minute"]) * 60 - 51
    )
    assert dt.strftime("%Y%m%d") == r["day"]
pairs = [(r["A"], r["B"]) for r in rows]
pairs_unique = sorted(set(pairs))
pday = np.array([a[:8] for a, b in pairs_unique])
n = Counter(pairs)
P = np.array([pairs_unique.index(k) for k in pairs])
dates = np.array([r["day"] for r in rows])
uniq = np.unique(dates)
# A given day, file pair and within-pair minute receive nested equal weights.
weights = np.array([1 / (n[k] * sum(pday == k[0][:8])) for k in pairs])
assert all(abs(weights[dates == d].sum() - 1) < 1e-10 for d in uniq)
X = np.array([[float(r[k]) for k in ("local_x", "local_y")] for r in rows])
y = np.array([1.5 * float(r["d_ms"]) for r in rows])
rad = np.radians(np.arange(3600) / 10)
U = np.stack([np.cos(rad), np.sin(rad)])
project = X @ U
start = np.flatnonzero(np.r_[True, np.diff(P) > 0])
assert np.array_equal(P[start], np.arange(len(start)))

late_row = dates >= CUT
late_pair = pday >= CUT
assert len(uniq) == 9 and len(rows) == 141 and len(n) == 60
assert np.array_equal(late_row, late_pair[P])


def geometry(L, scenario, mode, turn=0.0):
    # Shift only the late orientations. The early grid remains unchanged.
    Xlate = X[late_row]
    theta = rad + np.deg2rad(turn)
    prediction = project * L[0]
    prediction[late_row] = L[1] * (Xlate @ np.array([np.cos(theta), np.sin(theta)]))
    err = abs(prediction - y[:, None])
    hits = np.maximum.reduceat(err, start, axis=0) <= 43 + 1e-9
    byepoch = mode == "separate"
    best = (
        sum(int(hits[late_pair == i].sum(0).max()) for i in [True, False])
        if byepoch
        else int(hits.sum(0).max())
    )
    total = 0
    losses = []
    failed = []
    for d in uniq:
        test = dates == d
        hold = pday == d
        train = (~test) & ((late_row == (d >= CUT)) if byepoch else True)
        assert len(np.unique(dates[train])) >= 2
        idx = int((weights[train] @ err[train]).argmin())
        total += int(hits[hold, idx].sum())
        losses.append(weights[test] @ err[test, idx] / 1.5)
        for z in np.flatnonzero(hold):
            assert hits[z, idx] == all(err[P == z, idx] <= 43 + 1e-9)
            if not hits[z, idx]:
                failed.append(pairs_unique[z][0])
    print(scenario, mode, f"{turn:.4f}", best, total, f"{np.mean(losses):.3f}", *failed)
    if scenario == "reference" and mode == "shared":
        assert (best, total, round(float(np.mean(losses)), 3)) == (57, 57, 15.930)


def projections():
    print(
        "scenario orientation turn_deg best_pairs held_pairs equal_date_MAE_ms failed_A_starts"
    )
    for tag, L in main.items():
        geometry(L, tag, "shared")
        geometry(L, tag, "separate")
        if tag in turns:
            a, b = turns[tag]
            size = abs(np.degrees(np.arctan2(b[1], b[0]) - np.arctan2(a[1], a[0])))
            for angle in [size, -size]:
                geometry(L, tag, "relative", angle)
    # A descriptive bound, allowing each minute to use its own angle.
    for j, k in enumerate(pairs):
        if k == SUSPECT:
            r = np.linalg.norm(X[j])
            print(
                "post hoc necessary projected L (m)",
                rows[j]["start_utc"],
                f"{max(0, abs(y[j]) - 43) / r:.3f}",
            )


def excess(take, label):
    # max absolute error minus 43 m, with no restriction on length.
    x = X[take]
    assert np.linalg.matrix_rank(x) == 2
    g = np.vstack([x, -x])
    h = np.r_[y[take], -y[take]] + 43
    fit = linprog(
        [0.0, 0.0, 1.0],
        A_ub=np.c_[g, -np.ones(len(g))],
        b_ub=h,
        bounds=(None, None),
        method="highs-ds",
    )
    assert fit.success
    slack = fit.fun
    # Feasible primal plus nonnegative dual witness certify the minimum.
    cert = -fit.ineqlin.marginals
    assert abs(max(abs(x @ fit.x[:2] - y[take])) - 43 - slack) < 1e-6
    assert (
        min(cert) >= -1e-9
        and abs(cert.sum() - 1) < 1e-8
        and max(abs(cert @ g)) < 1e-8
        and abs(cert @ h + slack) < 1e-6
    )
    print("excess m", label, take.sum(), f"{slack:.4f}")
    return slack


def sensitivity():
    rest = np.array([k != SUSPECT for k in pairs])
    for label, keep in [("all", np.ones(len(P), bool)), ("without-pair", rest)]:
        baseline = excess(keep, label)
        if label == "without-pair":
            assert round(baseline, 2) == 121.59
        early = excess(keep & ~late_row, label + " early")
        late = excess(keep & late_row, label + " late")
        assert max(early, late) <= baseline + 1e-6


if __name__ == "__main__":
    assert passing(110, 75) and not passing(-110.01, 75)
    filters()
    projections()
    sensitivity()
