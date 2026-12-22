"""Independent reconstruction of the primary and endpoint forecasts in #453."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PINS = Path(__file__).parent / "translator" / "sensors.sha256"
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
STOP = {"sw106a": 30655, "sw119a": 33470, "sw061b": 26830,
        "sw078a": 35600, "sw085a": 34260}
Mark = namedtuple("Mark", "line tag t who gaps")


def verify(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong file version: {file.name}")


def annotations(file):
    verify(file, TABLE)
    days = defaultdict(list)
    with file.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t, tag, n = Decimal(r["TsTo"]), r["Tag"], int(r["nClicks"])
            gaps = tuple(Decimal(r[f"ICI{j}"]) for j in range(1, n)) if 2 <= n <= 41 else ()
            days[tag[:5]].append(Mark(i, tag, t, r["Focal"], gaps))
    return days


def duplicate(m, day):
    for v in day:
        if len(v.gaps) != len(m.gaps):
            continue
        if m.tag == v.tag and (v.who != "1.0" or abs(v.t - m.t) > Decimal(".1")):
            continue
        if all(abs(a-b) <= Decimal(".002") for a, b in zip(m.gaps, v.gaps)):
            return True
    return False


def posture(ypr):
    """Scalar-first unit quaternions for ZYX yaw, pitch, roll."""
    cy, cp, cr = np.cos(ypr.T / 2)
    sy, sp, sr = np.sin(ypr.T / 2)
    return np.column_stack((cy*cp*cr + sy*sp*sr, cy*cp*sr - sy*sp*cr,
                            cy*sp*cr + sy*cp*sr, sy*cp*cr - cy*sp*sr))


def measures(q):
    # Shortest chord on the unit quaternion sphere. Each span is two seconds.
    def rate(a, b):
        d = np.minimum(np.linalg.norm(a-b, axis=-1), np.linalg.norm(a+b, axis=-1))
        return np.degrees(2*np.arcsin(d/2))
    path = rate(q[:, 1:], q[:, :-1]).sum(axis=1)
    net = rate(q[:, -1], q[:, 0])
    if np.any(path + 1e-9 < net):
        raise ValueError("Path shorter than endpoint distance")
    return np.column_stack((path, net))


def forecast(data, starts, u):
    lags = np.r_[0, 12:121:6]
    centers = u - 10*lags
    ok = (centers >= 40) & (centers + 40 < len(data))
    windows = centers[ok, None] + np.arange(-40, 41)
    ok[ok] = np.isfinite(data[windows]).all(axis=(1, 2))
    if not ok[0] or ok.sum() < 6:
        return None
    centers, lags = centers[ok], lags[ok]

    def present(c, times):
        t = Decimal(int(c)) / 10
        return int(bisect_left(times, t) > bisect_left(times, t-4))

    def span(start):
        samples = centers[:, None] + start + np.arange(0, 21, 5)
        q = posture(data[samples.ravel(), 1:])
        return measures(q.reshape(-1, 5, 4))

    p = data[:, 0]
    features = np.column_stack((p[centers]/10, (p[centers]-p[centers-40])/2,
                                np.log1p(span(-40)), np.log1p(span(-20)),
                                [[present(c, s) for s in starts] for c in centers]))
    distance = np.abs(features-features[0]).sum(axis=1)
    order = sorted(range(1, len(centers)), key=lambda i: (round(float(distance[i]), 8), lags[i]))
    chosen = order[:5]
    target = span(20)
    forecast = np.median(target[chosen], axis=0)
    return ",".join(map(str, lags[chosen])), np.column_stack((target[0], forecast))


def cases(root, reverse_pitch=False):
    days = annotations(root / "S19A" / "retag.csv")
    records, counts = [], Counter()
    used = set()
    for row in sorted(PINS.read_text().splitlines(), key=lambda r: r.split()[1]):
        digest, name = row.split()
        tag = "sw" + name[5:9]
        date = tag[:5]
        if date in used or date in ("sw133", "sw134"):
            continue
        used.add(date)
        file = root / "S06" / name
        verify(file, digest)
        fields = ["p", "head", "pitch", "roll"]
        mat = loadmat(file, squeeze_me=True, variable_names=fields + ["fs"])
        if mat["fs"] != 10:
            raise ValueError(name)
        data = np.column_stack([mat[x] for x in fields])
        if reverse_pitch:
            data[:, 2] *= -1
        if tag in STOP:
            data = data[:10*(STOP[tag]-30)]
        same = [v for v in days[date] if v.tag == tag]
        times = Counter(v.t for v in same)
        starts = [sorted(v.t for v in same if v.who == w) for w in ("0.0", "1.0")]
        for m in same:
            if m.who != "0.0":
                continue
            counts["starts"] += 1
            if times[m.t] > 1:
                counts["tied"] += 1
            elif bisect_left(starts[0], m.t-4) < bisect_left(starts[0], m.t):
                counts["recent"] += 1
            elif not m.gaps or min(m.gaps) <= 0:
                counts["invalid"] += 1
            elif duplicate(m, days[date]):
                counts["duplicate"] += 1
            else:
                k = int(m.t*10 // 1)
                a, b = (forecast(data, starts, t) for t in (k, k-60))
                if a is None or b is None:
                    counts["coverage"] += 1
                else:
                    records.append((m.line, m.tag, k, a[0], b[0], np.stack([a[1], b[1]])))
    print(dict(counts), "scored", len(records))
    return sorted(records)


def report(records):
    groups = defaultdict(list)
    for _, tag, _, _, _, values in records:
        y, baseline = np.moveaxis(values, -1, 0)
        gain = ((np.log1p(y) - np.log1p(baseline))**2
                - (np.log1p(y) - np.log1p(.9*baseline))**2)
        groups[tag].append(gain.ravel())
    print("tag n gain L D early-L early-D")
    means = []
    for tag, gains in sorted(groups.items()):
        means.append(np.mean(gains, axis=0))
        print(tag, len(gains), *(f"{x:+.10f}" for x in means[-1]))
    print("equal dates", *(f"{x:+.10f}" for x in np.mean(means, axis=0)))
    diff = np.array([v[0]-v[2] for v in means])
    tail = sum(np.mean(diff*s) >= diff.mean()-1e-12 for s in product([-1, 1], repeat=len(means)))
    print(f"L minus early L {diff.mean():+.10f}  sign tail {tail}/{2**len(diff)}")
    for i, tag in enumerate(sorted(groups)):
        other = np.delete(np.array(means)[:, 0], i)
        contrast = np.delete(diff, i)
        if other.mean() <= 0 or contrast.mean() <= 0:
            print(f"fails without {tag}  L {other.mean():+.10f}  contrast {contrast.mean():+.10f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--reverse-pitch", action="store_true")
    args = parser.parse_args()
    test = np.zeros((5, 3))
    test[:, 0] = np.deg2rad([0, 10, 20, 10, 0])
    np.testing.assert_allclose(measures(posture(test)[None]), [[20, 0]])
    rows = cases(args.root, args.reverse_pitch)
    report(rows)
    if args.cases:
        with args.cases.open("w", encoding="utf-8", newline="") as f:
            for *ids, values in rows:
                print(*ids, *(f"{x:.6f}" for x in values.ravel()), sep="\t", file=f)
