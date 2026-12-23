"""T-472. Paired search clicks and vertical progress. See search-braking-plan.md."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Centiseconds added to the second tag (#429, EXACT). One pair per date.
DEV = {"14_119ab": 187017, "15_061bc": 383384, "15_078ac": 246684, "15_090ab": 144972}
LATER = {"15_091ab": 201147, "18_140ab": 209346, "21_215ab": 1357005}
RELEASE = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
NS = 10**9
H = Path(__file__).with_name("search-braking.sha256")
PINS = {f: h for h, f in map(str.split, H.read_text().splitlines())}


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Unexpected {name}")
    return path


def tags(pair):
    return ["sw" + pair[:-2] + c for c in pair[-2:]]


def read(root, pairs):
    rows = {name: [] for pair in pairs for name in tags(pair)}
    with checked(root, "clall.txt").open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for i, line in enumerate(f, 2):
            _, time, tag, z = line.split()
            name = tag[1:-1].decode()
            if name in rows:
                rows[name].append((round(float(time) * NS), float(z), i))
    return rows


def shared(x, y):
    """Return when each suspect five-click match first becomes knowable."""
    a, b = np.diff(x), np.diff(y)
    lo = y[:-4].searchsorted(x[:-4] - 3*NS)
    hi = y[:-4].searchsorted(x[:-4] + 3*NS, side="right")
    # For each x start, enumerate all y starts in its three-second band.
    counts = hi-lo
    i = np.repeat(np.arange(len(lo)), counts)
    offsets = np.cumsum(counts)-counts
    j = lo[i] + np.arange(len(i)) - offsets[i]
    for k in range(4):
        keep = abs(a[i+k] - b[j+k]) <= 3_000_000
        i, j = i[keep], j[keep]
    # Last of the ten marks is both the issue gate and the last suspect mark.
    return np.unique(np.maximum(x[i+4], y[j+4]))


class Tag:
    def __init__(self, name, rows, offset, root):
        self.name = name
        self.offset = offset
        time, z, row = zip(*rows)
        local, first = np.unique(time, return_index=True)
        self.time = local + offset
        self.z, self.row = np.array(z)[first], np.array(row)[first]
        gaps = np.diff(self.time)
        good = (gaps >= NS//5) & (gaps <= 3*NS//2)
        self.ends, self.gaps = self.time[1:][good], gaps[good]
        print(name, "marks, distinct, regular", len(rows), len(local), good.sum())
        if name.startswith(("sw18", "sw21")):
            return
        m = loadmat(checked(root, f"S06/{name}prh10.mat"),
                    variable_names=["fs", "p"], squeeze_me=True)
        assert m["fs"] == 10
        self.p = m["p"]
        k = local // (NS//10)
        inside = (k >= 0) & (k < len(self.p))
        err = abs(self.p[k[inside]] - self.z[inside])
        print("  depth check n, median, p95", inside.sum(), np.quantile(err, [.5, .95]))
        if not np.median(err) <= 2:
            raise ValueError(f"Investigate {name} clock")
        if name[-4:] in RELEASE:
            self.p = self.p[:10*(RELEASE[name[-4:]] - 30)]

    def depths(self, seconds, proxy):
        when = np.array(seconds) * NS
        if proxy:
            k = self.time.searchsorted(when, side="right") - 1
            return np.where((k >= 0) & (when - self.time[k] <= 2*NS), self.z[k], np.nan)
        k = (when - self.offset) // (NS//10)
        idx = k[:, None] - np.arange(5)
        return np.where((k >= 4) & (k < len(self.p)),
                        np.median(self.p[idx.clip(0, len(self.p)-1)], axis=1), np.nan)

    def cue(self, u):
        i, j, k = self.ends.searchsorted((u - np.array([20, 10, 0])) * NS, side="right")
        if min(j-i, k-j) < 5 or self.ends[k-1] < (u-2)*NS:
            return None
        old = np.median(self.gaps[i:j])
        return np.log(old / NS), np.log(np.median(self.gaps[j:k]) / old)


def trials(pair, instruments, bad, *, lag=5, wide=False, proxy=False, report=True):
    """One pressure endpoint per B per grid time, whether B continues clicking or not."""
    x, y = instruments
    begin = ((y.offset + 20*NS-1) // (20*NS)) * 20
    end = min(x.time[-1], y.time[-1]) // NS + lag + 2
    lost, cases = Counter(), []
    for t in range(begin, end+1, 20):
        u = t - lag
        pad = 30 if wide else 0
        left = bad.searchsorted((u-50-pad)*NS)
        if left < len(bad) and bad[left] <= (u+pad)*NS:
            lost["shared"] += 2
            continue
        cx, cy = x.cue(u), y.cue(u)
        if cx is None or cy is None:
            lost["pace"] += 2
            continue
        for a, b, ca, cb in [(x, y, cx, cy), (y, x, cy, cx)]:
            za = a.depths([u-40, u-20, u-10, u], proxy)
            zb = b.depths([u-40, u-20, u-10, u, t-10, t-5, t], proxy)
            if not np.isfinite(np.r_[za, zb]).all():
                lost["history"] += 1
                continue
            if min(za[-1], zb[-1]) < 100:
                lost["shallow"] += 1
                continue
            delta = zb[-1] - zb[-3]
            if abs(delta) < 3:
                lost["slow"] += 1
                continue
            sign = np.sign(delta)
            v = np.r_[np.diff(za)/[20, 10, 10], np.diff(zb[:4])/[20, 10, 10],
                      (zb[-1] - zb[-2])/5, delta/10]
            # Last two columns are the self and partner acoustic changes.
            features = np.r_[za[-1], zb[-1], abs(za[-1]-zb[-1]), sign, v, abs(v),
                             ca[0], cb[0], cb[1], ca[1]]
            future = b.depths([t+20], proxy)[0]
            if not np.isfinite(future):
                lost["follow"] += 1
                continue
            outcome = sign * (future - zb[-1])
            loc = [s.row[s.time.searchsorted(u*NS, side="right")-1] for s in (a, b)]
            cases.append((pair, b.name[-1], t, *loc, features, outcome))
    if report:
        print(pair, "opportunities", len(cases)+lost.total(), dict(lost), "scored", len(cases))
    return cases


def arrays(cases):
    return (np.stack([r[5] for r in cases]), np.array([r[6] for r in cases]),
            np.array([r[0] for r in cases]))


def weights(day):
    """Each date contributes a total weight of 1/n_dates."""
    days, idx, n = np.unique(day, return_inverse=True, return_counts=True)
    return 1 / (len(days) * n[idx])


def fit(x, y, w, test):
    center, mean = w @ x, w @ y
    scale = np.sqrt(w @ (x-center)**2)
    scale[scale == 0] = 1
    z = (x-center)/scale
    beta = np.linalg.solve((z.T*w) @ z + .01*np.eye(z.shape[1]), (z.T*w) @ (y-mean))
    return mean + ((test-center)/scale) @ beta, beta[-1]


def folds(day, later):
    for d in np.unique(day):
        if later and d in DEV:
            continue
        yield d, np.isin(day, list(DEV)) if later else day != d, day == d


def forecast(x, y, day, later=False, diagnostics=False):
    # Columns: constant vertical speed, no gap changes, + B's, + A's.
    pred = np.full((len(y), 4), np.nan)
    for d, train, test in folds(day, later):
        w = weights(day[train])
        pred[test, 0] = 20*x[test, 19]  # |B's last 10 s speed|
        slopes = []
        for col, width in enumerate([22, 23, 24], 1):
            pred[test, col], slope = fit(x[train, :width], y[train], w, x[test, :width])
            slopes.append(slope)
        if diagnostics:
            print(d, "B then A slopes (m per training SD)", np.round(slopes[1:], 6))
    return pred


def losses(y, pred, w):
    return w @ ((pred-y[:, None])**2)


def gain(mse):
    return 100*(1 - mse[-1]/mse[-2])


def report(label, cases, later=False, rows=False, detail=True):
    x, y, day = arrays(cases)
    pred = forecast(x, y, day, later, detail)
    for d, _, test in folds(day, later):
        if detail:
            err = abs(pred[test]-y[test, None])
            print(d, "n", test.sum(), "MSE", np.round((err**2).mean(0), 6),
                  "better/worse", (err[:, 3] < err[:, 2]).sum(), (err[:, 3] > err[:, 2]).sum())
    use = np.isin(day, list(LATER if later else DEV))
    w = weights(day[use])
    mse = losses(y[use], pred[use], w)
    print(label, "n", use.sum(), "MSE", np.round(mse, 6), "gain %", round(gain(mse), 6))
    if detail:
        print('  MSE columns: continue, no change cues, B change, B and A changes')
        base, full = pred[use, 2:].T
        step = full-base
        a, b = w @ (step*(y[use]-base)), w @ (step**2)
        alpha = max(0, a/b) if b else 0
        print("  hindsight scale, gain %", round(alpha, 6), round(100*alpha**2*b/mse[2], 6))
        print("  distinct intervals", len({(cases[i][0], cases[i][2]) for i in np.flatnonzero(use)}))
        for shorter in [True, False]:
            m = use & ((x[:, -1] < 0) == shorter)
            # Both intervals end before or at the beginning of A's recent block.
            print("  A shortened", shorter, "n", m.sum(), "B slower beforehand",
                  np.sum(x[m, 16] < x[m, 15]))
    if rows:
        print("date B t A_line B_line observed continue no_change history plus_A delta_squared_loss")
        for i in np.flatnonzero(use):
            diff = (pred[i, 3]-y[i])**2 - (pred[i, 2]-y[i])**2
            print(*cases[i][:5], *[f"{v:.9f}" for v in [y[i], *pred[i], diff]])
    return gain(mse)


def rotations(cases, observed):
    x, y, day = arrays(cases)
    groups = defaultdict(list)
    for i, (d, b, t, *_) in enumerate(cases):
        groups[d, b, t//600].append(i)
    # Circular shifts, including zero, of A's change within local blocks.
    rng = np.random.default_rng(472)
    lookup = np.empty((999, len(cases)), dtype=int)
    for ids in groups.values():
        k = np.arange(len(ids)) - rng.integers(len(ids), size=(999, 1))
        lookup[:, ids] = np.array(ids)[k]
    w, scores = weights(day), []
    cue = x[:, -1].copy()
    for order in lookup:
        x[:, -1] = cue[order]
        scores.append(gain(losses(y, forecast(x, y, day), w)))
    print("rotations >= observed of 999", np.sum(np.array(scores) >= observed),
          "median, p95 gain %", np.round(np.quantile(scores, [.5, .95]), 6))


def ceiling(log_ratio, overprediction, w):
    """Best nonnegative, monotone reduction for shorter gaps only, in hindsight."""
    from scipy.optimize import isotonic_regression

    use = log_ratio < 0
    cut = np.zeros_like(overprediction)
    if use.any():
        # Pool ties first. A single shortening must receive the same adjustment.
        _, group = np.unique(-log_ratio[use], return_inverse=True)
        mass = np.bincount(group, weights=w[use])
        total = np.bincount(group, weights=(w*overprediction)[use])
        level = isotonic_regression(total / mass, weights=mass).x.clip(min=0)
        cut[use] = level[group]
        # No upward step on any suffix can help. At each actual jump its
        # inner product with the remaining residual must be zero.
        sums = np.cumsum((total-mass*level)[::-1])[::-1]
        assert np.all(sums <= 1e-9)
        assert np.all(abs(sums[np.diff(level, prepend=0) > 0]) < 1e-9)
    return 100*(1 - (w @ (overprediction-cut)**2) / (w @ overprediction**2))


def possible_copy(x, y, u):
    """Could the same clicks survive gaps in the two lists? Diagnostic only."""
    a, b = [s.ends[(s.ends > (u-20)*NS) & (s.ends <= u*NS)] for s in (x, y)]
    delta = np.subtract.outer(a, b).ravel()
    lag = np.sort(delta[abs(delta) <= 3*NS + 3_000_000])
    n = (min(len(a), len(b)) + 1)//2
    # At 200 ms minimum separation, a 6 ms band cannot reuse an endpoint.
    return len(lag) >= n and np.any(lag[n-1:] - lag[:len(lag)-n+1] <= 6_000_000)


def audit(cases, later):
    x, y, day = arrays(cases)
    pred = forecast(x, y, day, later)
    mask = np.isin(day, list(LATER if later else DEV))
    for label in [*np.unique(day[mask]), "combined"]:
        pick = mask if label == "combined" else day == label
        w = weights(day[pick])
        change = x[pick, -1]
        residual = pred[pick, 2] - y[pick]
        print(label, "shorter", (change < 0).sum(), "monotone ceiling %",
              round(ceiling(change, residual, w), 6))
    # Individual failures and successes with the largest squared loss changes.
    for d, _, pick in folds(day, later):
        diff = (pred[:, 3]-y)**2 - (pred[:, 2]-y)**2
        idx = np.flatnonzero(pick & (x[:, -1] < 0))
        if not len(idx):
            continue
        for i in [idx[diff[idx].argmax()], idx[diff[idx].argmin()]]:
            print("example", *cases[i][:5], "ratio, y, baseline, updated",
                  np.round([np.exp(x[i, -1]), y[i], *pred[i, 2:]], 5))


def compare_proxy(primary, proxy):
    """Keep each forecast fixed and change only which test cases are compared."""
    left, right = [{r[:3] for r in rows} for rows in (primary, proxy)]
    print("common, pressure-only, proxy-only", len(left & right), len(left-right), len(right-left))
    common = left & right
    for label, rows in [("pressure", primary), ("proxy", proxy)]:
        x, y, day = arrays(rows)
        keep = np.array([r[:3] in common for r in rows])
        pred = forecast(x, y, day)
        loss = losses(y[keep], pred[keep], weights(day[keep]))
        print(label, "on common cases MSE", np.round(loss, 6), "gain %", round(gain(loss), 6))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--later", action="store_true")
    ap.add_argument("--rows", action="store_true")
    ap.add_argument("--audit", action="store_true")
    args = ap.parse_args()
    pairs = DEV | LATER if args.later else DEV
    data = read(args.root, pairs)
    main_rows, alternate, wider, delayed = [], [], [], []
    strict = []
    for pair, cs in pairs.items():
        x, y = [Tag(n, data[n], off, args.root)
                for n, off in zip(tags(pair), (0, cs*10**7))]
        bad = shared(x.time, y.time)
        print(pair, "suspect completions", len(bad))
        base = (pair, (x, y), bad)
        current = trials(*base, proxy=pair[:2] in ("18", "21"))
        main_rows.extend(current)
        if args.audit and (pair in DEV and not args.later):
            times = sorted({r[2]-5 for r in current})
            suspect = {u for u in times if possible_copy(x, y, u)}
            dz = abs(x.depths(times, False) - y.depths(times, False))
            print(pair, "intervals, suspect, depth gap >20 m", len(times), len(suspect), (dz > 20).sum())
            strict.extend(r for r in current if r[2]-5 not in suspect)
        if not args.later:
            alternate.extend(trials(*base, proxy=True, report=args.audit))
            wider.extend(trials(*base, wide=True, report=False))
            delayed.extend(trials(*base, lag=10, report=False))
    observed = report("later" if args.later else "primary", main_rows, args.later, args.rows)
    if args.audit:
        audit(main_rows, args.later)
        if not args.later:
            report("partial copy veto", strict)
            compare_proxy(main_rows, alternate)
    if args.later:
        return
    for d in DEV:
        report("without " + d, [r for r in main_rows if r[0] != d], detail=False)
    report("proxy", alternate)
    report("wide", wider)
    report("10 s", delayed)
    # Inject a known positive link in metres per unit log ratio, with the same backgrounds.
    report("planted", [(*r[:6], r[6]+20*r[5][-1]) for r in main_rows], detail=False)
    rotations(main_rows, observed)


if __name__ == "__main__":
    main()
