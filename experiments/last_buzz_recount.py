"""Independent recount of the frozen last-buzz verdict (separately written; csv module + Newton steps).

python3 -I experiments/last_buzz_recount.py DIR
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

PIN = {"buzz_events.csv": "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a",
       "buzz_features.csv": "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"}


def rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN[path.name]:
        raise SystemExit("bad checksum " + path.name)
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def num(s):
    return float(s) if s not in ("", "nan", "NaN", None) else math.nan


def build(raw, who, dep, vz):
    dives = defaultdict(list)
    for r in raw:
        dives[(r[who], r["dive_id"])].append(r)
    out = []
    for (w, dv), rs in dives.items():
        rs.sort(key=lambda r: int(r["buzz_order_in_dive"]))
        top = int(rs[-1]["buzz_order_in_dive"])
        deepest = None
        for r in rs:
            d = num(r[dep])
            rel = 0.0 if deepest is None else d - deepest
            # pandas cummax skips NaN; mirror that by ignoring missing depths for the running maximum
            if not math.isnan(d):
                deepest = d if deepest is None else max(deepest, d)
            elif deepest is not None:
                rel = math.nan
            feat = [math.log(int(r["buzz_order_in_dive"])), d, rel, num(r[vz]),
                    num(r["vertical_direction_before"]), math.log(num(r["buzz_duration_s"])),
                    num(r["median_click_rate_hz"])]
            out.append((w, feat, 1.0 if int(r["buzz_order_in_dive"]) == top else 0.0))
    return [o for o in out if not any(math.isnan(v) for v in o[1])]


def fit(data, k):
    X = np.array([o[1][:k] for o in data]); y = np.array([o[2] for o in data])
    cnt = defaultdict(int)
    for o in data:
        cnt[o[0]] += 1
    w = np.array([1.0 / (len(cnt) * cnt[o[0]]) for o in data])
    mu = X.mean(0); sd = X.std(0)
    Z = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    pen = np.diag([0.0] + [2 * 0.01] * k)
    b = np.zeros(k + 1)
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (w * (p - y)) + pen @ b
        H = (Z * (w * p * (1 - p))[:, None]).T @ Z + pen
        step = np.linalg.solve(H, g)
        b -= step
        if np.abs(step).max() < 1e-12:
            break
    return mu, sd, b


def score(model, data, k):
    mu, sd, b = model
    res = defaultdict(list)
    for w, f, y in data:
        z = (np.array(f[:k]) - mu) / sd
        p = 1 / (1 + math.exp(-(b[0] + z @ b[1:])))
        p = min(max(p, 1e-6), 1 - 1e-6)
        res[w].append(-(y * math.log(p) + (1 - y) * math.log(1 - p)))
    return {w: sum(v) / len(v) for w, v in res.items()}


def main():
    d = Path(sys.argv[1])
    dev = build(rows(d / "buzz_events.csv"), "individual_id", "avg_depth_m", "pre_buzz_vertical_velocity_m_s")
    test = build(rows(d / "buzz_features.csv"), "unit_id", "depth_mean_m", "pre_buzz_vertical_speed_mps")
    print("dev complete", len(dev), "last", int(sum(o[2] for o in dev)))
    print("test complete", len(test), "last", int(sum(o[2] for o in test)), "tags", len({o[0] for o in test}))
    lb = score(fit(dev, 5), test, 5)
    lf = score(fit(dev, 7), test, 7)
    gains = {w: lb[w] - lf[w] for w in lb}
    for w in sorted(gains):
        print(w, round(lb[w], 4), round(lf[w], 4), round(gains[w], 4))
    g = np.array([gains[w] for w in sorted(gains)])
    rng = np.random.default_rng(20261222)
    boot = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(10000)])
    lo = np.percentile(boot, 2.5)
    share = (g > 0).mean()
    print(f"mean gain {g.mean():+.6f}  lower {lo:+.6f}  positive {(g > 0).sum()}/{len(g)}")
    print("VERDICT:", "held" if (g.mean() > 0 and lo > 0 and share >= 0.6) else
          ("weakened" if g.mean() > 0 else "failed"))
    # Post hoc after review: recount the post hoc numbers and list excluded tags.
    keep = np.array([w != "U006" for w in sorted(gains)])
    gk = g[keep]
    rng = np.random.default_rng(20261222)
    bk = np.array([gk[rng.integers(0, len(gk), len(gk))].mean() for _ in range(10000)])
    print(f"post hoc without U006: gain {gk.mean():+.6f}  CI {np.percentile(bk, 2.5):+.6f} to "
          f"{np.percentile(bk, 97.5):+.6f}  positive {(gk > 0).sum()}/{len(gk)}")
    nb = {w: sum(1 for o in test if o[0] == w) for w in gains}
    ev = sum((lb[w] - lf[w]) * nb[w] for w in gains) / sum(nb.values())
    print(f"post hoc event-weighted gain {ev:+.6f}")
    raw = rows(d / "buzz_features.csv")
    allt = defaultdict(lambda: [0, set()])
    for r in raw:
        allt[r["unit_id"]][0] += 1
        allt[r["unit_id"]][1].add(r["dive_id"])
    kept = {o[0] for o in test}
    for w in sorted(allt):
        if w not in kept:
            print(f"excluded tag {w}: {allt[w][0]} buzzes, {len(allt[w][1])} dives, "
                  f"has_kinematics values {sorted({r['has_kinematics'] for r in raw if r['unit_id'] == w})}")
    print("U006 rows in raw file:", allt["U006"][0], "dives", sorted(allt["U006"][1]))


if __name__ == "__main__":
    main()
