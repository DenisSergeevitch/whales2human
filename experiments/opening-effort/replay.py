"""Reconstruct #62 development predictions. No transfer outcomes."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from io import StringIO
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paired_opening as src

TARGET = .005
S19 = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
# W02 dive.py suspected releases in tag seconds. No flag is borrowed for 090a.
FLAGS = dict(zip(src.DEV[:6], [30655, 23390, 31620, 26830, 35600, 34260]))


def write(path, rows):
    with path.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def metadata(root):
    path = root / S19
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Wrong version of S19A")
    out = defaultdict(set)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["Tag"].removeprefix("sw") in src.DEV and float(r["Focal"] or 0) == 1:
                out[r["Tag"].removeprefix("sw")].add((r["Unit"], r["IDN"]))
    assert set(out) == set(src.DEV)
    return {k: sorted(v) for k, v in out.items()}


def read(root, verbose=False):
    with redirect_stdout(sys.stdout if verbose else StringIO()):
        records = src.recordings(root, False, s01_only=True)
        rows = src.select(records, False)
    rows.sort(key=lambda p: (src.DEV.index(p.day), p.b.t, p.b.row))
    assert len({r.b.row for r in rows}) == len(rows) == 174
    return records, rows


def timing(records, pairs):
    starts = [(d, c.t) for (d, _), calls in records.items() for c in calls]
    gaps = [v-u for d in src.DEV for u, v in pairwise([p.b.t for p in pairs if p.day == d])]
    print("adjacent pairs within tag, <60 s, <900 s", len(gaps),
          sum(t < 60*src.SEC for t in gaps), sum(t < 900*src.SEC for t in gaps))
    for h in (1, 2, 4):
        for offset in (0, 15, 30, 45):
            def key(day, t):
                return day, (t-offset*60*src.SEC)//(h*3600*src.SEC)
            bins = {key(day, t): [] for day, t in starts}
            for p in pairs:
                bins[key(p.day, p.b.t)].append(p)
            groups = list(bins.values())
            peak = max(groups, key=len)
            yield dict(hours=h, offset_min=offset, marked=len(groups),
                       any_pair=sum(map(bool, groups)), ten=sum(len(g) >= 10 for g in groups),
                       mixed=sum(len({p.a.gap <= src.FAST for p in g}) == 2 for g in groups),
                       max_pairs=len(peak), quick_a_at_peak=sum(p.a.gap <= src.FAST for p in peak),
                       quick_b_at_peak=sum(p.b.gap <= src.FAST for p in peak))


@dataclass
class Panel:
    tag: np.ndarray
    cue: np.ndarray
    y: np.ndarray
    b: np.ndarray     # all-development history model
    a: np.ndarray     # all-development update
    hist: np.ndarray  # held-date history model
    aug: np.ndarray   # held-date update
    slope: float

    @property
    def counts(self):
        return np.array([np.sum(self.tag == d) for d in src.DEV])

    @property
    def cv2(self):
        n = self.counts
        return max(0., (n.var(ddof=1)-n.mean())/n.mean()**2)

    @property
    def mid(self):
        return (self.a+self.b)/2

    @property
    def diff(self):
        return self.a-self.b

    def weights(self, mix="equal"):
        count = Counter(self.tag)
        w = np.array([1./count[d] if d != mix else 0. for d in self.tag])
        if mix == "pooled":
            w[:] = 1.
        return w/w.sum()

    def mean(self, q, mix="equal"):
        return self.weights(mix) @ (2*self.diff*(q-self.mid))

    def tilt(self, delta, mix="equal"):
        def q(t):
            return expit(logit(self.mid)+t*self.diff)
        if self.mean(self.diff > 0, mix) <= delta:
            return None, np.nan
        theta = brentq(lambda t: self.mean(q(t), mix)-delta, 0, 1e7)
        return q(theta), theta


def fit(pairs):
    days = np.array([p.day for p in pairs])
    cue = np.array([p.a.gap <= src.FAST for p in pairs])
    y = np.array([p.b.gap <= src.FAST for p in pairs], float)
    hist = np.array([p.continuous for p in pairs])
    indicators = np.array([p.indicators for p in pairs])
    held, both = np.empty((2, len(y))), np.empty((2, len(y)))
    for d in [*sorted(set(days)), None]:
        train = days != d
        test = ~train if d else train
        raw = hist[train]
        z = (hist-raw.mean(0))/np.where(raw.std(0) > 0, raw.std(0), 1)
        x = np.column_stack((np.ones(len(y)), z, indicators))
        for i, m in enumerate([x, np.column_stack((x, cue))]):
            probs, beta = src.fit(m, y, train, test)
            (held if d else both)[i, test] = probs
    return Panel(days, cue, y, *both, *held, beta)


def components(x, group):
    # One-way method of moments for unequal group sizes. Retain negative estimates.
    blocks = [x[group == d] for d in sorted(set(group))]
    k, n = len(blocks), len(x)
    sizes = np.array(list(map(len, blocks)))
    m = np.array(list(map(np.mean, blocks)))
    w = sum(((z-z.mean())**2).sum() for z in blocks)/(n-k)
    b = sizes @ ((m-x.mean())**2)/(k-1)
    n0 = (n - sizes@sizes/n)/(k-1)
    v = (b-w)/n0
    return dict(n=n, blocks=k, within_sd=np.sqrt(w), ms_between=b, n0=n0,
                tau2_raw=v, tau_sd=np.sqrt(max(0., v)), block_sd=m.std(ddof=1))


def geometry(p, mix):
    w = p.weights(mix)
    top = p.mean(p.diff > 0, mix)
    calibrated = p.mean(p.a, mix)
    # Minimum-risk discrepancy subject to the box and expected improvement constraint.
    def risks(t):
        return np.clip(p.a+t*p.diff, 0, 1)
    dist = np.nan
    if calibrated < TARGET < top:
        lam = brentq(lambda t: p.mean(risks(t), mix)-TARGET, 0, 1e7)
        dist = np.sqrt(w @ (risks(lam)-p.a)**2)
    q, theta = p.tilt(TARGET, mix)
    return dict(mix=mix, unrestricted=top, correct_update=calibrated,
                correct_history=p.mean(p.b, mix), largest_diff=max(abs(p.diff[w > 0])),
                min_rms=dist, tilt_at_target=theta, quick_rate_at_target=w@q if q is not None else np.nan)


def summarize(pairs, label, out):
    p = fit(pairs)
    h, a = (p.hist-p.y)**2, (p.aug-p.y)**2
    gain = h-a
    w = p.weights()
    print(label, "N CV slope OOF history update gain", len(p.y), p.cv2**.5,
          p.slope, w@h, w@a, w@gain)
    print("post hoc binary logistic bound and necessary coefficient",
          .25*np.tanh(p.slope/4)**2, 4*np.arctanh(2*np.sqrt(TARGET)))
    rows = []
    q, theta = p.tilt(TARGET)
    for d in src.DEV:
        k = p.tag == d
        row = dict(tag=d, n=sum(k), quick_a=sum(p.cue[k]), quick_b=int(sum(p.y[k])))
        for name, v in {"baseline": h, "update": a, "observed": gain,
                        "calibrated": p.diff**2, "target_contribution": 2*p.diff*(q-p.mid)*w}.items():
            row[name] = (v[k].sum() if name == "target_contribution" else v[k].mean()) if k.any() else ""
        rows.append(row)
    write(out/(label+"-dates.csv"), rows)
    stats = []
    for drop in ["none", *src.DEV]:
        mask = p.tag != drop
        stats.append(dict(drop=drop, unit="tag", **components(gain[mask], p.tag[mask])))
    stats.append(dict(drop="none", unit="REC", **components(gain, np.array([r.rec for r in pairs]))))
    write(out/(label+"-variance.csv"), stats)
    write(out/(label+"-geometry.csv"), [geometry(p, mix) for mix in ("equal", "pooled", *src.DEV)])
    for i in [gain.argmin(), gain.argmax(), abs(p.diff).argmax()]:
        print("example", pairs[i].a.row, pairs[i].b.row, p.hist[i], p.aug[i], p.y[i], gain[i])
    return p


def before_stop(r):
    return (r.day not in FLAGS or
            max(r.a.times[1], r.b.times[1]) < (FLAGS[r.day]-30)*src.SEC)


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:3])
    out.mkdir(parents=True, exist_ok=True)
    records, pairs = read(root, True)
    print("metadata", metadata(root))
    write(out/"clock.csv", list(timing(records, pairs)))
    p = summarize(pairs, "original", out)
    print("W02 timing sensitivity, B rows omitted", [r.b.row for r in pairs if not before_stop(r)])
    summarize([r for r in pairs if before_stop(r)], "screen", out)
    if len(sys.argv) > 3:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import validate
        keys, y, tag, cue, full, held = validate.replay(validate.build(root/"S01/sperm-whale-dialogues.csv"))
        index = {key: j for j, key in enumerate(keys)}
        order = [index[r.a.row, r.b.row] for r in pairs]
        assert np.array_equal(p.tag, tag[order]) and np.array_equal(p.y, y[order])
        assert np.array_equal(p.cue, cue[order])
        np.testing.assert_allclose(np.array([p.b,p.a,p.hist,p.aug]),
                                   np.vstack((full, held))[:, order], rtol=0., atol=1e-10)
        print("independent check passed", len(order))
