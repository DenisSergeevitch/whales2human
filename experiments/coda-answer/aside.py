#!/usr/bin/env python3
"""Does a listener of T-3198 fall silent, or does it only leave the 3 degrees in which we listen for it? No vote. The rules are in plan.md, "Silent, or gone to the side".
It uses answer.py as it is and changes nothing in it.

  aside.py rehearse FOLDER      with the move of the rehearsal in place of the true moments
  aside.py planted FOLDER       what each way sees if listeners do fall silent, and if they click on but leave the 3 degrees. Moved moments only
  aside.py score FOLDER         at the true moments: after the output of answer.py score is public, not before 28 December 2026, 00:00 UTC

FOLDER is that of answer.py fetch. Needs numpy and scipy. A minute with six processes, --jobs 2 for fewer.
"""
import copy, datetime, functools, importlib.util, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("answer", HERE / "answer.py")
A = importlib.util.module_from_spec(spec)
sys.modules["answer"] = A
spec.loader.exec_module(A)
WIDE = np.cos(np.radians(10.0)) + 1e-9
WAYS = {"plan": "within 3 degrees, as in the plan", "track": "and all later clicks of its own track, from wherever", "wide": "and all later clicks within 10 degrees"}
KEEPS = {"track": 0.5, "wide": 0.25}                         # a real silence: at least so much of the change is left in this way
SHARE, SOME, TURN = 0.10, 200, (4.0, 9.0)                    # planted: so many listeners, at so many moves; those that leave turn by so many degrees


def silence(r, way, clicks, g, m, a, z):
    """As Recording.silence in answer.py. From a on, more clicks count as those of the listener."""
    t, v, _ = clicks
    lo, at, hi = np.searchsorted(t, (a - A.BEFORE, a, z + A.AFTER + A.LONG + 1))
    its = v[lo:hi] @ g > A.COS3
    whale, later = r.whale[lo:hi], np.arange(lo, hi) >= at
    known = whale[its & ~later & (whale >= 0)]
    if way == "track" and len(known):
        its |= later & (whale == np.bincount(known).argmax())
    if way == "wide":
        its |= later & (v[lo:hi] @ g > WIDE)
    q = t[lo:hi][its]
    q = q[np.diff(q, prepend=-9.0) > A.REPEAT]
    k = max(np.searchsorted(q, a) - 1, 0)
    x = np.diff(np.r_[q[k:], np.inf])
    hit = np.flatnonzero((x >= max(A.GAP, A.TIMES * m)) & (q[k:] <= z + A.AFTER))
    return x[hit[0]] if len(hit) else 0.0


def load(folder):
    data = A.load(folder)
    for r in data:
        with np.load(folder / f"{r.recorder}.npz") as z:
            r.whale = z[f"w/{r.name}"]
    return data


def count(job):
    """Listeners and those that fall silent, at each move and row, in each way"""
    r, moves = job
    out = {}
    for way in WAYS:
        s = copy.copy(r)
        s.silence = functools.partial(silence, s, way)
        out[way] = np.stack([s.steady(m) for m in moves]), None
    return out


def plant(job):
    """At each move the listeners, and those that seem to fall silent in each way: as it is, with so many that do fall silent, and with so many that go on clicking from 4 to 9 degrees aside.
    The clicks of a listener are those within 3 degrees and those of its track."""
    r, moves, seed = job
    out, none, (t, v, l) = np.zeros((SOME, 3, len(WAYS), 2)), 0, r.clicks
    for n, move in enumerate(moves[:SOME]):
        rng = np.random.default_rng((seed, n))
        for i, a, g, m, *_ in r.look(move):
            z = a + r.long[i]
            on = a + min(A.LATE * np.exp(A.SPREAD * rng.normal()), A.LAST)
            off = on + np.exp(rng.uniform(np.log(4), np.log(30)))
            turn = 2 * np.arcsin(np.sin(np.radians(rng.uniform(*TURN)) / 2) / np.hypot(*g[:2])) * rng.choice([-1, 1])
            chosen = rng.random() < SHARE
            known = r.whale[(t >= a - A.BEFORE) & (t < a) & (v @ g > A.COS3) & (r.whale >= 0)]
            its = v @ g > A.COS3
            if len(known):
                its |= r.whale == np.bincount(known).argmax()
            none += not len(known)
            lost, gone = chosen & its & (t >= on) & (t <= off), chosen & its & (t >= on)
            c, s = np.cos(turn), np.sin(turn)
            w = np.where(gone[:, None], v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]), v)
            quiet = copy.copy(r)
            quiet.whale = r.whale[~lost]
            for k, way in enumerate(WAYS):
                out[n, :, k, 0] += 1
                out[n, 0, k, 1] += silence(r, way, r.clicks, g, m, a, z) > 0
                out[n, 1, k, 1] += silence(quiet, way, (t[~lost], v[~lost], l[~lost]), g, m, a, z) > 0
                out[n, 2, k, 1] += silence(r, way, (t, w, l), g, m, a, z) > 0
    return out, none


def stays(x, way):
    """Is enough of the change left in this way? x: the change in each way"""
    return x[way] * x["plan"] > 0 and abs(x[way]) >= KEEPS[way] * abs(x["plan"])


def show(folder, step, pool, data):
    group = A.encounters(data)
    for r in data:
        r.sealed = step != "score"
    moves = A.draw(data, step != "score")
    if step == "planted":
        got, none = (sum(x) for x in zip(*pool.map(plant, [(r, m[1:], k) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1)))
        n = got[:, 0, 0, 0]
        print(f"What each way takes for a silence, at {SOME} moves of each recording, {n.sum():.0f} listeners, {none / n.sum():.0%} of them without a whale in the tables\n")
        for k, words in enumerate(WAYS.values()):
            old, new, away = got[:, :, k, 1].sum(0) / n.sum()
            print(f"  {words}\n    {old:.2%} as it is, {100 * (new - old):+.2f} points if {SHARE:.0%} fall silent for 4 to 30 s, {100 * (away - old):+.2f} if {SHARE:.0%} click on from {TURN[0]:.0f} to {TURN[1]:.0f} degrees aside")
        x = got[..., 1] / n[:, None, None] - got[:, 0, :, 1].sum(0) / n.sum()                       # moves, kinds, ways: more than usual
        print("\nIf each move were the score: does a change as large as 2.5 SD of the moves stay in the other two ways?")
        for kind, words in ((1, "fall silent"), (2, "click on from aside")):
            read = [dict(zip(WAYS, y)) for y in x[:, kind] if y[0] >= 2.5 * x[:, 0, 0].std()]
            both = [sum(stays(y, way) for way in KEEPS) for y in read]
            print(f"  {SHARE:.0%} {words}: seen at {len(read)} of {SOME} moves. It stays in both ways at {both.count(2)}, in one at {both.count(1)}, in neither at {both.count(0)}")
        return
    true, rest = ([m[:1] for m in moves], [m[1:] for m in moves]) if step == "rehearse" else ([np.zeros(1) for _ in moves], moves)
    real, null = (pool.map(count, list(zip(data, m)), chunksize=1) for m in (true, rest))
    print("REHEARSAL: one of the moves in place of the true moments. Nothing here is about codas\n" if step == "rehearse" else "The true moments\n")
    seen = {}
    for way, words in WAYS.items():
        a, b = (A.table([x[way] for x in got], group, "silent") for got in (real, null))
        j = A.judge(a[0], b)
        seen[way] = j["x"]
        print(f"{words}\n  silent: {a[0][:, 0].sum():.0f} of {j['n']:.0f} listeners in {j['e']} encounters, usually {b[..., 0].sum() / b[..., 1].sum():.2%} of {b[..., 1].sum():.0f}")
        print(f"  {j['x']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f}) beside the usual {j['usual']:+.4f}, p {j['p']:.3f}")
        if way != "plan":
            print(f"  same sign as in the plan and at least {KEEPS[way]:.2f} of its size: {'yes' if stays(seen, way) else 'no'}")


def main():
    words = sys.argv[1:]
    jobs = int(words.pop(words.index("--jobs") + 1)) if "--jobs" in words[:-1] else A.JOBS
    words = [w for w in words if w != "--jobs"]
    if len(words) != 2 or words[0] not in ("rehearse", "planted", "score"):
        return print(__doc__)
    if words[0] == "score" and datetime.datetime.now(datetime.timezone.utc) < A.CRITICS:
        raise SystemExit(f"Not before {A.CRITICS:%d %B %Y, %H:%M} UTC: see plan.md")
    data = load(pathlib.Path(words[1]))
    with multiprocessing.Pool(jobs) as pool:
        show(pathlib.Path(words[1]), words[0], pool, data)


if __name__ == "__main__":
    main()
