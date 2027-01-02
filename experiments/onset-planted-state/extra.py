"""Four runs made after the first run of planted.py, on 29 December 2026. None is in the plan. T-5027

    python3 -I experiments/onset-planted-state/extra.py            all four parts, four minutes on ten cores
    python3 -I experiments/onset-planted-state/extra.py alike      one of them: bands, alike, split, agree
    python3 -I experiments/onset-planted-state/extra.py --jobs 4   processes to use (default: all cores)

bands     Where the score of A lies against its two bands of moments, on average: the band of random moments (B) and the
          band of equally busy moments (G). For six worlds, with nothing there and with the silence at 5%, 2,000 studies each.
          Asked by the first run: G found a silence less often after a busy quarter and more often after a quiet one, the
          other way round than A, and more often in R than in U. The offset says whether a band is off centre with nobody
          responding, and the spread of a band says how far a score has to go.

alike     What G draws from. For every beginning of 200 studies of R and of U with nothing there: how many whole seconds
          of the recording the listeners left equally busy, and how many of them lie in the step of the onset itself or
          within a minute of it, where the minute after overlaps the one that the score reads. Asked by `bands`: the
          silence moved the score half as far against the band of G as against random moments.

split     Why the band of G goes down with a silence. For 2,000 studies of U with the silence at 5%, the middle of the band
          of every beginning is counted exactly, as the mean over the seconds it can draw: before the silence is put in,
          after it, and after it with the seconds to draw from held as they were before. The last is then split by where the
          drawn step lies from the onset step. Asked by a review of the page, which counted 300 studies and found the
          reading that the page gave (moments after the silence drop out of the band) to be the smaller part.

agree     The two programs side by side, from output.txt and recount.txt as they are kept. With the seeds of the plan:
          every count of studies found, in both readings, and every pair of gained and lost, number against number.
          With the seeds of the second program: the shares as two draws, and how many lie more than two and three
          standard errors apart.

The studies are those of planted.py for the same seed. The bands are drawn anew here, with random.Random(seed + 1,000,000),
so no p of the first run is counted again. Standard library only. Reads the tables of T-2038, unchanged."""
import argparse
import math
import os
import random
import re
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import planted
from planted import ob

SETS = 200


def one(job):
    where, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=where)
    if share:
        ob.plant(study, "silence", rng, share)
    change = ob.scores(study)[0]
    seen, cases = sum(r[1] for r in change), sum(r[2] for r in change)
    again = random.Random(seed + 1000000)
    even = [ob.moments(study, again)[0] for _ in range(SETS)]
    alike = [ob.equally_busy(study, again) for _ in range(SETS)]
    unit = 100 / (ob.MINUTE * cases)                              # points of the share of active steps
    return (seen * unit, (seen - statistics.mean(even)) * unit, statistics.pstdev(even) * unit,
            (seen - statistics.mean(alike)) * unit, statistics.pstdev(alike) * unit)


def alike():
    print("\nalike. The whole seconds that G can draw for a beginning: those at which the listeners of the recording had as many active\n"
          "steps in the minute before. 200 studies with nothing there, every beginning with a listener counted once.\n")
    for w, where in (("R", None), ("U", ("minute", 0.0))):
        rows = []
        for seed in range(200):
            study = ob.make_study(ob.records_of("test"), random.Random(seed), "redrawn", state=where)
            for u in study.units:
                table = u.table.equally_busy()
                for i in u.marks.at:
                    steps = table[u.table.busy(i)]
                    rows.append((min(u.table.cases, 3), len(steps), sum(k == i for k in steps) / len(steps),
                                 sum(abs(k - i) <= ob.MINUTE for k in steps) / len(steps), len(u.table.onsets())))
        for name, pick in (("all", rows), ("one listener", [r for r in rows if r[0] == 1]), ("two", [r for r in rows if r[0] == 2]),
                           ("three or more", [r for r in rows if r[0] == 3])):
            n = len(pick)
            print(f"  {w:2s} {name:14s} {n:6d} beginnings. Seconds to draw from: median {statistics.median(r[1] for r in pick):.0f} of {statistics.median(r[4] for r in pick):.0f}. "
                  f"Chance that the draw is in the step of the onset {100 * sum(r[2] for r in pick) / n:.1f}%, within a minute of it {100 * sum(r[3] for r in pick) / n:.1f}%. "
                  f"Beginnings with nothing to draw but their own step: {100 * sum(r[2] == 1 for r in pick) / n:.1f}%")


def split_one(seed):
    """Sums over the beginnings of one study of U with the silence at 5%, in active steps: the move of the score, of the middle
    of the band, of the middle with the seconds held, that last by where the drawn step lies, and the cases"""
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=("minute", 0.0))
    old = [u.table for u in study.units]
    ob.plant(study, "silence", rng, 0.05)
    score = band = held = cases = 0.0
    where, drawn, hit, hit_own = [0.0] * 5, [0.0] * 5, 0, 0.0
    for u, before in zip(study.units, old):
        after = u.table
        was, now = before.equally_busy(), after.equally_busy()
        for i in u.marks.at:
            cases += after.cases
            score += after.change[i] - before.change[i]
            a, b = was[before.busy(i)], now[after.busy(i)]
            band += sum(after.change[k] for k in b) / len(b) - sum(before.change[k] for k in a) / len(a)
            held += sum(after.change[k] - before.change[k] for k in a) / len(a)
            for k in a:
                j = 0 if k == i else 1 if i - ob.MINUTE <= k < i else 2 if i < k <= i + 6 else 3 if i + 6 < k <= i + 2 * ob.MINUTE else 4
                where[j] += (after.change[k] - before.change[k]) / len(a)
                drawn[j] += 1 / len(a)
            if after is not before:
                hit += 1
                hit_own += sum(k == i for k in a) / len(a)
    return score, band, held, where, drawn, cases, len([i for u in study.units for i in u.marks.at]), hit, hit_own


def split(jobs):
    with Pool(jobs) as pool:
        res = pool.map(split_one, range(10000, 12000), chunksize=10)
    unit = 100 / (ob.MINUTE * sum(r[5] for r in res))
    total = lambda k: sum(r[k] for r in res)
    n = total(6)
    print("\nsplit. The silence at 5% in U, 2,000 studies, seeds 10000 to 11999. Points of the share of active steps, summed over all beginnings.\n"
          "The middle of the band of G is the mean over the seconds it can draw, counted exactly and not drawn.\n")
    print(f"  the score moves                                                   {total(0) * unit:+.2f}")
    print(f"  the middle of the band of G moves                                 {total(1) * unit:+.2f}")
    print(f"    with the seconds to draw from held as before the silence        {total(2) * unit:+.2f}")
    print(f"    the rest, from the change of the seconds to draw from           {(total(1) - total(2)) * unit:+.2f}")
    print("  the part with the seconds held, by where the drawn step lies, and the share of draws there")
    for j, name in enumerate(("the onset step itself", "1 to 12 steps before it", "1 to 6 steps after it", "7 to 24 steps after it", "further away")):
        print(f"    {name:26s} {sum(r[3][j] for r in res) * unit:+.2f}   {100 * sum(r[4][j] for r in res) / n:5.1f}%")
    print(f"  recordings of a study in which a listener was silenced: at their beginnings the draw is the onset step itself in "
          f"{100 * total(8) / total(7):.1f}% ({total(7)} beginnings)")


THEIRS = {"A": "A", "B": "B+", "C": "C", "D": "D+", "E": "E", "E2": "E2", "F score of A": "FA+", "F score of E": "FE+",
          "F score of E2": "FE2+", "G": "G+", 'rule "a reaction"': "rule B", 'rule "a drop is seen"': "rule C"}
LABELS = {"nothing there": None, "silence at 10%": "silence at 10%", "silence at 5%": "silence at 5%", "exchange at 30%": "exchange at 30%"}


def second(lines):
    """One run of recount.txt: {(world, response or None, comparison): (found at p <= .05, found at a true 5% or None)} and
    {(world, response, comparison, reading): (gained, lost)}"""
    cells, pairs, at = {}, {}, None
    for line in lines:
        m = re.match(r"== ([\w+-]+), ([\w %]+): \d+ studies", line)
        n = re.match(r"== ([\w+-]+) against U, ([\w %]+): study by study", line)
        if m and m.group(2) in LABELS:
            at = ("cell", m.group(1), LABELS[m.group(2)])
        elif n:
            at = ("pair", n.group(1), n.group(2))
        elif line.startswith("== "):
            at = None
        elif at:
            for name, key in THEIRS.items():
                if re.match(r"   " + re.escape(name) + r"  ", line):
                    counts = re.findall(r"(\d+)/\d+", line)
                    if at[0] == "cell" and counts:
                        cells[at[1], at[2], key] = (int(counts[0]), int(counts[1]) if len(counts) > 1 else None)
                    elif at[0] == "pair":
                        f = line[len(name) + 3:].split()
                        reading = "page" if f[0] == "p" else "true"
                        f = f[3:] if f[0] == "p" else f[2:]
                        if f[0] != "-":
                            pairs[at[1], at[2], key, reading] = (int(f[2]), int(f[3]))
    return cells, pairs


def first(lines):
    """The same from output.txt"""
    cells, pairs, at = {}, {}, None
    names = {planted.state.NAMES[k]: k for k in planted.JUDGED}
    for k, line in enumerate(lines):
        m = re.match(r"([\w %]+), world ([\w+-]+): \d+ studies", line)
        if line.startswith("Nothing there."):
            keys = lines[k + 1].split()
            short = {v: key for key, v in planted.SHORT.items()}
            for row in lines[k + 2:]:
                f = row.split()
                if not f or f[0] == "The":
                    break
                if f[0] != "kept":
                    for name, v in zip(keys, f[1:]):
                        cells[f[0], None, short[name]] = (int(v), None)
        elif m:
            at = (m.group(2), m.group(1))
        elif "|" not in line:
            at = None if not line.strip() else at
        elif at and line.split("|")[0].rstrip() in names:
            key, f = names[line.split("|")[0].rstrip()], [x.split() for x in line.split("|")]
            cells[at[0], at[1], key] = (int(f[1][0]), None if f[2][0] == "-" else int(f[2][0]))
            if len(f) > 4:
                pairs[at[0], at[1], key, "page"] = (int(f[4][0]), int(f[4][1]))
                if len(f) > 5 and f[5][0] != "-":
                    pairs[at[0], at[1], key, "true"] = (int(f[5][0]), int(f[5][1]))
    return cells, pairs


def agree():
    here = Path(__file__).resolve().parent
    theirs = (here / "recount.txt").read_text().splitlines()
    cut = [k for k, line in enumerate(theirs) if line.startswith("== check 1:")]
    mine, mine_pairs = first((here / "output.txt").read_text().splitlines())
    plan, plan_pairs = second(theirs[:cut[1]])
    own, _ = second(theirs[cut[1]:])
    print("\nagree. The first program (output.txt) and the second (recount.txt), as they are kept.\n")
    both = sorted(set(mine) & set(plan), key=str)
    page = [k for k in both if mine[k][0] != plan[k][0]]
    true = [k for k in both if k[1] and mine[k][1] != plan[k][1]]
    print(f"  With the seeds of the plan: {len(both)} counts of studies found at p <= .05 in both outputs, "
          f"{sum(k[1] is None for k in both)} of them with nothing there. Not the same: {len(page)}.")
    print(f"  Found at a true 5%, with a response: {sum(k[1] is not None for k in both)} lines in both, "
          f"{sum(k[1] is not None and mine[k][1] is not None for k in both)} of them with a cut-off here. Not the same: {len(true)}.")
    gl = sorted(set(mine_pairs) & set(plan_pairs), key=str)
    other = [k for k in gl if mine_pairs[k] != plan_pairs[k]]
    print(f"  Gained and lost against U, study by study: {len(gl)} pairs in both outputs. Not the same: {len(other)}.")
    for k in (page + true + other)[:20]:
        print(f"    {k}: here {mine.get(k[:3])} {mine_pairs.get(k)}, second program {plan.get(k[:3])} {plan_pairs.get(k)}")
    for name, pick in (("p <= .05", 0), ("a true 5%", 1)):
        apart = []
        for k in sorted(set(mine) & set(own), key=str):
            a, b = mine[k][pick], own[k][pick]
            if a is None or b is None or (pick and k[1] is None):
                continue
            n = 5000 if k[1] else 2000
            se = math.sqrt(a / n * (1 - a / n) / n + b / n * (1 - b / n) / n)
            apart.append((abs(a - b) / n / se if se else 0.0, k, a, b))
        print(f"  With its own seeds, found at {name}: {len(apart)} shares in both outputs. Standard errors apart: above 2 in "
              f"{sum(z > 2 for z, *_ in apart)}, above 3 in {sum(z > 3 for z, *_ in apart)}. "
              f"Of {len(apart)} separate fair draws about {0.0455 * len(apart):.0f} and {0.0027 * len(apart):.1f} are expected.")
        for z, k, a, b in sorted(apart, key=lambda r: -r[0])[:8]:
            print(f"    {z:4.2f}  {k[0]:4s} {k[1] or 'nothing there':16s} {planted.SHORT[k[2]]:5s} here {a:5d}  second program {b:5d}")


def main(argv):
    a = argparse.ArgumentParser(description="The four runs made after the first run of planted.py.", allow_abbrev=False)
    a.add_argument("parts", nargs="*", metavar="part", help="which to run, of bands, alike, split, agree (default: all, in this order)")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    asked = a.parse_args(argv)
    if asked.jobs < 1:
        a.error("--jobs must be 1 or more")
    if any(part not in ("bands", "alike", "split", "agree") for part in asked.parts):
        a.error("no such part: " + ", ".join(part for part in asked.parts if part not in ("bands", "alike", "split", "agree")))
    if not asked.parts or "bands" in asked.parts:
        bands(asked.jobs)
    if not asked.parts or "alike" in asked.parts:
        alike()
    if not asked.parts or "split" in asked.parts:
        split(asked.jobs)
    if not asked.parts or "agree" in asked.parts:
        agree()


def bands(jobs):
    places, _ = planted.worlds()
    print("bands. The score of A against the middle of its band, in points of the share of active steps. 2,000 studies a line.\n"
          "offset: score minus the mean of the 200 sets, averaged over the studies, with its standard error. spread: the standard\n"
          "deviation of the 200 sets, averaged. between: the standard deviation of the offset from study to study.\n")
    print(f"{'':6s}{'':17s}| {'score of A':>10s} | {'random moments (B): offset':>30s} {'spread':>7s} {'between':>8s} | {'equally busy (G): offset':>30s} {'spread':>7s} {'between':>8s}")
    with Pool(jobs) as pool:
        for w, _, st, _ in places:
            if w in ("M-1", "M+1"):
                continue
            for label, share, seeds in (("nothing there", None, range(2000)), ("silence at 5%", 0.05, range(10000, 12000))):
                res = pool.map(one, [(st, share, s) for s in seeds], chunksize=10)
                n = len(res)
                col = lambda k: [r[k] for r in res]
                se = lambda k: statistics.pstdev(col(k)) / n ** 0.5
                print(f"{w:6s}{label:17s}| {statistics.mean(col(0)):+10.2f} | {statistics.mean(col(1)):+22.2f} ({se(1):.2f}) {statistics.mean(col(2)):7.2f} {statistics.pstdev(col(1)):8.2f}"
                      f" | {statistics.mean(col(3)):+22.2f} ({se(3):.2f}) {statistics.mean(col(4)):7.2f} {statistics.pstdev(col(3)):8.2f}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
