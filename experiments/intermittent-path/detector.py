"""T-3719 cc5df4dc8, @ormeilu. Reuse its prefix detector with the site changed."""

from hashlib import file_digest
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TABLE = HERE.parent / "whale-minutes"
SITE = "BLE2019-705"
DIGEST = "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8"


def check(path, expected):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Digest mismatch: {path.name}")


for line in (HERE / "inputs.sha256").read_text().splitlines():
    digest, name = line.split("  ")
    check(ROOT / name, digest)

sys.path[:0] = [str(HERE), str(TABLE), str(HERE.parent / "recheck-adeon-new-track-directional-pace")]
import listen
import numpy as np
import pyarrow.parquet as pq
import score
import tables


def detections(path, stamps):
    fields = {0: "second", 1: "loud", 2: "x", 3: "y", 4: "up", 7: "alike", 8: "khz"}
    tab = pq.read_table(path, columns=["recording", *fields.values()],
                        filters=[("recording", "in", sorted(stamps))], use_threads=False)
    stamps = tab["recording"].to_numpy()
    d = np.zeros((len(tab), 10), dtype="f4")
    for col, field in fields.items():
        d[:, col] = tab[field].to_numpy()
    return {s: d[stamps == s] for s in sorted(set(stamps))}


def rebuild(d, stamp, duration, a):
    # T-2986 stores the transformed delays, without the original extra precision.
    cal = listen.array(SITE, stamp)
    # Released directions are already calibrated.
    cal = cal | {"T": np.eye(3)}
    kept = tables.alone(listen.whales(d, cal, duration))
    tracks, rows, times = {}, {}, {}
    for n, (s, g, t) in enumerate(kept):
        # The parent also returns unused quality and depth diagnostics. Leave them missing.
        tracks[n] = dict(first=int(s[0]), last=int(s[-1]), uneven="", steady=0)
        times[n] = set(t[(t >= 60 * a) & (t < 60 * (a + 1))])
        bearing = np.unwrap(listen.lander.azel(g, cal["up"])[0], period=360)
        level = d[np.searchsorted(d[:, 0], t.astype("f4")), 1]
        gaps, ends = tables.pace.pace(t)
        for m in range(int((s[0] - 30) // 60), int((s[-1] + 30) // 60)):
            own = (t >= m * 60) & (t < m * 60 + 60)
            steady = gaps[(ends >= m * 60) & (ends < m * 60 + 60)]
            angle = tables.compass(np.interp(60 * m + 30, s, bearing))
            rows[n, m] = dict(clicks=int(own.sum()), bearing=tables.cell(angle, 1),
                              loud=tables.cell(tables.middle(level[own]), 1), depth="", range="",
                              interval=tables.cell(np.median(steady), 3) if len(steady) >= 5 else "")
    return tracks, rows, times, kept


NEAR, APART = np.cos(np.radians([3, 6]))


def beams(d, u, start, end):
    """T-2986 beam extraction on one closed window."""
    left, right = np.searchsorted(d[:, 0], [start, end])
    v, rows = u[left:right], d[left:right]
    count = (v @ v.T > NEAR).sum(axis=1)
    result = []
    while len(v) and count.max() >= 12:
        k = count.argmax()
        g = np.median(v[v @ v[k] > NEAR], axis=0)
        g /= np.linalg.norm(g)
        own = rows[v @ g > NEAR]
        t = own[:, 0].astype(float)
        if len(t) >= 12 and listen.far.steady(t) >= 10:
            result.append((g, own[np.r_[True, np.diff(t) > .12]]))
        count[v @ g > APART] = count[k] = 0
    return result


def joins(left, right):
    if not left or not right:
        return []
    dots = np.array([[x @ y for y, _ in right] for x, _ in left])
    best = (dots == dots.max(1)[:, None]) & (dots == dots.max(0)) & (dots > NEAR)
    return [(int(i), int(j)) for i, j in zip(*np.where(best))
            if (dots[i] == dots[i, j]).sum() == (dots[:, j] == dots[i, j]).sum() == 1]


def majority(x, y):
    return 2 * len(x & y) > max(len(x), len(y))


def copies(x, y):
    return max(tables.copy_share(x, y), tables.copy_share(y, x)) >= .25


def detect(raw, stamp, a, details=None):
    """No label arguments. Cut before echo removal or estimating any directions."""
    c = 60 * (a + 1)
    d = raw[raw[:, 0] < c]
    p = a - 2
    tracks, rows, times, kept = rebuild(d, stamp, c, a)
    residents = [k for k in tracks if score.covered(tracks, rows, k, p, a)
                 and all(float(rows[k, m]["loud"]) >= 15 for m in (p - 1, p, a))]
    cal = listen.array(SITE, stamp) | {"T": np.eye(3)}
    if details is not None:
        details.update({k: (times[k], kept[k][2], rows[k, a]) for k in residents})
    if not residents:
        return 0, 0, []
    clean = d[~np.isin(d[:, 0], listen.echoes(d, cal))]
    clean, u = listen.lander.directions(clean, cal)
    ok = clean[:, 8] < 4.6
    clean, u = clean[ok], u[ok].astype("f4")
    early = beams(clean, u, c - 180, c - 120)
    left = beams(clean, u, c - 60, c - 30)
    right = beams(clean, u, c - 30, c)
    links = joins(left, right)

    def angle(g):
        az = listen.lander.azel(g / np.linalg.norm(g), cal["up"])[0]
        return float(tables.cell(tables.compass(az), 1))

    paired = []
    for i, j in links:
        g, x = left[i]
        h, y = right[j]
        both = np.concatenate((x, y))
        paired.append((angle(g + h), both[:, 0].astype(float), np.median(both[:, 1])))

    candidates = []
    for idx, (az, t, level) in enumerate(paired):
        if any(score.angular(angle(g), az) <= 15 for g, _ in early):
            continue
        gaps = tables.pace.pace(t)[0]
        if len(t) < 20 or len(gaps) < 5 or float(tables.cell(level, 1)) < 15:
            continue
        interval = float(tables.cell(np.median(gaps), 3))
        if not .35 <= interval <= 2:
            continue
        for b in residents:
            bearing = float(rows[b, a]["bearing"])
            if score.angular(az, bearing) < 30 or copies(t, np.array(sorted(times[b]))):
                continue
            if any(k != idx and not majority(set(v), times[b])
                   and min(score.angular(z, az), score.angular(z, bearing)) < 30
                   for k, (z, v, _) in enumerate(paired)):
                continue
            pace = tuple(float(rows[b, m]["interval"]) for m in (a, p, p - 1))
            candidates.append((set(t), times[b], (interval, *pace)))
    return len(residents), len(links), candidates


def forecasts(values, y):
    cue, now, earlier, preceding = values
    h = now * min(1.1, max(1 / 1.1, earlier / preceding))
    factor = min(1.25, max(.8, cue / now)) ** .25
    predictions = h, h * factor, h / factor
    losses = None if y is None else [abs(math.log(v) - y) for v in predictions]
    return predictions, losses


def variant(d, c, kind):
    out = d[d[:, 0] < c].copy()
    if kind == "gap":
        out = out[(out[:, 0] < c - 31) | (out[:, 0] >= c - 29)]
    if kind == "grid":
        out[:, 0] = np.round(out[:, 0].astype(float), 3)
    return out[out[:, 0] < c]
