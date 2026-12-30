"""Runs made after the first run of state.py, on 28 December 2026. None is in the plan. T-4582

    python3 -I experiments/onset-shared-state/extra.py            all six parts, seven minutes on fourteen cores
    python3 -I experiments/onset-shared-state/extra.py day        one of them: day, quarter, agree, seeds, paired, clicks
    python3 -I experiments/onset-shared-state/extra.py --jobs 4   processes to use (default: all cores)

day       Is the world `day` many worlds or one? The parts of one day by their size, the scores that the pairing by day
          gives on average, and the same for 2,000 dealings of the same recordings into parts of the same sizes.
          Asked by the second count.
quarter   The window `quarter` fitted to the excess of the quarter before, where the plan fitted every window to the
          excess of the minute before. Asked by the second count.

agree     The two programs side by side: every cell that both ran, from output.txt and recount.txt as they are kept.
          The seeds differ, so the studies found are compared as two shares of 2,000.
seeds     Eight cells of this program with the seeds of the second one, 500,000 to 501,999, to tell a difference of
          seeds from a difference of programs. The five of part 1 were asked by a review.
paired    The cells of one set share their seeds, so a cell and its reference are the same 2,000 studies. For the fitted
          cells: the studies found in one and not in the other, and (gained - lost) / sqrt(gained + lost). Asked by a review.
clicks    The 20 s before a beginning in the unit that C reads: clicks, against every start time of the recording.
          On the tables as they are, and in six worlds of 200 studies. Asked by a review.

Standard library only. Reads the tables of T-2038 in experiments/slow-listeners, unchanged."""
import argparse
import collections
import math
import os
import random
import re
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import state
from state import ob


# ------------------------------------------------------------------ day
def on_average(recs, parts):
    """The scores of A, E and E2 when every recording gets the bouts of each other recording of its part with the same chance"""
    a = an = e = en = e2 = e2n = 0.0
    for part in parts:
        for x in part:
            t = recs[x].table
            if t is None or len(part) < 2:
                continue
            w = 1 / (len(part) - 1)
            for y in part:
                if y != x:
                    m = ob.marks(recs[y], recs[x].seconds)
                    a += w * sum(t.change[i] for i in m.at)
                    an += w * t.cases * len(m.at)
                    e += w * sum(t.ways[i] for i in m.late)
                    en += w * t.cases * len(m.late)
                    e2 += w * sum(t.ways2[i] for i in m.late)
                    e2n += w * sum(t.enough[i] for i in m.late)
    return a / an / ob.MINUTE, e / en / ob.MINUTE, e2 / e2n / ob.MINUTE, an, en


def day():
    for records in ob.RECORDS:
        recs = ob.records_of(records)
        parts = ob.groups(recs, "day")
        sizes = collections.Counter(map(len, parts))
        print(f"\n{records} set: {len(recs)} recordings with a bout in {len(parts)} parts of one day. By size: "
              + ", ".join(f"{sizes[k]} of {k}" for k in sorted(sizes)))
        print(f"  recordings alone in their part, which lose their bouts: {sizes[1]}. In a part of two, which has one arrangement: {2 * sizes[2]}")
        whole = on_average(recs, ob.groups(recs))
        real = on_average(recs, parts)
        print(f"  on average over whole groups, the reference: A {whole[0]:+.4f}, E {whole[1]:+.4f}, E2 {whole[2]:+.4f}, cases of A {whole[3]:.0f}, of E {whole[4]:.0f}")
        print(f"  on average over the parts of one day:         A {real[0]:+.4f}, E {real[1]:+.4f}, E2 {real[2]:+.4f}, cases of A {real[3]:.0f}, of E {real[4]:.0f}")
        # the recordings that have a partner of their day, dealt anew into parts of the same sizes inside each group
        group = {n: k for k, g in enumerate(ob.groups(recs)) for n in g}
        members, shape = collections.defaultdict(list), collections.defaultdict(list)
        for part in parts:
            if len(part) >= 2:
                members[group[part[0]]] += part
                shape[group[part[0]]].append(len(part))
        rng, dealt = random.Random(1), []
        for _ in range(2000):
            new = []
            for g in sorted(members):
                names = members[g][:]
                rng.shuffle(names)
                at = 0
                for size in shape[g]:
                    new.append(names[at:at + size])
                    at += size
            dealt.append(on_average(recs, new))
        for k, name in enumerate(("A", "E", "E2")):
            v = sorted(d[k] for d in dealt)
            print(f"  {name:2s} by day {real[k]:+.4f}. 2,000 dealings of the same recordings into parts of the same sizes: mean {statistics.mean(v):+.4f}, "
                  f"standard deviation {statistics.pstdev(v):.4f}, middle 95% {v[49]:+.4f} to {v[1949]:+.4f}. "
                  f"At or below the pairing by day: {sum(x <= real[k] for x in v)}, at or above: {sum(x >= real[k] for x in v)}")


# ------------------------------------------------------------------ quarter
def fitted_quarter(study, target):
    """The strength at which the window `quarter` gives this excess of the quarter before on the tables as they are"""
    per = []
    for u in study.units:
        if u.marks.at:
            t, steps = u.table, u.table.onsets()
            per.append((len(u.marks.at), [t.state("quarter", i) for i in steps], [t.busy(i, 3) for i in steps], state.usual_of(u, 3), t.cases))
    cases = sum(m * n for m, _, _, _, n in per)

    def excess(beta):
        total = 0.0
        for m, z, x, c, _ in per:
            w = [math.exp(beta * v) for v in z]
            total += m * (sum(a * b for a, b in zip(w, x)) / sum(w) - c)
        return total / (3 * cases)

    low, high = -8.0, 8.0
    if not excess(low) <= target <= excess(high):
        return None
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if excess(mid) < target else (low, mid)
    return (low + high) / 2


def quarter(jobs):
    study = state.own("test")
    measured = state.ranged(state.excess_rows(study, 3))
    fits = [fitted_quarter(study, v) for v in measured[:3]]
    print(f"\ntest set: excess of the quarter before {100 * measured[0]:+.2f} points ({100 * measured[1]:+.2f} to {100 * measured[2]:+.2f}). "
          "Strength of `quarter` fitted to it, to the low end and to the high end: " + ", ".join(f"{b:+.3f}" for b in fits))
    with Pool(jobs) as pool:
        run = lambda beta: pool.map(state.one, [("test", ("quarter", beta), s) for s in range(2000)], chunksize=10)
        even = run(0.0)
        state.block("Every beginning at a second drawn evenly: test set", even, None)
        for what, beta in zip(("at the measured excess of the quarter", "at the low end of its range", "at the high end of its range"), fits):
            state.block(f"State of the quarter, fitted {what}, strength {beta:+.3f}: test set", run(beta), even)


# ------------------------------------------------------------------ agree
THEIRS = {"A": "A", "B": "B+", "C": "C", "D": "D+", "E": "E", "E2": "E2", "F score of A": "FA+", "F score of E": "FE+",
          "F score of E2": "FE2+", "G": "G+", 'rule "a reaction"': "rule B", 'rule "a drop is seen"': "rule C"}


def second():
    """The studies found in every cell of recount.txt, by (set, cell, comparison)"""
    theirs, cell = {}, None
    for line in (Path(__file__).resolve().parent / "recount.txt").read_text().splitlines():
        m = re.match(r"== cells: (\w+) set \(.*?\), (?:part \d )?([\w+\- ]+?); 2000 studies", line)
        if m:
            cell = (m.group(1), m.group(2))
        elif line.startswith("== "):
            cell = None
        elif cell:
            m = re.match(r"   (.+?)\s+(\d+)/2000", line)
            if m and m.group(1) in THEIRS:
                theirs[cell + (THEIRS[m.group(1)],)] = int(m.group(2))
    return theirs


def agree():
    here = Path(__file__).resolve().parent
    mine, cell = {}, None
    for line in (here / "output.txt").read_text().splitlines():
        m = (re.match(r"Reference, moved bouts: (\w+) set", line) or re.match(r"Part 1, bouts moved inside one part by (\w+): (\w+) set", line)
             or re.match(r"Part 2, (every) beginning at a second drawn evenly: (\w+) set", line)
             or re.match(r"Part 2, state of the (\w+), strength ([+-]\d+): (\w+) set", line))
        if m:
            g = m.groups()
            cell = (g[-1], "reference" if len(g) == 1 else "beta 0" if g[0] == "every" else g[0] if len(g) == 2 else f"{g[0]} {g[1]}")
        elif line.startswith(("Part", "Summary")):
            cell = None
        elif cell and "|" in line:
            for key, name in state.NAMES.items():
                if key in state.JUDGED and line.startswith(name):
                    mine[cell + (key,)] = int(line.split("|")[1].split()[0])
    theirs = second()
    both = sorted(set(mine) & set(theirs))
    apart = []
    for key in both:
        p1, p2 = mine[key] / 2000, theirs[key] / 2000
        se = math.sqrt(p1 * (1 - p1) / 2000 + p2 * (1 - p2) / 2000)
        apart.append((abs(p1 - p2) / se if se else 0.0, key))
    cells = sorted({k[:2] for k in both})
    print(f"\n{len(cells)} cells in both outputs, {len(both)} pairs of shares. Standard errors apart: "
          f"above 2 in {sum(z > 2 for z, _ in apart)}, above 2.5 in {sum(z > 2.5 for z, _ in apart)}, above 3 in {sum(z > 3 for z, _ in apart)}. "
          f"Of {len(both)} pairs of fair draws about {0.0455 * len(both):.0f}, {0.0124 * len(both):.0f} and {0.0027 * len(both):.1f} are expected.")
    for z, key in sorted(apart, reverse=True)[:15]:
        print(f"  {z:4.2f}  {key[0]:11s} {key[1]:11s} {state.SHORT[key[2]]:5s} here {mine[key]:5d}  second program {theirs[key]:5d}")


# ------------------------------------------------------------------ seeds
def seeds(jobs):
    theirs = second()
    print("\nThis program with the seeds of the second one. Studies at p <= .05 of 2,000, and the same from recount.txt")
    with Pool(jobs) as pool:
        for records, name, world in (("test", "reference", None), ("test", "beta 0", ("minute", 0.0)), ("test", "minute +1", ("minute", 1.0)),
                                     ("test", "company", "company"), ("test", "hour", "hour"), ("test", "day", "day"),
                                     ("development", "company", "company"), ("development", "day", "day")):
            res = pool.map(state.one, [(records, world, s) for s in range(500000, 502000)], chunksize=10)
            here = {k: state.found(res, k) for k in state.JUDGED}
            there = {k: theirs[records, name, k] for k in state.JUDGED}
            other = [state.SHORT[k] for k in state.JUDGED if here[k] != there[k]]
            print(f"  {records:11s} {name:10s} " + " ".join(f"{state.SHORT[k]} {here[k]}" for k in state.JUDGED)
                  + "".join(f", mean {k} {sum(r['score ' + k] for r in res) / len(res):+.4f}" for k in ("A", "E", "E2")))
            print(f"  {'':11s} {'there':10s} " + " ".join(f"{state.SHORT[k]} {there[k]}" for k in state.JUDGED)
                  + "   not the same: " + (", ".join(other) or "none"), flush=True)


# ------------------------------------------------------------------ paired
def hit(r, key):
    return bool(r[key]) if key.startswith("rule") else r[key] <= 0.05


def paired(jobs):
    print("\nA fitted cell against the beginnings placed evenly, study by study. gained: found in the cell and not in the reference")
    with Pool(jobs) as pool:
        run = lambda records, world: pool.map(state.one, [(records, world, s) for s in range(2000)], chunksize=10)
        for records in ob.RECORDS:
            study = state.own(records)
            minute = [state.fitted(study, "minute", v) for v in state.ranged(state.excess_rows(study, ob.MINUTE))[:3]]
            worlds = [("minute", b) for b in minute]
            if records == "test":
                worlds += [("quarter", fitted_quarter(study, v)) for v in state.ranged(state.excess_rows(study, 3))[:3]]
            even = run(records, ("minute", 0.0))
            for (window, beta), what in zip(worlds, ("at the measured excess", "at the low end", "at the high end") * 2):
                res = run(records, (window, beta))
                print(f"  {records} set, {window} fitted to its own excess {what}, strength {beta:+.3f}")
                for key in state.JUDGED:
                    gained = sum(hit(r, key) and not hit(e, key) for r, e in zip(res, even))
                    lost = sum(hit(e, key) and not hit(r, key) for r, e in zip(res, even))
                    z = (gained - lost) / math.sqrt(gained + lost) if gained + lost else 0.0
                    print(f"    {state.SHORT[key]:5s} {state.found(even, key):5d} -> {state.found(res, key):5d}   gained {gained:4d}  lost {lost:4d}   {z:+5.1f}"
                          + ("   more than 3" if abs(z) > 3 else ""), flush=True)


# ------------------------------------------------------------------ clicks
def click_rows(study):
    """(week, clicks of the listeners in the four steps before a beginning, the same averaged over every start time)"""
    return [(u.week, u.table.four[f - 4], u.table.before) for u in study.units for f in u.marks.floor]


def clicks():
    print("\nClicks in the 20 s before a beginning over the same at every start time of the recording, minus one: the `before` of C")
    for records in ob.RECORDS:
        b, c = ob.by_weeks(None, click_rows(state.own(records)))
        got = sorted(ob.dot(count, b) / ob.dot(count, c) - 1 for count in ob.draws(len(b)))
        print(f"  {records} set, the tables as they are: {100 * (sum(b) / sum(c) - 1):+.1f}% ({100 * got[25]:+.1f} to {100 * got[974]:+.1f}), {len(b)} weeks")
    study = state.own("test")
    own_fit = [fitted_quarter(study, v) for v in state.ranged(state.excess_rows(study, 3))[1:3]]
    plan_fit = state.fitted(study, "quarter", state.ranged(state.excess_rows(study, ob.MINUTE))[2])
    recs = ob.records_of("test")
    for world in (("minute", 0.0), ("quarter", own_fit[0]), ("quarter", own_fit[1]), ("quarter", plan_fit), ("quarter", 1.0), ("quarter", 2.0)):
        total = 0.0
        for seed in range(200):
            rows = click_rows(ob.make_study(recs, random.Random(seed), "redrawn", state=world))
            total += sum(r[1] for r in rows) / sum(r[2] for r in rows) - 1
        print(f"  test set, 200 studies, {'placed evenly' if world[1] == 0 else f'{world[0]} {world[1]:+.3f}'}: {100 * total / 200:+.1f}%", flush=True)


RUNS = {"day": lambda jobs: day(), "quarter": quarter, "agree": lambda jobs: agree(), "seeds": seeds, "paired": paired,
        "clicks": lambda jobs: clicks()}


def main(argv):
    a = argparse.ArgumentParser(description="The six runs made after the first run of state.py.", allow_abbrev=False)
    a.add_argument("parts", nargs="*", metavar="part", help="which to run, of " + ", ".join(RUNS) + " (default: all, in this order)")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    asked = a.parse_args(argv)
    unknown = [p for p in asked.parts if p not in RUNS]
    if unknown:
        a.error("no such part: " + ", ".join(unknown))
    if asked.jobs < 1:
        a.error("--jobs must be 1 or more")
    for part, run in RUNS.items():
        if part in (asked.parts or RUNS):
            run(asked.jobs)


if __name__ == "__main__":
    main(sys.argv[1:])
