"""T-3557. Two retrospective choices on the recordings used in T-2648. See plan.md."""

import argparse
import csv
import hashlib
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
LABELS = HERE.parent / "behaviour-labels"
TABLE = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
MANIFEST = "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
ORDER = [
    "106a",
    "106b",
    "114a",
    "114b",
    "085a",
    "097a",
    "100a",
    "100b",
    "103a",
    "115b",
    "133a",
    "134a",
]
PAIRS = [
    ("119a", "119b", 1870.17),
    ("061b", "061c", 3833.84),
    ("078a", "078b", 1224.22),
    ("090a", "090b", 1449.72),
    ("091a", "091b", 2011.47),
]
READINGS = ("A", "length", "direction", "field", "M", "cosine", "residual")
SHIFTS = (0, -17, 17, -0.25, 0.25, -1, 1)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, pin, lf=False):
    if lf:
        h = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    else:
        with path.open("rb") as f:
            h = hashlib.file_digest(f, "sha256").hexdigest()
    require(h == pin, f"Bad SHA-256 for {path.name}")


def inputs(table, folder):
    verify(table, TABLE)
    manifest, csvfile = LABELS / "inputs.sha256", LABELS / "deployments.csv"
    verify(manifest, MANIFEST, True)
    verify(csvfile, WEAR, True)
    pins = {f: h for h, f in map(str.split, manifest.read_text().splitlines())}
    tags = ORDER + [tag for a, b, _ in PAIRS for tag in (a, b)]
    files, aliases, wear = {}, {}, {}
    for row in csv.DictReader(csvfile.read_text(encoding="utf-8").splitlines()):
        name = row["tag"]
        tag = name[5:]
        if tag in tags:
            file = folder / (name + ("prh13.mat" if tag == "134a" else "prh10.mat"))
            verify(file, pins[file.name])
            files[tag] = file
            aliases[name + ("d" if tag == "134a" else "")] = tag
            wear[tag] = int(row["on_whale_s"]), int(row["off_whale_s"])
    rows = defaultdict(list)
    with table.open("rb") as f:
        next(f)
        for line in f:
            _, t, name, _ = line.split()
            tag = aliases.get(name[1:-1].decode("ascii"))
            if tag:
                rows[tag].append(float(t))
    require(set(rows) == set(files) == set(tags), "Incomplete inputs")
    times = {tag: np.unique(ts) for tag, ts in rows.items()}
    print("Verified 22 sensor files, click table, wear and pin manifests.")
    print("tag rows unique leftover near skip wear middle early late")
    for tag in tags:
        require(np.isfinite(times[tag]).all(), tag)
    return files, wear, times, {k: len(v) for k, v in rows.items()}


def bias_residual(u, length, fs, bounds):
    x, y, z = u.T
    design = np.column_stack((np.ones(len(x)), x, y, z, x * x, y * y, x * y, x * z, y * z))
    time = np.arange(len(u)) / fs
    use = (time >= bounds[0] + 48) & (time < sum(bounds) / 2 - 60)
    require(np.isfinite(design[use]).all() and np.isfinite(length[use]).all(), "Bias fit")
    b = np.linalg.lstsq(design[use], length[use], rcond=1e-12)[0]
    return length - design @ b


def load(tag, file, bounds, order):
    m = loadmat(file, variable_names=("A", "M", "fs"), squeeze_me=True)
    a, b, fs = m["A"].astype(float), m["M"].astype(float), float(m["fs"])
    require(a.shape == b.shape and a.ndim == 2 and a.shape[1] == 3, tag)
    require(fs == (12.5 if tag == "134a" else 10), tag)
    if tag in {"106b", "114b", "119b"}:
        a[:, 0] *= -1
    r, s = (np.linalg.norm(v, axis=1, keepdims=True) for v in (a, b))
    require(all(not np.any(h == 0) for h in (r, s)), tag)
    u = a / r
    data = {"A": a, "length": r, "direction": u, "field": s}
    if order:
        data.update(
            M=b,
            cosine=(u * (b / s)).sum(axis=1, keepdims=True),
            residual=bias_residual(u, r, fs, bounds),
        )
    return fs, data


def fives(x, y, radius=3, both=False):
    """T-1338. Test the first-list floor alone and also both-list floors."""
    g, h = np.diff(x), np.diff(y)
    lo, hi = (np.searchsorted(y[:-4], x[:-4] + k) for k in (-radius, radius))
    i = np.repeat(np.arange(len(lo)), hi - lo)
    j = lo[i] + np.arange(len(i)) - np.r_[0, (hi - lo).cumsum()][i]
    good = np.ones(len(i), dtype=bool)
    for k in range(4):
        good &= (g[i + k] > 0.2) & (np.abs(g[i + k] - h[j + k]) < 0.002)
        if both:
            good &= h[j + k] > 0.2
    return i[good], j[good]


def shared(x, y, both=False):
    i, j = fives(x, y, both=both)
    pairs = {(x[p + k], y[q + k] - x[p + k]) for p, q in zip(i, j) for k in range(5)}
    chains = []
    for t, d in sorted(pairs):
        for chain in reversed(chains):
            if t - chain[-1][0] <= 60 and abs(d - chain[-1][1]) < 0.02:
                break
        else:
            chain = []
            chains.append(chain)
        chain.append((t, d))
    return len(i), [c for c in chains if len(c) >= 12]


def select(tags, times, rows, wear, offset=0, error=0):
    """Block before masking. Positive error selects the stricter concurrent-plan screen."""
    streams = [times[tags[0]]]
    spans = []
    start, end = wear[tags[0]]
    skip = tags[0] == "091a"
    if len(tags) == 2:
        streams.append(times[tags[1]] + offset)
        if error:
            x, y = streams
            i, j = fives(x, y, radius=3 + error)
            lo = np.minimum(x[i], y[j]) - (60 + error)
            hi = np.maximum(x[i + 4], y[j + 4]) + (60 + error)
            spans = list(zip(lo, hi))
            print(tags[0][:3], "five-mark matches", len(spans))
        else:
            n, chains = shared(*streams)
            other_n, other = shared(*streams, both=True)
            print(
                tags[0][:3],
                "fives",
                n,
                other_n,
                "chains",
                [len(c) for c in chains],
                "identical under both floors",
                chains == other,
            )
            spans = [(c[0][0] - 60, c[-1][0] + 60) for c in chains]
        on, off = wear[tags[1]]
        start, end = max(start, on + offset), min(end + 11.23 * skip, off + offset)
    mid = (start + end) / 2
    keys, native = [], []
    for owner, (tag, t) in enumerate(zip(tags, streams)):
        lost = {"left": 0, "near": 0, "skip": 0, "wear": 0, "middle": 0, "early": 0, "late": 0}
        gap = np.diff(t)
        for run in np.split(t, np.flatnonzero((gap < 0.25) | (gap > 1.5)) + 1):
            count, left = divmod(len(run), 48)
            lost["left"] += left
            for block in run[: 48 * count].reshape(-1, 48):
                first, last = block[0], block[-1]
                if any(first <= b and last >= a for a, b in spans):
                    lost["near"] += 1
                    continue
                if skip and first <= 6443.23 + 18 + error and last >= 6432 - 18 - error:
                    lost["skip"] += 1
                    continue
                local = [block - 11.23 if skip and first > 6443.23 else block]
                if len(tags) == 2:
                    local.append(block - offset)
                if any(
                    v[0] < wear[k][0] + 48 + error or v[-1] > wear[k][1] - 48 - error
                    for k, v in zip(tags, local)
                ):
                    lost["wear"] += 1
                    continue
                if last < mid - 60 - 2 * error:
                    side = 0
                elif first > mid + 60 + 2 * error:
                    side = 1
                else:
                    lost["middle"] += 1
                    continue
                lost[("early", "late")[side]] += 1
                keys.append((owner, side))
                native.append(local)
        require(lost["left"] + 48 * (sum(lost.values()) - lost["left"]) == len(t), tag)
        print(tag, rows[tag], len(t), *lost.values())
    return np.array(keys).T, np.array(native).transpose(1, 0, 2), len(spans)


def features(d, clock, rate, shifts):
    """Trials x shifts x features. d[i-1] is the difference centred at sample i."""
    q = rate * (clock[:, None, :] + np.array(shifts)[None, :, None])
    i = np.floor(q).astype(int)
    f = (q - i)[..., None, None]
    k = i[..., None] + np.arange(-3, 2)
    require(k.min() >= 0 and k.max() + 1 < len(d), "Missing support")
    x = ((1 - f) * d[k] + f * d[k + 1]).reshape(*q.shape, -1)
    require(np.isfinite(x).all(), "Nonfinite support, including shifts")
    size = np.linalg.norm(x, axis=-1, keepdims=True)
    return (x / np.where(size == 0, 1, size)).mean(axis=2)


def fit(v):
    x = v[:, 0] - v[:, 1:3].mean(axis=1)
    c = np.cov(x.T, bias=True)
    c += np.eye(len(c)) * (0.1 * np.trace(c) / len(c))
    w = np.linalg.solve(c, x.mean(axis=0))
    scale = w @ c @ w
    require(scale > 0, "Degenerate calibration")
    return w / np.sqrt(scale)


def rival(t, local=False):
    alt = t.copy()
    if local:
        alt[:, 1:46:2] = t[:, :46:2] + t[:, 2::2] - t[:, 1:46:2]
    else:
        alt[:, 1:-1] = t[:, :1] + t[:, -1:] - t[:, -2:0:-1]
    return alt


def order_scores(inputs_, trials, labels):
    files, wear, times, rows = inputs_
    train = 0
    for tag in ORDER:
        (_, side), (t,), _ = select([tag], times, rows, wear)
        require(np.bincount(side, minlength=2).min() >= 20, tag + " abstains")
        train += np.sum(side == 0)
        rate, data = load(tag, files[tag], wear[tag], True)
        labels[tag] = np.full(np.sum(side), 1)
        for key, a in data.items():
            d = np.diff(a, n=2, axis=0)
            v = features(d, t, rate, SHIFTS[:3])
            w = fit(v[side == 0])
            for local, task in enumerate(("order", "adjacent")):
                alt = rival(t[side == 1], local)
                fake = features(d, alt, rate, SHIFTS[:3])
                trials[task, key][tag] = (v[side == 1] - fake) @ w
    main = np.vstack(list(trials["order", "A"].values()))
    require(
        train == 2005 and len(main) == 2445 and (main[:, 0] > 0).sum() == 1610,
        "T-2648 order result changed",
    )


def paired_scores(inputs_, trials, labels):
    files, wear, times, rows = inputs_
    for one, two, offset in PAIRS:
        tags = [one, two]
        (owner, side), native, n = select(tags, times, rows, wear, offset)
        require(n == {"119": 1, "061": 2, "078": 0, "090": 3, "091": 3}[one[:3]], one)
        counts = np.bincount(2 * side + owner, minlength=4).reshape(2, 2)
        complete = counts.min() >= 20
        require(complete == (one != "078a"), one + " support changed")
        scoreable = counts.min(axis=1)[1 - side] >= 20
        print(one[:3], "calibration losses", int((~scoreable).sum()))
        records = [load(k, files[k], wear[k], False)[1] for k in tags]
        for key in READINGS[:4]:
            shifts = SHIFTS if key in ("A", "length") else SHIFTS[:5]
            scores = np.full((2, len(side), len(shifts)), np.nan)
            reversals = np.full((2, len(side), 3), np.nan)
            for i, t in enumerate(native):
                d = np.diff(records[i][key], n=2, axis=0)
                v = features(d, t, 10, shifts)
                fake = features(d, rival(t), 10, SHIFTS[:3])
                for s in (0, 1):
                    if counts[s].min() < 20:
                        continue
                    w = fit(v[(side == s) & (owner == i)])
                    use = side != s
                    scores[i, use] = v[use] @ w
                    reversals[i, use] = (v[use, :3] - fake[use]) @ w
            for i, tag in enumerate(tags):
                use = scoreable & (owner == i)
                if not use.any():
                    continue
                labels[tag] = side[use]
                own, other = scores[i, use], scores[1 - i, use]
                margins = own[:, :5] - other[:, :5]
                if len(shifts) == 7:
                    margins = np.column_stack((margins, own[:, :1] - other[:, 5:]))
                trials["list", key][tag] = margins
                trials["listed", key][tag] = reversals[i, use]
                trials["other", key][tag] = reversals[1 - i, use]


def credit(x):
    require(np.isfinite(x).all(), "Missing prediction")
    return (1 + np.sign(x)) / 2


def day_means(tag_scores):
    days = defaultdict(list)
    for tag, score in tag_scores.items():
        days[tag[:3]].append(score.mean(axis=0))
    return {d: np.mean(v, axis=0) for d, v in days.items()}


def merged(days, group):
    remaining = [v for k, v in days.items() if k not in group]
    combined = [v for k, v in days.items() if k in group]
    return np.mean(remaining + [np.mean(combined, axis=0)], axis=0)


def meets_o(v):
    return v[0] >= 0.55 and v[0] - v[1:3].mean() >= 0.05


def statistics(task, key, margins, labels):
    paired = task in ("list", "listed", "other")
    values = {t: credit(v) for t, v in margins.items()}
    print("\n" + task, key)
    for tag, v in values.items():
        missed = np.flatnonzero(v[:, 0] == 0)
        print(
            tag,
            len(v),
            "wins",
            *(v == 1).sum(axis=0),
            "first loss",
            missed[0] + 1 if len(missed) else "-",
            "ties",
            *(v == 0.5).sum(axis=0),
        )
    values.pop("078a", None)
    all_scores = np.vstack(list(values.values()))
    days = day_means(values)
    a = np.array(list(days.values()))
    n = len(a)
    for day, rate in days.items():
        print(day, rate.round(6))
    mean = a.mean(axis=0)
    loo = (a.sum(axis=0) - a) / (n - 1)
    delta = a[:, 0] - a[:, 1:3].mean(axis=1)
    diff = loo[:, 0] - loo[:, 1:3].mean(axis=1)
    signs = np.array(list(product((-1, 1), repeat=n)))
    rank = np.sum((signs * delta).sum(axis=1) >= delta.sum() - 1e-12)
    combined = merged(days, ("090", "091") if paired else ("133", "134"))
    repeats = merged(days, ("119", "078", "090", "091") if paired else ("114", "100", "133", "134"))
    print("pooled", len(all_scores), "credits", *all_scores.sum(axis=0))
    print(
        "mean",
        mean.round(8),
        f"gap {delta.mean():.8f}",
        "positive",
        (delta > 0).sum(),
        "signs",
        rank,
        "/",
        len(signs),
    )
    print(
        f"drop one range {loo[:, 0].min():.6f} {loo[:, 0].max():.6f} gap {diff.min():.6f} {diff.max():.6f}"
    )
    print("adjacent dates", combined.round(6), "repeat wearers", repeats.round(6))
    clean = {t: v for t, v in values.items() if t not in ("106b", "114b", "119a", "119b")}
    print("without mirrored", np.mean(list(day_means(clean).values()), axis=0).round(6))
    if paired:
        late = {t: v[labels[t] == 1] for t, v in values.items()}
        print(
            "late only",
            sum(map(len, late.values())),
            np.mean(list(day_means(late).values()), axis=0).round(6),
        )
        if task == "list":
            if key == "A":
                require(
                    len(all_scores) == 3069 and round(mean[0] * 100, 2) == 67.72,
                    "T-2648 list changed",
                )
            print(
                "list threshold",
                mean[0] >= 0.65
                and (a[:, 0] > 0.50).all()
                and mean[0] - max(mean[1:3].mean(), mean[3:5].mean()) >= 0.10,
            )
    else:
        print("without 115b", np.mean([v for d, v in days.items() if d != "115"], axis=0).round(6))
        if task == "order":
            print(
                "order threshold",
                all(map(meets_o, [mean, combined, *loo])) and (delta > 0).sum() >= 7,
            )
    return mean


def save(path, trials, labels):
    require(not path.resolve().is_relative_to(HERE.parents[1]), "Use an external cases path")
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["task", "reading", "tag", "half", "ordinal", *SHIFTS])
        for (task, key), scores in trials.items():
            for tag, matrix in scores.items():
                for j, row in enumerate(matrix):
                    writer.writerow([task, key, tag, labels[tag][j], j + 1, *row])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("sensors", type=Path)
    parser.add_argument(
        "--cases", type=Path, help="write private score differences to a fresh external CSV"
    )
    args = parser.parse_args()
    data = inputs(args.table, args.sensors)
    trials, labels = defaultdict(dict), {}
    order_scores(data, trials, labels)
    paired_scores(data, trials, labels)
    means = {k: statistics(*k, v, labels) for k, v in trials.items()}
    print("length minus field %.8f" % (means["order", "length"][0] - means["order", "field"][0]))
    if args.cases:
        save(args.cases, trials, labels)


if __name__ == "__main__":
    main()
