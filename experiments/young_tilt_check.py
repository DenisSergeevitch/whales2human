"""Independent T-287 recount. No imports from the scorer. Run after verified replay."""
import csv
import sys
from decimal import Decimal as D
from itertools import combinations, product
from math import degrees, dist, floor
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

# Fixed offset bins from the acoustic inventory, before movement scoring.
PAIRS = [("119a", "119b", 1870), ("078a", "078c", 2467), ("090a", "090b", 1450),
         ("091a", "091b", 2000), ("133a", "133b", 109)]
IDS = dict(zip("119a 119b 078a 090a 090b 091a 091b 133a".split(),
               (6052, 5759, 5151, 5560, 5151, 5759, 5726, 5987)))


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = dict(enumerate(csv.DictReader(f), 2))
    for row in data.values():
        row["tag"] = row["REC"][2:6]
        t = D(row["TsTo"])
        if row["tag"] == "133a" and "Tag" not in row:
            t -= D("7446.3355")
        row["time"] = [t]
        for j in range(1, int(row["nClicks"])):
            gap = D(row["ICI%d" % j])
            if gap <= 0:
                break
            row["time"].append(row["time"][-1] + gap)
    return data


def collisions(rows, key):
    x = rows[key]
    for i, y in rows.items():
        if x["tag"] != y["tag"] or i == key or y["time"][0] > x["time"][2]:
            continue
        for n, t in enumerate(x["time"][:3], 1):
            for j, u in enumerate(y["time"], 1):
                if u <= x["time"][2] and abs(t - u) <= D(".002"):
                    ipi = None
                    if "Tag" in x:
                        ipi = x[f"IPI{n}"] == y[f"IPI{j}"]
                    yield (key, n, i, j, float(abs(t - u) * 1000), ipi)


def recount(rows, left, right, delta):
    # Search only within the known second. Confirm uniqueness before checking roles.
    views = {}
    for tag in (left, right):
        views[tag] = [i for i, r in rows.items() if r["tag"] == tag and
                      min(D(r["ICI1"]), D(r["ICI2"])) >= D(".015")]
    used = set()
    for i, j in product(views[left], views[right]):
        x, y = rows[i], rows[j]
        rel = x["time"][0] - y["time"][0] - delta
        if not D("-.5") <= rel < D(".5"):
            continue
        if any(abs(D(x[k]) - D(y[k])) > D(".001") for k in ("ICI1", "ICI2")):
            continue
        assert not used.intersection((i, j))
        used.update((i, j))
        if (x["Whale"] == "1") == (y["Whale"] == "1"):
            continue
        a, b = (i, j) if x["Whale"] == "1" else (j, i)
        if rows[a]["tag"] not in IDS:
            continue
        assert int(rows[a]["IDN"]) == IDS[rows[a]["tag"]] and D(rows[a]["Focal"]) == 1
        assert int(rows[b]["IDN"]) == 0 and D(rows[b]["Focal"] or "0") == 0
        # Conservative all-day exclusion, including similar calls in distant bouts.
        caller = rows[a]
        if any(other["Whale"] == "1" and other["tag"][:3] == x["tag"][:3]
               and other["tag"] != caller["tag"] and other["nClicks"] == caller["nClicks"]
               and all(abs(D(other[f"ICI{k}"]) - D(caller[f"ICI{k}"])) < D(".002")
                       for k in range(1, int(caller["nClicks"]))) for other in rows.values()):
            print("excluded full match", a, b)
            continue
        shared = list(collisions(rows, a)) + list(collisions(rows, b))
        if right == "078c" and shared:
            print("S19A shared (row, click, other row, click, ms, same IPI)", shared)
        yield a, b, "shared" if shared else "case"


def estimate(a, b, data, starts):
    def measure(z, t):
        d = data[z]
        rate = D(str(d["fs"]))
        i, j = floor((t - 1) * rate) + 1, floor(t * rate) + 1
        assert 0 < i < j <= len(d["p"])
        return median(d["p"][i:j]), degrees(median(d["pitch"][i:j]))

    def state(tag, t):
        p, u = measure(tag, t)
        q, v = measure(tag, t - 4)
        n = sum(t - 10 < s <= t for s in starts[tag])
        return [p / 10, u / 10, (p - q) / 4, (u - v) / 10, n / 5]

    x, y = a["tag"], b["tag"]
    s, t = a["time"][0], b["time"][2]
    onset = b["time"][0]
    current = state(x, s) + state(y, t)
    past = [(dist(current, state(x, s - lag) + state(y, t - lag)), lag)
            for lag in range(10, 181, 5)]
    change = median(measure(y, t - k + 4)[1] - measure(y, t - k)[1]
                    for _, k in sorted(past)[:5])
    P, B = measure(x, s)[1], measure(y, t)[1]
    H = B + change
    F = (P + 3 * H) / 4
    z = float(t - onset)
    Q = H + (P - H) / (2 + 5 * z)
    Y = measure(y, t + 4)[1]
    closer = abs(measure(y, onset)[1] - P) < abs(measure(y, onset - 4)[1] - P)
    return [z, P, B, H, F, Q, Y, Q - Y, abs(F - Y) - abs(Q - Y), int(closer)]

def best_errors(values):
    # LP variables are one weight per distinct span and one absolute error per case.
    spans = sorted(set(v[0] for v in values))
    k, n = len(spans), len(values)
    c = [0] * k + [1 / n] * n
    M = np.zeros((2 * n + k - 1, k + n))
    rhs = np.zeros(len(M))
    for i, (z, p, _, h, _, _, y, *_) in enumerate(values):
        for j, sign in enumerate([1, -1]):
            M[2*i+j, spans.index(z)] = sign * (p - h)
            M[2*i+j, k+i] = -1
            rhs[2*i+j] = sign * (y - h)
    for j in range(k - 1):
        M[2*n+j, j:j+2] = (-1, 1)
    bounds = [(0, 1)] * k + [(0, None)] * n
    for tied in (True, False):
        result = linprog(c, M, rhs, M[2*n:] if tied else None,
                         rhs[2*n:] if tied else None, bounds=bounds)
        assert result.success
        yield round(result.fun, 6)


def diagnostics(rows, keys, values):
    z, p, b, h, f, q, y = np.array(values).T[:7]
    print("below 400 ms", int(sum(z < .4)), "of", len(z))
    fork = np.array([rows[i]["IDN"] == "5151" for i, _ in keys])
    if fork.any():
        fixed, pace = abs(f - y)[fork], abs(q - y)[fork]
        print("Fork", len(fixed), "spans", z[fork].min(), z[fork].max(),
              "MAE fixed and pace", fixed.mean(), pace.mean(), "wins", sum(pace < fixed))
    print("outside +/-90 H, fixed, pace", [int(sum(abs(v) > 90)) for v in (h, f, q)])
    for name, base in [("clip output", h), ("clip history", np.clip(h, -90, 90)),
                       ("last only", b)]:
        mae = []
        for w in (.25, 1 / (2 + 5 * z)):
            pred = np.clip(base + w * (p - base), -90, 90)
            mae.append(np.mean(abs(y - pred)))
        print(name, "fixed, pace, saving", *(round(v, 6) for v in [*mae, mae[0] - mae[1]]))
    if rows[keys[0][1]]["tag"] in {"078c", "133b"}:
        ipi = np.array([[[float(rows[v][f"IPI{k}"]) for k in (1, 2, 3)]
                         for v in pair] for pair in keys])
        print("IPI min, max, largest difference", ipi.min(), ipi.max(),
              abs(ipi[:, 0] - ipi[:, 1]).max())
        for rec in sorted({rows[j]["REC"] for i, j in keys}):
            group = [v for (i, j), v in zip(keys, values) if rows[j]["REC"] == rec]
            print(rec, len(group), "saving", mean(v[8] for v in group))


def check(root, files):
    R, S = read(root / "roles.csv"), read(root / "marks.csv")
    seen, rotations, savings = {}, [], {}
    for path in files:
        for line in path.read_text().splitlines():
            if line.startswith(("case ", "shared ")):
                label, a, b, u, v, x, y, *nums = line.split()
                key = int(a), int(b), label
                assert key not in seen
                seen[key] = int(u), int(v), x, y, list(map(float, nums))
    for x, y, delta in PAIRS[:3 if len(files) == 1 else 5]:
        data = {t: loadmat(next(root.glob(f"sw*_{t}prh*.mat")), squeeze_me=True,
                           variable_names=["pitch", "fs", "p"]) for t in (x, y)}
        starts = {t: [r["time"][0] for r in R.values() if r["tag"] == t] for t in data}
        values, extra, keys = [], [], []
        for i, j, label in recount(R, x, y, delta):
            u, v, a, b, expected = seen.pop((i, j, label))
            assert [R[i]["tag"], R[j]["tag"]] == [a, b]
            for n, m in [(i, u), (j, v)]:
                assert (R[n]["REC"], R[n]["Whale"]) == (S[m]["REC"], S[m]["Whale"])
                assert max(abs(r - s) for r, s in zip(R[n]["time"][:3],
                                                     S[m]["time"][:3])) < D(".000003")
            hits = list(collisions(S, u)) + list(collisions(S, v))
            if y == "078c" and hits:
                print("S01 shared", hits)
            actual = estimate(R[i], R[j], data, starts)
            np.testing.assert_allclose(actual, expected, rtol=0, atol=6e-8)
            if label == "case":
                keys.append((i, j))
                values.append(actual)
            else:
                extra.append(actual)
        diagnostics(R, keys, values)
        savings[y] = mean(row[8] for row in values)
        print(x, y, len(values), "clean", len(extra), "disputed, savings",
              round(savings[y], 6), "LP constant and monotone", *best_errors(values))
        if y in ("078c", "133b"):
            z, p, _, h, _, _, target = np.array(values).T[:7]
            rotations.append([np.mean(abs(target - h - (p - h) / (2 + 5 * np.roll(z, j))))
                              for j in range(len(z))])
            all_means = [mean(row[8] for row in values + list(group))
                         for k in range(len(extra) + 1) for group in combinations(extra, k)]
            print("subset range", min(all_means), max(all_means))
    assert not seen, "unexpected forecasts"
    if len(files) == 2:
        null = [mean(p) for p in product(*rotations)]
        print("young rotation tail", sum(z <= null[0] + 1e-9 for z in null), "/", len(null))
        for omit in [None, *savings]:
            young, adult = (mean(s for t, s in savings.items() if t != omit
                                 and (t in {"078c", "133b"}) == flag) for flag in (True, False))
            print("omit", omit, "young, adult, difference", young, adult, young - adult)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (3, 4):
        sys.exit("Use python -I young_tilt_check.py ROOT DEV [LATER] without -O")
    check(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]])
