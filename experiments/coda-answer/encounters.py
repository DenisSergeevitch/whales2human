#!/usr/bin/env python3
"""The score of T-3198 from its sums: what was counted in each encounter at the true times and at each of the 999 shifts.

  encounters.py check           reads scored/encounters.csv.gz alone, no clicks. Works out the four results by the rules of plan.md, shows what they are made of (spread of the shifts,
                                error by encounters, how many shifts lie as far out, the limit) and compares them with scored/answer.txt
  encounters.py make FOLDER     writes that table from the clicks, half a minute. FOLDER as for answer.py score
  encounters.py second FOLDER   counts all of it again with the independent program scored/second.py and compares every sum and every number, two minutes. Needs numba

The table has one line for each outcome, shift and encounter with a case. shift 0: the true times. shift 1 to 999: every recording is moved by its own draw, see plan.md. sum, not rounded, and cases:
silent, the listeners that fall silent, of all listeners. pace, the changes of the logarithm of the pace, one for each row. head, the changes of loudness in dB without their sign, one for each
listener. course, the scores of the whales, one for each whale and recording.
"""
import argparse, collections, csv, gzip, io, multiprocessing, os, pathlib, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
TABLE, SHIFTS = HERE / "scored/encounters.csv.gz", 999
LIMIT = dict(silent=0.10, pace=0.06, head=0.7, course=0.25)    # plan.md: "no change" if the interval lies within. For the course: this share of what a whale that turns straight to the caller scores above the usual
SAYS = dict(silent="15 in 100 listeners", pace="10%", head="15 in 100 listeners by 10 dB", course="40 in 100 whales")
STRAIGHT = 0.95                                            # the score of a whale that turns straight to the caller


def read():
    """The names of the encounters, and for each outcome sums and cases, shifts by encounters"""
    lines = list(csv.DictReader(io.TextIOWrapper(gzip.open(TABLE)))); names = sorted({r["encounter"] for r in lines}); out = {q: np.zeros((2, SHIFTS + 1, len(names))) for q in LIMIT}
    for r in lines: out[r["outcome"]][:, int(r["shift"]), names.index(r["encounter"])] = float(r["sum"]), int(r["cases"])
    return names, out


def above(s, n, usual):
    """What is seen less the usual value of each encounter, for every line of s and n"""
    return (s - n * usual).sum(-1) / np.maximum(n.sum(-1), 1)


def result(s, n):
    """s, n: sums and cases, the true times first, then the shifts"""
    from scipy.stats import t as student
    mean = lambda s, n: np.where(n.sum(0) > 0, s.sum(0) / np.maximum(n.sum(0), 1), s.sum() / n.sum()); usual = mean(s[1:], n[1:]); x = above(s, n, usual); spread = x[1:].std()
    used = np.flatnonzero(n[0]); e = len(used); left = np.array([above(np.delete(s[0], j), np.delete(n[0], j), np.delete(usual, j)) for j in used])    # without each encounter in turn
    error = np.sqrt((e - 1) / e * ((left - left.mean()) ** 2).sum()); wide = student.ppf(0.975, e - 1) * max(error, spread); far = np.abs(above(s, n, mean(s, n)))    # for p the true times count as one of the 1,000
    most = np.argmin(left * np.sign(x[0])); return dict(n=int(n[0].sum()), e=e, x=x[0], low=x[0] - wide, high=x[0] + wide, usual=(n[0] * usual).sum() / n[0].sum(), spread=spread, error=error, out=int((far[1:] >= far[0] - 1e-12).sum()), left=left[most], which=used[most])


def check():
    names, data = read(); got = {q: result(*data[q]) for q in LIMIT}; corrected, worst = {}, 0; s, n = data["course"]; limit = LIMIT | dict(course=LIMIT["course"] * (STRAIGHT - s[1:].sum() / n[1:].sum()))
    p = {q: (r["out"] + 1) / (SHIFTS + 1) for q, r in got.items()}; text = (HERE / "scored/answer.txt").read_text(); lines = same = 0
    for rank, q in enumerate(sorted(p, key=p.get)): worst = corrected[q] = max(worst, min(1, (len(p) - rank) * p[q]))    # the four together, Holm
    for q, r in got.items():
        reach = max(-r["low"], r["high"]); block = text[text.index(f"\n{q} ("):].split("\n")[1:6]
        told = "corrected p of .05 or less, see plan.md" if corrected[q] <= 0.05 else f"no change larger than {SAYS[q]}, all rows together" if p[q] > 0.05 and reach <= limit[q] else "cannot tell"
        say = [f"{r['n']} cases, {r['e']} encounters: {r['x']:+.4f} (95% {r['low']:+.4f} to {r['high']:+.4f}) beside the usual {r['usual']:+.4f}, p {p[q]:.3f}, corrected {corrected[q]:.3f}", f"READING: {told}", f"without {names[r['which']]}, the encounter that carries most of it: {r['left']:+.4f}"]
        lines += len(say); same += sum(any(b.endswith(x) for b in block) for x in say)
        print(f"{q}: {say[0]}\n  {say[1]}\n  {say[2]}\n  spread of the shifts {r['spread']:.5f}, error by encounters {r['error']:.5f}, the larger one makes the interval. It reaches {reach:.4f}, the limit is {limit[q]:.4f}\n  {r['out']} of {SHIFTS} shifts lie as far out, so p = {r['out'] + 1} / {SHIFTS + 1}")
    print(f"{same} of these {lines} lines stand in scored/answer.txt")


def one(job):
    r, moves = job; return np.stack([r.steady(m) for m in moves]), r.courses((r.last + moves[:, None]) % r.end)


def make(folder):
    sys.path.insert(0, str(HERE)); import answer
    data = answer.load(folder); group, moves = answer.encounters(data), answer.draw(data); names = answer.names(data, group); count = collections.Counter()
    for r in data: r.sealed = False                        # the true times, open since the score
    with multiprocessing.Pool(answer.JOBS) as pool: got = pool.map(one, [(r, np.r_[0.0, m]) for r, m in zip(data, moves)], chunksize=1)
    with open(TABLE, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as z, io.TextIOWrapper(z, newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("outcome shift encounter sum cases".split())
        for q in LIMIT:
            for k, row in enumerate(answer.table(got, group, q)):
                for name, (s, n) in zip(names, row):
                    if n: w.writerow((q, k, name, repr(float(s)), int(n))); count[q] += 1
    print(len(data), "recordings,", len(names), "encounters,", dict(count), "lines")


def second(folder):
    os.environ |= dict(DATA=str(folder), PLAN=str(HERE)); sys.path.insert(0, str(HERE / "scored")); import second as other
    result = other.count(other.records(), None, real=True); names, data = read(); theirs = [str(x) for x in result["encounters"]]; at = [theirs.index(n) for n in names]
    for j, q in enumerate(LIMIT):
        x = result["counts"][:, :, other.MAIN, j]; rest = np.delete(x[..., 1], at, 1).sum(); x = x[:, at]; s, n = data[q]
        print(f"{q}: {(n > 0).sum():,} lines, cases differ in {(x[..., 1] != n).sum() + int(rest > 0)}, largest difference of a sum {np.abs(x[..., 0] - s).max():.1e}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("step", choices=("check", "make", "second")); p.add_argument("folder", nargs="?", type=pathlib.Path); a = p.parse_args()
    if a.step == "check": return check()
    if a.folder is None: p.error("FOLDER is missing")
    make(a.folder) if a.step == "make" else second(a.folder.resolve())


if __name__ == "__main__": main()
