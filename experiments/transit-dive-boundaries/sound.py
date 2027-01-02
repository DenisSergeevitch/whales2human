"""Count seconds of overlap on the same dives as #3146. See sound-plan.md."""

import gzip
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

SOUNDS = {b"RC", b"BUZZ", b"BUZZ?", b"SC", b"CODA"}
OPTIONS = ("sound", "unpadded", "all", "minus30", "plus30")


def read_audit(path):
    """Fixed primitive XDR columns following experiments/click-imprint/intervals.py."""
    score.verify(path, score.ARCHIVE)
    base, n = 527381899, 53567
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)

    def strings(pos, count):
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            if flag & 255 != 9 or not -1 <= size < 65536:
                raise ValueError("Invalid archive string")
            pos += 8
            yield data[pos : pos + max(0, size)]
            pos += max(0, size)

    def vector(start, dtype=">f8"):
        pos = start - base
        if struct.unpack_from(">I", data, pos + 4)[0] != n:
            raise ValueError("Wrong audit column length")
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = [s.decode() for s in strings(levels + 8, 44)]
    names = list(strings(534988661 - base + 8, 17))
    if names[:5] != [b"ind", b"sfromtot", b"GMTtime", b"duration", b"label"]:
        raise ValueError("Unexpected audit layout")
    ids = vector(527381907, ">i4")
    if min(ids) < 1 or max(ids) > len(tags):
        raise ValueError("Invalid tag")
    t, utc, duration = (vector(p) for p in (527596981, 528025525, 528454145))
    labels = strings(528882689 - base + 8, n)
    rows = defaultdict(list)
    for i, a, u, d, label in zip(ids, t, utc, duration, labels, strict=True):
        rows[tags[i - 1]].append((float(a), float(u), float(d), label))
    return rows


def marks(rows, origin, padding=1.0, all_labels=False):
    intervals = []
    for a, u, d, label in rows:
        if not (all_labels or label in SOUNDS):
            continue
        if not np.isfinite([a, u]).all() or abs(u - a - origin) > 0.1:
            raise ValueError("Sound clock disagrees with minute records")
        end = a + d if np.isfinite(d) and d > 0 else a
        if end + padding > a - padding:
            intervals.append((a - padding, end + padding))
    return sorted(intervals)


def union(intervals):
    merged = []
    for a, b in sorted(intervals):
        if not merged or a > merged[-1][1]:
            merged.append((a, b))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
    return np.array(merged, dtype=float).reshape(-1, 2)


def overlap(gaps, mask):
    """Return one duration per gap. Both inputs use half-open time intervals."""
    seconds = []
    for a, b in gaps:
        lower = mask[:, 1].searchsorted(a, side="right")
        upper = mask[:, 0].searchsorted(b)
        x, y = mask[lower:upper].T
        seconds.append(float((np.minimum(y, b) - np.maximum(x, a)).sum()))
    return np.asarray(seconds)


def sweep(gaps, intervals):
    """Recount on raw, possibly nested marks with a time-ordered event sweep."""
    if not len(gaps):
        return 0.0
    low, high = gaps[0][0], gaps[-1][1]
    events = []
    for a, b in gaps:
        events.extend([(a, 1, 0), (b, -1, 0)])
    for a, b in intervals:
        if b > low and a < high:
            events.extend([(a, 0, 1), (b, 0, -1)])
    total = active = marked = 0
    last = low
    for t, da, dm in sorted(events):
        if active and marked:
            total += t - last
        active += da
        marked += dm
        last = t
    return total


def leg(gaps, span, masks, raw, counts):
    lengths = gaps[:, 1] - gaps[:, 0]
    hits = {key: overlap(gaps, mask) for key, mask in masks.items()}
    marked = hits["sound"]
    if abs(sweep(gaps, raw) - marked.sum()) > 1e-8:
        raise ValueError("Overlap recount disagrees")
    counts["gaps"] += len(gaps)
    counts["touched"] += int((marked > 0).sum())
    counts["full"] += int((marked == lengths).sum())
    counts["long_seconds"] += float(lengths.sum())
    counts["exposure"] += float(span)
    for key, v in hits.items():
        counts[key] += float(v.sum())
    residual = [lengths.sum() - hits[k].sum() for k in OPTIONS]
    return np.array([lengths.sum(), *residual, lengths[marked == 0].sum()]) / span


def masks_for(rows, origin):
    raw = marks(rows, origin)
    primary = union(raw)
    masks = {
        "sound": primary,
        "unpadded": union(marks(rows, origin, 0)),
        "all": union(marks(rows, origin, all_labels=True)),
        "minus30": primary - 30,
        "plus30": primary + 30,
    }
    return raw, masks


def report(results, ranges, counts, examples):
    np.set_printoptions(precision=7, suppress=True)
    paired = {}
    for tag, values in results.items():
        down, up = np.mean(values, axis=0)
        original = up[0] - down[0]
        stress = up[1] - down[0]
        paired[tag] = (original, stress, stress - original)
    groups = score.date_groups(ranges)
    print("Dives, tags, UTC groups", sum(map(len, results.values())), len(results), len(groups))
    if (len(results), len(groups), sum(map(len, results.values()))) != (32, 23, 437):
        raise ValueError("Check cohort")
    for side, c in enumerate(counts):
        print(("Descent", "Ascent")[side], {k: round(v, 5) for k, v in c.items()})
        print(
            "Marked percent of long time (-30, actual, +30)",
            [round(100 * c[k] / c["long_seconds"], 4) for k in ("minus30", "sound", "plus30")],
        )
    avg = np.mean([np.mean(v, axis=0) for v in results.values()], axis=0)
    if abs(avg[1, 0] - avg[0, 0] - 0.2064384877122732) > 1e-8:
        raise ValueError("Original contrast changed")
    print("Raw, padded, unpadded, all labels, -30, +30, entire gap removed")
    print("Descent (%)", 100 * avg[0])
    print("Ascent (%)", 100 * avg[1])
    print("Both legs adjusted (pp)", 100 * (avg[1] - avg[0]))
    print("Only ascent adjusted (pp)", 100 * (avg[1] - avg[0, 0]))
    delta = np.vstack(list(results.values()))
    effect = delta[:, 1, 1] - delta[:, 0, 0]
    print(
        "Dives positive, zero, negative",
        int(sum(effect > 0)),
        int(sum(effect == 0)),
        int(sum(effect < 0)),
    )
    for key, example in sorted(examples.items()):
        print("Example", key, example)
    score.report_groups(groups, paired, "Original, asymmetric", "Asymmetric")
    short = {
        "sw05_199a",
        "sw05_199b",
        "sw05_199c",
        "sw08_152a",
        "sw09_141a",
        "sw10_147a",
        "sw10_149a",
        "sw17_186a",
        "sw19_241b",
        "sw19_243a",
        "sw19_245a",
        "sw19_248a",
        "sw19_259b",
    }
    for label, excluded in (
        ("sonar", score.SONAR),
        ("short", short),
        ("shallow", {"sw19_255c", "sw19_259b"}),
    ):
        keep = sorted(results.keys() - excluded)
        print(
            "Omit",
            label,
            "tags, dives, original, asymmetric (pp)",
            len(keep),
            sum(len(results[t]) for t in keep),
            100 * np.mean([paired[t][:2] for t in keep], axis=0),
        )


def main(click_path, archive_path):
    tables = score.tables(archive_path)
    labels = read_audit(archive_path)
    results, ranges = defaultdict(list), {}
    counts = [Counter(), Counter()]
    examples = {}
    for tag, records in score.clicks(click_path, tables):
        dives, minutes = tables[tag]
        dives = dives[dives[:, 0].argsort()]
        if score.screen(tag, records, dives, minutes):
            continue
        if not len(score.evaluate(records, score.windows(records[:, 0]))[0]):
            continue
        if not labels[tag]:
            raise ValueError(f"No sound audit on {tag}")
        raw, masks = masks_for(labels[tag], np.median(minutes[:, 2] - minutes[:, 0]))
        for ordinal, (i, j) in enumerate(score.windows(records[:, 0], dives), 1):
            t, z = records[i:j].T
            legs = score.segment(t, z)
            if isinstance(legs, str):
                continue
            ranges[tag] = (dives[:, 2].min() // 86400, dives[:, 3].max() // 86400)
            values = []
            for side, (span, ix) in enumerate(legs):
                gaps = np.column_stack((t[ix], t[ix + 1]))
                values.append(leg(gaps, span, masks, raw, counts[side]))
            down, up = values
            results[tag].append(values)
            if up[0] > down[0] and up[1] < down[0]:
                examples.setdefault(
                    "reversal",
                    (
                        tag,
                        ordinal,
                        round(100 * (up[0] - down[0]), 3),
                        round(100 * (up[1] - down[0]), 3),
                    ),
                )
            if up[1] > down[0]:
                examples.setdefault(
                    "survives",
                    (
                        tag,
                        ordinal,
                        round(100 * (up[0] - down[0]), 3),
                        round(100 * (up[1] - down[0]), 3),
                    ),
                )
    report(results, ranges, counts, examples)


if __name__ == "__main__":
    main(*sys.argv[1:])
