"""T-373 · Independent recount of the dive-cycle coupling score.

Written from experiments/dive-phase-plan.md without reusing dive_phase.py.
Submergences, cases and sums are explicit loops over rows, and the held-out
fit solves its own normal equations.

    python3 -I experiments/dive_phase_check.py D [--compare OUTPUT]

D holds the two unchanged source files. OUTPUT is the saved text of
dive_phase.py, whose inventory, date table, pooled skill and following
counts are then compared. If OUTPUT was made with --explore, three numbers
of the review section are recounted too: the distinct recipient cycles by
date, the skill with each recipient cycle weighted once, and the following
check with bands pooled over pairs.
"""
import math
import statistics
import sys
import warnings
from collections import defaultdict
from pathlib import Path

GROUPS = [
    ("2005-07-18", ["sw05_199a", "sw05_199b", "sw05_199c"]),
    ("2017-07-01", ["sw17_182a", "sw17_182b"]),
    ("2017-07-05", ["sw17_186a", "sw17_186b"]),
    ("2019-08-29", ["sw19_241a", "sw19_241b"]),
    ("2019-09-02", ["sw19_244a", "sw19_245a"]),
    ("2019-09-12", ["sw19_254a", "sw19_255b", "sw19_255c"]),
    ("2019-09-16", ["sw19_259a", "sw19_259b"]),
]
ORDER = ["early", "depth", "uncovered", "noref", "noperiod", "offrhythm", "notbase", "ok"]
EDGES = [2, 4, 6, 9, 13, 21]


def read(folder):
    """{tag: [(start, depth or None, baseline)]} in time order."""
    import rdata
    rows = defaultdict(list)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        old = rdata.conversion.convert(rdata.parser.parse_file(folder / "Manuscript_mtab_etab.Rd"))
        new = rdata.conversion.convert(rdata.parser.parse_file(folder / "Supplementary_data.Rdata"))
    m = old["mtab"]
    for tag, start, depth, session in zip(m["Tag_ID"], m["Start_UTC"], m["depth_first"], m["Session"]):
        z = float(depth)
        rows[str(tag)].append((float(start), None if math.isnan(z) else z, str(session) == "Baseline"))
    m = new["mtab"]
    for tag, start, depth, base in zip(m["ind"], m["datetime"], m["depth_first"],
                                       list(new["fitBool_baseline"])):
        z = float(depth)
        rows[str(tag)].append((float(start), None if math.isnan(z) else z, bool(base)))
    return {tag: sorted(r) for tag, r in rows.items()}


def submerged_runs(rows):
    """[(first row, length)] of runs at 20 m or deeper after a known shallow row."""
    out = []
    i = 1
    while i < len(rows):
        here, before = rows[i][1], rows[i - 1][1]
        if here is not None and here >= 20 and before is not None and before < 20:
            j = i
            while j + 1 < len(rows) and rows[j + 1][1] is not None and rows[j + 1][1] >= 20:
                j += 1
            out.append((i, j - i + 1))
            i = j + 1
        else:
            i += 1
    return out


def caller_state(rows, runs, u):
    """Reference start, period and reference row at time u, or the reason there is none."""
    if not (rows[0][0] - 1e-6 <= u < rows[-1][0] + 60 + 1e-6):
        return "uncovered", None
    ref = None
    for first, length in runs:
        start = rows[first][0]
        if start <= u + 1e-6 and (length >= 10 or start + 60 * length > u + 1e-6):
            ref = (start, first)
    if ref is None:
        return "noref", None
    known = [rows[first][0] for first, length in runs
             if length >= 10 and rows[first][0] + 600 <= u + 1e-6]
    if len(known) < 2:
        return "noperiod", None
    gaps = [(b - a) / 60 for a, b in zip(known, known[1:])][-3:]
    period = statistics.median(gaps)
    lag = (u - ref[0]) / 60
    if lag > 1.5 * period + 1e-6:
        return "offrhythm", None
    return "ok", (lag, period, ref[1])


def pair_cases(caller, recipient):
    """Cases (outcome, phase) and reasons for one ordered pair, baseline rows only."""
    runs_a = submerged_runs(caller)
    dives = [first for first, length in submerged_runs(recipient) if length >= 10]
    cycles = [(recipient[b][0] - recipient[a][0]) / 60 for a, b in zip(dives, dives[1:])]
    reasons = defaultdict(int)
    cases = []
    for n, length in enumerate(cycles):
        if n < 2:
            reasons["early"] += 1
            continue
        span = recipient[dives[n - 2]:dives[n + 1]]
        if any(r[1] is None for r in span):
            reasons["depth"] += 1
            continue
        why, state = caller_state(caller, runs_a, recipient[dives[n]][0])
        if why != "ok":
            reasons[why] += 1
            continue
        lag, period, ref_row = state
        if not (all(r[2] for r in recipient[dives[n]:dives[n + 1]]) and caller[ref_row][2]):
            reasons["notbase"] += 1
            continue
        reasons["ok"] += 1
        own = statistics.median(cycles[max(0, n - 3):n])
        cases.append((length - own, 2 * math.pi * lag / period, recipient[dives[n]][0]))
    return cases, reasons


def solve3(m, v):
    """Gaussian elimination with partial pivoting for a 3 x 3 system."""
    a = [row[:] + [x] for row, x in zip(m, v)]
    for c in range(3):
        piv = max(range(c, 3), key=lambda r: abs(a[r][c]))
        a[c], a[piv] = a[piv], a[c]
        for r in range(c + 1, 3):
            f = a[r][c] / a[c][c]
            for k in range(c, 4):
                a[r][k] -= f * a[c][k]
    x = [0.0, 0.0, 0.0]
    for c in (2, 1, 0):
        x[c] = (a[c][3] - sum(a[c][k] * x[k] for k in range(c + 1, 3))) / a[c][c]
    return x


def held_out(by_date):
    """Per date: cases, squared error without and with phase, each date predicted from the rest.

    A case is (outcome, phase, weight). The weight enters the fit and the error.
    """
    out = []
    for d, test in enumerate(by_date):
        train = [c for e, cs in enumerate(by_date) if e != d for c in cs]
        if not test or len(train) < 10:
            out.append((len(test), 0.0, 0.0))
            continue
        feats = [(1.0, math.sin(p), math.cos(p)) for _, p, _ in train]
        ys = [y for y, _, _ in train]
        ws = [w for _, _, w in train]
        gram = [[sum(w * f[i] * f[j] for f, w in zip(feats, ws)) for j in range(3)] for i in range(3)]
        rhs = [sum(w * f[i] * y for f, y, w in zip(feats, ys, ws)) for i in range(3)]
        coef = solve3(gram, rhs)
        mean = sum(w * y for y, w in zip(ys, ws)) / sum(ws)
        sse0 = sum(w * (y - mean) ** 2 for y, _, w in test)
        sse1 = sum(w * (y - coef[0] - coef[1] * math.sin(p) - coef[2] * math.cos(p)) ** 2
                   for y, p, w in test)
        out.append((len(test), sse0, sse1))
    return out


def following(caller, recipient):
    """{band: [cue rows, dives after cue, other rows, dives otherwise]}, baseline rows."""
    runs_a = submerged_runs(caller)
    runs_b = [(f, n) for f, n in submerged_runs(recipient) if n >= 10]
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for (f0, n0), (f1, _) in zip(runs_b, runs_b[1:]):
        surface = range(f0 + n0, f1)
        if any(recipient[r][1] is None for r in surface):
            continue
        for r in surface:
            if recipient[r][1] >= 20:
                continue
            u = recipient[r][0]
            covered = caller[0][0] - 1e-6 <= u < caller[-1][0] + 60 + 1e-6
            if not covered or u - 180 < caller[0][0] or not (recipient[r][2] and recipient[r + 1][2]):
                continue
            ref = None
            for first, length in runs_a:
                start = caller[first][0]
                if start <= u + 1e-6 and (length >= 10 or start + 60 * length > u + 1e-6):
                    ref = start
            cue = ref is not None and ref > u - 180 + 1e-6
            minutes = r - (f0 + n0)
            band = sum(minutes >= e for e in EDGES)
            cell = cells[band]
            cell[0 if cue else 2] += 1
            cell[1 if cue else 3] += int(r == f1 - 1)
    return cells


def main():
    args = sys.argv[1:]
    compare = None
    if "--compare" in args:
        i = args.index("--compare")
        compare = Path(args[i + 1])
        del args[i:i + 2]
    data = read(Path(args[0]))
    by_date, inventory, by_cycle, shared = [], [], [], []
    cue = [0, 0, 0, 0]
    bands = defaultdict(lambda: [0, 0, 0, 0])
    for date, tags in GROUPS:
        cases, reasons = [], defaultdict(int)
        for b in tags:
            for a in tags:
                if a == b:
                    continue
                got, why = pair_cases(data[a], data[b])
                cases += [(y, phase, (b, start)) for y, phase, start in got]
                for key, value in why.items():
                    reasons[key] += value
                for band, (n1, y1, n0, y0) in following(data[a], data[b]).items():
                    cue = [cue[0] + y1, cue[1] + n1, cue[2] + y0, cue[3] + n0]
                    for i, v in enumerate((n1, y1, n0, y0)):
                        bands[band][i] += v
        times = defaultdict(int)
        for _, _, cycle in cases:
            times[cycle] += 1
        shared.append((len(cases), len(times)))
        by_date.append([(y, phase, 1.0) for y, phase, _ in cases])
        by_cycle.append([(y, phase, 1.0 / times[cycle]) for y, phase, cycle in cases])
        inventory.append([reasons[k] for k in ORDER])
    scored = held_out(by_date)
    once = held_out(by_cycle)
    once_skill = 1 - sum(v[2] for v in once) / sum(v[1] for v in once)
    num = den = 0.0
    for n1, y1, n0, y0 in bands.values():
        if n1 and n0:
            num += n1 * n0 / (n1 + n0) * (y1 / n1 - y0 / n0)
            den += n1 * n0 / (n1 + n0)
    band_rd = num / den
    for (date, _), inv, (n, sse0, sse1) in zip(GROUPS, inventory, scored):
        print(date, "reasons", *inv, "cases", n, f"sse {sse0:.3f} {sse1:.3f}",
              f"skill {1 - sse1 / sse0:+.4f}" if sse0 else "")
    total = [sum(v) for v in zip(*scored)]
    pooled = 1 - total[2] / total[1]
    print("pooled cases", total[0], f"skill {pooled:+.4f}")
    print(f"following: after a caller start {cue[0]} of {cue[1]} rows, otherwise {cue[2]} of {cue[3]}")
    print("distinct recipient cycles by date:", *[f"{n}/{c}" for c, n in shared],
          f"all {sum(n for _, n in shared)}/{sum(c for c, _ in shared)}")
    print(f"skill with each recipient cycle weighted once {once_skill:+.4f}; "
          f"following with bands pooled over pairs {band_rd:+.4f}")
    if compare is None:
        return 0
    text = compare.read_text().splitlines()
    bad = 0
    for (date, _), inv, (n, sse0, sse1) in zip(GROUPS, inventory, scored):
        lines = [line.split() for line in text if line.startswith(date + " ")]
        if [int(v) for v in next(l for l in lines if len(l) == 9)[1:]] != inv:
            bad += 1
            print("inventory differs", date)
        row = next(l for l in lines if l[-1] in ("scores", "floor"))
        want = (n, math.sqrt(sse0 / max(n, 1)), math.sqrt(sse1 / max(n, 1)), 1 - sse1 / sse0)
        if (int(row[1]) != n or abs(float(row[2]) - want[1]) > 6e-4
                or abs(float(row[3]) - want[2]) > 6e-4 or abs(float(row[8]) - want[3]) > 6e-5):
            bad += 1
            print("date table differs", date)
    pool = next(line.split() for line in text if line.startswith("pooled "))
    if int(pool[1]) != total[0] or abs(float(pool[8]) - pooled) > 6e-5:
        bad += 1
        print("pooled differs")
    follow = next(line for line in text if line.startswith("following, caller began"))
    if f"B dived {cue[0]} of {cue[1]} rows, otherwise {cue[2]} of {cue[3]}," not in follow:
        bad += 1
        print("following counts differ")
    if any(line.startswith("== REVIEW") for line in text):
        review = text[next(i for i, line in enumerate(text) if line.startswith("== REVIEW")):]
        for (date, _), (cases_, cycles_) in zip(GROUPS, shared):
            row = next(line.split() for line in review if line.startswith(date + " ") and len(line.split()) == 4)
            if [int(v) for v in row[1:3]] != [cases_, cycles_]:
                bad += 1
                print("distinct cycles differ", date)
        line = next(l for l in review if l.startswith("each recipient cycle weighted once"))
        if abs(float(line.split("skill ")[1].split()[0]) - once_skill) > 6e-5:
            bad += 1
            print("cycle-weighted skill differs")
        line = next(l for l in review if l.startswith("bands only, pooled over pairs, caller began"))
        if abs(float(line.split("risk difference ")[1].split()[0]) - band_rd) > 6e-5:
            bad += 1
            print("band-only following differs")
        print("review section recounted: distinct cycles, cycle-weighted skill, band-only following")
    print("OK: independent recount agrees on every count, error sum and skill" if not bad
          else f"{bad} disagreements")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
