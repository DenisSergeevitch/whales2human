"""Do the onset comparisons hold when the caller shares a state with the listeners and nobody responds? T-4582

    python3 -I experiments/onset-shared-state/state.py              every cell, 2,000 studies each
    python3 -I experiments/onset-shared-state/state.py --quick      200 studies a cell
    python3 -I experiments/onset-shared-state/state.py --measure    only what the tables show, and the fitted strengths
    python3 -I experiments/onset-shared-state/state.py --jobs 4     processes to use (default: all cores)

Standard library only. The worlds and the comparisons are in tools/onset_bench.py, the rules in plan.md beside this file.
Reads the tables of T-2038 in experiments/slow-listeners, unchanged. Nothing is written but the output."""
import argparse
import math
import os
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import onset_bench as ob

STRENGTHS = (-2.0, -1.0, -0.5, -0.25, 0.25, 0.5, 1.0, 2.0)
JUDGED = ("A", "B+", "C", "D+", "E", "E2", "FA+", "FE+", "FE2+", "G+", "rule B", "rule C")
PRINTED = JUDGED + ("B", "D", "FA", "FE", "FE2", "G")              # the bands as the plan of T-4217 counted them, beside
NAMES = {
    "A": "A   after minus before, against zero", "B+": "B   against random moments", "C": "C   clicks after over before, other start times",
    "D+": "D   gate on the steps before, random moments", "E": "E   the same listener a minute earlier",
    "E2": "E2  the same, 30 clicks before the onset", "FA+": "F   score of A against moved bouts", "FE+": "F   score of E against moved bouts",
    "FE2+": "F   score of E2 against moved bouts", "G+": "G   score of A against equally busy moments",
    "rule B": "    rule of T-2038, 'a reaction' (A and B)", "rule C": "    rule of T-3274, 'a drop is seen', 2.5% meant",
    "B": "B   as the plan of T-4217 counted a band", "D": "D   as that plan counted", "FA": "F   score of A, as that plan counted",
    "FE": "F   score of E, as that plan counted", "FE2": "F   score of E2, as that plan counted", "G": "G   as that plan counted",
}
SHORT = {"A": "A", "B+": "B", "C": "C", "D+": "D", "E": "E", "E2": "E2", "FA+": "F:A", "FE+": "F:E", "FE2+": "F:E2", "G+": "G",
         "rule B": "2038", "rule C": "3274"}
PUBLISHED = {     # studies at p <= .05 in the output of T-4217, weeks redrawn, seeds 0 to 1,999
    "test": {"A": 140, "B": 123, "C": 124, "D": 124, "E": 125, "E2": 877, "FA": 117, "FE": 111, "rule B": 73, "rule C": 73},
    "development": {"A": 167, "B": 127, "C": 158, "D": 123, "E": 170, "E2": 387, "FA": 120, "FE": 113, "rule B": 78, "rule C": 75},
}
WIDTHS = (ob.MINUTE, 3)          # the minute before and the quarter before, in steps


# ------------------------------------------------------------------ what a study shows of the state
def usual(table, width):
    """Active steps in the width steps before the onset, summed over listeners and averaged over every whole second"""
    steps = table.onsets()
    return sum(table.busy(i, width) for i in steps) / len(steps)


USUAL = {}


def usual_of(unit, width):
    key = (unit.rec.name, width)
    if key not in USUAL:
        USUAL[key] = usual(unit.rec.table, width)
    return USUAL[key]


def excess_rows(study, width):
    """(week, the listeners' active steps before a beginning minus the same at any second, steps x cases) for every beginning"""
    return [(u.week, u.table.busy(i, width) - usual_of(u, width), width * u.table.cases) for u in study.units for i in u.marks.at]


def ranged(rows):
    """A ratio of sums over beginnings, with the 26th and the 975th of 1,000 draws of whole weeks"""
    num, den = ob.by_weeks(None, rows)
    got = sorted(ob.dot(count, num) / ob.dot(count, den) for count in ob.draws(len(num)) if ob.dot(count, den))
    return sum(num) / sum(den), got[25], got[974], len(num)


def own(records):
    return ob.make_study(ob.records_of(records), random.Random(0), "fixed", own=True)


def fitted(study, window, target):
    """The strength at which the window gives this excess of the minute before on the tables as they are; None outside -8 to 8"""
    per = []
    for u in study.units:
        if u.marks.at:
            t, steps = u.table, u.table.onsets()
            per.append((len(u.marks.at), [t.state(window, i) for i in steps], [t.busy(i) for i in steps], usual_of(u, ob.MINUTE), t.cases))
    cases = sum(m * n for m, _, _, _, n in per)

    def excess(beta):
        total = 0.0
        for m, z, x, c, _ in per:
            w = [math.exp(beta * v) for v in z]
            total += m * (sum(a * b for a, b in zip(w, x)) / sum(w) - c)
        return total / (ob.MINUTE * cases)

    low, high = -8.0, 8.0
    if not excess(low) <= target <= excess(high):
        return None
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if excess(mid) < target else (low, mid)
    return (low + high) / 2


def measure(records):
    """Printed lines, and for every window the strengths fitted to the excess of the minute before and to both ends of its range"""
    study = own(records)
    lines, fits = [], {}
    minute = ranged(excess_rows(study, ob.MINUTE))
    quarter = ranged(excess_rows(study, 3))
    lines.append(f"  {records} set, {minute[3]} weeks with a case")
    lines.append(f"    excess of the minute before   {100 * minute[0]:+.2f} points ({100 * minute[1]:+.2f} to {100 * minute[2]:+.2f})")
    lines.append(f"    excess of the quarter before  {100 * quarter[0]:+.2f} points ({100 * quarter[1]:+.2f} to {100 * quarter[2]:+.2f})")
    single = []
    for back in range(ob.MINUTE, 0, -1):          # the step that lies `back` steps before the onset step
        rows = []
        for u in study.units:
            t, steps = u.table, u.table.onsets()
            mean = sum(t.pool[i - back + 1] - t.pool[i - back] for i in steps) / len(steps)
            rows += [(u.week, t.pool[i - back + 1] - t.pool[i - back] - mean, t.cases) for i in u.marks.at]
        single.append(100 * ranged(rows)[0])
    lines.append("    single steps, 12 before to 1 before: " + " ".join(f"{v:+.1f}" for v in single))
    for window in ob.WINDOWS:
        fits[window] = [fitted(study, window, v) for v in minute[:3]]
        lines.append(f"    fitted strength, {window:7s}: " + ", ".join("outside -8 to 8" if b is None else f"{b:+.3f}" for b in fits[window])
                     + "   (at the excess, at the low end of its range, at the high end)")
    return lines, fits


# ------------------------------------------------------------------ the cells
def one(job):
    records, state, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of(records), rng, "redrawn", state=state)
    out = ob.compare(study, rng, matched=True)
    for width in WIDTHS:
        rows = excess_rows(study, width)
        out[f"excess {width}"] = sum(r[1] for r in rows) / sum(r[2] for r in rows) if rows else 0.0
    return {k: out[k] for k in PRINTED + ("score A", "score C", "score D", "score E", "score E2", "cases A", "cases E", f"excess {WIDTHS[0]}", f"excess {WIDTHS[1]}")}


def found(res, key):
    return sum(r[key] for r in res) if key.startswith("rule") else sum(r[key] <= 0.05 for r in res)


def moved(k1, k2, n):
    """More than three standard errors between two shares of n studies"""
    p1, p2 = k1 / n, k2 / n
    return abs(p1 - p2) > 3 * math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)


def generous(k, n, key):
    return ob.limits(k, n)[0] > (0.025 if key == "rule C" else 0.05)


def block(title, res, base):
    n = len(res)
    mean = lambda key: sum(r[key] for r in res) / n
    print(f"\n{title}, {n} studies. Cases of A {mean('cases A'):.0f}, of E {mean('cases E'):.0f}. "
          f"Excess of the minute before {100 * mean('excess 12'):+.2f} points, of the quarter before {100 * mean('excess 3'):+.2f}")
    print(f"{'p <= .05: studies, per cent (95% limits)':52s}|{'':24s}| mean score | against its reference")
    for key in PRINTED:
        k = found(res, key)
        score = f" {mean('score ' + key.rstrip('+')):+.4f}   " if "score " + key.rstrip("+") in res[0] and key in ("A", "C", "D+", "E", "E2") else " " * 11
        note = ""
        if key in JUDGED:
            note = ("too generous. " if generous(k, n, key) else "") + ("" if base is None else "MOVED" if moved(k, found(base, key), n) else "not moved")
        print(f"{NAMES[key]:52s}|{k:5d} {ob.cell(k, n):>17s} |{score}| {note}".rstrip(), flush=True)


def options(argv):
    a = argparse.ArgumentParser(description="Onset comparisons where caller and listeners share a state.", allow_abbrev=False)
    a.add_argument("--quick", action="store_true", help="200 studies a cell")
    a.add_argument("--studies", type=int, help="another number of studies a cell, to see that the program ends")
    a.add_argument("--measure", action="store_true", help="only what the tables show, and the fitted strengths")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    got = a.parse_args(argv)
    if got.jobs < 1:
        a.error("--jobs must be 1 or more")
    return got


def main(argv):
    asked = options(argv)
    ok, lines = ob.published()
    print("The tables as they are\n" + "\n".join(lines))
    if not ok:
        sys.exit("The counts of the pages do not come out. No table.")
    print("\nHow much of a state of the minute the tables show: the listeners before a beginning against any second of the recording")
    fits = {}
    for records in ob.RECORDS:
        lines, fits[records] = measure(records)
        print("\n".join(lines))
    if asked.measure:
        return
    studies = asked.studies or (200 if asked.quick else 2000)
    full = studies == 2000
    cells = {}

    def run(pool, records, state):
        cells[records, state] = pool.map(one, [(records, state, s) for s in range(studies)], chunksize=10)
        return cells[records, state]

    with Pool(asked.jobs) as pool:
        # the reference, and the check that it is the world of T-4217
        for records in ob.RECORDS:
            res = run(pool, records, None)
            block(f"Reference, moved bouts: {records} set", res, None)
            got = {k: found(res, k) for k in PUBLISHED[records]}
            same = got == PUBLISHED[records]
            print(f"Studies at p <= .05 in the output of T-4217: {PUBLISHED[records]}\nhere: {got}  "
                  + ("the same" if same else "NOT THE SAME" if full else "not compared, fewer studies"))
            if full and not same:
                sys.exit("The reference is not the world of T-4217. No table.")
        # part 1
        for records in ob.RECORDS:
            for part in ob.PARTS:
                block(f"Part 1, bouts moved inside one part by {part}: {records} set", run(pool, records, part), cells[records, None])
        # part 2
        for records in ob.RECORDS:
            windows = tuple(ob.WINDOWS) if records == "test" else ("minute",)
            even = run(pool, records, ("minute", 0.0))
            block(f"Part 2, every beginning at a second drawn evenly: {records} set", even, None)
            for window in windows:
                for beta in STRENGTHS:
                    block(f"Part 2, state of the {window}, strength {beta:+g}: {records} set", run(pool, records, (window, beta)), even)
                for what, beta in zip(("at the measured excess", "at the low end of its range", "at the high end of its range"), fits[records][window]):
                    if beta is None:
                        print(f"\nPart 2, state of the {window}, fitted {what}: {records} set. Outside -8 to 8, left out.")
                    else:
                        block(f"Part 2, state of the {window}, fitted {what}, strength {beta:+.3f}: {records} set",
                              run(pool, records, (window, beta)), even)

    # ------------------------------------------------------------------ the summary
    n = studies
    print(f"\n\nSummary. Per cent of {n} studies at p <= .05. * moved against its reference (the first line of its group), ! too generous")
    for records in ob.RECORDS:
        print(f"\n{records} set\n{'':38s}" + "".join(f"{SHORT[k]:>8s}" for k in JUDGED) + "   excess of the minute before")
        base = None
        for (rec, state), res in cells.items():
            if rec != records:
                continue
            first = state is None or state == ("minute", 0.0)
            base = res if first else base
            marks = ["" if first else "*" if moved(found(res, k), found(base, k), n) else "" for k in JUDGED]
            marks = [m + ("!" if generous(found(res, k), n, k) else "") for m, k in zip(marks, JUDGED)]
            name = "reference" if state is None else state if isinstance(state, str) else "placed evenly" if state[1] == 0 else f"{state[0]} {state[1]:+.3f}"
            print(f"{name:38s}" + "".join(f"{100 * found(res, k) / n:6.1f}{m:2s}" for k, m in zip(JUDGED, marks))
                  + f"   {100 * sum(r['excess 12'] for r in res) / n:+.2f}")

    # ------------------------------------------------------------------ what the plan expected
    def is_moved(records, state, key):
        ref = cells[records, None] if isinstance(state, str) else cells[records, ("minute", 0.0)]
        return moved(found(cells[records, state], key), found(ref, key), n)

    def rise(records, state, key):
        return found(cells[records, state], key) - found(cells[records, ("minute", 0.0)], key)

    print("\n\nWhat the plan expected")
    part1 = [(r, p, k) for r in ob.RECORDS for p in ob.PARTS for k in JUDGED if is_moved(r, p, k)]
    print(f"1. Part 1, no comparison moved in any world: {'came out' if not part1 else 'DID NOT COME OUT'}. Moved: "
          + (", ".join(f"{SHORT[k]} in {p} ({r})" for r, p, k in part1) or "none"))

    def expected(number, window, to_move, to_stay, more):
        lines, good = [], True
        for beta in (1.0, -1.0):
            state = (window, beta)
            for k in to_move:
                yes = is_moved("test", state, k) and (rise("test", state, k) > 0 or not more)
                good = good and yes
                lines.append(f"{SHORT[k]} at {beta:+g} {'moved' if yes else 'NOT moved'}")
            for k in to_stay:
                yes = not is_moved("test", state, k)
                good = good and yes
                lines.append(f"{SHORT[k]} at {beta:+g} {'not moved' if yes else 'MOVED'}")
            if number == 2:
                yes = rise("test", state, "D+") < rise("test", state, "A")
                good = good and yes
                lines.append(f"rise of D at {beta:+g} {rise('test', state, 'D+'):+d} studies and of A {rise('test', state, 'A'):+d}, {'smaller' if yes else 'NOT smaller'}")
        if number == 2:
            bad = [(r, st) for (r, st), res in cells.items() if isinstance(st, tuple) and st[0] == "minute" and generous(found(res, "G+"), n, "G+")]
            good = good and not bad
            lines.append("G too generous in a cell of the minute: " + (", ".join(f"{st[1]:+.3f} ({r})" for r, st in bad) or "none"))
        print(f"{number}. State of the {window}, strength +1 and -1, test set: {'came out' if good else 'DID NOT COME OUT'}. " + "; ".join(lines))

    expected(2, "minute", ("A", "B+", "C", "FA+"), ("E", "G+"), True)
    expected(3, "around", ("D+", "E", "G+"), ("A", "B+", "C", "FA+"), False)
    lines = [f"D at {beta:+g} {'moved' if is_moved('test', ('quarter', beta), 'D+') else 'NOT moved'}" for beta in (1.0, -1.0)]
    print(f"4. State of the quarter, D moved at +1 and -1: {'came out' if all('NOT' not in x for x in lines) else 'DID NOT COME OUT'}. " + "; ".join(lines))
    for records in ob.RECORDS:
        for window in (tuple(ob.WINDOWS) if records == "test" else ("minute",)):
            beta = fits[records][window][0]
            if beta is not None:
                hit = [SHORT[k] for k in JUDGED if is_moved(records, (window, beta), k)]
                print(f"5. At the fitted strength, {window}, {records} set ({beta:+.3f}): moved " + (", ".join(hit) or "none"))


if __name__ == "__main__":
    main(sys.argv[1:])
