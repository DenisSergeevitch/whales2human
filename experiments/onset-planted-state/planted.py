"""What do the onset comparisons find of a response when the caller shares a state with the listeners? T-5027

    python3 -I experiments/onset-planted-state/planted.py              every cell: 2,000 studies without a response, 5,000 with one
    python3 -I experiments/onset-planted-state/planted.py --quick      a tenth of the studies, the two checks on kept outputs left out
    python3 -I experiments/onset-planted-state/planted.py --worlds     only the eight worlds and their strengths
    python3 -I experiments/onset-planted-state/planted.py --jobs 4     processes to use (default: all cores)

Standard library only. The worlds, the responses and the comparisons are in tools/onset_bench.py, the fitted strengths in
the two programs of T-4582, the rules in plan.md beside this file. Reads the tables of T-2038 in experiments/slow-listeners,
unchanged, and the kept outputs of T-4217 and T-4582 to check itself against. Nothing is written but the output."""
import argparse
import importlib.util
import math
import os
import random
import sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
sys.path.insert(0, str(HERE.parent / "onset-shared-state"))
import onset_bench as ob
import state

# extra.py of T-4582, loaded by its path: the file beside this one has the same name
_spec = importlib.util.spec_from_file_location("shared_state_extra", HERE.parent / "onset-shared-state" / "extra.py")
extra = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(extra)

RESPONSES = (("silence at 10%", "silence", 0.10), ("silence at 5%", "silence", 0.05), ("exchange at 30%", "exchange", 0.30))
JUDGED = state.JUDGED                 # A, B+, C, D+, E, E2, FA+, FE+, FE2+, G+, rule B, rule C
SHORT = state.SHORT
FOOLED = ("A", "B+", "C", "FA+")      # the readings of a difference that a state of the minute moved in T-4582
HOLD = ("E", "FE+", "FE2+", "G+")     # the ones it did not move, with D+
KEPT = JUDGED + ("B", "D", "FA", "FE", "FE2", "G", "score A", "score C", "score D", "score E", "score E2")
STATES = ("M-", "M+", "Q-", "Q+", "M-1", "M+1")
ENDS = ("M-", "M+", "Q-", "Q+")
SIGN = {"M-": -1, "M+": 1, "Q-": -1, "Q+": 1, "M-1": -1, "M+1": 1}


# ------------------------------------------------------------------ the worlds
def worlds():
    """(short name, what it is, state for make_study, where its kept output without a response is)"""
    study = state.own("test")
    minute = state.ranged(state.excess_rows(study, ob.MINUTE))
    quarter = state.ranged(state.excess_rows(study, 3))
    m = [state.fitted(study, "minute", v) for v in minute[1:3]]
    q = [extra.fitted_quarter(study, v) for v in quarter[1:3]]
    out = [
        ("R", "reference, moved bouts at their own times", None, ("output.txt", "Reference, moved bouts: test set")),
        ("U", "every beginning at a second drawn evenly", ("minute", 0.0), ("output.txt", "Part 2, every beginning at a second drawn evenly: test set")),
        ("M-", f"minute, low end of the range, strength {m[0]:+.3f}", ("minute", m[0]),
         ("output.txt", f"Part 2, state of the minute, fitted at the low end of its range, strength {m[0]:+.3f}: test set")),
        ("M+", f"minute, high end of the range, strength {m[1]:+.3f}", ("minute", m[1]),
         ("output.txt", f"Part 2, state of the minute, fitted at the high end of its range, strength {m[1]:+.3f}: test set")),
        ("Q-", f"quarter, low end of its own range, strength {q[0]:+.3f}", ("quarter", q[0]),
         ("extra.txt", f"State of the quarter, fitted at the low end of its range, strength {q[0]:+.3f}: test set")),
        ("Q+", f"quarter, high end of its own range, strength {q[1]:+.3f}", ("quarter", q[1]),
         ("extra.txt", f"State of the quarter, fitted at the high end of its range, strength {q[1]:+.3f}: test set")),
        ("M-1", "minute, strength -1, beyond what the tables allow", ("minute", -1.0), ("output.txt", "Part 2, state of the minute, strength -1: test set")),
        ("M+1", "minute, strength +1, beyond what the tables allow", ("minute", 1.0), ("output.txt", "Part 2, state of the minute, strength +1: test set")),
    ]
    lines = [f"  excess of the minute before   {100 * minute[0]:+.2f} points ({100 * minute[1]:+.2f} to {100 * minute[2]:+.2f}), {minute[3]} weeks with a case",
             f"  excess of the quarter before  {100 * quarter[0]:+.2f} points ({100 * quarter[1]:+.2f} to {100 * quarter[2]:+.2f})"]
    return out, lines


# ------------------------------------------------------------------ one study
def one(job):
    where, how, share, seed = job
    rng = random.Random(seed)
    study = ob.make_study(ob.records_of("test"), rng, "redrawn", state=where)
    if how:
        ob.plant(study, how, rng, share)
    out = ob.compare(study, rng, matched=True)
    return {k: out[k] for k in KEPT}


def found(res, key, cut=0.05):
    if key.startswith("rule"):
        return [bool(r[key]) for r in res]
    return [r[key] <= cut + 1e-12 for r in res]


def true_cut(none, key):
    """The largest p among the studies without a response at which at most 5% of them are found; None if there is none"""
    p = [r[key] for r in none]
    cuts = [c for c in sorted(set(p)) if sum(x <= c + 1e-12 for x in p) / len(p) <= 0.05]
    return cuts[-1] if cuts else None


def side_by_side(here, there):
    """Two lists of found or not for the same seeds: gained, lost and (gained - lost) / sqrt(gained + lost)"""
    gained = sum(a and not b for a, b in zip(here, there))
    lost = sum(b and not a for a, b in zip(here, there))
    return gained, lost, (gained - lost) / math.sqrt(gained + lost) if gained + lost else 0.0


def apart(k1, k2, n):
    """Two shares of n studies as if they were apart: standard errors between them"""
    p1, p2 = k1 / n, k2 / n
    se = math.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
    return (p1 - p2) / se if se else 0.0


def five_points(k1, k2, n):
    """Whether two counts of n studies lie 5 points or more apart. In whole numbers: two shares taken from each other can
    give 4.9999999999999964 for exactly 5 (1,606 and 1,356 of 5,000)"""
    return 20 * abs(k1 - k2) >= n


# ------------------------------------------------------------------ the checks on kept outputs
def kept_counts(name, title):
    """The studies at p <= .05 that a kept output of T-4582 has in the block with this title, by line; None without the block"""
    lines = (HERE.parent / "onset-shared-state" / name).read_text().splitlines()
    at = [k for k, line in enumerate(lines) if line.startswith(title + ",")]
    if len(at) != 1:
        return None
    out = {}
    for line in lines[at[0] + 2:]:
        if "|" not in line:
            break
        for key in JUDGED:
            if line.split("|")[0].rstrip() == state.NAMES[key]:
                out[key] = int(line.split("|")[1].split()[0])
    return out


def as_t4217(base, res, title):
    """The lines that the program of T-4217 prints for studies with a response, and the same lines of its kept output"""
    n = len(res)
    mine = []
    for key in ob.KEYS + ob.LATER:
        h = ob.honest([r[key] for r in base], [r[key] for r in res])
        mean = f" {sum(r['score ' + key] for r in res) / n:+.4f}" if "score " + key in res[0] else ""
        mine.append(f"{ob.NAMES[key]:49s}|{ob.cell(sum(r[key] <= 0.05 for r in res), n):>18s} |" + ("    -              " if h is None else f"{100 * h:18.1f} ") + "|" + mean)
        if "rule " + key in res[0]:
            mine.append(f"{ob.NAMES['rule ' + key]:49s}|{ob.cell(sum(r['rule ' + key] for r in res), n):>18s} |")
    lines = (HERE.parent / "onset-bench" / "output.txt").read_text().splitlines()
    at = lines.index(title)
    return [x.rstrip() for x in mine], [x.rstrip() for x in lines[at + 2:at + 2 + len(mine)]]


# ------------------------------------------------------------------ printing
def cell(flags):
    return f"{sum(flags):5d} {ob.cell(sum(flags), len(flags)):>17s}"


def differs(z):
    return abs(z) > 3


def options(argv):
    a = argparse.ArgumentParser(description="What onset comparisons find of a planted response under a shared state.", allow_abbrev=False)
    a.add_argument("--quick", action="store_true", help="200 studies without a response and 500 with one a cell; the checks on kept outputs are left out")
    a.add_argument("--studies", type=int, help="another number of studies without a response; a quarter as many with one")
    a.add_argument("--worlds", action="store_true", help="only the eight worlds and their strengths")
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
    places, lines = worlds()
    print("\nThe test set, 2022 with 2024\n" + "\n".join(lines))
    print("The worlds\n" + "\n".join(f"  {w:4s} {what}" for w, what, _, _ in places))
    if asked.worlds:
        return
    quiet = asked.studies or (200 if asked.quick else 2000)
    loud = 5000 if quiet == 2000 else max(quiet // 4, 4) if asked.studies else 500
    full = quiet == 2000
    where = {w: st for w, _, st, _ in places}
    none, resp = {}, {}

    with Pool(asked.jobs) as pool:
        run = lambda st, how, share, seeds: pool.map(one, [(st, how, share, s) for s in seeds], chunksize=10)
        # ------------------------------------------------------------------ nothing there, and check 2
        print(f"\n\nNothing there. Studies at p <= .05 of {quiet}, seeds 0 to {quiet - 1}, and the same from the kept outputs of T-4582")
        print(f"{'':6s}" + "".join(f"{SHORT[k]:>7s}" for k in JUDGED))
        for w, what, st, (name, title) in places:
            none[w] = run(st, None, None, range(quiet))
            got = {k: sum(found(none[w], k)) for k in JUDGED}
            print(f"{w:6s}" + "".join(f"{got[k]:7d}" for k in JUDGED), flush=True)
            if full:
                want = kept_counts(name, title)
                if want is None:
                    sys.exit(f"No block '{title}' in {name} of T-4582: the strength is not the one it printed. No table.")
                print(f"{'kept':6s}" + "".join(f"{want[k]:7d}" for k in JUDGED) + ("   the same" if got == want else "   NOT THE SAME"))
                if got != want:
                    sys.exit(f"The world {w} is not the world of T-4582. No table.")
        if not full:
            print("Not compared with the kept outputs: fewer studies.")
        print("The cut-off that gives a true 5% in each world, by comparison (- where none does)")
        cuts = {w: {k: None if k.startswith("rule") else true_cut(none[w], k) for k in JUDGED} for w in where}
        for w in where:
            print(f"{w:6s}" + "".join("      -" if cuts[w][k] is None else f"{cuts[w][k]:7.3f}" for k in JUDGED))

        # ------------------------------------------------------------------ a response, and check 3
        seeds = range(10000, 10000 + loud)
        for label, how, share in RESPONSES:
            for w in where:
                resp[label, w] = run(where[w], how, share, seeds)
                if w == "R" and full and share == ob.PLANT[how]:
                    mine, theirs = as_t4217(none["R"], resp[label, w], f"Added after the first run. Planted, {how} at {share:.0%}: test set, weeks redrawn, 5000 studies")
                    print(f"\nCheck against the output of T-4217, {label} in R: " + ("every line the same" if mine == theirs else "NOT THE SAME"))
                    if mine != theirs:
                        print("\n".join(f"  here   {a}\n  there  {b}" for a, b in zip(mine, theirs) if a != b))
                        sys.exit("The reference with a response is not that of T-4217. No table.")
                res, n = resp[label, w], loud
                print(f"\n{label}, world {w}: {n} studies, seeds 10000 to {10000 + n - 1}")
                print(f"{'':52s}|{'found at p <= .05':>24s} |{'found at a true 5%':>24s} | mean score"
                      + ("" if w in ("R", "U") else " | against U, study by study: gained, lost, standard errors. At p <= .05, then at a true 5%, then as if apart"))
                for key in JUDGED:
                    page = found(res, key)
                    true = None if cuts[w][key] is None else found(res, key, cuts[w][key])
                    score = f" {sum(r['score ' + key.rstrip('+')] for r in res) / n:+.4f}   " if key in ("A", "C", "D+", "E", "E2") else " " * 11
                    line = f"{state.NAMES[key]:52s}|{cell(page):>24s} |{'-' if true is None else cell(true):>24s} |{score}"
                    if w not in ("R", "U"):
                        ref = resp[label, "U"]
                        g, l, z = side_by_side(page, found(ref, key))
                        line += f"| {g:4d} {l:4d} {z:+6.1f}{' differs' if differs(z) else '        '}"
                        if true is not None and cuts["U"][key] is not None:
                            g, l, z = side_by_side(true, found(ref, key, cuts["U"][key]))
                            line += f" | {g:4d} {l:4d} {z:+6.1f}{' differs' if differs(z) else '        '}"
                        else:
                            line += f" | {'-':>24s}"
                        line += f" | {apart(sum(page), sum(found(ref, key)), n):+6.1f}"
                    print(line.rstrip(), flush=True)

    # ------------------------------------------------------------------ the summary
    n = loud

    def share(label, w, key, true=False):
        """Per cent found, or None where no cut-off gives a true 5%"""
        cut = cuts[w][key] if true else 0.05
        return None if cut is None else 100 * sum(found(resp[label, w], key, cut)) / n

    def true5(label, w, key):
        """Per cent found at a true 5%, not a number where no cut-off gives one, so that nothing compares as larger or smaller"""
        v = share(label, w, key, True)
        return float("nan") if v is None else v

    def z_of(label, w, key, true=False):
        if true and (cuts[w][key] is None or cuts["U"][key] is None):
            return None
        return side_by_side(found(resp[label, w], key, cuts[w][key] if true else 0.05), found(resp[label, "U"], key, cuts["U"][key] if true else 0.05))[2]

    for true in (False, True):
        print(f"\n\nSummary. Per cent of {n} studies found {'at a true 5%' if true else 'at p <= .05, as a page would call it'}."
              " * differs from U study by study (more than 3 standard errors)")
        for label, _, _ in RESPONSES:
            print(f"\n{label}\n{'':52s}" + "".join(f"{w:>9s}" for w in where))
            for key in JUDGED:
                if true and key.startswith("rule"):
                    continue
                row = ""
                for w in where:
                    v = share(label, w, key, true)
                    z = z_of(label, w, key, true) if w in STATES else None
                    row += f"{'-':>8s} " if v is None else f"{v:8.1f}{'*' if z is not None and differs(z) else ' '}"
                print(f"{state.NAMES[key]:52s}{row}")

    # ------------------------------------------------------------------ what the plan expected
    print("\n\nWhat the plan expected")
    s5, s10, ex = RESPONSES[1][0], RESPONSES[0][0], RESPONSES[2][0]

    def leans(label, w, key):
        """Found as a page would call it differs from U, on the side of the state: fewer after a quiet one, more after a busy one"""
        z = z_of(label, w, key)
        return differs(z) and z * SIGN[w] > 0, z

    def said(number, text, checks):
        good = all(yes for yes, _ in checks)
        print(f"{number}. {text}: {'came out' if good else 'DID NOT COME OUT'}. " + "; ".join(t for _, t in checks))

    checks = []
    for w in ("M-", "M+"):
        for key in FOOLED:
            yes, z = leans(s5, w, key)
            checks.append((yes, f"{SHORT[key]} in {w} {share(s5, 'U', key):.1f} -> {share(s5, w, key):.1f} ({z:+.1f}){'' if yes else ' NOT SO'}"))
    said(1, "Silence at 5% in the minute: A, B, C and F for A found less at the low end and more at the high end, all differing", checks)
    checks = []
    for w in ("Q-", "Q+"):
        yes, z = leans(s5, w, "C")
        checks.append((yes, f"C in {w} {share(s5, 'U', 'C'):.1f} -> {share(s5, w, 'C'):.1f} ({z:+.1f}){'' if yes else ' NOT SO'}"))
    said(2, "Silence at 5% in the quarter: C found less at the low end and more at the high end, both differing", checks)
    checks, moved = [], []
    for label, _, _ in RESPONSES:
        for w in ENDS:
            for key in HOLD:
                z = z_of(label, w, key, True)
                if z is None or differs(z):
                    moved.append(f"{SHORT[key]} with the {label} in {w} ({'no cut-off' if z is None else f'{z:+.1f}'})")
    checks.append((not moved, "E, G, F for E and F for E2 at a true 5%, of 48: differing " + (", ".join(moved) or "none")))
    far, wrong = [], []
    for label, _, _ in RESPONSES:
        for w in ENDS:
            d, z = true5(label, w, "D+") - true5(label, "U", "D+"), z_of(label, w, "D+", True)
            counts = [None if cuts[x]["D+"] is None else sum(found(resp[label, x], "D+", cuts[x]["D+"])) for x in (w, "U")]
            if None in counts or five_points(*counts, n):
                far.append(f"{label} in {w} ({d:+.1f} points)")
            if z is None or (differs(z) and z * SIGN[w] < 0):
                wrong.append(f"{label} in {w} ({'no cut-off' if z is None else f'{z:+.1f}'})")
    checks.append((not far, "D by 5 points or more: " + (", ".join(far) or "none")))
    checks.append((not wrong, "D differing the other way: " + (", ".join(wrong) or "none")))
    said(3, "At the ends, the five that kept their rate keep their sight", checks)
    g10, gex = true5(s10, "R", "G+"), true5(ex, "R", "G+")
    below = [f"{label} in {w} (G {true5(label, w, 'G+'):.1f}, D {true5(label, w, 'D+'):.1f})" for label in (s5, s10) for w in where
             if not true5(label, w, "G+") > true5(label, w, "D+")]
    said(4, "G sees a silence", [(80 <= g10 <= 92, f"in R the silence at 10% in {g10:.1f}%, 80 to 92 expected"), (gex <= 7, f"the exchange in {gex:.1f}%, at most 7 expected"),
                                 (not below, "G not above D with a silence: " + (", ".join(below) or "nowhere"))])
    low = [f"{SHORT[key]} in {w} ({true5(ex, w, key):.1f} against E {true5(ex, w, 'E'):.1f})" for w in where for key in ("D+", "FE+")
           if not true5(ex, w, key) > true5(ex, w, "E")]
    said(5, "With an exchange, D and F for E each find more than E in every world", [(not low, "not so: " + (", ".join(low) or "nowhere"))])
    checks = []
    for w in ("M-1", "M+1"):
        for key in FOOLED:
            yes, z = leans(s5, w, key)
            checks.append((yes, f"{SHORT[key]} in {w} {share(s5, 'U', key):.1f} -> {share(s5, w, key):.1f} ({z:+.1f}){'' if yes else ' NOT SO'}"))
    said(6, "Silence at 5% at strength -1 and +1: the same directions", checks)


if __name__ == "__main__":
    main(sys.argv[1:])
