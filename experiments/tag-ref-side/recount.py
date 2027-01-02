"""A second count of the sides of `Rf` and of both readings of the plan.

Written by the supervisor from `plan.md`, before the full command was run. It reads
`side.py` only for the form of the lines it prints, and imports nothing from it, from
`roc.py`, `power.py`, `mismatch.py` or `paired.py`.

Part 1 makes `low` and `high` of every study and reference again. It takes from the
bench the loaded tags, the pools and the cue lists (`tag_onset_bench.ensure`,
`between.install_worlds`) and, from the supervisor's second count of T-5741
(`experiments/tag-ref-power/recount.py`), the random stream, the plant, the score
of every second, the mean of a list, the table of planted seeds and the order of the
references. The draw of listeners and strangers, the 200 reference sets and the two
counts are made here. It is independent of this task's program, not of that earlier
second count. A null study is a planted study
with share 0: nothing is deleted.

Part 2 makes the two readings again from the counts of part 1: the split of the false
alarms of each null cell with its exact p and lean, `G50` and `Dg` of each pair with
the resampled interval and its word, the 12 verdicts and the headline.

    python3 -I -B experiments/tag-ref-side/recount.py experiments/tag-ref-side/sides.txt experiments/tag-ref-side/side.txt | diff experiments/tag-ref-side/recount.txt -

With the two files of the run it prints, beside each line, whether the run has the
same. Without them it prints its own lines only. `--published` prints nothing of a
side: it makes the counts and says only whether the two-sided step of every study is
the one T-5754 published (what was run before the full command). It writes nothing. `--jobs K` sets
the processes (default 6); the output does not depend on it.
"""

import importlib.util
import math
import re
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

_spec = importlib.util.spec_from_file_location("power_recount", ROOT / "experiments" / "tag-ref-power" / "recount.py")
first = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(first)
tb, between = first.tb, first.between

SETS = 200
NULL_BASE = {("W0", 7): 0, ("W0", 29): 2000, ("W1", 7): 4000, ("L50a", 7): 308000, ("L50b", 7): 312000,
             ("L75a", 7): 316000, ("L75b", 7): 320000}
CUES = ("W0", "L50a", "L50b", "L75a", "L75b", "W1")
NULLS = [(cue, None, 7) for cue in CUES] + [("W0", None, 29)]
PLANTED = [(cue, share, 7) for cue in CUES for share in (0.2, 0.5)] + [("W0", 0.2, 29)]
KEY = 840017
RESAMPLES = 2000
DEFICITS = [("L50a", 0.2, "W1"), ("L50a", 0.2, "W0"), ("L50a", 0.5, "W0"), ("L75a", 0.2, "W1"), ("L75a", 0.2, "W0"),
            ("L75a", 0.5, "W1"), ("L75a", 0.5, "W0"), ("L75b", 0.2, "W1"), ("L75b", 0.2, "W0"), ("L75b", 0.5, "W0"),
            ("W1", 0.2, "W0"), ("W1", 0.5, "W0")]
DATA = None


def resample_key(cue, share, size):
    if size == 29:
        return 12
    return 2 * CUES.index(cue) + (0 if share == 0.2 else 1)


def sides_of(args):
    """`low` and `high` of every study of one group, for each of its references."""
    cue, share, size = args
    data = DATA
    enc = data["encounters"]
    refs = first.refs_of(cue)
    if share is None:
        base, studies = NULL_BASE[(cue, size)], 2000
    else:
        base, studies = first.base_of(cue, share, size), 1000
    out = {ref: np.zeros((studies, 2), dtype=np.int64) for ref in refs}
    for at, seed in enumerate(range(base, base + studies)):
        rng = first.stream(seed, 0)
        picks = [int(i) for i in rng.integers(0, len(enc), size=7)] if size == 7 else list(range(len(enc)))
        chosen = []
        for i in picks:
            listener = enc[i][1]
            pool = data["pool"][listener]
            chosen.append((listener, pool[int(rng.integers(0, len(pool)))], pool))
        own = []
        alt = {ref: [] for ref in refs}
        for listener, stranger, pool in chosen:
            cues = data["cache"][(listener, stranger, cue, "buzz", False)]
            score = first.planted_score(data["tags"][listener], cues, rng, 0.0 if share is None else share)
            own.append(first.list_mean(score, cues))
            for ref in refs:
                alt[ref].append(
                    np.asarray([first.list_mean(score, data["cache"][(listener, other, ref, "buzz", False)]) for other in pool])
                )
        kept = [v for v in own if not math.isnan(v)]
        for ref in refs:
            if not kept:
                out[ref][at] = (SETS, SETS)
                continue
            observed = sum(kept) / len(kept)
            rng13 = first.stream(seed, 13)
            columns = [v[rng13.integers(0, v.size, size=SETS)] if v.size else np.full(SETS, np.nan) for v in alt[ref]]
            mat = np.vstack(columns)
            n = np.sum(~np.isnan(mat), axis=0)
            sets = np.full(SETS, np.nan)
            np.divide(np.nansum(mat, axis=0), n, out=sets, where=n > 0)
            missing = np.isnan(sets)
            out[ref][at] = (
                int(np.count_nonzero(missing | (sets <= observed + 1e-12))),
                int(np.count_nonzero(missing | (sets >= observed - 1e-12))),
            )
    return args, out


def split_p(a, b):
    n = a + b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(a, b) + 1)) / 2**n
    return min(1.0, 2 * tail)


def lean_of(falls, rises):
    if split_p(falls, rises) <= 0.05 + 1e-12 and falls != rises:
        return "rise" if rises > falls else "fall"
    return "none"


def null_split(pairs):
    low, high = pairs[:, 0], pairs[:, 1]
    found = np.minimum(101, np.minimum(low, high) + 1) <= 5
    return int(np.count_nonzero(found & (low < high))), int(np.count_nonzero(found & (high < low)))


def fall_steps(pairs):
    return np.minimum(101, pairs[:, 0] + 1)


def g_at(null_steps, planted_steps, target):
    """The plan's rule: the found count at the cut where the reference has `target` null studies."""
    a = np.cumsum(np.bincount(null_steps, minlength=102))
    f = np.cumsum(np.bincount(planted_steps, minlength=102))
    c = int(np.nonzero(a <= target)[0].max())
    w = (target - int(a[c])) / (int(a[c + 1]) - int(a[c]))
    return int(f[c]) + w * (int(f[c + 1]) - int(f[c]))


def word_of(lo, hi):
    if hi < 0:
        return "fewer"
    if lo > 0:
        return "more"
    return "not-told-apart"


def dg_of(cue, share, size, nulls, planted):
    """`G50` of each reference, `Dg` of each mismatched one with its interval and word."""
    refs = first.refs_of(cue)
    ns = {ref: fall_steps(nulls[ref]) for ref in refs}
    ps = {ref: fall_steps(planted[ref]) for ref in refs}
    g = {ref: g_at(ns[ref], ps[ref], 50) for ref in refs}
    rng = np.random.default_rng([KEY, resample_key(cue, share, size)])
    draws = {ref: [] for ref in refs[1:]}
    for _ in range(RESAMPLES):
        i = rng.integers(0, 2000, size=2000)
        j = rng.integers(0, 1000, size=1000)
        again = {ref: g_at(ns[ref][i], ps[ref][j], 50) for ref in refs}
        for ref in refs[1:]:
            draws[ref].append(again[ref] - again[cue])
    out = {}
    for ref in refs[1:]:
        lo, hi = np.percentile(np.asarray(draws[ref]), [2.5, 97.5], method="linear")
        out[ref] = (g[ref], g[cue], g[ref] - g[cue], float(lo), float(hi), word_of(float(lo), float(hi)))
    return out


def verdict_of(word, lean):
    if word == "fewer":
        return "fails"
    if lean == "rise":
        return "explains"
    return "cannot-be-told"


def headline_of(verdicts):
    explains, fails = verdicts.count("explains"), verdicts.count("fails")
    if explains >= 9 and fails <= 1:
        return "main-story"
    if fails >= 6:
        return "wrong-as-main-story"
    return "neither"


def label(cue, share, size):
    return f"cue={cue} share={'-' if share is None else format(share, '.1f')} size={size}"


def run_sides(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        m = re.match(r"S kind=(\S+) cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) seeds=\S+: (.*)$", line)
        if m:
            share = None if m.group(3) == "-" else float(m.group(3))
            pairs = np.asarray([[int(x) for x in item.split("/")] for item in m.group(6).split()], dtype=np.int64)
            out[(m.group(2), share, int(m.group(4)), m.group(5))] = pairs
    return out


def published_steps():
    """The two-sided steps T-5754 published, by cell. The reference of a matched cell is named by its cue world."""
    out = {}
    for line in (ROOT / "experiments" / "tag-ref-roc" / "pvalues.txt").read_text().splitlines():
        m = re.match(r"P kind=\S+ cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) seeds=\S+: (.*)$", line)
        if m:
            share = None if m.group(2) == "-" else float(m.group(2))
            out[(m.group(1), share, int(m.group(3)), m.group(4))] = np.asarray([int(x) for x in m.group(5).split()], dtype=np.int64)
    return out


def run_lines(path):
    nulls, dgs, pairs, head = {}, {}, {}, None
    for line in Path(path).read_text().splitlines():
        m = re.match(r"NULL cue=(\S+) size=(\d+) ref=(\S+) .*?falls=(\d+) rises=(\d+) split_p=(\S+) \[([^\]]*)\]", line)
        if m:
            text = m.group(7)
            lean = "rise" if "rise" in text and "no" not in text.split() else "fall" if "fall" in text and "no" not in text.split() else "none"
            nulls[(m.group(1), int(m.group(2)), m.group(3))] = (int(m.group(4)), int(m.group(5)), m.group(6), lean, text)
        m = re.match(
            r"DG cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) role=\S+ G50=(\S+) matched=(\S+) Dg=(\S+) interval=(\S+?)\.\.(\S+) \[([^\]]*)\]", line
        )
        if m:
            dgs[(m.group(1), float(m.group(2)), int(m.group(3)), m.group(4))] = (
                m.group(5), m.group(6), m.group(7), m.group(8), m.group(9), m.group(10))
        m = re.match(r"PAIR (\d+) cue=(\S+) share=(\S+) size=(\d+) ref=(\S+) .*: (.+)$", line)
        if m:
            pairs[int(m.group(1))] = (m.group(2), float(m.group(3)), m.group(5), m.group(6))
        if line.startswith("HEADLINE "):
            head = line
    return nulls, dgs, pairs, head


def same_word(mine, theirs):
    """The run writes its words in its own way; compare by what they say."""
    t = theirs.lower().replace("-", " ")
    if mine in ("fewer", "more"):
        return mine in t and "not" not in t
    if mine == "not-told-apart":
        return "not" in t
    if mine == "explains":
        return "explain" in t
    if mine == "fails":
        return "fail" in t
    if mine == "cannot-be-told":
        return "cannot" in t
    return False


def same_headline(mine, theirs):
    """The run writes the headline word in its own way; compare by what it says."""
    t = theirs.lower()
    if mine == "neither":
        return t == "neither"
    if mine == "wrong-as-main-story":
        return "wrong" in t and "main story" in t
    return "main story" in t and "wrong" not in t


def main(argv):
    global DATA
    jobs = 6
    if "--jobs" in argv:
        at = argv.index("--jobs")
        jobs = int(argv[at + 1])
        del argv[at:at + 2]
    published = "--published" in argv
    argv = [a for a in argv if a != "--published"]
    DATA = tb.ensure()
    between.install_worlds(DATA)
    todo = NULLS + PLANTED
    with get_context("fork").Pool(jobs) as pool:
        done = dict(pool.map(sides_of, todo, chunksize=1))
    if published:
        print("tag-ref-side recount, against the published steps of T-5754 only")
        steps = published_steps()
        agree = total = 0
        for key in todo:
            cue, share, size = key
            for ref in first.refs_of(cue):
                mine = np.minimum(101, done[key][ref].min(axis=1) + 1)
                got = steps.get((cue, share, size, ref))
                ok = got is not None and got.shape == mine.shape and bool(np.array_equal(got, mine))
                total += 1
                agree += ok
                print(f"STEPS {label(cue, share, size)} ref={ref} studies={len(mine)} {'same' if ok else 'DIFFERENT'}")
        print(f"recount of published steps: {agree} of {total} cells the same")
        return
    theirs = run_sides(argv[0]) if argv else None
    r_null, r_dg, r_pair, r_head = run_lines(argv[1]) if len(argv) > 1 else ({}, {}, {}, None)
    compare = len(argv) > 1
    print("tag-ref-side recount")
    agree = total = 0
    for key in todo:
        cue, share, size = key
        for ref in first.refs_of(cue):
            mine = done[key][ref]
            line = f"SIDES {label(cue, share, size)} ref={ref} studies={len(mine)}"
            if theirs is not None:
                got = theirs.get((cue, share, size, ref))
                ok = got is not None and got.shape == mine.shape and bool(np.array_equal(got, mine))
                same = 0 if got is None or got.shape != mine.shape else int(np.count_nonzero(np.all(got == mine, axis=1)))
                total += 1
                agree += ok
                line += f" same={same}/{len(mine)} {'same' if ok else 'DIFFERENT'}"
            print(line)
    if theirs is not None:
        print(f"recount of sides: {agree} of {total} cells the same")
    leans = {}
    agree = total = 0
    for cue, _share, size in NULLS:
        for ref in first.refs_of(cue):
            falls, rises = null_split(done[(cue, None, size)][ref])
            p = split_p(falls, rises)
            leans[(cue, size, ref)] = lean_of(falls, rises)
            line = f"NULL cue={cue} size={size} ref={ref} falls={falls} rises={rises} split_p={p:.6f} lean={leans[(cue, size, ref)]}"
            if compare:
                got = r_null.get((cue, size, ref))
                ok = got is not None and got[:3] == (falls, rises, f"{p:.6f}") and got[3] == leans[(cue, size, ref)]
                total += 1
                agree += ok
                line += f" run=[{got[4] if got else None}] {'same' if ok else 'DIFFERENT'}"
            print(line)
    if compare:
        print(f"recount of null cells: {agree} of {total} the same")
    words = {}
    agree = total = 0
    for cue, share, size in PLANTED:
        readings = dg_of(cue, share, size, done[(cue, None, size)], done[(cue, share, size)])
        for ref, (g, matched, dg, lo, hi, word) in readings.items():
            words[(cue, share, size, ref)] = word
            mine = (f"{g:.2f}", f"{matched:.2f}", f"{dg:+.2f}", f"{lo:+.2f}", f"{hi:+.2f}")
            line = f"DG {label(cue, share, size)} ref={ref} G50={mine[0]} matched={mine[1]} Dg={mine[2]} interval={mine[3]}..{mine[4]} {word}"
            if compare:
                got = r_dg.get((cue, share, size, ref))
                ok = got is not None and got[:5] == mine and same_word(word, got[5])
                total += 1
                agree += ok
                line += f" run=[{got[5] if got else None}] {'same' if ok else 'DIFFERENT'}"
            print(line)
    if compare:
        print(f"recount of pairs: {agree} of {total} the same")
    verdicts = []
    agree = 0
    for n, (cue, share, ref) in enumerate(DEFICITS, start=1):
        v = verdict_of(words[(cue, share, 7, ref)], leans[(cue, 7, ref)])
        verdicts.append(v)
        line = f"PAIR {n} cue={cue} share={share:.1f} ref={ref} Dg={words[(cue, share, 7, ref)]} null={leans[(cue, 7, ref)]}: {v}"
        if compare:
            got = r_pair.get(n)
            ok = got is not None and got[:3] == (cue, share, ref) and same_word(v, got[3])
            agree += ok
            line += f" run=[{got[3] if got else None}] {'same' if ok else 'DIFFERENT'}"
        print(line)
    head = (f"HEADLINE of=12 explains={verdicts.count('explains')} fails={verdicts.count('fails')} "
            f"cannot-be-told={verdicts.count('cannot-be-told')}: {headline_of(verdicts)}")
    if compare:
        m = re.match(r"HEADLINE of=(\d+) explains=(\d+) fails=(\d+) cannot-be-told=(\d+)", r_head or "")
        ok = m is not None and [int(x) for x in m.groups()] == [12, verdicts.count("explains"), verdicts.count("fails"), verdicts.count("cannot-be-told")]
        ok = ok and same_headline(headline_of(verdicts), (r_head or "").split(": ")[-1])
        print(f"recount of verdicts: {agree} of 12 the same")
        head += f" run=[{(r_head or '').split(': ')[-1]}] {'same' if ok else 'DIFFERENT'}"
    print(head)


if __name__ == "__main__":
    main(sys.argv[1:])
