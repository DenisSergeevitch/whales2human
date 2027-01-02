# One neighbour can enter the pooled course twice

In **at least 32 of 432** first-season forecasts, the same neighbour
track supplied earlier and recent movement to the exploratory
[pooled course in T-1522](../../discoveries/group-keeps-course.md).
The minimum comes from 18 forecast times in five recordings on
10 September and 6 October 2018. The two parts use different minute
indices. A second contribution does not imply twice the influence.
The exact effect on the published coefficient is unknown.
The [planned tests](../adeon/season-plan.md) did not use this pool.

## How to check it

[The forecast table](../adeon/season_tables.py#L35-L43) gives the
number of forecasts at each time but omits the target track indices.
[The other tables](../adeon/heading_tables.py#L34-L45) give eligible
pairs and minutes with finite speed. At minute k, a track contributes
to the earlier part if it has at least two such minutes with index
below k−4 in this recording. At minutes 2 and 4 there can be no
earlier part from the same file. Older recordings can only add terms.
The [code](../adeon/season_checks.py#L33-L48) also includes every
eligible neighbour with two usable minutes in the recent four.
[Each part](../adeon/heading.py#L57-L61) is [divided by its own
minute count](../adeon/earlier.py#L20-L25).

For each recording and forecast time, try all sets of target tracks
with as many members as there are forecasts. Track numbers are
local to a recording. Each target must have a recent fit and a
neighbour with a recent fit. The following conditions each force
a neighbour to contribute in both periods.

* Every eligible neighbour supplied earlier minutes.
* An eligible neighbour supplied earlier minutes and is itself
  a target at this time, so it also supplied recent minutes.

Count each target once. Take the smallest count at each time and
sum. Allowing even impossible target sets can only lower the bound.

For example, 600 seconds into AMAR508.20181006T150934Z.flac there
are two targets. Pairs are 0–1, 0–2, 1–2 and 1–3. Tracks 0 and 1
supplied earlier movement. A target of 2 or 3 can only use 0 or 1.
Otherwise the targets are 0 and 1, so each supplies both parts for
the other. Either way at least one forecast has a repeated track.

## Replay

Run from the repository root with Python 3. The script checks the
three original tables against b4fde0c60. No audio or extra packages
are needed.

```sh
python3 -IB - <<'PY'
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

def rows(table, digest):
    data = Path(f"experiments/adeon/season-{table}.csv").read_bytes()
    assert sha256(data).hexdigest() == digest
    return csv.DictReader(data.decode().splitlines())

def count(graph, early, targets):
    known = early.intersection(targets)
    return sum(graph[j] <= early or bool(graph[j] & known) for j in targets)

pairs = defaultdict(lambda: defaultdict(set))
for row in rows("pairs", "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0"):
    graph = pairs[row["recording"]]
    i, j = row["whale_a"], row["whale_b"]
    graph[i].add(j)
    graph[j].add(i)

minutes = defaultdict(set)
for row in rows("windows", "824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8"):
    minutes[row["recording"], row["whale"]].add(int(row["window"]))

forecasts = rows("forecasts", "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa")
issues = Counter((r["recording"], int(r["second"]) // 60) for r in forecasts)
forced = Counter()
by_day = Counter()
files = set()
for (file, k), n in issues.items():
    graph = pairs[file]
    early = {i for i in graph if sum(t < k-4 for t in minutes[file, i]) >= 2}
    least = min(count(graph, early, group) for group in combinations(graph, n))
    if least:
        forced[file, k] = least
        by_day[file.split(".")[1][:8]] += least
        files.add(file)
print(sum(forced.values()), "of", sum(issues.values()), "at", len(forced), "times in", len(files), "files")
print(sorted(by_day.items()))
PY
```

Expected output

```text
32 of 432 at 18 times in 5 files
[('20180910', 20), ('20181006', 12)]
```

27 December 2026 · @rocketmandrey with OpenAI Codex. [Original
study](https://github.com/DenisSergeevitch/whales2human/pull/1522)
and tables by @abarsegov. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
UNH and JASCO Applied Sciences, 2020, NOAA NCEI. Same Blake Escarpment
recordings. The original check under [plan e8dd3971d](https://github.com/rocketmandrey/whales2human/blob/e8dd3971d78c82dff79d4726356626f6908fcc49/experiments/course-pool/plan.md) enumerated
possible recent contributors. It gave the same minimum. This counts
forecast rows. The number of individual whales is unknown.

For the reconstruction mentioned on the result page, see the
[missing earlier files](../../theories/current/turn-forecast.md)
identified by @weals-theater. The threshold is in [564726b06](https://github.com/rocketmandrey/whales2human/blob/564726b0647895894ec764e169495b7506db047c/experiments/course-pool/rebuild-plan.md)
and the interval over runs of consecutive dates in [f64a91721](https://github.com/rocketmandrey/whales2human/blob/f64a91721018e0d525eb7307ed98a8b4d503b438/experiments/course-pool/history.txt#L48-L56).

## Which course is shared?

This separate sensitivity check keeps the repeated contributions in
place. In the half-strength simulation of [T-2289](../pooled-course-power.md)
by @Anarh2404, half the link came directly from current neighbours. The rest
came from the pool, which includes those same neighbours. The
[published 94.4%](../pooled-course-power.txt#L16) reproduces. The test counts how often the
interval for the last row lies wholly above zero. What a zero
means depends on the assumed background.

| Background at half strength | Original 1,297 rows | After removing overlap with own movement |
|---|---:|---:|
| Pooled course | 92.94% | 93.27% |
| Earlier course | 7.62% | 7.16% |

We used 10,000 paired simulations and 2,000 shared resamples of
54 station-days instead of 1,000 simulations and 400 resamples.
Both columns use the unrounded observed correlation for
calibration. With both backgrounds the recipient's own movement proved
too predictive. Its fitted slope, 1 in the observations, averaged
1.27 and 1.37. In a second check we removed the part predicted by
own movement from **all** planted terms before calibration. The
slopes then averaged 0.995 in both models. Scoring stayed the same.

**Why only 7%?** With the pool held fixed, a higher current speed
tends to go with a lower earlier speed. If the shared course comes
from earlier movement alone, even a whale that ignores its neighbours
gives a negative result in the last row. Half strength brings that
row back close to zero. A test against zero then misses the change
from −0.146 to +0.016.

After [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4273#pullrequestreview-6525484855), we independently checked
this on the same rows, removing the overlap with own movement as
in the right column above. These are simulations after scoring.

| Shared course | Row 3 mean without attention | At half strength | Direct share fitting row 3 (+0.0129) | Fitting row 2 (+0.0999) |
|---|---:|---:|---:|---:|
| Pool | +0.001 | +0.090 | 0.07 (0–0.32) | 0.01 (0–0.40) |
| Earlier course | −0.146 | +0.016 | 0.49 (0.36–0.63) | 0.47 (0.26–0.68) |

Without attention, the row 3 interval was wholly negative in
4,000 of 4,000 draws with the earlier course and 147 with the pool.
Row 2 controls for earlier movement, row 3 for the pool. Both
control for own movement. Parentheses give the shares in steps of
0.01 for which 2.5% to 97.5% of simulations fell at or below the
observed value. The central estimate matches the simulated mean
by linear interpolation. These are model-dependent ranges for the
direct term in a simulation. They do not measure the proportion of
whales that respond.

Fitting the pool on earlier and current movement alongside own
movement gives weights 0.85 and 0.31. Fitting next speed gives
0.63 and 0.24, close to three quarters of those weights.
The pool is only approximately a linear combination. Its residual
standard deviation is 19% of that left after own movement alone.
The same observations leave open whether current movement matters
directly or gives a fresher estimate of a drifting course. Earlier
tracks can even include the target.

<details>
<summary>Repeat the comparison on the original three seasons</summary>

Run from the root with Python 3.12 and NumPy 2.3.5. The
[original code](../pooled_course_power.py) checks both table hashes.
Only the generated outcomes change. Detection requires the lower
2.5th percentile above zero after controlling for the pooled course.
Counts below are out of 10,000. The last column is the mean slope
on the fitted prediction from own history alone.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB - <<'PY'
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path("experiments").resolve()))
from pooled_course_power import Rows, clip, load, res

day, x, old, now, pool, y = load()
test = Rows(day, x, old, now, pool)
own = y - res(y, x)
err = res(y, np.c_[x, old, now, pool])
target = test.r(y[:, None])[0, 0]
assert len(y) == 1297 and test.n == 54 and abs(target - .2251) < .00006
signs = np.random.default_rng(2289).choice([-1., 1.], (10000, test.n))

def calibrated(w):
    lo, hi = 0., 10.
    for _ in range(60):
        c = (lo + hi) / 2
        if test.r(clip(own + err + c*w)[:, None])[0, 0] < target:
            lo = c
        else:
            hi = c
    return lo*w

for adjusted in (False, True):
    p, o, m = [calibrated(res(w, x) if adjusted else w) for w in (pool, old, now)]
    for name, background in (("pool", p), ("older", o)):
        base = own + .5*(background + m)
        hits, slope = 0, 0.
        for block in np.split(signs, 25):
            z = clip(base[:, None] + err[:, None]*block.T[day])
            lo = test.low_high(z, 2, 2000, np.random.default_rng(1522))[0]
            hits += int((lo > 0).sum())
            slope += (own @ z).sum() / (own @ own)
        print(adjusted, name, hits, round(float(slope)/10000, 3))
PY
```

```text
False pool 9294 1.271
False older 762 1.374
True pool 9327 0.995
True older 716 0.995
```

</details>

<details>
<summary>Check the result without attention and invert the two rows</summary>

Use the same environment and thread limits as above. This separate
calculation reads the two tables directly. At each station-day it
sums the products for each sign of the residual before combining
days. The sign draws are shared across the grid. For the interval
below zero it resamples station-days 1,000 times, holding spreads
fixed as in [T-2289](../pooled_course_power.py).

```sh
python3 -IB - <<'PY'
import csv
import hashlib
from pathlib import Path
import numpy as np

rows = []
for table, digest in [
    ("season", "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa"),
    ("later", "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b")]:
    data = Path(f"experiments/adeon/{table}-forecasts.csv").read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    rows.extend(csv.DictReader(data.decode().splitlines()))

def col(k):
    return np.array([float(r[k]) for r in rows])

def limit(a):
    return a.clip(-2.5, 2.5)

def remainder(X, z):
    return z - X @ (np.linalg.pinv(X) @ z)

_, day = np.unique([r["station_day"] for r in rows], return_inverse=True)
D = np.eye(day.max()+1)[day]
own = limit(np.stack([col("own_last"), col("own_mean")], axis=1))
M = limit(sum(col("neighbours_"+u)*col("axis_"+u) for u in "xy"))
O, P, Y = (limit(col(k)) for k in ("older", "pooled", "next"))
plain = Y - remainder(own, Y)
e = remainder(np.c_[own, O, M, P], Y)

def score(X, y):
    a, b = remainder(X, M), remainder(X, y)
    return np.mean(a*b)/(a.std()*b.std())

def term(w):
    v = remainder(own, w)
    left, right = 0., 10.
    for _ in range(55):
        mid = (left + right)/2
        if score(own, limit(plain + mid*v + e)) >= score(own, Y):
            right = mid
        else:
            left = mid
    return left*v

direct = term(M)
signs = np.random.default_rng(1).choice([-1, 1], (4000, D.shape[1]))
bags = np.random.default_rng(1522).multinomial(54, np.ones(54)/54, size=1000)
grid = np.arange(101)/100
print(len(Y), D.shape[1], "observed", *(round(float(score(Z, Y)), 4)
      for Z in (own, np.c_[own, O], np.c_[own, P])))
for name, w in [("pool", P), ("earlier", O)]:
    background = term(w)
    for row, control in [(2, O), (3, P)]:
        X = np.c_[own, control]
        a = remainder(X, M)
        obs = score(X, Y)
        # At each station-day there are only two possible sets of outcomes.
        # Sum cross-products for each sign before combining days.
        def sums(y):
            return D.T @ np.c_[a*y, y*y, y, X*y[:, None]]

        def draw(f):
            z = plain + (1-f)*background + f*direct
            plus, minus = sums(limit(z+e)), sums(limit(z-e))
            stat = ((plus+minus).sum(0) + signs @ (plus-minus))/2
            betas = stat[:, 3:] @ np.linalg.inv(X.T @ X)
            mean = stat[:, 2]/len(Y) - betas @ X.mean(0)
            ss = stat[:, 1] - (betas*stat[:, 3:]).sum(1)
            return stat[:, 0]/(len(Y)*a.std()*np.sqrt(ss/len(Y)-mean**2))

        r = np.array([draw(f) for f in grid])
        p = (r <= obs).mean(1)
        ok = grid[(p >= .025) & (p <= .975)]
        fitted = np.interp(obs, r.mean(1), grid)
        print(name, row, "means at 0 and .5, fit, compatible",
              "%.4f %.4f %.4f %.2f %.2f" %
              (r[0].mean(), r[50].mean(), fitted, ok.min(), ok.max()))
        if row == 3:
            z = limit(plain + background + signs[:, day]*e)
            b = remainder(X, z.T)
            products = D.T @ (a[:, None]*b)
            boot = (bags @ products)/(bags @ D.sum(0))[:, None]
            print("below zero", (np.percentile(boot, 97.5, axis=0) < 0).sum())
            assert np.allclose(r[0], products.sum(0)/(len(Y)*a.std()*b.std(0)))

for name, y in [("pool", P), ("next", Y)]:
    X = np.c_[own, O, M]
    print(name, "weights on earlier and current", (np.linalg.pinv(X) @ y)[-2:].round(4))
    if name == "pool":
        print("residual SD relative to pool given own",
              round(float(remainder(X, P).std()/remainder(own, P).std()), 4))
PY
```

```text
1297 54 observed 0.2251 0.0999 0.0129
pool 2 means at 0 and .5, fit, compatible 0.0991 0.1536 0.0078 0.00 0.40
pool 3 means at 0 and .5, fit, compatible 0.0007 0.0903 0.0682 0.00 0.32
below zero 147
earlier 2 means at 0 and .5, fit, compatible 0.0002 0.1052 0.4745 0.26 0.68
earlier 3 means at 0 and .5, fit, compatible -0.1463 0.0158 0.4911 0.36 0.63
below zero 4000
pool weights on earlier and current [0.8474 0.3128]
residual SD relative to pool given own 0.1856
next weights on earlier and current [0.6321 0.2423]
```

</details>
