"""T-2827. Forecast a hunting train's phase across a one-second blank."""

import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from math import sqrt
from pathlib import Path
from statistics import mean, median, stdev
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1] / "slow-click-beat"
DIGESTS = {
    2022: "b459c98370799867d469e9363ed50272d5def355b055f42f819ba137210bd2ce",
    2023: "e84af8395ad67c753463fc17863475c7da119f752bd1844973521724a5347f0c",
    2024: "9f0632a58603fa148914918e3f6c56a811c26bac0718bfbc718fa5afd4386128",
}
S = 10000  # integer 0.1 ms units


def times(field):
    values = [Decimal(x) * S for x in field.split()]
    if any(v != int(v) for v in values) or values != sorted(set(values)):
        raise ValueError("Invalid times")
    return list(map(int, values))


def inputs():
    cases, bouts = {}, defaultdict(set)
    for year, digest in DIGESTS.items():
        path = ROOT / f"trains-{year}.csv.gz"
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path.name)
        with gzip.open(path, "rt") as source:
            for row in csv.DictReader(source):
                rec = row["recording"]
                key = year, rec, int(row["case"])
                if key in cases:
                    raise ValueError(key)
                day = date.fromisoformat(rec.split(".")[1][:8])
                slow = times(row["slow_clicks"])
                bouts[year, rec].add((row["caller"], tuple(slow)))
                cases[key] = day, slow, times(row["hunting_clicks"])
    ticks = {k: sorted(t for _, seq in rows for t in seq) for k, rows in bouts.items()}
    return cases, ticks


def history(h, t):
    marks = [x for x in h if t - 2 * S <= x < t - 2500]
    if len(marks) < 3:
        return None
    a, b, c = marks[-3:]
    p, q = b - a, c - b
    if 2500 < min(p, q) and max(p, q) < 16000 and 4 * max(p, q) <= 5 * min(p, q):
        return c, p, q


def match(h, t, slow, ticks, prior):
    last, p, q = prior
    candidates = []
    for b in h:
        u = b + t - last
        if u + 6 * S > t or u - 3 * S < slow[0]:
            continue
        if any(u - 3 * S <= x < u + 3 * S for x in ticks):
            continue
        ref = history(h, u)
        if ref and ref[0] == b:
            dp, dq = abs(ref[1] - p), abs(ref[2] - q)
            if 20 * dp <= 3 * p and 20 * dq <= 3 * q:
                candidates.append((dp + dq, -u))
    if candidates:
        return -min(candidates)[1]


def select(h, i, slow, ticks):
    t = slow[i]
    if abs(2 * t - slow[i - 1] - slow[i + 1]) <= 2:
        return "compatible"
    if t - 3 * S < slow[0] or t + 3 * S > slow[-1]:
        return "edge"
    if sum(t - 3 * S <= x < t + 3 * S for x in ticks) != 1:
        return "competition"
    prior = history(h, t)
    if not prior:
        return "history"
    return match(h, t, slow, ticks, prior) or "no match"


def errors(x, prior):
    last, p, q = prior
    # Four times the residual keeps the half-cycle wrap boundary integral.
    period = 2 * (p + q)

    def phase(delay):
        return ((4 * (x - last - delay) + period // 2) % period - period // 2) / 40

    old = phase(0)
    return old, abs(old), abs(phase(200))


class Window(NamedTuple):
    counts: list
    trend: float
    pre: list
    first: float | None
    late: float | None
    marks: list


def window(h, t, shift=0):
    prior = history(h, t)
    relative = [x - t + (shift if x >= t else 0) for x in h]
    counts = [sum(a <= x < a + 2500 for x in relative) for a in range(-2500, 12500, 2500)]
    early = [x for x in relative if -2500 <= x < 0]
    after = [x for x in relative if 0 <= x < 3 * S]
    late = [x for x in after if x >= S]
    return Window(
        counts,
        (prior[2] - prior[1]) / 10,
        [errors(t + x, prior) for x in early[:1]],
        after[0] / 10 if after else None,
        late[0] / 10 if late else None,
        [errors(t + x, prior) for x in late[:3]],
    )


class Pair(NamedTuple):
    key: tuple
    day: date
    tick: int
    sham: int
    real: Window
    control: Window
    plant: Window

    @property
    def week(self):
        return self.day - timedelta(days=self.day.weekday())


def collect(offset=0):
    cases, ticks = inputs()
    pairs, exclusions = [], Counter()
    if not offset:
        print(
            "cases",
            len(cases),
            "files",
            len(ticks),
            "case ticks and B marks",
            *[sum(len(c[j]) for c in cases.values()) for j in (1, 2)],
        )
    for key, (day, slow, h) in cases.items():
        h = [x + offset for x in h]
        for i in range(1, len(slow) - 1):
            t = slow[i]
            u = select(h, i, slow, ticks[key[:2]])
            if isinstance(u, str):
                exclusions[u] += 1
                continue
            real, control = window(h, t), window(h, u)
            pairs.append(Pair(key, day, i + 1, u, real, control, window(h, u, 200)))
            for center, arm in [(t, real), (u, control)]:
                erased = [x for x in h if not center <= x < center + S]
                for alt in (erased, sorted(erased + [center, center + S - 1])):
                    assert history(alt, center) == history(h, center)
                    assert window(alt, center).marks == arm.marks
                    assert select(alt, i, slow, ticks[key[:2]]) == u
    if not offset:
        print("interior", sum(exclusions.values()) + len(pairs), exclusions)
    return pairs, cases


def gain(marks):
    return mean(old - new for _, old, new in marks)


def contrast(p):
    return gain(p.real.marks) - gain(p.control.marks)


def report(label, pairs, measure):
    groups = defaultdict(list)
    for p in pairs:
        groups[p.week].append(measure(p))
    values = list(map(mean, groups.values()))
    if not values:
        print(label, "unsupported")
        return
    avg = mean(values)
    out = f"{label}: {len(pairs)} pairs {len(groups)} weeks {avg:+.4f}"
    if len(values) >= 3:
        half = 1.96 * stdev(values) / sqrt(len(values))
        out += f" [{avg - half:+.4f}, {avg + half:+.4f}]"
    print(out)


def support(label, pairs):
    print(
        label,
        "pairs/cases/files/days/weeks/shams",
        len(pairs),
        len({p.key for p in pairs}),
        len({p.key[:2] for p in pairs}),
        len({p.day for p in pairs}),
        len({p.week for p in pairs}),
        len({(p.key, p.sham) for p in pairs}),
    )


def main():
    # Exact clocks with a mark exactly on the blank boundary.
    regular = list(range(-20000, 30000, 5000))
    assert gain(window(regular, 0).marks) == -20
    assert gain(window(regular, 0, 200).marks) == 20
    pairs, cases = collect()
    support("matched", pairs)
    seen = [p for p in pairs if p.real.late is not None and p.control.late is not None]
    print("both at least one late mark", len(seen))
    for name in ("real", "control"):
        arms = [getattr(p, name) for p in pairs]
        print(name, "quarters", *map(sum, zip(*(a.counts for a in arms))))
        print(
            "erased marks/windows",
            sum(sum(a.counts[1:5]) for a in arms),
            sum(any(a.counts[1:5]) for a in arms),
        )
        if seen:
            print(
                "median first before/after ms",
                *[median(getattr(getattr(p, name), x) for p in seen) for x in ("first", "late")],
            )
    for i in range(6):
        report(f"quarter {i - 1}", pairs, lambda p, i=i: p.real.counts[i] - p.control.counts[i])
    print(
        "late marks (capped at 3), real x sham",
        sorted(Counter((len(p.real.marks), len(p.control.marks)) for p in pairs).items()),
    )
    full = [p for p in pairs if len(p.real.marks) == len(p.control.marks) == 3]
    support("complete", full)
    report("prior gap trend difference ms", full, lambda p: p.real.trend - p.control.trend)
    report(
        "pre gain difference ms",
        [p for p in full if p.real.pre and p.control.pre],
        lambda p: gain(p.real.pre) - gain(p.control.pre),
    )
    for name in ("real", "control"):
        for i in range(3):
            report(
                f"{name} phase {i + 1}",
                full,
                lambda p, name=name, i=i: getattr(p, name).marks[i][0],
            )
        for j in (1, 2):
            report(
                f"{name} MAE {j}",
                full,
                lambda p, j=j, name=name: mean(m[j] for m in getattr(p, name).marks),
            )
        report(name + " gain", full, lambda p, name=name: gain(getattr(p, name).marks))
    for i in range(3):
        report(
            f"gain contrast {i + 1}",
            full,
            lambda p, i=i: gain([p.real.marks[i]]) - gain([p.control.marks[i]]),
        )
    report("primary ms", full, contrast)
    print(
        "win/tie/loss",
        *(
            sum(f(round(contrast(p), 9)) for p in full)
            for f in (lambda x: x > 0, lambda x: x == 0, lambda x: x < 0)
        ),
    )
    for p in sorted(full, key=contrast)[:3]:
        print("low contrast", p.key, p.tick, round(contrast(p), 4))
    for year in DIGESTS:
        report(str(year), [p for p in full if p.key[0] == year], contrast)
    if full:
        n = Counter(p.week for p in full)
        busy = min(n, key=lambda w: (-n[w], w))
        report(f"omit {busy}", [p for p in full if p.week != busy], contrast)
    for bound in (-40, 40):
        report(
            f"missing {bound}",
            pairs,
            lambda p, bound=bound: (
                contrast(p) if len(p.real.marks) == len(p.control.marks) == 3 else bound
            ),
        )
    planted = [p for p in pairs if len(p.plant.marks) == len(p.control.marks) == 3]

    def change(p):
        return gain(p.plant.marks) - gain(p.control.marks)

    report("plant vs sham", planted, change)

    # Post hoc: a shift can promote a previously blanked mark into the triple.
    print(
        "post hoc: distinct control anchors",
        len({(p.key, history(cases[p.key][2], p.sham)[0]) for p in pairs}),
    )
    entrants = {
        (p.key, p.tick)
        for p in planted
        if any(p.sham + 9800 <= x < p.sham + S for x in cases[p.key][2])
    }
    for status in (False, True):
        group = [p for p in planted if ((p.key, p.tick) in entrants) == status]
        report(f"crossed boundary={status}", group, change)
    report(
        "all plant weeks, crossings set to zero",
        planted,
        lambda p: 0 if (p.key, p.tick) in entrants else change(p),
    )
    report(
        "pre gain difference, all available pairs",
        [p for p in pairs if p.real.pre and p.control.pre],
        lambda p: gain(p.real.pre) - gain(p.control.pre),
    )
    for offset in (-1, 1):
        alt, _ = collect(offset)
        keys = {(p.key, p.tick, p.sham) for p in pairs}
        shifted = {(p.key, p.tick, p.sham) for p in alt}
        print(
            "B offset ms",
            offset / 10,
            "lost/added matches",
            len(keys - shifted),
            len(shifted - keys),
        )
        report(
            "shifted B",
            [p for p in alt if len(p.real.marks) == len(p.control.marks) == 3],
            contrast,
        )
    if full:
        worst = min(full, key=contrast)
        print(
            "worst real/sham phase ms",
            [x[0] for x in worst.real.marks],
            [x[0] for x in worst.control.marks],
        )


if __name__ == "__main__":
    main()
