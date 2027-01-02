"""Search pulse transfer and a matched-template sensitivity check. See plan.md."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from fractions import Fraction
import hashlib
from itertools import accumulate, product
from math import ceil
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TAGS = """sw14_106a sw14_114b sw14_119a sw15_061b sw15_078a sw15_085a
          sw15_090b sw15_091b sw15_097a sw15_100b sw16_103a sw16_133a""".split()
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
CLICKS = "S429C/clall.txt"
MANIFEST = "experiments/same-call/inputs.sha256"
PAIRS = "tools/coda-pairs.csv"
WEAR = "experiments/behaviour-labels/deployments.csv"
NODES = np.arange(-4, 5) * .05
ALPHA = np.array([0., 1., 2., 4., 8.])
RANGES = [(7284, 7288), (7452, 7454), (7564, 7569),
          (8533, 8544), (8566, 8573), (8610, 8626)]


def inputs(folder):
    for name, digest in [
        (PAIRS, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
        (WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"),
        (MANIFEST, "9277d0151b241688eb84b2eb22fe1d19558def599648c222134ec86577ea0f30"),
    ]:
        b = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(b).hexdigest() != digest:
            raise ValueError(name)
    pins = {n: h for h, n in map(str.split, (ROOT / MANIFEST).read_text().splitlines())}
    pins[CLICKS] = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    for name in [CLICKS, TABLE] + [f"S06/{t}prh10.mat" for t in TAGS]:
        with (folder / name).open("rb") as src:
            if hashlib.file_digest(src, "sha256").hexdigest() != pins[name]:
                raise ValueError(name)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def click_lists(path):
    ids = {f'"{tag}"'.encode(): tag for tag in TAGS}
    listed = defaultdict(set)
    with path.open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for row in f:
            if b'"sw' not in row:
                continue
            _, raw, name, _ = row.split()
            if name in ids and raw != b"NA":
                stamp = D(raw.decode())
                if stamp.is_finite():
                    listed[ids[name]].add(stamp)
    return {key: sorted(v) for key, v in listed.items()}


def grouping(rows):
    freq = defaultdict(Counter)
    for r in rows.values():
        if r["Focal"] == "1.0" and r["Name"].strip():
            freq[r["Tag"]][r["Name"].strip()] += 1
    groups = {r["Tag"][2:5]: r["Tag"][2:5] for r in rows.values()}
    seen = {}
    for tag, names in freq.items():
        name = names.most_common(1)[0][0]
        a, b = groups[tag[2:5]], groups[seen.setdefault(name, tag[2:5])]
        groups = {key: min(a, b) if g in (a, b) else g for key, g in groups.items()}
    return groups


def disputes(rows):
    bad = set()
    for r in read(ROOT / PAIRS):
        if r["table"] == "S19A":
            i, j = int(r["line"]), int(r["other_line"])
            if rows[i]["Focal"] == rows[j]["Focal"] == "1.0":
                bad.update([i, j])
    return bad


def annotation(tag, rows, bad):
    times, candidates = {}, []
    for i, r in rows.items():
        if r["Tag"] != "sw" + tag[-4:]:
            continue
        start = D(r["TsTo"] or "NaN")
        if not start.is_finite() or start < 0:
            continue
        n = int(r["nClicks"])
        gaps = [D(r[f"ICI{k}"] or "NaN") for k in range(1, n)] if 2 <= n <= 41 else []
        valid = gaps and all(g.is_finite() and g > 0 for g in gaps)
        duration = sum(gaps) if valid else D(r["Duration"] or 0)
        end = start + (duration if duration.is_finite() and duration > 0 else 0)
        times[i] = start, end
        if (valid and 4 <= n <= 12 and min(gaps) >= D(".015") and duration <= 2
                and r["Focal"] in ("0.0", "1.0") and i not in bad
                and not any(lo <= int(r["codaNUM2018"]) <= hi for lo, hi in RANGES)):
            candidates.append((i, int(r["Focal"][0]), list(accumulate(gaps, initial=start))))
    anchors = [(i, role, t) for i, role, t in candidates if not any(
        j != i and e >= t[0] - D(".01") and s <= t[-1] + D(".01")
        for j, (s, e) in times.items())]
    return sorted(s for s, _ in times.values()), anchors


def ordinary(marks, starts, on, off):
    fit, tests, run = [], [], []
    low, high = D(".5"), D("1.5")
    for i in range(1, len(marks) - 1):
        t = marks[i]
        j = bisect_left(starts, t)
        if not (on + 1 <= t <= off - 1 and low <= t - marks[i-1] <= high
                and low <= marks[i+1] - t <= high
                and all(abs(s - t) > 60 for s in starts[max(0, j-1):j+1])):
            run.clear()
            continue
        if t // 120 % 2 == 0:
            run.clear()
            fit.append(t)
        elif 18 <= t % 120 < 102:
            run.append(t)
            if len(run) == 24:
                tests.append(run)
                run = []
        else:
            run.clear()
    return fit, tests


def detrend(z):
    """Project the next-to-last dimension off a constant and a slope."""
    t = np.arange(z.shape[-2], dtype=float)
    t -= t.mean()
    t = t[:, None]
    centered = z - z.mean(axis=-2, keepdims=True)
    return centered - t * ((centered * t).sum(axis=-2, keepdims=True) / (t.T @ t))


def basis(lag):
    return np.maximum(0., 1 - np.abs(lag[..., None] - NODES) / .05)


def train(ts, sensors):
    if len(ts) < 500:
        return len(ts), None
    ix = np.array([ceil((t - D(".35")) * 10) for t in ts])[:, None] + np.arange(7)
    ok = np.isfinite(sensors[ix]).all(axis=(1, 2))
    n = int(ok.sum())
    if n < 500:
        return n, None
    lag = ix[ok] / 10 - np.array(ts, dtype=float)[ok, None]
    x = detrend(basis(lag)).reshape(-1, 9)
    y = detrend(sensors[ix[ok]]).reshape(-1, 6)
    pulse, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    return n, pulse if rank == 9 else None


def credit(margin):
    return .5 + .5 * np.sign(margin)


def templates(t, samples, pulse):
    other = [t[0] + t[-1] - v for v in reversed(t)]
    lag = samples[:, None] / 10 - np.array([t, other], dtype=float)[:, None, :]
    return detrend(basis(lag).sum(axis=2) @ pulse)


def compare(t, on, off, sensors, pulse, coda):
    lo, hi = ceil(t[0]*10) - 5, ceil(t[-1]*10) + 5
    if lo - 170 < on*10 or hi + 170 > off*10:
        return None
    samples = np.arange(lo, hi)
    offsets = [0, -170, 170] + ([-1, 1] if coda else [])
    y = sensors[samples + np.array(offsets)[:, None]]
    if not np.isfinite(y).all():
        return None
    y = detrend(y)
    p, q = templates(t, samples, pulse)
    m, u = (p + q) / 2, (p - q) / 2

    def dot(a, b):
        # Sensors have separate scales. Never combine their scores here.
        return (a*b).reshape(*a.shape[:-2], -1, 2, 3).sum(axis=(-3, -1))

    power = dot(u, u)
    tied = power <= 1e-24
    margin = dot(y - m, u)
    check = (dot(y - q, y - q) - dot(y - p, y - p)) / 4
    np.testing.assert_allclose(margin, check, rtol=1e-6, atol=1e-10)
    win = credit(np.where(tied, 0., margin))
    scores = np.r_[win[0], win[1:3].mean(axis=0), win[3:, 0]]
    if not coda:
        return scores, None

    b = y[1:3, :, :3]
    alpha = ALPHA[:, None, None, None]
    if tied[0]:
        thresholds = np.full(2, np.inf)
    else:
        thresholds = np.abs((b * u[:, :3]).sum(axis=(1, 2))) / power[0]
        # Independently inject and compare squared residuals in the two orders.
        d = p[:, :3] - q[:, :3]
        loss = lambda z: np.square(z).sum(axis=(-2, -1))
        direct = (credit(loss(b+alpha*d)-loss(b)) + credit(loss(b-alpha*d)-loss(b))) / 2
        np.testing.assert_allclose(direct, planted(thresholds).T)
    return scores, thresholds


def planted(thresholds):
    return .5 + .5 * credit(ALPHA - np.asarray(thresholds)[..., None])


def simultaneous(times, sensors, pulse):
    """Extra check in overlap.md. Exact expectation over complete recordings."""
    shared, fixed, neighbourhood = [], [], []
    for i, t in enumerate(times):
        lo, hi = ceil(t[0]*10) - 5, ceil(t[-1]*10) + 5
        ix = np.arange(lo, hi)
        p, q = templates(t, ix, pulse[:, :3])
        m, u = (p + q) / 2, (p - q) / 2
        power = np.square(u).sum()
        b = detrend(sensors[ix + np.array([[-170], [170]]), :3])
        noise = (b*u).sum(axis=(1, 2))[:, None]
        neighbours = []
        for j, ticks in enumerate(times):
            if i != j and (ticks[0]-D(".25"))*10 <= hi-1 and (ticks[-1]+D(".25"))*10 >= lo:
                extra = templates(ticks, ix, pulse[:, :3])
                neighbours.append((extra*u).sum(axis=(1, 2)))
        neighbourhood.append(len(neighbours))

        def correct(bias):
            if power <= 1e-24:
                return np.full(len(ALPHA), .5)
            return (credit(ALPHA*power+bias) + credit(ALPHA*power-bias)).mean(axis=0) / 2

        fixed.append(correct(noise + (ALPHA-1)*(m*u).sum()))
        shared.append(np.mean([correct(noise + ALPHA*sum(vals))
                               for vals in product(*neighbours)], axis=0))
    return np.array(neighbourhood), np.mean(shared, axis=0), np.mean(fixed, axis=0)


def threshold(dates):
    """20% resolved gives 50 + 20/2 = 60% correct. Take the infimum."""
    z = [r["thresholds"] for r in dates]
    weighted = sorted((t, Fraction(1, len(x))) for x in z for t in x)
    mass = 0
    for t, w in weighted:
        mass += w
        if 5 * mass >= len(z):
            return t
    raise ValueError("empty threshold set")


# Exploratory diagnostic specified in another.md after seeing the first results.
LAGS = [0, -170, 170, -1, 1, -2, 2, -5, 5, -10, 10, -20, 20, -50, 50]


def matched(cases, lines=False):
    by_size = defaultdict(list)
    for line, t in cases:
        by_size[len(t)].append((t[-1] - t[0], line, t))
    for group in by_size.values():
        group.sort()
        while group:
            d, first, a = group.pop(0)
            for i, (e, second, b) in enumerate(group):
                if e <= d * D("1.10") and abs(a[0] - b[0]) >= 5:
                    group.pop(i)
                    yield (first, second) if lines else (a, b)
                    break


def diagnostic(cases, sensors, pulse):
    distances, thresholds = [], []

    def trial(t, donor=None):
        ix = np.arange(ceil(t[0]*10) - 5, ceil(t[-1]*10) + 5)
        y = detrend(sensors[ix + np.array(LAGS)[:, None], :3])
        assert np.isfinite(y).all()

        def choose(p, q):
            if np.linalg.norm(p-q) <= 2e-12:
                return np.full(len(LAGS), .5)
            loss = lambda z: ((y-z)**2).sum(axis=(1, 2))
            return credit(loss(q)-loss(p))

        p, q = templates(t, ix, pulse[:, :3])
        own = choose(p, q)
        if donor is None:
            return own
        scale = (t[-1] - t[0]) / (donor[-1] - donor[0])
        other = [t[0]] + [t[0] + scale*(r-donor[0]) for r in donor[1:-1]] + [t[-1]]
        u, v = templates(other, ix, pulse[:, :3])
        all_three = np.array([own, choose(u, v), choose(p, u)])

        # Descriptive sensitivity check after seeing the exchange rates (scale.md).
        def distance(a, b):
            return float(1000*sum(abs(x-z) for x, z in zip(a, b))/(len(a)-2))

        def reverse(a):
            return [a[0]+a[-1]-x for x in reversed(a)]

        def limit(a, b):
            half = (a-b)/2
            h = np.square(half).sum()
            if h <= 1e-24:
                return np.full(2, np.inf)
            return np.abs((y[1:3]*half).sum(axis=(1, 2))) / h

        distances.append([distance(t, reverse(t)), distance(other, reverse(other)),
                          distance(t, other)])
        thresholds.append([limit(p, q), limit(u, v), limit(p, u)])
        return np.r_[all_three[:, 0], all_three[:, 1:3].mean(axis=1)]

    shifts = np.mean([trial(t) for _, t in cases], axis=0)
    pairs = [(trial(a, b) + trial(b, a))/2 for a, b in matched(cases)]
    return (shifts, len(pairs), np.mean(pairs, axis=0) if pairs else None,
            np.asarray(distances), np.asarray(thresholds))


def review(dates, selected, rows, role, distances):
    """Post-review description of the original pairs, each counted once."""
    counts = Counter()
    different = Counter()
    for r in dates:
        if r["tag"] not in selected:
            continue
        for i, j in matched(r["cases"][role], lines=True):
            guy, tree = (rows[i][k] == rows[j][k] for k in
                         ("guy_coda_type", "decision_tree_coda_type"))
            counts[guy, tree] += 1
            if not guy:
                different[r["tag"]] += 1
    shifts = distances[:, 2].reshape(-1, 2)
    assert len(shifts) == sum(counts.values())
    print("type review: pairs, same guy, same tree, both differ, both shifts >=100 ms",
          len(shifts), counts[True, True] + counts[True, False],
          counts[True, True] + counts[False, True], counts[False, False],
          (shifts >= 100).all(axis=1).sum())
    print("different guy by tag", dict(different))


def exchanges(dates, rows):
    print("diagnostic lags in samples", LAGS)
    for role in (0, 1):
        print("Focal", role)
        selected = {}
        shifts = []
        for r in dates:
            profile, n, rates, distances, limits = r["diagnostic"][role]
            shifts.append(profile)
            print(r["tag"], n, rates)
            if n >= 3:
                selected[r["tag"]] = (r["group"], n, rates, distances, limits)
        print("profile", np.mean(shifts, axis=0))
        if selected:
            def stats(drop=None):
                v = np.mean([x[2] for x in selected.values() if x[0] != drop], axis=0)
                return np.r_[v, v[0] - v[1], v[3] - v[4]]
            print("dates, pairs, rates, differences", len(selected),
                  sum(x[1] for x in selected.values()), stats())
            for g in sorted({x[0] for x in selected.values()}):
                print("drop", g, stats(g))
            d = np.vstack([x[3] for x in selected.values()])
            review(dates, selected, rows, role, d)
            print("zero displacements", (d == 0).sum(axis=0))
            print("quartiles (ms)", np.percentile(d, [25, 50, 75], axis=0))
            for j in range(3):
                z = [x[4][:, j, :].ravel() for x in selected.values()]
                print("plant", j, np.mean([planted(v).mean(axis=0) for v in z], axis=0),
                      "threshold", threshold([dict(thresholds=v) for v in z]))
    print("omit 106 114", summary([r for r in dates if r["tag"][-4:-1]
                                   not in ("106", "114")]))


def panel(folder, tag, wear, clicks, rows, bad):
    import s06
    mat = s06.loadmat(folder / f"S06/{tag}prh10.mat", repair=["end"],
                      variable_names=["fs", "A", "M"])
    if mat["fs"].item() != 10:
        raise ValueError(f"sampling rate on {tag}")
    sensors = np.column_stack((mat["A"], mat["M"]))
    on = int(wear["on_whale_s"])
    off = min(D(int(wear["off_whale_s"])), D(len(sensors))/10)
    if tag == "sw14_106a":
        off = min(off, D(30000))
    starts, anchors = annotation(tag, rows, bad)
    training, tests = ordinary(clicks, starts, on, off)
    n, pulse = train(training, sensors)
    if pulse is None:
        print(tag, n, "insufficient calibration")
        return None
    if tag == "sw14_114b":
        flip = np.array([-1., 1., 1., 1., -1., 1.])
        reflected = sensors * flip
        _, mirror = train(training, reflected)
        np.testing.assert_allclose(mirror, pulse * flip, atol=1e-12)

    values = defaultdict(list)
    cases = defaultdict(list)
    limits, focal = [], []
    examples = {}
    for line, role, t in anchors:
        case = compare(t, on, off, sensors, pulse, True)
        if case is None:
            continue
        score, cutoff = case
        if tag == "sw14_114b":
            alt = compare(t, on, off, reflected, mirror, True)
            np.testing.assert_allclose(alt[0], score)
            np.testing.assert_allclose(alt[1], cutoff)
        values[role].append(score)
        cases[role].append((line, t))
        if role == 1:
            focal.append(t)
            limits.extend(cutoff)
            examples.setdefault(score[0], line)
    for t in tests:
        case = compare(t, on, off, sensors, pulse, False)
        if case is not None:
            values[24].append(case[0])
            values[5].append(compare(t[:5], on, off, sensors, pulse, False)[0])
    counts = [len(values[k]) for k in (1, 0, 24)]
    if any(a < b for a, b in zip(counts, (5, 5, 10))):
        print(tag, n, *counts, "excluded (support)")
        return None
    means = {k: np.mean(v, axis=0) for k, v in values.items()}
    limits = np.asarray(limits)
    rates = planted(limits).mean(axis=0)
    print(tag, n, *counts, " ".join(f"{x:.6f}" for x in
          [*means[1], *means[0], *means[24], *means[5], *rates]))
    print("  first listed/reversed lines", examples.get(1), examples.get(0))
    neighbours, shared, fixed = simultaneous(focal, sensors, pulse)
    print("  neighbours (affected/max)", np.count_nonzero(neighbours), max(neighbours),
          "shared", shared, "fixed", fixed)
    return dict(tag=tag, counts=counts, means=means, thresholds=limits, rates=rates,
                neighbours=neighbours, shared=shared, fixed=fixed,
                cases=cases, diagnostic={k: diagnostic(v, sensors, pulse) for k, v in cases.items()})


def summary(dates):
    first, second, full, short = (np.mean([r["means"][k] for r in dates], axis=0)
                                  for k in (1, 0, 24, 5))
    return np.r_[first, second, full, short, np.mean([r["rates"] for r in dates], axis=0),
                 threshold(dates), first[0]-first[2], first[0]-second[0], full[0]-full[2]]


def main(folder):
    inputs(folder)
    sys.path.insert(0, str(ROOT / "tools"))
    rows = dict(enumerate(read(folder / TABLE), 2))
    groups = grouping(rows)
    bad = disputes(rows)
    wear = {r["tag"]: r for r in read(ROOT / WEAR)}
    clicks = click_lists(folder / CLICKS)
    print("tag fit F1 F0 blocks | in order F1 F0 24 5: A M shiftedA shiftedM",
          "(codas also -1A +1A) | plant 0 1 2 4 8")
    dates = []
    for tag in TAGS:
        result = panel(folder, tag, wear[tag], clicks[tag], rows, bad)
        if result:
            result["group"] = groups[tag[-4:-1]]
            dates.append(result)
    total = np.sum([r["counts"] for r in dates], axis=0)
    print("included dates and counts", len(dates), total)
    if len(dates) < 6 or total[0] < 150:
        print("Inconclusive support")
        return
    print("as above plus threshold, F1-shift, F1-F0, 24-shift")
    np.set_printoptions(precision=8, linewidth=130)
    print("all", summary(dates))
    neighbours = np.concatenate([r["neighbours"] for r in dates])
    print("affected/max", np.count_nonzero(neighbours), max(neighbours))
    for key in ("shared", "fixed"):
        print(key, np.mean([r[key] for r in dates], axis=0))
    for field in ("tag", "group"):
        omissions = []
        for item in sorted({r[field] for r in dates}):
            omitted = [r["tag"] for r in dates if r[field] == item]
            stats = summary([r for r in dates if r[field] != item])
            print("omit", *omitted, "F1 and advantages", stats[[0, -3, -2]])
            omissions.append(stats)
        print(field, "min", np.min(omissions, axis=0))
        print(field, "max", np.max(omissions, axis=0))
    print("omit 106 061 090", summary([r for r in dates if r["tag"][-4:-1]
                                      not in ("106", "061", "090")]))
    exchanges(dates, rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
