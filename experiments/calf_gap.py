"""T-371. Next calf-like click after an adult-like arrival, Fig. 3 of S-T18."""
import argparse
import hashlib
import zlib
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import log10
from pathlib import Path
from statistics import mean, median

SHA = "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"
# Milliseconds per PDF point, measured between labelled ticks in m–p.
SCALE = (100000 / 63.120, 1000000 / 68.961, 2000000 / 85.369, 600000 / 84.370)
TOL = 0.0021  # points


def panels(path):
    """Only for these exact bytes. Page 6, object 159, panels e–p."""
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Expected the S-T18 author copy. Check SHA-256.")
    raw = data.split(b"\n159 0 obj\n")[1].split(b"stream\n", 1)[1]
    blocks = zlib.decompress(raw).decode("latin1").split(" re\n")[7:19]
    result = []
    for block in blocks:
        # Each panel resets to page coordinates. Dots start at their
        # right edge and reach the left edge after two cubic curves.
        x = y = 0
        curves, points = [], []
        for line in block.splitlines():
            if line.endswith(" cm"):
                assert line.startswith("1 0 0 1 ")
                dx, dy = map(float, line.split()[4:6])
                x += dx
                y += dy
            if line == "0 0 m":
                curves = []
            if line.endswith(" c"):
                curves.append(float(line.split()[-3]))
            if line == "f" and len(curves) == 4:
                assert -1.76 < curves[1] < -1.73
                points.append((x + curves[1], x, y))
                curves = []
        result.append(points)
    assert [len(g) for g in result] == [297, 2259, 4246, 1092, 450, 3117,
                                         4847, 1841, 457, 3283, 5453, 1914]
    return result


@dataclass(frozen=True)
class Mark:
    row: int
    t: float  # ms, arbitrary common origin per panel
    ipi: float
    angle: float | None
    level: float | None
    calf: bool


def marks(groups, d, edge=0, margin=0, tol=TOL, floor=154):
    def positions(group):
        return [((lo + hi + edge * (hi - lo)) / 2, y) for lo, hi, y in group]

    def lookup(group, zero, step):
        xy = sorted(positions(group))
        xs = [x for x, y in xy]

        def unique(x):
            i = bisect_left(xs, x - tol)
            if bisect_right(xs, x + tol) == i + 1:
                return (xy[i][1] - zero) / step
        return unique

    angle = lookup(groups[d + 4], 233.721, .29219)
    level = lookup(groups[d + 8], 144.161 - 56.042, .56042)
    for row, (x, y) in enumerate(positions(groups[d]), 1):
        ipi = .5 + (y - 267.764) / 15.862
        a, l = angle(x), level(x)
        calf = ipi < 2 - margin and a is not None and l is not None and l >= floor
        yield Mark(row, x * SCALE[d], ipi, a, l, calf)


@dataclass(frozen=True)
class Forecast:
    d: int
    h: tuple  # three most recent B marks
    issue: float
    cue: Mark | None = None

    @property
    def anchor(self):
        return self.h[-1].t

    @property
    def gaps(self):
        x, y, z = self.h
        return y.t - x.t, z.t - y.t

    @property
    def period(self):
        return (self.anchor - self.h[0].t) / 2

    @property
    def angle(self):
        return median(m.angle for m in self.h)

    def regular(self):
        g = self.gaps
        a = [m.angle for m in self.h]
        return (280 <= min(g) and max(g) <= min(900, 1.25 * min(g))
                and max(a) - min(a) <= 15)


def issue_calls(stream, d, counts, margin=0, loud=False, lag=TOL):
    """Walk the IPI panel forward. Only look through the angle join deadline."""
    history = []
    first = True
    wait = lag * SCALE[d]
    times = [m.t for m in stream]
    for a in stream:
        if a.calf:
            history.append(a)
            first = True
        if a.ipi <= 2:
            continue
        if not first:
            counts["repeat"] += 1
            continue
        first = False
        if (a.angle is None or a.ipi <= 2 + margin or
                (loud and (a.level is None or a.level < 154))):
            counts["source"] += 1
            continue
        f = Forecast(d, tuple(history[-3:]), a.t + wait, a)
        if len(f.h) < 3 or not f.regular():
            counts["history"] += 1
        elif abs(f.angle - a.angle) < 20:
            counts["angle"] += 1
        elif not .20 <= (a.t - f.anchor) / f.period <= .75:
            counts["phase"] += 1
        elif f.issue >= f.anchor + f.period or any(
                m.ipi < 2 for m in stream[bisect_right(times, f.anchor):
                                           bisect_right(times, f.issue)]):
            counts["too_late"] += 1
        else:
            # A cannot share a matched angle dot with any B.
            assert all(a.angle != b.angle for b in f.h)
            counts["issued"] += 1
            yield f


def controls(stream, f, used):
    """Match on earlier gaps and angle, preserving elapsed fraction at issue."""
    phase = (f.issue - f.anchor) / f.period
    history, choices = [], []
    for i, m in enumerate(stream):
        if not m.calf:
            continue
        history.append(m)
        dt = abs(m.t - f.anchor)
        if len(history) < 3 or not 2000 <= dt <= 60000 or m.row in used:
            continue
        h = tuple(history[-3:])
        issue = m.t + phase * (m.t - h[0].t) / 2
        g = Forecast(f.d, h, issue)
        if not g.regular() or abs(g.angle - f.angle) > 15:
            continue
        if i + 1 < len(stream) and stream[i + 1].t <= issue:
            continue
        cost = (sum(abs(a - b) for a, b in zip(g.gaps, f.gaps)) / 40
                + abs(g.angle - f.angle) / 10 + dt / 60000)
        choices.append((cost, m.row, g))
    for _, row, g in sorted(choices)[:5]:
        used.add(row)
        yield g


@dataclass(frozen=True)
class Result:
    f: Forecast
    run: int
    target: Mark
    others: tuple

    @property
    def actual(self):
        return self.target.t - self.f.anchor

    @property
    def residual(self):
        return self.actual - self.f.period

    @property
    def gain(self):
        return abs(self.residual) - abs(self.residual - .2 * self.f.period)


def score(stream, f, run):
    others = []
    for m in stream:
        if m.t <= f.issue:
            continue
        if m.t > f.anchor + 2 * f.period:
            break
        if m.calf:
            return Result(f, run, m, tuple(others))
        others.append(m)


def summary(label, results):
    if not results:
        print(label, "none")
        return
    pace = mean(abs(r.residual) for r in results)
    gain = mean(r.gain for r in results)
    last = mean(abs(r.actual - r.f.gaps[1]) for r in results)
    wins = sum(r.gain > 0 for r in results)
    print(f"{label:18} {len(results):3}  last {last:6.2f}  mean {pace:6.2f}  "
          f"delayed {pace-gain:6.2f}  saved {gain:+7.2f}  wins {wins}")


def gain_ceiling(pending, dx):
    """Optimistic total saving with fixed assignments, per-mark jitter ±dx points.

    With observed gap z, gain <= max(-.2P, 2z-2.2P). Pick either linear
    expression for each case. A shared dot gets one perturbation everywhere.
    A missing outcome can save at most .2P by the triangle inequality.
    """
    def ceiling(signs):
        weights = Counter()
        for (f, r), sign in zip(pending, signs):
            # Coefficients on P and z, hence on their endpoint times.
            a, b = (-2.2, 2) if sign else (-.2, 0)
            if r is None:
                a, b = .2, 0
            weights[f.h[0]] -= a/2
            weights[f.h[2]] += a/2 - b
            if r is not None:
                weights[r.target] += b
        eps = dx * SCALE[pending[0][0].d]
        return sum(w*m.t + abs(w)*eps for m, w in weights.items())

    return max(ceiling(bits) for bits in product([0, 1], repeat=len(pending)))


def prefix_check(groups, f):
    """Remove all later dots, including those on the angle and level panels."""
    early = list(groups)
    for j in (f.d, f.d + 4, f.d + 8):
        early[j] = [p for p in groups[j] if (p[0]+p[1])/2 * SCALE[f.d] <= f.issue]
    stream = sorted(marks(early, f.d), key=lambda m: m.t)
    assert list(issue_calls(stream, f.d, Counter()))[-1] == f
    assert score(stream, f, 0) is None
    delayed = Mark(-1, f.anchor + 1.2*f.period, 1.4, f.angle, 166, True)
    assert abs(score(stream + [delayed], f, 0).gain - .2*f.period) < .00001


def compare(groups, label, edge=0, margin=0, loud=False, full=False):
    results, pairs, isolated, pending = [], [], [], []
    run = 0
    for d in range(4):
        stream = sorted(marks(groups, d, edge, margin), key=lambda m: m.t)
        counts = Counter()
        calls = list(issue_calls(stream, d, counts, margin, loud))
        if full:
            ambiguous = sum(m.ipi < 2 and not m.calf for m in stream)
            print("Short IPI without B support", ambiguous,
                  "round to 2.000", [m.row for m in stream if round(m.ipi, 3) == 2])
            print("Dive", d + 1, "IPI", len(stream), "B", sum(m.calf for m in stream),
                  "long", sum(counts.values()), dict(counts))
        prev, used = -float("inf"), set()
        for f in calls:
            if full:
                prefix_check(groups, f)
            if f.cue.t - prev > 10000:
                run += 1
            prev = f.cue.t
            matches = list(controls(stream, f, used)) if full else []
            r = score(stream, f, run)
            pending.append((f, r))
            if not r:
                seen = [m.row for m in stream if f.issue < m.t <= f.anchor + 2*f.period]
                print(label, "dive", d+1, "A", f.cue.row, "no B within 2P, marks", seen,
                      "P", round(f.period, 2), "B history", [m.row for m in f.h])
                continue
            results.append(r)
            if full:
                # Post-score exclusion for overlapping matching windows.
                if all(abs(m.t-b.t) > 2*TOL*SCALE[d]
                       for b in (*f.h, f.cue, r.target) for m in stream if b != m):
                    isolated.append(r)
                cs = [score(stream, g, run) for g in matches]
                pairs.append((r, [c for c in cs if c]))
                print(f" run {run} B", *(m.row for m in f.h), "A", f.cue.row,
                      "B", r.target.row, "issue/P", round((f.issue-f.anchor)/f.period, 3),
                      "P delayed actual saved",
                      *(f"{v:.2f}" for v in (f.period, 1.2*f.period, r.actual, r.gain)),
                      "other", [m.row for m in r.others],
                      "controls", [g.h[-1].row for g in matches], "scored", len(pairs[-1][1]))
    summary(label, results)
    if full and results:
        print("Prefix and injected return checks", len(pending))
        diagnostics(results, pairs)
        summary("isolated supports", isolated)
        for dx in (0, .0005, .001):
            by_panel = [[p for p in pending if p[0].d == d] for d in range(4)]
            cap = sum(gain_ceiling(g, dx) for g in by_panel if g)
            print("Upper bound on saving including missing at", dx, round(cap/len(pending), 2))
    return results


def diagnostics(rows, pairs):
    def average_gain(rs):
        return mean(r.gain for r in rs)

    for d in sorted(set(r.f.d for r in rows)):
        summary(f"Dive {d+1}", [r for r in rows if r.f.d == d])
    for slower in (True, False):
        summary(f"slowing {slower}", [r for r in rows
                                    if (r.f.gaps[1] > r.f.gaps[0]) == slower])
    summary("clean return", [r for r in rows if not r.others
                             and abs(r.target.angle - r.f.angle) <= 15])
    latest = mean(abs(r.actual - 1.2*r.f.gaps[1]) for r in rows)
    print("Delayed latest gap MAE", round(latest, 2))
    print("Shortest lead (ms)", round(min(r.target.t-r.f.issue for r in rows), 2))
    runs = {r.run: [x for x in rows if x.run == r.run] for r in rows}
    summary("first in run", [rr[0] for rr in runs.values()])
    print("Equal-run saving", round(mean(map(average_gain, runs.values())), 2))
    if len(runs) > 1:
        print("Drop one run", [round(average_gain([r for r in rows if r.run != k]), 2)
                               for k in runs])
    matched = [(r, cs) for r, cs in pairs if cs]
    if matched:
        summary("matched cues", [r for r, cs in matched])
        summary("decoys (pooled)", [x for r, cs in matched for x in cs])
        print("Cue minus decoy saving, equal sets",
              round(mean(r.gain - average_gain(cs) for r, cs in matched), 2))
        signed = [(r.run, r.residual - mean(c.residual for c in cs)) for r, cs in matched]
        print("Mean signed lateness, cue minus control (ms)", round(mean(x for k, x in signed), 2))
        print("Drop each run", [round(mean(x for k, x in signed if k != j), 2) for j in runs])
        print("Median lateness vs matched median (ms)",
              round(median(r.residual - median(c.residual for c in cs) for r, cs in matched), 2))
    # Piecewise-linear absolute loss: minima at zero or a residual breakpoint.
    for relative in (False, True):
        scales = [r.f.period if relative else 1 for r in rows]

        def error(k):
            return mean(abs(r.residual - k*s) for r, s in zip(rows, scales))

        candidates = [0] + [max(0, r.residual/s) for r, s in zip(rows, scales)]
        best = min(candidates, key=error)
        print("Best extra", "fraction" if relative else "ms", round(best, 5),
              "saved", round(error(0)-error(best), 3))


def review(groups, label, tol=TOL, lag=TOL, floor=154):
    """Rebuild histories, returns and controls after the two review challenges."""
    results, decoys, levels = [], [], []
    print(label)
    for d in range(4):
        stream = sorted(marks(groups, d, tol=tol, floor=floor), key=lambda m: m.t)
        used = set()
        if d == 2:
            for m in stream:
                x = m.t / SCALE[d]
                if abs(x - 355.463) < .003:
                    hits = [sum(abs((a+b)/2-x) <= tol for a,b,y in groups[j])
                            for j in (6, 10)]
                    print(" III", m.row, round(x, 6), "angle/level counts", hits)
        for f in issue_calls(stream, d, Counter(), lag=lag):
            levels.extend(m.level for m in f.h)
            matched = list(controls(stream, f, used))
            r = score(stream, f, 0)
            print(" dive", d+1, "A", f.cue.row, "next B", r.target.row if r else "-",
                  "lead (ms)", round(r.target.t - f.issue, 2) if r else "-")
            if r:
                results.append(r)
                decoys.extend(c for g in matched if (c := score(stream, g, 0)))
    print("Minimum B level, history and return", round(min(levels), 2),
          round(min(r.target.level for r in results), 2))
    summary(label, results)
    summary("decoys (pooled)", decoys)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    data = panels(parser.parse_args().pdf)
    compare(data, "primary", full=True)
    compare(data, "left edges", edge=-1)
    compare(data, "right edges", edge=1)
    compare(data, "IPI margin", margin=.1)
    compare(data, "A >=154 dB", loud=True)
    review(data, "higher B level", floor=154 + 20*log10(2))
    review(data, "narrow, same lag", tol=.0015)
    review(data, "narrow, short lag", tol=.0015, lag=.0015)
