"""Test #2647 orientation at the #3797 windows. From the repo root:
OPENBLAS_NUM_THREADS=1 python3 -I experiments/prior-orientation/audit.py D
where D/s.csv is S19A and D/S06 holds the Jacobs et al. v2 files in plan.md.
"""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
E = HERE.parent
sys.path[:0] = [str(HERE), str(E.parent / "tools")]
from prior import Prior, forward, unit  # noqa: E402
import s06  # noqa: E402
import axis  # noqa: E402
import frame  # noqa: E402
import slide  # noqa: E402

# Same grid as #3797. Rows at -12 to -0.1 s.
TIMES = np.arange(-120, 0) / 10
OMEGA = 2 * np.pi * (np.arange(8, 31) / 100)
ARG = OMEGA[:, None] * TIMES
BASIS = np.stack(np.broadcast_arrays(np.ones_like(ARG), TIMES, np.cos(ARG), np.sin(ARG)), -1)
PINV = np.linalg.pinv(BASIS)
DIRECT = [(i, q) for q in (20, -20, 5, -5) for i in range(3)]


def check(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"wrong hash for {path}")


def inputs(folder):
    for line in (HERE / "dependencies.sha256").read_text().splitlines():
        digest, relative = line.split()
        check(E.parent / relative, digest)
    check(folder / "s.csv", (E / "heard-call.sha256").read_text().split()[0])
    with (folder / "s.csv").open(encoding="utf-8-sig", newline="") as f:
        calls = defaultdict(list)
        for line, row in enumerate(csv.DictReader(f), 2):
            calls[row["Tag"][2:]].append((float(row["TsTo"]), line, row))
    with (E / "coda-in-progress/inputs.tsv").open() as f:
        base = {r["path"] for r in csv.DictReader(f, delimiter="\t") if r["path"].startswith("S06/")}
    files = base | {"S06/sw14_119bprh10.mat", "S06/sw15_090bprh10.mat"}
    sums = {name: digest for digest, name in (x.split(maxsplit=1) for x in
            (E / "inputs.sha256").read_text().splitlines() if x.strip() and not x.startswith("#"))}
    assert len(files) == 16
    for name in sorted(files):
        tag = Path(name).name[:9]
        if tag == "sw16_115b":
            continue
        check(folder / name, sums[name])
        limits = next(r for r in axis.table("deployments.csv") if r["tag"] == tag)
        bounds = float(limits["on_whale_s"]), float(limits["off_whale_s"])
        yield folder / name, tag, bounds, sorted(calls[tag[5:]]) if name in base else None


@dataclass
class Event:
    t: float
    d: float
    cut: int
    lo: np.ndarray
    hi: np.ndarray
    frac: np.ndarray
    baseline: np.ndarray
    turn: object

    def trace(self, A, C):
        def read(index):
            g = unit(A[index] @ C.T)
            return np.degrees(np.arcsin(np.clip(g[:, 0], -1, 1)))
        left = read(self.lo)
        return left + self.frac * (read(self.hi) - left)

    def motion(self, A, C):
        return fit(self.trace(A, C), self.d)[0]


def fit(z, d, fixed=None):
    """Mean, harmonic continuation P and actual signed change Y in degrees, plus frequency index."""
    x = z[:-2]
    coef = PINV @ x
    fitted = (BASIS @ coef[..., None]).squeeze(-1)
    j = np.argmin(np.sum((fitted - x) ** 2, axis=1)) if fixed is None else fixed
    a, b = OMEGA[j] * np.array([d + 2., d + 4.])
    p = coef[j, 2] * (np.cos(b) - np.cos(a)) + coef[j, 3] * (np.sin(b) - np.sin(a))
    return np.array([x.mean(), p, z[-1] - z[-2]]), j


def panel(path, tag, bounds, calls):
    """Reconstruct the fixed primary comparison panel of #3797."""
    data = s06.loadmat(path, squeeze_me=True, variable_names=("p", "pitch", "fs"),
                       repair=["faults", "end", "compass", "posture"], blame="acc")
    pitch, p, fs = np.degrees(data["pitch"]), data["p"], float(data["fs"])
    barriers = [(a - 1, b + 1) for a, b in s06.FAULTS.get(tag, [])]
    barriers.extend((t, t) for t in s06.jumps(tag))
    if tag == "sw15_091a":
        barriers.append((6432., 6432.))
    turns = s06.stays(tag)
    for t, line, r in calls:
        if r["Focal"] != "0.0" or int(r["nClicks"]) < 3:
            continue
        a, b = (float(r[c] or "nan") for c in ("ICI1", "ICI2"))
        if not (.015 <= a <= 1 and .015 <= b <= 1):
            continue
        d = a + b
        left, right = t - 12, t + d + 4
        if left < max(0, bounds[0] + 30) or right > min(bounds[1] - 30, (len(pitch) - 1) / fs):
            continue
        if any(left <= end and right >= start for start, end in barriers):
            continue
        at = Decimal(r["TsTo"]) * Decimal(str(fs))
        if (at - Decimal("0.1") * Decimal(str(fs))).to_integral_value(rounding="ROUND_CEILING") >= at:
            continue
        idx = np.round(fs * np.r_[t + TIMES, t + d + 2, right, t - .1, t - 5.1], 9)
        lo, hi = np.floor(idx).astype(int), np.ceil(idx).astype(int)
        frac = idx - lo
        x = pitch[lo[:-2]] + frac[:-2] * (pitch[hi[:-2]] - pitch[lo[:-2]])
        if not (np.isfinite(x).all() and np.isfinite(p[lo[-2:]]).all() and np.isfinite(p[hi[-2:]]).all()):
            continue
        cut = int(at.to_integral_value(rounding="ROUND_CEILING"))
        assert hi[119] < cut
        turn = next((C for a, b, C in turns if a <= lo[0]/fs and hi[-3]/fs < b), None)
        yield Event(t, d, cut, lo[:-2], hi[:-2], frac[:-2], fit(x, d)[0], turn)


def retro(raw, fs, p, parts, tag, cut=None, R=None):
    """Recompute #2647 from sensor samples. Same finite-block guard as slide.dive."""
    s = round(5 * fs)
    mid = np.arange(s // 2, len(p) // s * s, s)
    A, M = (raw[k].astype(float) for k in ("A", "M"))
    if R is not None:
        A[cut:] = A[cut:] @ R.T
        M[cut:] = M[cut:] @ R.T
    C = slide.basis(raw["Aw"][mid].astype(float), raw["Mw"][mid].astype(float)) @ \
        slide.basis(A[mid], M[mid]).transpose(0, 2, 1)
    G = unit(axis.blocks(A, s))
    u = -np.gradient(axis.blocks(p, s)) * fs / s
    good = []
    for a, b in parts:
        k = np.arange(-(-a // s), b // s)
        k = k[np.isfinite(G[k]).all(axis=1) & np.isfinite(C[k]).all(axis=(1, 2))]
        if len(k) < 100:
            continue
        v, _, r2 = axis.axis(G[k], u[k])
        odd = ((k - k[0]) * (s / fs) // 120).astype(int) % 2 == 1
        gap = axis.between(*[axis.axis(G[j], u[j])[0] for j in (k[odd], k[~odd])])
        if r2 >= .8 and gap <= 10:
            good.append(dict(start=a/fs, end=b/fs, nose=v))
    r = dict(p=p, s=s, u=u, G=G, t=mid/fs, tag=tag)
    return frame.turns(r, good), r, frame.stays(good)


def paired(raw, tag, A, fs, bounds, cases, pooled, common):
    """Suffix interventions only. Count mutually exclusive reasons for omission."""
    s = round(5 * fs)
    excluded = Counter()
    if tag in s06.MIRROR:
        return dict(mirror=len(cases))
    active = [e for e in cases if e.turn is not None]
    excluded["outside"] = len(cases) - len(active)
    if not active:
        return dict(excluded)
    p = axis.mend(raw["p"], fs)
    parts = axis.parts(p, fs, tag)
    eligible = [(e, int(e.hi[-1] // s + 1) * s) for e in active if parts and
                (e.hi[-1] // s + 1) * s <= parts[0][0]]
    excluded["late"] = len(active) - len(eligible)
    if not eligible:
        return dict(excluded)
    turns, r, groups = retro(raw, fs, p, parts, tag)
    # The only possible stay is the first, extended backwards to attachment.
    a, b, n, C = turns[0]
    assert a == bounds[0] and n == len(groups[0])
    nose = unit(sum(x["nose"] for x in groups[0]))
    t = r["t"]
    calm = ((t >= a) & (t <= min(b + 180, bounds[1])) &
            (axis.blocks(p, s) < 3) & (np.abs(r["u"]) < .15) & np.isfinite(r["G"]).all(axis=1))
    G = r["G"][calm]
    mid = np.flatnonzero(calm) * s + s // 2

    def perturb(R, cut):
        changed = G.copy()
        changed[mid >= cut] = G[mid >= cut] @ R.T
        return frame.whale(R @ nose, unit(np.median(changed, axis=0)))

    rotations = [Rotation.from_rotvec(np.eye(3)[i] * np.deg2rad(q)).as_matrix() for i, q in DIRECT]
    shared = [perturb(R, max(c for _, c in eligible)) for R in rotations]  # posthoc.md
    zero = []
    for j, (e, cut) in enumerate(eligible):
        assert a <= e.lo[0] / fs and e.hi[-1] / fs < b
        zero_turn = perturb(np.eye(3), cut)
        np.testing.assert_allclose(zero_turn, C, rtol=0, atol=1e-12)
        base = e.motion(A, C)
        zero.append(abs(base - e.baseline))
        effects = []
        for R in rotations:
            turn = perturb(R, cut)
            if not j:
                full, _, _ = retro(raw, fs, p, parts, tag, cut, R)
                np.testing.assert_allclose(full[0][3], turn, rtol=0, atol=1e-9)
            effects.append(e.motion(A, turn))
        if not j:
            print("first", tag, "cut", cut, "samples, base", base,
                  "plus 20 y", effects[DIRECT.index((1, 20))])
        pooled.append((tag, base, np.array(effects)))
        common.append((tag, posthoc(e, A, C, shared)))
    print(tag, "zero max", np.max(zero, axis=0))
    if np.max(zero) > .01:
        raise ValueError("check discrepancy with stored turn")
    excluded["paired"] = len(eligible)
    return dict(excluded)


def posthoc(e, A, C, shared):
    """posthoc.md. The same rotation and cutoff for every event on the tag."""
    base, j = fit(e.trace(A, C), e.d)
    flags = []

    def flip(value):
        return base[1] * value < 0 and min(abs(base[1]), abs(value)) > 1

    for alternative in shared:
        z = e.trace(A, alternative)
        free, k = fit(z, e.d)
        fixed, _ = fit(z, e.d, j)
        flags.append([abs(free[0] - base[0]) > 5, k != j, flip(free[1]), flip(fixed[1])])
    return np.array(flags)


def posthoc_summary(common):
    if not common:
        return
    print("post hoc: mean >5, frequency changed, P flipped free, P flipped fixed")
    dates = np.array([tag[:8] for tag, _ in common])
    flags = np.stack([x for _, x in common])

    def report(name, test):
        covered = [len(set(dates[k])) for k in test.T]
        print("common", name, "cases", test.sum(axis=0), "dates", covered)

    for j, (i, q) in enumerate(DIRECT):
        report(f"{'xyz'[i]} {q}", flags[:, j])
    for size in (20, 5):
        report(f"union {size}", flags[:, [abs(q) == size for i, q in DIRECT]].any(axis=1))


def check_cut(A, p, fs, cut, expected):
    got = Prior(A[:cut], p[:cut], fs).at(cut)
    for a, b in zip(got, expected):
        assert (a is None) == (b is None)
        if a is not None:
            if isinstance(a, np.ndarray):
                np.testing.assert_allclose(a, b, atol=1e-10)
            else:
                assert (a.start, a.end, a.release, a.since) == (b.start, b.end, b.release, b.since)
                for k in ("mean", "latest"):
                    np.testing.assert_allclose(getattr(a, k), getattr(b, k), atol=1e-10)


def dive_summary(name, rows):
    if not rows:
        print("dives", name, 0)
        return
    x = np.array(rows).reshape(-1, 2)
    x = x[np.isfinite(x).all(axis=1)]
    values = [len(rows), len(x)]
    for col in x.T:
        values.extend([*np.round(np.percentile(col, [50, 90]), 3), int(sum(col >= 15))] if len(x) else ["-"]*3)
    print("dives", name, *values)


def effect_summary(name, values):
    if not values:
        return
    baseline = np.array([x[0] for x in values])[:, None, :]
    changed = np.array([x[1] for x in values])
    delta = abs(changed - baseline).max(axis=1)
    signs = (changed * baseline < 0) & (abs(changed) > 1) & (abs(baseline) > 1)
    print(name, len(values), "median", np.median(delta, axis=0), "max", delta.max(axis=0),
          "witness", sum(delta[:, 0] > .01), "large", (delta > [5, 1, 1]).sum(axis=0),
          "flips P,Y", signs.any(axis=1).sum(axis=0)[1:])


def main(folder):
    np.set_printoptions(precision=5, suppress=True)
    scores, contrasts, interventions, common = [], [], [], []
    coverage = Counter()
    for path, tag, bounds, calls in inputs(folder):
        raw = loadmat(path, variable_names=["A", "M", "Aw", "Mw", "fs", "p"])
        A, p, fs = raw["A"].astype(float), raw["p"].ravel(), float(raw["fs"].item())
        sensor = Prior(A, p, fs)
        for x in sensor.readable:
            if x.start/fs < bounds[0] or x.end/fs > bounds[1]:
                continue
            prior, _ = sensor.at(x.start)
            pair = [axis.between(v, x.latest) for v in (prior.mean, prior.latest)] if prior else [np.nan]*2
            scores.append((tag, pair))
        dive_summary(tag, [x for k, x in scores if k == tag])
        if calls is None:
            continue
        cases = list(panel(path, tag, bounds, calls))
        counts = Counter(panel=len(cases))
        for j, e in enumerate(cases):
            state, up = sensor.at(e.cut)
            if j in (0, len(cases)-1):
                check_cut(A, p, fs, e.cut, (state, up))
            label = "repaired" if e.turn is not None else "other"
            if state is None:
                counts["no_nose_" + label] += 1
                continue
            if up is None:
                counts["no_up_" + label] += 1
                continue
            counts["both_" + label] += 1
            for theta in (5.6, 0):
                x = forward(state.mean, up, theta)
                y = unit(np.cross(up, x))
                C = np.stack([x, y, np.cross(x, y)])
                result = e.motion(A, C)
                if not np.isfinite(result).all():
                    raise ValueError(f"raw acceleration gap {tag} at {e.t}")
                contrasts.append((tag, label, theta, e.baseline, result))
        counts.update(paired(raw, tag, A, fs, bounds, cases, interventions, common))
        print("coverage", tag, dict(counts))
        coverage.update(counts)
    print("coverage total", dict(coverage))
    dive_summary("total", [x for k, x in scores])
    for day in sorted(set(k[:8] for k, x in scores)):
        dive_summary("without " + day, [x for k, x in scores if k[:8] != day])
    for label in ("repaired", "other"):
        for theta in (5.6, 0):
            effect_summary(f"prior {label} {theta}",
                           [(b, [a]) for _, group, t, b, a in contrasts if t == theta and group == label])
    for tag, group, angle in sorted(set(row[:3] for row in contrasts)):
        effect_summary(f"prior {tag} {group} {angle}", [(b, [a]) for k, g, t, b, a in contrasts
                                                        if (k, g, t) == (tag, group, angle)])
    for tag in ["all"] + sorted(set(k for k, _, _ in interventions)):
        for size in (20, 5):
            keep = [abs(q) == size for i, q in DIRECT]
            effect_summary(f"suffix {tag} {size}",
                           [(b, v[keep]) for k, b, v in interventions if tag in ("all", k)])
    for j, (i, q) in enumerate(DIRECT):
        effect_summary(f"suffix {'xyz'[i]} {q}", [(b, [v[j]]) for _, b, v in interventions])
    posthoc_summary(common)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
