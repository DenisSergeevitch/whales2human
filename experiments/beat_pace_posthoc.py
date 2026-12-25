"""Usage: python3 -I experiments/beat_pace_posthoc.py DATA_DIR [--control | --limit | --mix | --figure] [--moves N] [--procs N]

What stands behind the readings of beat_pace.py, which it imports unchanged.

--control is the control that beat-pace-plan.md asks for. Every recording was added to itself 13, 17, 21 and 25 minutes
later and sent through the unchanged detector. Whales of the two halves never heard each other, so any coupling between
them is made by the method. It runs twice, without and with tracks that mix the halves, and compares the same moments
with each half processed alone. Needs DATA_DIR/S08K/mix/DATE-MINUTES.npy, which --mix makes from the audio of
beat_clicks.py.
By default (post hoc): the statistics with stricter rules, echoes that the scorer's rule may have missed, how much the
beat rests on a few pair-minutes, and real against moved pairs at the same difference of pace. --limit plants pushes to
find the largest one that the real beat leaves open. --figure draws beat-pace-tracks.svg.
"""

import argparse
import hashlib
import multiprocessing
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_pace as bp

LATER = (13, 17, 21, 25)  # minutes; far enough apart that no move of 2 to 10 minutes brings a whale back to itself
EACH = (0.001, 0.1)  # s and ms within which a click of a mixture is a known one
PACES = np.array((0, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.2, 0.35))  # lower edges of the differences of pace
MATCH, ALIEN = 0.7, (0.1, 0.3)  # least share of a track's clicks from one half; largest from the other, in two rounds


# ---------------------------------------------------------------- control


def mixed(job):
    """Clicks of one minute added to a later one."""
    import beat_clicks as bc

    data, date, start, one, two = job
    ac = bc.detector(data)
    x, y = ac.audio(data, *one), ac.audio(data, *two)
    n = min(x.shape[1], y.shape[1])
    c, _ = ac.clicks(x[:, :n] + y[:, :n], bc.WIRING[date])
    t = c[:, 0] - ac.MARGIN
    keep = (t >= 0) & (t < ac.MINUTE) & (c[:, 3] < ac.HIGH)
    return np.column_stack([np.rint((start + t[keep]) * 1e5), np.rint(c[keep, 2] * 1e4)]).astype("<i4")


def mix(data, procs):
    import beat_clicks as bc

    ac = bc.detector(data)
    (data / "S08K" / "mix").mkdir(exist_ok=True)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        for date in bp.HELD_OUT:
            stems = [stem for stem, *_ in bc.manifest()[date]]
            for later in LATER:
                jobs = []
                for part in ac.segments(stems):
                    near = ac.neighbours(part)
                    starts = [(ac.when(x[0]) - ac.when(stems[0])).total_seconds() for x in near]
                    jobs += [(data, date, s, x, y) for s, x, y in zip(starts, near, near[later:], strict=False)]
                clicks = np.concatenate(pool.map(mixed, jobs, chunksize=2))
                path = data / "S08K" / "mix" / f"{date}-{later}.npy"
                np.save(path, clicks[np.argsort(clicks[:, 0], kind="stable")])
                print(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  mix/{path.name}", flush=True)


def known(time, delay, t0, d0):
    """Which clicks are also in a table, within EACH?"""
    lo, hi = np.searchsorted(t0, time - EACH[0]), np.searchsorted(t0, time + EACH[0])
    out = np.zeros(len(time), bool)
    for k in range(int((hi - lo).max())):
        i = np.minimum(lo + k, len(t0) - 1)
        out |= (lo + k < hi) & (np.abs(d0[i] - delay) < EACH[1])
    return out


def halves(data, date, later):
    """Tracks of a mixture, each with the shares of its clicks that come from one half only."""
    path = data / "S08K" / "mix" / f"{date}-{later}.npy"
    pinned = dict(x.split()[::-1] for x in Path(__file__).with_name("beat-pace-mix.sha256").read_text().splitlines())
    if hashlib.sha256(path.read_bytes()).hexdigest() != pinned[f"mix/{path.name}"]:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")
    time, delay = (np.load(path) / (1e5, 1e4)).T
    t0, d0 = (np.load(data / "S08K" / f"{date}.npy") / (1e5, 1e4)).T
    one, two = known(time, delay, t0, d0), known(time, delay, t0 - 60 * later, d0)
    out = []
    for n, i in enumerate(bp.follow(time, delay)):
        x = bp.Train(n, time[i], delay[i])
        x.shares = (one[i] & ~two[i]).mean(), (two[i] & ~one[i]).mean()
        if x.windows or x.pace:
            out.append(x)
    return out


def across(trains, move, every=bp.pairs):
    """Only pairs of whales from different halves."""
    return ((A, B) for A, B in every(trains, move) if A.half and B.half and A.half != B.half)


def side(shares, alien):
    """The half that a track comes from, 0 if unclear."""
    a, b = shares
    return 1 if a >= MATCH and b <= alien else 2 if b >= MATCH and a <= alien else 0


def follows(rows):
    """Slope of B's next change of pace on A's last one, by the minutes between the halves."""
    return " ".join(f"{bp.slope(np.concatenate(rows[i :: len(LATER)]), 3):+.3f}" for i in range(len(LATER)))


def control(data, procs):
    encounters, alone = [], []
    for date in bp.HELD_OUT:
        trains = bp.load(data, date)
        for later in LATER:
            rows = [r for m in (-later, later) for A, B in bp.pairs(trains, 6 * m) for r in bp.pace_rows(A, B, 6 * m)]
            alone.append(np.array(rows) - np.nanmean(rows, 0))
    for date in bp.HELD_OUT:
        for later in LATER:
            trains = halves(data, date, later)
            encounters.append((trains, bp.memory(trains)))
    bp.pairs = across
    for alien in ALIEN:
        print(f"== Tracks with at most {100 * alien:.0f}% of their clicks from the other half")
        for k, (trains, _) in enumerate(encounters):
            for x in trains:
                x.half = side(x.shares, alien)
            n = np.bincount([x.half for x in trains], minlength=3)
            print(
                f"  {bp.HELD_OUT[k // len(LATER)]} plus itself {LATER[k % len(LATER)]} min later: {n[1]} and {n[2]} tracks from the two halves, {n[0]} unclear"
            )
        print("  Whales of different halves at the same time in the mixture, against moves of 2 to 10 minutes:")
        rows = show(encounters, procs)
        print(f"  follow by the minutes between the halves: {follows([pace for _, pace in rows[1:]])}")
    print("== The same moments with each half processed alone")
    print(
        f"  follow {bp.slope(np.concatenate(alone), 3):+.4f} over {sum(map(len, alone))} rows; by the minutes between the halves: {follows(alone)}"
    )


# ---------------------------------------------------------------- post hoc


def show(encounters, procs):
    bp._JOB["encounters"] = encounters
    base = bp.null(procs)[:, 0]
    skip = [{(A.name, B.name) for A, B in bp.pairs(t, 0) if bp.copy(A, B)} for t, _ in encounters]
    rows, seen = bp.measure(encounters, [0] * len(encounters), skip=skip)
    print(f"  {len(rows[0][0])} pair-minutes, {len(rows[0][1])} pace rows")
    for j, name in enumerate(bp.NAMES[: bp.DECIDE]):
        y, x = base[:, j], seen[0, j]
        worse = np.abs(y - y.mean()) >= abs(x - y.mean()) if bp.TWO_SIDED[j] else y >= x
        p = (1 + worse.sum()) / (1 + len(y))
        print(
            f"  {name}: {x:+.4f}; {y.mean():+.4f} ({y.std():.4f}); z {(x - y.mean()) / y.std():+.2f}, p {p:.4f}",
            flush=True,
        )
    return rows


def common_lag(A, B, window, move, wide=0.003, reach=15.0):
    """The largest share of B's clicks in a window that have a click of A at one common lag."""
    lo = window * bp.WINDOW * bp.BIN
    b = B.t[(B.t >= lo) & (B.t < lo + bp.WINDOW * bp.BIN)] - move * bp.BIN
    near = [A.t[slice(*np.searchsorted(A.t, (x - reach, x + reach)))] - x for x in b]
    lag = np.sort(np.concatenate(near))
    return (np.searchsorted(lag, lag + wide, "right") - np.arange(len(lag))).max(initial=0) / len(b)


def pace(x, window, move):
    """Median regular interval of a whale in a window, once it is moved by so many bins."""
    start = window * bp.WINDOW * bp.BIN - move * bp.BIN
    return np.median(x.x[x.ok & (x.t[:-1] >= start) & (x.t[:-1] < start + bp.WINDOW * bp.BIN)])


def terms(encounters, moves, echoes=False):
    """Per pair-minute: score, expectation, information, difference of the two paces (share), encounter, and if asked for
    the share of clicks at one lag."""
    out = []
    for place, ((trains, mem), move) in enumerate(zip(encounters, moves, strict=True)):
        for A, B in bp.pairs(trains, move):
            for q in bp.beat_terms(A, B, mem, move):
                w = int(q[6])
                apart = abs(np.log(pace(A, w, move) / pace(B, w, 0)))
                out.append((*q[:3], apart, place, common_lag(A, B, w, move) if echoes else 0))
    return np.array(out)


def rank_z(x, y):
    """Rank test of two samples, as if independent."""
    both = np.concatenate([x, y])
    rank = np.empty(len(both))
    rank[np.argsort(both)] = np.arange(1, len(both) + 1)
    n, m = len(x), len(y)
    return (rank[:n].sum() - n * (n + m + 1) / 2) / (n * m * (n + m + 1) / 12) ** 0.5


def variants(beat):
    """The beat's size from all pair-minutes, without the largest one or five, and with the information of the steadiest
    pair-minutes capped; then the excess and the information by encounter and difference of pace."""
    part = np.sort(2 * (beat[:, 0] - beat[:, 1]) / beat[:, 2].sum())[::-1]
    out = [part.sum(), part[1:].sum(), part[5:].sum()]
    for cap in bp._JOB["caps"]:
        w = np.minimum(1, cap / beat[:, 2])
        out.append(2 * ((beat[:, 0] - beat[:, 1]) * w).sum() / (beat[:, 2] * w).sum())
    cell = len(PACES) * beat[:, 4].astype(int) + np.searchsorted(PACES, beat[:, 3], "right") - 1
    n = len(PACES) * len(bp.HELD_OUT)
    return [*out, *np.bincount(cell, 2 * (beat[:, 0] - beat[:, 1]), n), *np.bincount(cell, beat[:, 2], n)]


def moved_variants(seed):
    return variants(terms(bp._JOB["encounters"], bp.draw(np.random.default_rng(seed))))


def compare(name, x, y):
    z, p = (x - y.mean()) / y.std(), (1 + (y >= x).sum()) / (1 + len(y))
    print(f"  {name}: {x:+.2f}; {y.mean():+.2f} ({y.std():.2f}); z {z:+.2f}, p {p:.4f}")


def limit(data, procs, sims=200):
    """The plan's formula for the largest push left takes the estimate for unbiased and as steady as chance. Planted
    pushes are neither, so this asks which of them would give a beat as small as the real one in 5% of data sets."""
    trains = [bp.load(data, date) for date in bp.HELD_OUT]
    bp._JOB["encounters"] = encounters = [(t, bp.memory(t)) for t in trains]
    seen = bp.measure(encounters, [0] * len(encounters))[1][0, 0]
    print(f"== Planted pushes, {sims} data sets each: how many give a beat no larger than the real {seen:+.4f}?")
    for i, size in enumerate((3.0, 3.25, 3.5, 3.75, 4.0)):
        got = bp.pool(bp.planted, [(10**6 * (20 + i) + s, "beat", size) for s in range(sims)], procs)[:, 0]
        print(f"  {size:.2f} ms: {100 * (got <= seen).mean():.1f}% (median {np.median(got):+.2f})", flush=True)


def post_hoc(data, procs):
    encounters = []
    for date in bp.HELD_OUT:
        trains = bp.load(data, date)
        encounters.append((trains, bp.memory(trains)))
    for name, value, words in (
        ("COINCIDE", 0.03, "30 ms instead of 15 ms around coinciding clicks"),
        ("APART", 1.0, "whales at least 1 ms apart instead of 0.5"),
    ):
        usual = getattr(bp, name)
        setattr(bp, name, value)
        print(f"== {words}")
        show(encounters, procs)
        setattr(bp, name, usual)
    bp._JOB["encounters"] = encounters
    rng = np.random.default_rng(1)
    real = terms(encounters, [0] * 3, True)
    moved = np.concatenate([terms(encounters, bp.draw(rng), True) for _ in range(6)])
    print("== Echoes: share of B's clicks with a click of A at one common lag, 3 ms wide, up to 15 s either way")
    print(
        f"  median, 99th percentile and largest: real {np.percentile(real[:, 5], (50, 99, 100)).round(3)}, moved {np.percentile(moved[:, 5], (50, 99, 100)).round(3)}"
    )
    kept = real[real[:, 5] < 0.2]
    print(
        f"  without the {len(real) - len(kept)} pair-minutes at 0.2 or more: beat {bp.amplitude2(kept):+.2f} instead of {bp.amplitude2(real):+.2f}"
    )
    print("== How much the beat rests on a few pair-minutes")
    order = np.argsort(-real[:, 2])
    held = np.cumsum(real[order, 2]) / real[:, 2].sum()
    print(
        f"  the most informative 1%, 5% and 20% of {len(real)} pair-minutes hold {', '.join(f'{100 * held[int(q * len(real)) - 1]:.0f}%' for q in (0.01, 0.05, 0.2))} of the information"
    )
    print(
        f"  score over expectation, median: real {np.median(real[:, 0] / real[:, 1]):.2f}, moved {np.median(moved[:, 0] / moved[:, 1]):.2f}; rank test z {rank_z(real[:, 0] / real[:, 1], moved[:, 0] / moved[:, 1]):+.2f}"
    )
    top = np.argmax(real[:, 0] - real[:, 1])
    print(
        f"  the largest pair-minute adds {2 * (real[top, 0] - real[top, 1]) / real[:, 2].sum():.2f} ms2; its score is {real[top, 0] / real[top, 1]:.0f} times the expected one"
    )
    bp._JOB["caps"] = np.percentile(real[:, 2], (95, 90))
    seen, base = np.array(variants(real)), bp.pool(moved_variants, [bp.SEED + i for i in range(bp.SHIFTS)], procs)
    names = (
        "all pair-minutes",
        "without the largest of each data set",
        "without the five largest",
        "information capped at its 95th percentile",
        "information capped at its 90th percentile",
    )
    for name, x, y in zip(names, seen, base.T, strict=False):
        compare(name, x, y)
    print("== Two whales that share a pace can look coupled: real against moved pairs with the same difference of pace")
    for name, x in (("real", real), ("moved", moved)):
        q = 100 * np.percentile(x[:, 3], (25, 50, 75))
        print(f"  difference of the two paces, {name}: median {q[1]:.1f}%, quartiles {q[0]:.1f} and {q[2]:.1f}%")
    excess, held = np.split(np.vstack([seen, base])[:, len(names) :], 2, axis=1)
    usual = excess[1:].sum(0) / np.maximum(held[1:].sum(0), 1e-30)  # the moves' size by encounter and difference
    edges = [f"{100 * a:.0f}-{100 * b:.0f}%" for a, b in pairwise(PACES)] + [f"over {100 * PACES[-1]:.0f}%"]
    for name, rows in (("moved", slice(1, None)), ("real", slice(0, 1))):
        by = [x[rows].sum(0).reshape(-1, len(PACES)).sum(0) for x in (excess, held)]
        print(
            f"  beat by that difference, {name}: "
            + ", ".join(f"{e} {v:+.1f}" for e, v in zip(edges, by[0] / by[1], strict=True))
        )
    print(f"  moved pairs with the real differences give {(usual * held[0]).sum() / held[0].sum():+.2f}")
    over = (excess - usual * held).sum(1) / held.sum(1)
    compare("excess over them", over[0], over[1:])


def figure(data):
    """The tracks of half an hour on 16 July 2017 with a regular rhythm: direction against time, one line per track."""
    first, last, axis, colours = (
        45,
        73,
        38.05 / 1.538,
        ("#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf"),
    )
    time, delay = (np.load(data / "S08K" / "2017-07-16.npy") / (1e5, 1e4)).T
    angle = np.degrees(np.arccos(np.clip(delay / axis, -1, 1)))
    lines, n = [], 0
    for i in bp.follow(time, delay):
        if bp.Train(0, time[i], delay[i]).windows and time[i[0]] < last * 60 and time[i[-1]] > first * 60:
            t, a = time[i], angle[i]
            step = (t // 2).astype(int)
            points = [(t[step == s].mean() / 60, np.median(a[step == s])) for s in np.unique(step)]
            points = [p for p in points if first <= p[0] <= last]
            for part in np.split(np.array(points), np.flatnonzero(np.diff([p[0] for p in points]) > 0.2) + 1):
                xy = " ".join(f"{60 + 28.5 * (x - first):.1f},{20 + 3.3 * (y - 55):.1f}" for x, y in part)
                lines.append(f'<polyline points="{xy}" stroke="{colours[n % len(colours)]}"/>')
            n += 1
    text = [f'<text x="{60 + 28.5 * m}" y="402" text-anchor="middle">{m + first}</text>' for m in range(0, 29, 5)]
    text += [f'<text x="52" y="{24 + 3.3 * (d - 55):.0f}" text-anchor="end">{d}°</text>' for d in range(60, 151, 30)]
    text += ['<text x="460" y="424" text-anchor="middle">minutes since 03:30 UTC, 16 July 2017</text>']
    text += [
        '<text x="14" y="200" text-anchor="middle" transform="rotate(-90 14 200)">direction from the array\'s axis</text>'
    ]
    grid = [
        f'<line x1="60" x2="860" y1="{20 + 3.3 * (d - 55):.0f}" y2="{20 + 3.3 * (d - 55):.0f}"/>'
        for d in range(60, 151, 30)
    ]
    Path(__file__).with_name("beat-pace-tracks.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 432" font-family="sans-serif" font-size="13" fill="#777">\n'
        f'<g stroke="#999" stroke-width="0.4">{"".join(grid)}</g>\n'
        '<g fill="none" stroke-width="1.6" stroke-linejoin="round">\n'
        + "\n".join(lines)
        + "\n</g>\n"
        + "".join(text)
        + "\n</svg>\n"
    )
    print(f"beat-pace-tracks.svg: {n} tracks, minutes {first} to {last} of 16 July 2017")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--control", action="store_true")
    ap.add_argument("--mix", action="store_true")
    ap.add_argument("--limit", action="store_true")
    ap.add_argument("--moves", type=int, default=999)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--figure", action="store_true")
    args = ap.parse_args()
    bp.SHIFTS = args.moves
    if args.figure:
        figure(args.data)
    elif args.mix:
        mix(args.data, args.procs)
    elif args.control:
        control(args.data, args.procs)
    elif args.limit:
        limit(args.data, args.procs)
    else:
        post_hoc(args.data, args.procs)


if __name__ == "__main__":
    main()
