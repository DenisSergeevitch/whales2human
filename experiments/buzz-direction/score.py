"""T-368. Predict a return to feeding buzzes. Also audit the clocks in #339."""

import argparse
import hashlib
import itertools
import math
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rdata


EARLY = {"199": ("199a", "199b", "199c"), "182": ("182a", "182b"),
         "186": ("186a", "186b")}
LATE = {"241": ("241a", "241b"), "245": ("244a", "245a"),
        "255": ("255b", "255c"), "259": ("259a", "259b")}
FILES = [
    ("Manuscript_mtab_etab.Rd",
     "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata",
     "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
]
MIN = 600  # integer tenths of a second
BETA = math.log(1.5)


@dataclass
class Tag:
    t: np.ndarray      # minute starts
    row: np.ndarray    # original R row names
    base: np.ndarray
    z: np.ndarray      # first depth
    stroke: np.ndarray
    mark: np.ndarray   # any attributed buzz onset
    active: np.ndarray  # time with ongoing buzzes, unavailable in 2019

    def before(self, t, guard):
        return int(np.searchsorted(self.t, t - MIN - guard, side="right")) - 1

    def after(self, t, guard):
        return int(np.searchsorted(self.t, t + MIN + guard))


def read(folder, dev):
    tags = {}
    keep = set(itertools.chain(*EARLY.values(), *LATE.values())) | {"254a", "255d"}
    for year, (name, sha) in enumerate(FILES[:1] if dev else FILES):
        path = folder / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Unexpected digest for {name}")
        # Keep POSIX times as numeric seconds. Never load code or R packages.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
            obj = rdata.read_rda(path)
        m = obj["mtab"]
        if year:
            who, time, stroke = "ind", "datetime", "fluken"
            m["base"] = obj["fitBool_baseline"]
            m["mark"] = m["BUZZ_pres"]
            m["active"] = np.nan
        else:
            who, time, stroke = "Tag_ID", "Start_UTC", "fl_rate"
            m["base"] = m["Session"] == "Baseline"
            m["mark"] = m["nBUZZ"].clip(upper=1)
            m["active"] = m["BUZZ_prop"]
        for label, h in m.groupby(who, observed=True):
            tag = label[-4:]
            if tag not in keep:
                continue
            h = h.sort_values(time)
            raw = h[time].to_numpy(float) * 10
            t = np.rint(raw).astype(np.int64)
            if np.max(abs(t - raw)) > 1e-4 or np.any(np.diff(t) != MIN):
                raise ValueError(f"Check clock or missing minute on {label}")
            if tag in tags or not h["mark"].dropna().isin([0, 1]).all():
                raise ValueError(f"Ambiguous deployment or mark on {label}")
            tags[tag] = Tag(t, h.index.to_numpy(int), h["base"].fillna(False).to_numpy(bool),
                            *(h[k].to_numpy(float, na_value=np.nan)
                              for k in ("depth_first", stroke, "mark", "active")))
    return tags


# The original comparison conditions on B history separately for each direction.
# A physical key is (earlier tag, earlier bin, later tag, later bin) in BOTH passes.
def contrast(tags, names, future=False):
    cells = defaultdict(dict)
    for a, b in itertools.permutations(names, 2):
        if b == "255d":  # caller only in #339
            continue
        donor, rec = tags[a], tags[b]
        locate = donor.after if future else donor.before
        for i in range(2, len(rec.t)):
            j = locate(rec.t[i], 0)
            if not (0 <= j < len(donor.t) and donor.base[j] and rec.base[i-2:i+1].all()):
                continue
            # A boundary observation cannot stand in for a grid slot outside the record.
            if not MIN <= abs(donor.t[j] - rec.t[i]) < 2*MIN:
                continue
            x, y = donor.mark[j], rec.mark[i]
            z, step = rec.z[i], rec.z[i] - rec.z[i-1]
            last, prev = rec.mark[i-1], rec.mark[i-2]
            if not all(map(math.isfinite, (x, y, z, step, last, prev))):
                continue
            key = (b, i, a, j) if future else (a, j, b, i)
            band = (a, b, last, prev, z >= 20, step > 10, step < -10)
            cells[band][key] = int(x), int(y)

    pairs, mixed = {}, set()
    num = den = 0.0
    for group in cells.values():
        pairs.update(group)
        n = len(group)
        yes = sum(x for x, _ in group.values())
        if 0 < yes < n:
            mixed.update(group)
            # Within-cell covariance / cue variance, pooled before dividing.
            num += sum((x - yes / n) * y for x, y in group.values())
            den += yes * (n - yes) / n
    return pairs, mixed, num, den


def audit(tags, groups):
    total = np.zeros(4)
    counts = np.zeros(9, dtype=int)
    for name, members in groups.items():
        names = ("254a", *members, "255d") if name == "255" else members
        f, fm, fn, fd = contrast(tags, names)
        r, rm, rn, rd = contrast(tags, names, True)
        joint = {k for k, v in f.items() if v == (1, 1)}
        assert all(f[k] == r[k][::-1] for k in f.keys() & r.keys())
        total += [fn, fd, rn, rd]
        counts += [len(f), len(r), len(f.keys() & r.keys()), len(joint), len(joint & r.keys()),
                   len(fm), len(fm & rm), sum(x for x, _ in f.values()), sum(y for _, y in f.values())]
        if name == "simulation":
            for tag in members:
                print("synthetic forward", tag, "as donor", raw_difference(f, tag))
        print("audit", name, "forward/reverse/common", len(f), len(r), len(f.keys() & r.keys()),
              "both-marked/reused", len(joint), len(joint & r.keys()),
              "mixed/reused-mixed", len(fm), len(fm & rm),
              "missing by earlier tag", dict(sorted(Counter(k[0] for k in f.keys()-r.keys()).items())),
              "RD", f"{fn/fd:+.6f}", f"{rn/rd:+.6f}")
    fn, fd, rn, rd = total
    print("audit pooled", f"{fn/fd:+.8f}", f"{rn/rd:+.8f}", "counts incl. cue, target", counts)


def raw_difference(forward, tag):
    return sum(sign * np.mean([y for k, (x, y) in forward.items() if k[0] == tag and x == flag])
               for flag, sign in ((1, 1), (0, -1)))


def synthetic():
    # A cannot depend on B. In 20% of slots force B to copy A's preceding bit.
    rng = np.random.default_rng(368)
    n = 12000
    a = rng.binomial(1, .25, n)
    b = rng.binomial(1, .25, n)
    copy = rng.random(n-1) < .20
    b[1:] = np.where(copy, a[:-1], b[1:])
    tags = {}
    for j, (name, bits) in enumerate([("A", a), ("B", b)]):
        row = np.arange(n)
        tags[name] = Tag(MIN * row + j * 300, row, np.ones(n, bool),
                         np.full(n, 100.), np.zeros(n), bits, np.zeros(n))
    print("synthetic A to B only, forced copies", copy.sum(), "of", n-1)
    audit(tags, {"simulation": ("A", "B")})


def history(tag, edge):
    """Five completed bins and the boundary depth, never activity after it."""
    if edge < 5 or edge >= len(tag.t):
        return None
    h = slice(edge-5, edge)
    z = tag.z[edge-5:edge+1]
    stroke, flags = tag.stroke[h], tag.mark[h]
    if not tag.base[h].all() or not all(np.isfinite(v).all() for v in (z, stroke, flags)):
        return None
    dz = np.diff(z)
    features = (z[-1], np.log1p(max(z[-1], 0)), dz[-1], abs(dz[-1]),
                dz.sum(), abs(dz).sum(), stroke[-1], stroke.mean())
    return features, flags


@dataclass
class Trial:
    group: str
    b: str
    a: str
    rb: int
    ra: int
    t: int
    lag: float
    own: tuple
    both: tuple
    x: int
    y: int
    future: float
    ongoing: float


def trials(tags, group, names):
    out, counts = [], Counter()
    candidates, extra = 0, 0
    past_keys, future_keys = set(), set()
    for b in names:
        rec = tags[b]
        for i, t in enumerate(rec.t):
            hb = history(rec, i)
            if hb is None:
                counts["B history"] += 1
                continue
            motion, flags = hb
            if motion[0] < 20:
                counts["B shallow"] += 1
                continue
            if flags[-3:].any():
                counts["recent B"] += 1
                continue
            own = (*motion, *flags[:2])
            choices = []
            covered = False
            for a in names:
                if a == b:
                    continue
                donor = tags[a]
                j = donor.before(t, 300)
                ha = history(donor, j+1)
                if ha is None:
                    continue
                covered = True
                features, marks = ha
                if marks[-3:-1].any():
                    choices.append((t - donor.t[j] - MIN, a, j, features, marks))
            if not choices:
                counts["no recent A" if covered else "A coverage"] += 1
                continue
            candidates += len(choices)
            extra += len(choices)-1
            lag, a, j, features, marks = min(choices)
            donor = tags[a]
            assert 300 <= lag < 900 and donor.t[j] >= rec.t[i-3]
            # Do not use the value of marks[-1] to choose the caller or fit context.
            both = (*own, *features, *marks[:-1], abs(motion[0] - features[0]), lag/10)
            if not rec.base[i]:
                counts["target outside baseline"] += 1
                continue
            if not np.isfinite(rec.mark[i]):
                counts["target unknown"] += 1
                continue
            k = donor.after(t, 300)
            future = donor.mark[k] if k < len(donor.t) and donor.base[k] else np.nan
            past_keys.add((a, j, b, i))
            if np.isfinite(future):
                future_keys.add((b, i, a, k))
            counts["scored"] += 1
            out.append(Trial(group, b, a, rec.row[i], donor.row[j], t, lag/10,
                             own, both, int(marks[-1]), int(rec.mark[i]), future,
                             rec.active[i-3:i].sum()))
    assert not past_keys & future_keys
    assert len(past_keys) == len(out)
    assert sum(counts.values()) == sum(len(tags[b].t) for b in names)
    print("screen", group, sum(counts.values()), dict(counts),
          "A candidates/extra", candidates, extra, "distinct A", len({r.ra for r in out}))
    return out


def logistic(x):
    return np.exp(-np.logaddexp(0., -x))


def forecast(train, test, features, target):
    """Newton updates for summed log loss plus 10/2 times squared slopes."""
    x = np.array([getattr(d, features) for d in train])
    y = np.array([getattr(d, target) for d in train])
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1.
    design = np.column_stack((np.ones(len(x)), (x - center) / sd))
    w = np.zeros(design.shape[1])
    penalty = np.diag([0.] + [10.] * (len(w)-1))
    for _ in range(50):
        p = logistic(design @ w)
        h = design.T @ ((p * (1.-p))[:, None] * design) + penalty
        change = np.linalg.solve(h, design.T @ (p-y) + penalty @ w)
        w -= change
        if abs(change).max() < 1e-10:
            xx = np.array([getattr(d, features) for d in test])
            return w[0] + ((xx - center) / sd) @ w[1:]
    raise ArithmeticError("Ridge fit did not converge")


def loss(y, logit):
    return np.logaddexp(0., (1 - 2*y) * logit)


def evaluate(train, test, rng, details):
    name = test[0].group
    own = forecast(train, test, "own", "y")
    base = forecast(train, test, "both", "y")
    q = logistic(forecast(train, test, "both", "x"))
    x, y, future = (np.array([getattr(r, f) for r in test]) for f in ("x", "y", "future"))
    residual = x - q
    update = base + BETA * residual
    losses = np.stack([loss(y, z) for z in (own, base, update)])
    gain = losses[1] - losses[2]
    slope = (y - logistic(base)) * residual
    common = np.isfinite(future)
    future_logit = base[common] + BETA * (future[common] - q[common])
    undo = losses[1, common] - loss(y[common], future_logit)
    changes = np.array([gain[common].sum(), undo.sum(), common.sum()])
    blocks = np.array([r.t // (10*MIN) for r in test])
    deleted = [gain[blocks != k].mean() for k in np.unique(blocks)]
    directions = defaultdict(list)
    for i, r in enumerate(test):
        directions[r.a, r.b].append(i)
    shifted = np.empty((999, len(test)))
    for idx in directions.values():
        size = len(idx)
        offsets = rng.integers(1, size, (999, 1)) if size > 1 else np.zeros((999, 1), int)
        shifted[:, idx] = residual[idx][(np.arange(size) - offsets) % size]
    null = (losses[1] - loss(y, base + BETA * shifted)).mean(axis=1)
    rates = [int(((x == k) & (y == 1)).sum()) for k in (0, 1)]
    support = int(x.min() != x.max() and y.sum() > 0)
    print("result", name, "starts/decisions by 0,1", *(f"{rates[k]}/{(x == k).sum()}" for k in (0, 1)),
          "own/context/updated", *(f"{v:.8f}" for v in losses.mean(axis=1)),
          "saved/slope", f"{gain.mean():+.8f}", f"{slope.mean():+.8f}",
          "wins/ties/losses", (gain > 0).sum(), (gain == 0).sum(), (gain < 0).sum())
    print("control", name, "common/forward/future", common.sum(),
          f"{gain[common].mean():+.8f}", f"{undo.mean():+.8f}",
          "blocks/range", len(deleted), f"{min(deleted):+.8f}", f"{max(deleted):+.8f}",
          "lag", min(r.lag for r in test), max(r.lag for r in test))
    if name in EARLY:
        print("prior buzz time positive/unknown", sum(r.ongoing > 0 for r in test),
              sum(np.isnan(r.ongoing) for r in test))
    if details:
        for i, d in enumerate(test):
            print("row", name, d.a, d.ra, d.b, d.rb, d.lag, d.x, d.y, d.future,
                  *(f"{v:.12f}" for v in (logistic(own[i]), logistic(base[i]), q[i],
                                         logistic(update[i]), gain[i])))
    return (losses.mean(axis=1), slope.mean(), changes, deleted, null,
            [len(y), y.sum(), support])


def summarize(results):
    losses, slope, future, deleted, null, support = zip(*results)
    own, base, updated = np.mean(losses, axis=0)
    gains = np.array([v[1]-v[2] for v in losses])
    n, starts, usable = np.sum(support, axis=0)
    k = len(gains)
    boot = np.mean(list(itertools.product(gains, repeat=k)), axis=1)
    omissions = (gains.sum() - gains)/(k-1)
    blocks = [(gains.sum() - gains[i] + v)/k for i, vals in enumerate(deleted) for v in vals]
    actual, placebo = np.mean([f[:2]/f[2] for f in future], axis=0)
    control = np.mean(null, axis=0)
    exceed = int(np.sum(control >= gains.mean() - 1e-14))
    print("equal groups", n, starts, usable, "own/context/updated", own, base, updated,
          "saved", gains.mean(), "slope", np.mean(slope))
    print("omissions", omissions, "bootstrap", np.quantile(boot, [.025, .975]),
          "blocks", len(blocks), min(blocks), max(blocks))
    print("shifts", exceed, "of 999", "mean", control.mean(),
          "common", int(sum(v[2] for v in future)), "forward/future", actual, placebo)
    if k == len(LATE):
        if n < 100 or starts < 10 or usable < 3:
            print("INCONCLUSIVE: coverage")
        elif gains.mean() <= 0 or (gains > 0).sum() < 3:
            print("RETIRE")
        elif (updated <= .99*base and updated < own and min(omissions) > 0
              and (1+exceed)/1000 <= .05 and actual > placebo):
            print("CANDIDATE")
        else:
            print("INCONCLUSIVE: controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dev", action="store_true", help="read the earlier release only")
    parser.add_argument("--details", action="store_true", help="emit every issued forecast")
    parser.add_argument("--synthetic", action="store_true", help="test only simulated clocks")
    args = parser.parse_args()
    synthetic()
    if args.synthetic:
        return
    tags = read(args.folder, args.dev)
    groups = EARLY if args.dev else EARLY | LATE
    audit(tags, groups)
    data = {g: trials(tags, g, names) for g, names in groups.items()}
    for phase in [EARLY] if args.dev else [EARLY, LATE]:
        print("development" if phase is EARLY else "transfer")
        if args.details:
            print("fields group A Arow B Brow lag cue target future own context q updated saved")
        rng = np.random.default_rng(20261220)
        scores = []
        for g in phase:
            train = [r for key in EARLY if key != g for r in data[key]]
            scores.append(evaluate(train, data[g], rng, args.details))
        summarize(scores)


if __name__ == "__main__":
    main()
