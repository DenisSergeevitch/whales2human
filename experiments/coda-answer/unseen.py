#!/usr/bin/env python3
"""The score of T-3198 once more, apart for the moments that nobody had looked at before and for the others. No vote. The rules are in plan.md, "Moments that somebody had looked at".
It uses answer.py as it is and changes nothing in it.

  unseen.py rehearse FOLDER      with the move of the rehearsal in place of the true moments
  unseen.py score FOLDER         at the true moments: after the output of answer.py score is public, not before 28 December 2026, 00:00 UTC

FOLDER is that of answer.py fetch. Needs numpy and scipy. A minute with six processes.
"""
import datetime, importlib.util, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("answer", HERE / "answer.py"); A = importlib.util.module_from_spec(spec); sys.modules["answer"] = A; spec.loader.exec_module(A)
APART = 140.0                                                # s between two moments, so that they share no click: the course needs 70 s on both sides of each


def parts(r, every):
    """Which rows of a recording belong to which part. every: all its rows like a coda, asked or not"""
    old = np.array([float(x["first"]) for x in every if x["seen"]]); seen = np.array([bool(x["seen"]) for x in r.rows]); far = np.array([(np.abs(old - a) >= APART).all() for a in r.first])
    return {"never looked at before": ~seen, f"never looked at, and {APART:.0f} s or more from every moment that was": ~seen & far, "looked at before": seen}


def looks(now, past, group, q, rows):
    """As looks in answer.py, for some of the rows. For the course the two looks stand one after the other"""
    if q == "pace": return [A.table(now, group, "pace before", rows)]
    return [A.table([x[k] for x in past], group, q, [np.tile(m, len(A.AGO)) for m in rows] if q == "course" and k else rows) for k in (0, 1)]


def show(j): return f"{j['n']:.0f} cases, {j['e']} encounters: {j['x']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f}) beside the usual {j['usual']:+.4f}, p {j['p']:.3f}"


def apart(data, group, pool, rehearsal):
    """Every line that answer.py prints for a question, for each part of the rows alone, and what the plan's rules say of it"""
    for r in data: r.sealed = rehearsal
    moves = A.draw(data, rehearsal); true, rest = ([m[:1] for m in moves], [m[1:] for m in moves]) if rehearsal else ([np.zeros(1) for _ in moves], moves)
    now, past = ([pool.map(A.measure, [(r, x, early) for r, x in zip(data, m)], chunksize=1) for m in (true, rest)] for early in (False, True)); first = A.names(data, group)
    print("REHEARSAL: one of the moves in place of the true moments. Nothing here is about codas\n" if rehearsal else "The true moments\n"); every = A.read_list(); own = [parts(r, every[r.recorder, r.name]) for r in data]; masks = {name: [x[name] for x in own] for name in own[0]}
    print("No vote. p is not corrected\n" + ", ".join(f"{sum(m.sum() for m in rows)} moments {name}" for name, rows in masks.items()))
    one = lambda t: A.judge(t[0][0], t[1]); told = lambda q, rows=None: [A.table(x, group, q, rows) for x in now]
    for q in A.QUESTIONS:
        whole = one(told(q)); print(f"\n{q} ({A.QUESTIONS[q]})\n  all rows: {show(whole)}")
        for name, rows in masks.items():
            t = told(q, rows)
            if t[0][0, :, 1].sum() < 10: print(f"  {name}: fewer than 10 cases"); continue
            j = one(t); before = [one(x) for x in zip(*(looks(n, p, group, q, rows) for n, p in zip(now, past)))]; pulses = one(told(q, [m & (r.recorder not in A.CLOSED) for m, r in zip(rows, data)]))
            print(f"  {name}: {show(j)}\n    as in all rows, same sign and at least half the size: {'yes' if A.half(j['x'], whole) else 'no'}")
            print("\n".join(f"    before the coda, {words}: {show(b)}" for words, b in zip(("the closest look", "all looks together"), before)))
            print(f"    already under way before the coda, by rule: {'yes' if any(b['p'] <= 0.05 and A.half(b['x'], j) for b in before) else 'no'}\n    without {first[j['which']]}, the encounter that carries most of it: {j['least']:+.4f}. Hangs on it, by rule: {'no' if A.half(j['least'], j) else 'yes'}\n    after callers with pulses: {show(pulses)}")
    print("\nCases in each encounter, never looked at before + looked at before"); n = {q: [told(q, masks[name])[0][0, :, 1] for name in ("never looked at before", "looked at before")] for q in A.QUESTIONS}
    for e, name in enumerate(first):
        if any(a[e] + b[e] for a, b in n.values()): print(f"  {name} " + ", ".join(f"{q} {a[e]:.0f} + {b[e]:.0f}" for q, (a, b) in n.items()))


def main():
    if "--help" in sys.argv or len(sys.argv) != 3 or sys.argv[1] not in ("rehearse", "score"): print(__doc__); return
    if sys.argv[1] == "score" and datetime.datetime.now(datetime.timezone.utc) < A.CRITICS: raise SystemExit(f"Not before {A.CRITICS:%d %B %Y, %H:%M} UTC: see plan.md")
    data = A.load(pathlib.Path(sys.argv[2]))
    with multiprocessing.Pool(A.JOBS) as pool: apart(data, A.encounters(data), pool, sys.argv[1] == "rehearse")


if __name__ == "__main__": main()
