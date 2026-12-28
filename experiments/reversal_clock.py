"""When could the reversal be detected? See reversal-clock-plan.md."""

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reversal_transfer as parent

NS = parent.NS
TENTH = NS // 10
CASES = {
    ("119a", 28770),
    ("119b", 3660),
    ("078a", 14580),
    ("078c", 15210),
    ("091a", 19350),
}


def prior(ns):
    """Last 10 Hz pressure sample strictly before an integer ns time."""
    return (ns - 1) // TENTH


def onset(p, i, direction):
    """First negative one-second speed in the current run, at most 5 s back."""
    if i < 60 or i >= len(p):
        raise IndexError(i)
    for end in range(i, i - 51, -1):
        if direction * (p[end] - p[end - 10]) >= 0:
            return None if end == i else end + 1
    return i - 50


def injections():
    x = np.arange(-80, 31)
    j = prior(8 * NS)
    assert j == 79 and prior(8 * NS + 1) == 80
    for direction in (-1, 1):
        assert all(onset(direction * x, end, direction) is None for end in (j, j + 5))
    print("straight", 0, "flags in 2 tracks, both methods")
    for speed in (1, 3):
        for advance in (0, 5):
            flags = Counter()
            delays = Counter()
            for direction in (-1, 1):
                for turn in range(-20, 21):
                    p = direction * np.where(x <= turn, x, turn - speed * (x - turn))
                    detected = onset(p, j + advance, direction)
                    if detected is not None:
                        flags["earlier" if turn < 0 else "at_or_after"] += 1
                    first = onset(p, len(p) - 1, direction)
                    assert first is not None and first > len(p) - 51
                    delay = int(x[first]) - advance - turn
                    delays[delay] += 1
                    if not advance:
                        assert delay >= 0 and detected == onset(
                            p[: j + 1], j, direction
                        )
                        assert turn < 0 or detected is None
            print(
                "plant",
                speed,
                "advance",
                advance,
                "earlier /40",
                flags["earlier"],
                "at_or_after /42",
                flags["at_or_after"],
                "delay ticks",
                dict(delays),
            )


def train(marks, t):
    tight, offsets = parent.rhythm(marks, t)
    cut_tight, cut_offsets = parent.rhythm(
        marks[: marks.searchsorted(t, side="right")], t
    )
    assert tight == cut_tight and np.array_equal(offsets, cut_offsets)
    return int(tight), offsets


def errors(base, cue, old, moving, early, centered, y):
    """Integer percentage point squared losses. The gate is shared with stale A."""
    b = round(base * 100)
    update = 15 * cue
    fresh = update * (not early)
    stale = 15 * old * (not early)
    strong = 25 if early else b
    risks = [
        b,
        b + update,
        b + update * (not moving),
        b + fresh,
        b + update * (not centered),
        b + stale,
        strong,
        strong + fresh,
        strong + stale,
    ]
    return (np.array(risks) - 100 * y) ** 2


def fixed_train(p, d, now, sign, offsets, b, t):
    """Stress the same +2 s train at all clocks, even when it ends after t."""
    gaps = np.diff(offsets)
    short = 10 * gaps[5:] <= 9 * sorted(gaps[:5])[2]
    third = 6 + int(np.flatnonzero(short)[2])  # zero-based end mark
    for label, index in (("fixed", 10), ("prefix", third)):
        u = now + int(offsets[index])
        flags = []
        for alt in (-2, 0, 2):
            j = prior(u + sign * (2 - alt) * NS)
            assert np.isfinite(p[j - 60 : j + 1]).all()
            first = onset(p, j, d)
            flags.append(int(first is not None))
        lead = "-" if first is None else f"{(u - first * TENTH) / NS:.6f}"
        print(
            label,
            b,
            t,
            "click",
            index + 1,
            "flags at -2,0,+2",
            *flags,
            "lead",
            lead,
            "censored",
            first == j - 50,
        )


def replay(marks, depths, shift, details):
    counts = defaultdict(Counter)
    losses = defaultdict(list)
    cases = set()
    for (b, t), row in parent.sample(marks, depths, shift, False).items():
        base, cue, old, brake, moving, y = row
        day = b[:3]
        (a,) = [tag for tag in depths if tag.startswith(day) and tag != b]
        sign = 1 if b > a else -1
        delta = (parent.OFFSET[day] + shift * 100) * sign * (NS // 100)
        at = t * NS + delta
        current, offsets = train(marks[a], at)
        own, own_offsets = train(marks[b], t * NS)
        assert current == cue and train(marks[a], at - 120 * NS)[0] == old
        assert not parent.shared(own_offsets, offsets)
        assert base == (0.25 if brake or own else 0.10)

        now = parent.sensor(b, t * 100, True) * (NS // 100)
        age = -int(offsets[-1])
        u = now - age
        j, k = prior(u), now // TENTH
        p = depths[b]
        c = counts[day]
        if not np.isfinite(p[j - 60 : max(k, j + 5) + 1]).all():
            c["unsupported"] += 1
            continue
        d = 1 if p[k - 300] > p[k - 600] else -1
        start = onset(p, j, d)
        assert start == onset(p[: j + 1], j, d)
        early = start is not None
        centered = onset(p, j + 5, d) is not None
        tick = onset(p, k, d) is not None
        lead = "-" if not early else f"{(u - start * TENTH) / NS:.6f}"
        c.update(
            {
                "n": 1,
                "cue": cue,
                "y": y,
                "hits": cue * y,
                "early": early,
                "early_events": early * y,
                "center_after_tick": j + 5 > k,
                "removed": early * cue,
                "removed_hits": early * cue * y,
                "tick": tick,
                "changed": early != centered,
                "changed_cue": cue * (early != centered),
                "centered_only": centered and not early,
                "centered_only_cue": cue * centered * (not early),
                "tick_only": tick and not early,
                "censored": start == j - 50,
            }
        )
        losses[day].append(errors(base, cue, old, moving, early, centered, y))
        if details or cue and (moving or early or centered or tick):
            print(
                "case",
                shift,
                b,
                t,
                d,
                base,
                cue,
                old,
                moving,
                y,
                age,
                lead,
                int(start == j - 50),
                int(early),
                int(centered),
                int(tick),
            )
        if shift == 2 and (b, t) in CASES:
            cases.add((b, t))
            assert moving and cue and y
            fixed_train(p, d, now, sign, offsets, b, t)
    assert shift != 2 or cases == CASES
    print("columns B A parent pre center stale strong strong_A strong_stale")
    means = {}
    supported = set(losses) == set(parent.OFFSET)
    for day in parent.OFFSET:
        c = counts[day]
        supported &= min(c["cue"], c["n"] - c["cue"]) >= 5
        print("counts", shift, day, dict(c))
        if losses[day]:
            means[day] = np.mean(losses[day], axis=0) / 10000
            print("date", shift, day, *[f"{v:.8f}" for v in means[day]])
    total = sum(counts.values(), Counter())
    print("total", shift, dict(total))
    if not supported or not 0 < total["y"] < total["n"]:
        print("inconclusive", shift)
        return
    survives = True
    for omit in ("none", *means):
        score = np.mean([v for day, v in means.items() if day != omit], axis=0)
        survives &= score[3] < min(score[0], score[5])
        print("omit", shift, omit, *[f"{v:.8f}" for v in score])
    print("survives", shift, bool(survives))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    injections()
    marks = parent.read(args.root / "clall.txt")
    depths = {tag: parent.load_depth(args.root, tag) for tag in parent.S06}
    print(
        "case shift B t d base cue stale moving y age_ns lead_s censored pre center tick"
    )
    for shift in (2, 0, -2):
        replay(marks, depths, shift, args.rows)
