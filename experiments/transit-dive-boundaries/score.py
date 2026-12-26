"""T-2960: compare detection gaps within click segments and archive dives."""

import gzip
import hashlib
import math
import struct
import sys
from array import array
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
ARCHIVE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
SONAR = {
    "sw05_199a",
    "sw05_199b",
    "sw05_199c",
    "sw08_152a",
    "sw09_141a",
    "sw09_142a",
    "sw09_160a",
    "sw16_126a",
    "sw16_130a",
    "sw16_134b",
    "sw16_135a",
    "sw16_136a",
    "sw17_180a",
    "sw17_182a",
    "sw17_182b",
    "sw17_184a",
    "sw17_186a",
    "sw17_186b",
    "sw17_188a",
    "sw17_191a",
    "sw19_241a",
    "sw19_241b",
    "sw19_243a",
    "sw19_245a",
    "sw19_248a",
    "sw19_248b",
    "sw19_250a",
    "sw19_253c",
    "sw19_254a",
    "sw19_255b",
    "sw19_255c",
    "sw19_259b",
}
KINDS = ("same", "different", "outside")


def verify(path, expected):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Wrong version of {Path(path).name}")


def tables(path):
    """Read only fixed XDR vectors of mtab_all and dtab, in stream order."""
    verify(path, ARCHIVE)
    with gzip.open(path) as stream:

        def read(pos, count, string=False):
            stream.seek(pos)
            kind, n = struct.unpack(">II", stream.read(8))
            if n != count or kind & 255 != (16 if string else 14):
                raise ValueError(f"Wrong vector at {pos}")
            if string:
                rows = np.frombuffer(stream.read(17 * n), dtype=[("header", ">u8"), ("tag", "S9")])
                if not np.all(rows["header"] == 0x4000900000009):
                    raise ValueError("Unexpected deployment name")
                return rows["tag"].astype(str)
            return np.frombuffer(stream.read(8 * n), dtype=">f8").astype(float)

        utc = read(177151536, 37301)
        mt = read(177450028, 37301, True)
        tm, depth = (read(p, 37301) for p in (178084153, 179277817))
        dt = read(684560665, 1099, True)
        dives = np.column_stack(
            [read(p, 1099) for p in (684588156, 684596956, 684690612, 684699488)]
        )
    return {
        str(k): (dives[dt == k], np.column_stack((tm, depth, utc))[mt == k]) for k in np.unique(dt)
    }


def clicks(path, tags):
    verify(path, CLICKS)
    raw = {f'"{k}"'.encode(): array("d") for k in tags}
    missing = Counter()
    with open(path, "rb") as f:
        next(f)
        for line in f:
            _, t, k, z = line.split()
            if k not in raw:
                continue
            if b"NA" in (t, z) or not (math.isfinite(float(t)) and math.isfinite(float(z))):
                missing[k.decode().strip('"')] += 1
                continue
            raw[k].extend((float(t), float(z)))
    print("Nonfinite click rows", dict(missing))
    for k in sorted(tags):
        v = np.frombuffer(raw[f'"{k}"'.encode()], dtype=float).reshape(-1, 2)
        yield k, v[v[:, 0].argsort(kind="stable")]


def clock(t, z, minutes):
    """Return match count, median and 90th percentile absolute errors in metres."""
    u, depth = minutes[:, :2].T
    j = np.searchsorted(t, u)
    left, right = np.maximum(0, j - 1), np.minimum(len(t) - 1, j)
    nearest = np.where(abs(t[left] - u) <= abs(t[right] - u), left, right)
    ok = np.isfinite(depth) & (abs(t[nearest] - u) <= 1)
    errors = abs(z[nearest[ok]] - depth[ok])
    if not len(errors):
        return 0, np.inf, np.inf
    return len(errors), *np.percentile(errors, [50, 90])


def screen(tag, records, dives, minutes):
    if not len(minutes):
        return "missing minutes"
    if not len(records):
        return "missing clicks"
    if tag == "sw19_243a":
        return "duplicate"
    start, end, a, b = dives.T
    if not np.isfinite(dives).all() or np.any(start >= end) or np.any(end[:-1] > start[1:]):
        return "invalid dives"
    offset = np.median(minutes[:, 2] - minutes[:, 0])
    if not np.all(abs(np.r_[a - start, b - end] - offset) <= 0.1):
        return "UTC"
    n, med, p90 = clock(*records.T, minutes)
    if n < 100 or med > 1 or p90 > 3:
        return "depth agreement"
    return None


def windows(t, dives=None, shift=0):
    """Index pairs [start, stop), including empty archive intervals."""
    if dives is None:
        edges = np.r_[0, np.flatnonzero(np.diff(t) > 600) + 1, len(t)]
        return np.column_stack((edges[:-1], edges[1:]))
    return np.searchsorted(t, dives[:, :2] + shift)


def partition(t, dives):
    ids = np.full(len(t), -1)
    for i, (a, b) in enumerate(windows(t, dives)):
        ids[a:b] = i
    return ids


def kind(left, right):
    if min(left, right) < 0:
        return "outside"
    return "same" if left == right else "different"


def witness(a, b, minutes):
    u, z = minutes[:, :2].T
    inside = (a < u) & (u < b) & np.isfinite(z)
    if not inside.any():
        return "unknown"
    return "shallow" if z[inside].min() < 20 else "other"


def segment(t, z):
    """Return a rejection or two (exposure, indices of long gaps) pairs."""
    if not len(t):
        return "empty"
    m = z.argmax()
    if z[m] < 200:
        return "depth"
    band = z <= 0.75 * z[m]
    if min(band[: m + 1].sum(), band[m:].sum()) < 20:
        return "marks"
    dt = np.diff(t)
    valid = band[:-1] & band[1:]
    legs = []
    for lo, hi in ((0, m), (m, len(dt))):
        indices = np.flatnonzero(valid[lo:hi]) + lo
        span = dt[indices].sum()
        if span < 60:
            return "exposure"
        legs.append((span, indices[dt[indices] > 2.5]))
    return legs


def evaluate(records, intervals, audit=None):
    """Each row holds descent, ascent, trimmed difference and three contributions."""
    t, z = records.T
    rows, counts, gaps = [], Counter(), []
    for ordinal, (a, b) in enumerate(intervals, 1):
        legs = segment(t[a:b], z[a:b])
        if isinstance(legs, str):
            counts[legs] += 1
            continue
        row = np.zeros(6)
        for leg, (span, ix) in enumerate(legs):
            idx = ix + a
            durations = t[idx + 1] - t[idx]
            row[leg] = durations.sum() / span
            sign = 2 * leg - 1
            row[2] += sign * (durations.sum() - durations.max(initial=0)) / span
            if audit is not None:
                ids, minutes = audit
                for i, dt in zip(idx, durations):
                    category = kind(ids[i], ids[i + 1])
                    label = witness(t[i], t[i + 1], minutes)
                    row[3 + KINDS.index(category)] += sign * dt / span
                    gaps.append((ordinal, leg, category, label, dt))
        counts["eligible"] += 1
        counts["positive" if row[1] > row[0] else "negative" if row[1] < row[0] else "tied"] += 1
        rows.append(row)
    return np.array(rows).reshape(-1, 6), counts, gaps


def shallow_stress(records, intervals, minutes, counts):
    """Post-score diagnostic. Keep only ascent gaps too short for a shallow visit."""
    t, z = records.T
    kept = []
    for a, b in intervals:
        legs = segment(t[a:b], z[a:b])
        if isinstance(legs, str):
            continue
        span, gaps = legs[1]
        i = gaps + a
        dt = t[i + 1] - t[i]
        x, y = z[i], z[i + 1]
        shallow = np.array([witness(t[k], t[k + 1], minutes) == "shallow" for k in i], dtype=bool)
        flag = shallow | (np.minimum(x, y) <= 20) | (x + y - 40 <= 4 * dt) | (abs(x - y) > 4 * dt)
        counts["ascent gaps"] += len(i)
        counts["shallow minute"] += int(shallow.sum())
        counts["flagged"] += int(flag.sum())
        counts["seconds removed"] += float(dt[flag].sum())
        kept.append(dt[~flag].sum() / span)
    return np.mean(kept)


def date_groups(ranges):
    groups = []
    for tag in sorted(ranges, key=ranges.get):
        a, b = ranges[tag]
        if not groups or a > groups[-1][1]:
            groups.append([a, b, [tag]])
        else:
            groups[-1][1] = max(b, groups[-1][1])
            groups[-1][2].append(tag)
    return groups


def contrasts(values):
    return values[:, 1] - values[:, 0]


def report_groups(groups, means, labels="Segment, archive", rule="Archive"):
    sums, sizes = [], []
    for a, b, tags in groups:
        start, stop = (date(1970, 1, 1) + timedelta(days=int(x)) for x in (a, b))
        values = np.array([means[k] for k in tags])
        sums.append(values.sum(axis=0))
        sizes.append(len(tags))
        print(start, stop, ",".join(tags), "pp", 100 * values.mean(axis=0))
    sums, sizes = np.array(sums), np.array(sizes)
    estimate = sums.sum(axis=0) / sizes.sum()
    print(f"{labels}, change (pp)", 100 * estimate)
    if len(groups) < 2:
        print("Open: insufficient groups")
        return
    leave = (sums.sum(axis=0) - sums) / (sizes.sum() - sizes[:, None])
    print("Delete one group min/max (pp)", 100 * leave.min(axis=0), 100 * leave.max(axis=0))
    draws = np.random.default_rng(20261226).integers(len(groups), size=(10000, len(groups)))
    boot = sums[draws].sum(axis=1) / sizes[draws].sum(axis=1)[:, None]
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    print("Group bootstrap limits (pp)", 100 * lo, 100 * hi)
    verdict = "open"
    if len(groups) >= 10:
        if estimate[1] < 0.02:
            verdict = "below minimum"
        elif lo[1] > 0:
            verdict = "passes"
    print(f"{rule} rule", verdict)


def main(click_path, archive_path):
    np.set_printoptions(precision=7, suppress=True)
    data = tables(archive_path)
    excluded = defaultdict(list)
    totals = defaultdict(Counter)
    results, ranges, by_gap = {}, {}, defaultdict(list)
    examples, stress = [], []
    for tag, records in clicks(click_path, data):
        dives, minutes = data[tag]
        dives = dives[dives[:, 0].argsort()]
        reason = screen(tag, records, dives, minutes)
        if reason:
            excluded[reason].append(tag)
            continue
        t = records[:, 0]
        ids = partition(t, dives)
        audit = (ids, minutes)
        methods = {
            "segment": windows(t),
            "archive": windows(t, dives),
            "minus5": windows(t, dives, -5),
            "plus5": windows(t, dives, 5),
        }
        scores = {}
        for method, intervals in methods.items():
            rows, counts, events = evaluate(
                records, intervals, audit if method == "segment" else None
            )
            totals[method].update(counts)
            scores[method] = rows
            if method == "segment":
                gaps = events
        lost = [m for m in ("segment", "archive") if not len(scores[m])]
        if lost:
            excluded["no eligible " + " or ".join(lost)].append(tag)
            continue
        totals["clicks"].update({"retained": len(t), "outside": int((ids < 0).sum())})
        sample = clock(*records.T, minutes)
        print(
            tag,
            "matches, median, p90",
            sample[0],
            f"{sample[1]:.3f} {sample[2]:.3f}",
            "segments, dives",
            len(scores["segment"]),
            len(scores["archive"]),
        )
        ranges[tag] = (dives[:, 2].min() // 86400, dives[:, 3].max() // 86400)
        results[tag] = scores
        kept = shallow_stress(records, methods["archive"], minutes, totals["stress"])
        stress.append(kept - scores["archive"][:, 0].mean())
        for ordinal, leg, category, label, duration in gaps:
            by_gap[leg, category, label].append(duration)
            if category == "different" and label == "shallow":
                examples.append((tag, ordinal, leg))
        if not np.allclose(contrasts(scores["segment"]), scores["segment"][:, 3:].sum(axis=1)):
            raise ValueError(f"Contributions do not add up on {tag}")

    print("Excluded", dict(excluded))
    for k, v in totals.items():
        print(k, dict(v))
    for key, durations in sorted(by_gap.items()):
        print("gap", *key, len(durations), round(sum(durations), 3))
    print("Shallow between dives (tag, segment, 0 down/1 up)", examples[:8])
    if not results:
        raise ValueError("No common tags")
    groups = date_groups(ranges)
    print("Common tags, UTC groups", len(results), len(groups))
    print("Shallow stress contrast (pp)", 100 * np.mean(stress))
    for method in ("segment", "archive", "minus5", "plus5", "listed"):
        cohort = {
            k: v["archive" if method == "listed" else method]
            for k, v in results.items()
            if method != "listed" or k not in SONAR
        }
        supported = {k: v for k, v in cohort.items() if len(v)}
        if not supported:
            print(method, "no support")
            continue
        avg = np.mean([v.mean(axis=0) for v in supported.values()], axis=0)
        print(
            method,
            "tags, units, missing",
            len(supported),
            sum(map(len, supported.values())),
            sorted(cohort.keys() - supported.keys()),
            "down, up, difference (pp)",
            100 * np.array([avg[0], avg[1], avg[1] - avg[0]]),
        )
        if method == "segment":
            print("Contributions (pp)", KINDS, 100 * avg[3:])
        if method == "archive":
            print("Without longest (pp)", 100 * avg[2])
    paired = {}
    for tag, v in results.items():
        a, b = (contrasts(v[m]).mean() for m in ("segment", "archive"))
        paired[tag] = (a, b, b - a)
    report_groups(groups, paired)


if __name__ == "__main__":
    main(*sys.argv[1:])
