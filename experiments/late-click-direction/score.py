"""Recount the T-1767 direction contrast from the pinned S429C inputs."""
import argparse
from array import array
from collections import Counter, defaultdict
import hashlib
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


CLICK_HASH = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAG_HASH = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
PANELS = ("main", "one_tag", "phase")
CLOCK_EXCLUSIONS = {b"sw15_091a": (6420, np.inf), b"sw15_078c": (16100, 16600)}


def verify_input(path, digest):
    with open(path, "rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise ValueError(f"unexpected input digest: {path}")


def read_inputs(clicks, roster):
    verify_input(clicks, CLICK_HASH)
    verify_input(roster, TAG_HASH)
    with open(roster, "rb") as source:
        next(source)
        dates = {}
        for line in source:
            _, name, _, year, *_ = line.split()
            tag = name.strip(b'"')
            dates[tag] = (int(year), int(tag[5:8]))
    observations = defaultdict(lambda: (array("d"), array("d")))
    excluded = Counter()
    with open(clicks, "rb") as source:
        next(source)
        for line in source:
            _, t, name, z = line.split()
            tag = name.strip(b'"')
            if tag not in dates:
                excluded["unlisted rows"] += 1
                continue
            times, depths = observations[tag]
            times.append(float(t))
            depths.append(float(z) if z != b"NA" else np.nan)
    if observations.keys() != dates.keys():
        raise ValueError("click table and roster disagree")
    return dates, observations, excluded


def timeline(columns, excluded):
    times, depths = map(np.asarray, columns)
    finite = np.isfinite(times)
    excluded["nonfinite time rows"] += len(times) - np.count_nonzero(finite)
    times, depths = times[finite], depths[finite]
    order = times.argsort(kind="stable")
    times, depths = times[order], depths[order]
    first = np.r_[0, np.flatnonzero(np.diff(times)) + 1]
    low, high = np.minimum.reduceat(depths, first), np.maximum.reduceat(depths, first)
    good = np.isfinite(low) & (low == high)
    excluded["duplicate time rows"] += len(times) - len(first)
    excluded["unusable depth times"] += np.count_nonzero(~good)
    return times[first], np.where(good, low, np.nan)


def ordinary(gap):
    return (gap >= 0.20) & (gap <= 2.50)


def phase_incompatible(gap, left, right):
    clean = np.ones(len(gap), dtype=bool)
    for tempo in (left, right):
        ratio = gap / tempo
        clean &= (ratio >= 2.5) & (ratio <= 6.5) & (abs(ratio - np.rint(ratio)) >= 0.20)
    return ordinary(gap) | clean


def bracket_classes(times, depths, allowed):
    """Return cue, pause outcomes and eligibility in chronological order."""
    window = sliding_window_view(np.diff(times), 13)
    left, right = window[:, :5], window[:, 8:]
    previous, center, following = window[:, 5:8].T
    supported = (depths[6:-7] >= 100) & (depths[7:-6] >= 100) & allowed
    regular = ordinary(center) & ordinary(left).all(axis=1) & ordinary(right).all(axis=1)
    past, future = previous >= 3, following >= 3
    outcomes = (ordinary(previous) | past) & (ordinary(following) | future)
    structural = supported & regular & outcomes
    # Only structural rows have positive, ordinary reference gaps.
    index = np.flatnonzero(structural)
    left, right = left[index], right[index]
    m_l, m_r = np.median(left, axis=1), np.median(right, axis=1)
    aligned = np.maximum(m_l, m_r) / np.minimum(m_l, m_r) <= 1.10
    ratio = center[index] / np.sqrt(m_l * m_r)
    on_time = (ratio >= 0.98) & (ratio <= 1.02)
    late = (ratio >= 1.05) & (ratio <= 1.40)
    kept = aligned & (on_time | late)
    phase = (
        (left.max(axis=1) / left.min(axis=1) <= 1.10)
        & (right.max(axis=1) / right.min(axis=1) <= 1.10)
        & phase_incompatible(previous[index], m_l, m_r)
        & phase_incompatible(following[index], m_l, m_r)
    )
    return index[kept], late[kept], past[index][kept], future[index][kept], phase[kept], structural.sum()


def counts(late, past, future):
    """Rows are on-time and late. Columns are candidates, past, future."""
    return np.array([
        [group.sum(), (group & past).sum(), (group & future).sum()]
        for group in (~late, late)
    ])


def summarize(panel, by_date):
    """Report the planned equal-date estimand and show discarded date support."""
    ordered = sorted(by_date)
    all_counts = np.array([by_date[date] for date in ordered])
    integer_rows = [(date, by_date[date].flatten().tolist()) for date in ordered]
    print("  date counts digest", hashlib.sha256(repr(integer_rows).encode()).hexdigest())
    qualified = (all_counts[:, :, 0] >= 20).all(axis=1) & (all_counts[:, :, 1:].sum(axis=(1, 2)) > 0)
    sample = all_counts[qualified]
    print(f"{panel}: dates={len(sample)} omitted={len(all_counts) - len(sample)}")
    print(f"  pooled all [on-time;late] [n,past,future]={all_counts.sum(axis=0).tolist()}")
    print(f"  pooled qualified [on-time;late] [n,past,future]={sample.sum(axis=0).tolist()}")
    if not len(sample):
        print("  inconclusive: no eligible date")
        return
    rates = sample[:, :, 1:] / sample[:, :, :1]
    contrasts = (rates[:, 1, 1] - rates[:, 0, 1]) - (rates[:, 1, 0] - rates[:, 0, 0])
    mean = contrasts.mean()
    largest = np.argmax(sample[:, :, 0].sum(axis=1))
    drops = (contrasts.sum() - contrasts) / (len(contrasts) - 1) if len(contrasts) > 1 else np.array([np.nan])
    random = np.random.default_rng(1767)
    boot = contrasts[random.integers(0, len(contrasts), (10_000, len(contrasts)))].mean(axis=1)
    low, high = np.quantile(boot, [0.025, 0.975], method="linear")
    print(f"  equal-date on-time/late past/future rates (%): {(100 * rates.mean(axis=0)).round(6).tolist()}")
    print(f"  direction (pp): {100 * mean:+.6f} [{100 * low:+.6f}, {100 * high:+.6f}], positive dates={(contrasts > 0).sum()}")
    print(f"  leave-date-out (pp): [{100 * drops.min():+.6f}, {100 * drops.max():+.6f}], largest date removed {100 * drops[largest]:+.6f}")
    verdict = "inconclusive"
    if len(sample) >= 20:
        if mean >= 0.0025 and low > 0 and drops.min() > 0:
            verdict = "material directional excess"
        elif high < 0.0025:
            verdict = "planned positive effect size excluded"
    print(f"  {verdict}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks")
    parser.add_argument("roster")
    parser.add_argument("--audit", type=argparse.FileType("w", encoding="utf-8"))
    args = parser.parse_args()
    dates, observations, excluded = read_inputs(args.clicks, args.roster)
    first_tags = {}
    for tag in sorted(dates):
        first_tags.setdefault(dates[tag], tag)
    by_panel = {name: defaultdict(lambda: np.zeros((2, 3), dtype=np.int64)) for name in PANELS}
    if args.audit:
        args.audit.write("tag\tleft_time_s\tright_time_s\tlate\tpast_pause\tfuture_pause\tphase_panel\n")
    for tag, data in observations.items():
        t, z = timeline(data, excluded)
        if len(t) < 14:
            continue
        left_edge, right_edge = CLOCK_EXCLUSIONS.get(tag, (np.inf, np.inf))
        allowed = (t[13:] < left_edge) | (t[:-13] > right_edge)
        index, late, past, future, phase, eligible = bracket_classes(t, z, allowed)
        mirrored = bracket_classes(-t[::-1], z[::-1], allowed[::-1])
        if (
            not np.array_equal(index, len(allowed) - 1 - mirrored[0][::-1])
            or not all(np.array_equal(normal, reverse[::-1])
                       for normal, reverse in zip((late, past, future, phase), (mirrored[1], mirrored[3], mirrored[2], mirrored[4])))
        ):
            raise AssertionError("clock reversal changed eligibility or labels")
        excluded["full windows"] += len(allowed)
        excluded["clock-skip windows"] += np.count_nonzero(~allowed)
        excluded["structural windows"] += eligible
        main_counts = counts(late, past, future)
        date = dates[tag]
        by_panel["main"][date] += main_counts
        by_panel["phase"][date] += counts(late[phase], past[phase], future[phase])
        if tag == first_tags[date]:
            by_panel["one_tag"][date] += main_counts
        if args.audit:
            for pos in np.flatnonzero(past != future):
                i = index[pos] + 6
                args.audit.write(f"{tag.decode()}\t{t[i]}\t{t[i+1]}\t{int(late[pos])}\t{int(past[pos])}\t{int(future[pos])}\t{int(phase[pos])}\n")

    print(f"allowlisted tags={len(dates)} dates={len(first_tags)}; exact clock reversal passed")
    print("input and eligibility:", dict(excluded))
    for name, table in by_panel.items():
        summarize(name, table)
    if args.audit:
        args.audit.close()


if __name__ == "__main__":
    main()
