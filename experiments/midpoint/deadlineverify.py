"""Check every primary 50 m clock flag directly at B5, in integer ticks and scaled metres."""

import sys
from fractions import Fraction
from pathlib import Path
from statistics import median

import blind
import tetra
from tally import key, records

FS = 100000


def check(inputs, output, view):
    bands = {}
    for line in Path(__file__).with_name("prior-spacing.txt").read_text().splitlines():
        stem, *ticks = line.split()
        bands[stem] = [tuple(map(int, p.split("="))) for p in ticks]
    name = "buoy" if view == "B" else "second"
    scored = {
        key(r): int(r["next"]) for r in records(output / f"test-{name}-40-cases.csv") if r["status"] == "scored"
    }
    flags = 0
    shifts = {
        key(r): float(r["all_50"]) for r in records(output / f"deadlines-{view}.csv") if r["shift"] == "0"
    }
    left = {p.name: p for p, _, _ in tetra.slices(inputs, "test", view == "C")}
    right = {p.name[:-6]: p for p, _, _ in tetra.slices(inputs, "test", view == "B")}
    count = 0
    for k, d in shifts.items():
        if k not in scored:
            continue
        count += 1
        file, history, _ = k
        stem = file[:-6]
        b = list(map(int, history.split()))
        p = median([b[j + 1] - b[j] for j in range(3)])
        issue = Fraction(4 * b[3] + 3 * p, 4) + 5000
        target = scored[k]
        old = (float(issue) + FS * d - target) * (1510 * 1425 + 36000) / (1510 * 1425)
        if old <= 0.0001:
            continue
        end = (issue - 5000) // 50000 * 50000
        lower = []
        gate = 0
        for mark in b[:3]:
            second, part = divmod(mark, FS)
            lo = 10 * FS * max((j, m) for j, m in bands[stem] if j <= second)[1]
            lower.append(lo - 20 * part)
            high = lo + 10 * FS + 20 * part
            # Round a two-sided gate up in ms, independently of the floating-point implementation.
            gate = max(gate, ((high + 60 * FS + 6000 + 142999) // 143000 + 6) * 100)
        assert b[0] - gate >= 428 and b[2] + gate + 428 < end
        search = blind.Find(
            blind.source(left[file])[:, :end], blind.source(right[stem])[:, :end], set(b[:3]), gate
        )
        match = search.paths(tuple(b[:3]), 0)
        assert match.strong

        def last_range(i, q, ticks=b, target_tick=target, low=lower):
            delay = q - ticks[i] + 600
            # Twice the lower bound times FS. Each observed peak can err by 300 samples.
            radius = low[i] - 10 * FS - 6000 - max(1440 * delay, 1510 * delay) - 10 * abs(delay)
            delta = target_tick - ticks[i] + 600
            return (radius - 50 * FS - 20 * delta) * 1425 - 30 * (1450 * delta + 50 * FS)

        r5 = min(max(last_range(j, t) for j, t in enumerate(path.times)) for path in match.routes)
        latest_emission = target + 300 - Fraction(r5, 2 * 1425 * 1510)
        assert latest_emission < issue and abs(float(issue - latest_emission) - old) < 1e-6
        flags += 1
        search.clear()
    print(view, "independently recomputed positive bounds / tested", flags, count)


if __name__ == "__main__":
    for letter in sys.argv[3:] or "BC":
        check(Path(sys.argv[1]) / "S09", Path(sys.argv[2]), letter)
