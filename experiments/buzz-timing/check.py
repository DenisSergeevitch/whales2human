"""Reconstruct T-1006 using pyreadr, arithmetic clock offsets and augmented least squares."""

import hashlib
import itertools
import math
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import pyreadr
import rdata

EARLY = ["199a 199b 199c", "182a 182b", "186a 186b"]
LATE = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]


def read(folder, later):
    name, digest = (
        ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
        ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    )[later]
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check {name}")
    data = pyreadr.read_r(str(path), use_objects=["mtab", "fitBool_baseline"])
    m = data["mtab"]
    # pyreadr drops the R row labels. Use rdata for those locators alone.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m["loc"] = rdata.read_rda(path)["mtab"].index.to_numpy(int)
    if later:
        m["ok"] = data["fitBool_baseline"].iloc[:, 0]
        who, when, stroke, mark = "ind", "datetime", "fluken", "BUZZ_pres"
    else:
        m["ok"] = m.Session == "Baseline"
        who, when, stroke, mark = "Tag_ID", "Start_UTC", "fl_rate", "nBUZZ"
    result = {}
    for label, h in m.groupby(who, observed=True):
        if label[-4:] not in " ".join(LATE if later else EARLY).split():
            continue
        clock = h[when].dt.round("100ms").to_numpy("datetime64[ms]").astype("int64")
        assert (np.diff(clock) == 60000).all()
        fired = np.sign(h[mark].to_numpy(float))
        result[label[-4:]] = (clock, h["loc"].to_numpy(), h.ok.to_numpy(), fired,
                              h[stroke].to_numpy(float), h.depth_first.to_numpy(float))
    return result


def features(tag, end):
    tm, loc, ok, fired, strokes, depth = tag
    if not 5 <= end < len(tm):
        return
    window = slice(end-5, end)
    z, s, f = depth[end-5:end+1], strokes[window], fired[window]
    if not all(ok[window]) or not all(map(math.isfinite, [*z, *s, *f])):
        return
    step = z[-1] - z[-2]
    travel = sum(abs(y-x) for x, y in zip(z, z[1:]))
    return [z[-1], math.log(1+max(0., z[-1])), step, abs(step), z[-1]-z[0],
            travel, s[-1], sum(s)/5, *f]


def reconstruct(tags, names, phase):
    for b in names:
        tm, loc, ok, fired, _, z = tags[b]
        for i in range(6-phase, len(tm)-1, 2):
            own = features(tags[b], i)
            if not own or z[i] < 20 or not all(ok[i:i+2]) or not np.isfinite(fired[i:i+2]).all():
                continue
            donors = []
            for a in set(names) - {b}:
                clock, source = tags[a][:2]
                # Number of complete minutes from the first record to the cutoff.
                end = (tm[i]-30000-clock[0]) // 60000
                h = features(tags[a], end)
                if h:
                    donors.append((int(tm[i]-clock[end])/1000, a, source[end-1], h))
            if donors:
                delay, a, source, h = min(donors)
                both = own + h[:-1] + [abs(h[0]-z[i]), delay]
                code = "%d%d" % tuple(fired[i:i+2])
                key = (phase, a, source, b, loc[i], loc[i+1], delay, int(h[-1]), code)
                yield key, own, both, h[-1], fired[i]-fired[i+1]


def refit(train, test, field, target):
    raw = np.array([d[field] for d in train + test])
    n = len(train)
    centered = raw - raw[:n].mean(axis=0)
    scales = np.sqrt(np.mean(centered[:n]**2, axis=0))
    x = np.column_stack([np.ones(len(raw)), centered / np.where(scales > 1e-10, scales, 1)])
    y = np.array([d[target] for d in train])
    penalty = np.eye(x.shape[1])[1:]*np.sqrt(10.)
    design = x[:n]
    work, weight = y, np.ones(n)
    for _ in range(60):
        # Append pseudo-observations instead of solving the normal equations.
        b = np.linalg.lstsq(np.vstack([design*weight[:, None], penalty]),
                            np.r_[work*weight, np.zeros(len(penalty))], rcond=None)[0]
        if target == 4:
            return x[n:] @ b
        eta = design @ b
        p = 1/(1+np.exp(-eta))
        if np.max(abs(design.T @ (p-y) + penalty.T @ (penalty @ b))) < 1e-8:
            return 1/(1+np.exp(-x[n:] @ b))
        weight = np.sqrt(p*(1-p))
        work = eta + (y-p)/weight**2
    raise RuntimeError("IRLS failed")


def three_scores(pair, test, error, residual):
    """Four choices per pair. Refit the loss curve from MSE at weights 0, +1 and -1."""
    for bits in itertools.product((0, 1), repeat=2):
        grid = dict(zip(pair.split(), bits))
        idx = [i for i, (key, *_) in enumerate(test) if grid[key[3]] == key[0]]
        yield [np.mean((error[idx] - w*residual[idx])**2) for w in (0, 1, -1)]


def joint_check(scores):
    # First find the smallest positive weight saving 1% in each combination.
    # A pair losing at that weight cannot improve at any larger weight.
    reached = together = 0
    for combo in itertools.product(*scores):
        start, plus, minus = np.asarray(combo).T
        a, b = (plus+minus)/2-start, (plus-minus)/2
        roots = np.roots([a.mean(), b.mean(), .01*start.mean()])
        viable = [v.real for v in roots if v.imag == 0 and v.real > 0]
        if viable:
            reached += 1
            together += int((a*min(viable)+b < 0).sum() >= 3)
    print("grids reaching 1% / also improving three pairs", reached, together)


def verify(folder, report, later):
    printed = {}
    for line in report.read_text().splitlines():
        if line.startswith("row "):
            _, group, phase, a, ra, b, rb, rb2, lag, flag, code, *values = line.split()
            key = (int(phase), a, int(ra), b, int(rb), int(rb2), float(lag), int(flag), code)
            assert key not in printed
            printed[key] = list(map(float, values))
    tags = read(folder, False)
    training = {pair: list(reconstruct(tags, pair.split(), 0)) for pair in EARLY}
    if later:
        tags.update(read(folder, True))
    total, gains, scores, counts = 0, [], [], Counter()
    for pair in LATE if later else EARLY:
        train = [row for group in EARLY if group != pair for row in training[group]]
        test = [row for phase in (0, 1) for row in reconstruct(tags, pair.split(), phase)]
        expected = np.array([printed.pop(d[0]) for d in test])
        own = refit(train, test, 1, 4)
        base = refit(train, test, 2, 4)
        q = refit(train, test, 2, 3)
        bump = (np.array([d[3] for d in test])-q)/10
        actual = np.array([d[4] for d in test])
        saved = bump*(2*(actual-base) - bump)
        calc = np.column_stack([own, base, q, base+bump, saved])
        np.testing.assert_allclose(calc, expected, rtol=0, atol=1e-9)
        primary = np.array([d[0][0] == 0 for d in test])
        gains.append(saved[primary].mean())
        total += len(test)
        counts.update((row[0][-2], row[0][-1]) for row in test if row[0][0] == 0)
        if later:
            scores.append(list(three_scores(pair, test, actual-base, 10*bump)))
        print(pair, primary.sum(), "primary gain", gains[-1], "max discrepancy", abs(calc-expected).max())
    assert not printed
    for cue in [0, 1]:
        print("A", cue, "B 00/01/10/11", *(counts[cue, code] for code in ("00", "01", "10", "11")))
    if later:
        joint_check(scores)
    print("verified both grids", total, "equal-group primary gain", np.mean(gains))


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]), "--dev" not in sys.argv)
