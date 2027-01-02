"""Stress-test #2821 using the published #2887 protections. Python 3.10+."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "joint-starts-by-stage"))
import score as S

P = S.P


def load(root):
    tags, dates = P.load(root)
    bouts = S.stages()
    lines = defaultdict(list)
    for i, r in enumerate(P.table(root, next(iter(P.FILES))), 2):
        if r["Focal"].strip():
            lines[r["Tag"]].append(i)
    flags = {}
    for row in (HERE.parent / "near-start-bound/results.txt").read_text(encoding="utf8").splitlines()[-116:]:
        tag, w, o, gap, stereo, *_ = row.split()
        flags[int(w), int(o)] = (int(gap), stereo == "two")
    assert len(flags) == 116 and len(set(sum(map(list, flags), []))) == 232
    assert sum(g for g, s in flags.values()) == 46 and sum(s and not g for g, s in flags.values()) == 9
    seen = set()
    for t, cs in sorted(tags.items()):
        raw = dict(zip(lines[t], cs, strict=True))
        ids = {id(c): i for i, c in raw.items()}
        base = S.table({dates[t]: S.pieces(cs, bouts[t])})
        down = {}
        for group, a, b in P.clusters(P.screen(cs)[0]):
            for w in group:
                if w.voice != "w":
                    continue
                for o in group:
                    if o.voice == "w" or not -.15 <= (o.start-a)-(w.start-a) < .15:
                        continue
                    key = ids[id(w)], ids[id(o)]
                    seen.add(key)
                    if S.stage(bouts[t], w.start) == "descent":
                        down[key] = flags[key]
        if base:
            assert len(down) == sum(n for _, g, n, _ in base if g)
            free = [k for k, (g, s) in down.items() if not g and not s]
            early = [k for k in free if raw[k[0]].start <= raw[k[1]].start]
            gap_only = [k for k, (g, s) in down.items() if not g]
            print(t, dates[t], len(down), len(free), len(early), len(gap_only), flush=True)
            yield dates[t], raw, bouts[t], (free, early, gap_only)
    assert seen == set(flags)


def rescore(date, raw, bouts, edits):
    cs = raw.copy()
    for i, j in edits:
        w = cs[i]
        marks = sorted(w.clicks + cs.pop(j).clicks)
        gaps = [y-x for x, y in zip(marks, marks[1:])]
        cs[i] = P.Coda(w.tag, "w", marks[0], marks[-1], gaps[0], len(marks), gaps, marks, None)
    rows = S.table({date: S.pieces(list(cs.values()), bouts)})
    return tuple((date, g, sum(o for _, h, o, n in rows if g == h),
                  sum(n for _, h, o, n in rows if g == h)) for g in (1, 0)) if rows else ()


def margin(rows, q):
    if not rows:
        return 0.
    (_, _, d, e), (_, _, o, f) = rows
    return d - (d+o)*q*e/(q*e+f)


def search(states, q, omit=None):
    # Minimize the conditional score at q at each total cost.
    best = {0: (0., (), ())}
    for date, options in states.items():
        if date == omit:
            continue
        new = {}
        for edits, rows in options.items():
            for k, (score, path, data) in best.items():
                size = k + len(edits)
                trial = score + margin(rows, q), path + edits, data + rows
                if size not in new or trial < new[size]:
                    new[size] = trial
        best = new
    for k in sorted(best):
        value, path, data = best[k]
        assert abs(value) > 1e-10
        if value < 0:
            return k, path, data, best[k-1][0], value
    return None


def show(label, result):
    if not result:
        print(label, "unreachable")
        return
    k, path, data, before, after = result
    print(label, k, "margin %.6f -> %.6f ratio %.6f" % (before, after, S.ratio(data)),
          " ".join(f"{i}/{j}" for i, j in path))


def main(root):
    print("tag date descent free wearer-first gap-only")
    panel = list(load(root))
    assert len(panel) == 7
    cache = {}
    for date, raw, bouts, sets in panel:
        free = sets[2]
        cache[date] = {edits: rescore(date, raw, bouts, edits)
                       for k in range(len(free)+1) for edits in combinations(free, k)}
        print(date, "down/other", " ".join(f"{o}/{n:.6f}" for _, _, o, n in cache[date][()]),
              "states", len(cache[date]), "lost", sum(not rows for rows in cache[date].values()))
    base = sum((v[()] for v in cache.values()), ())
    S.show("original", base, spread=False)
    for mode, name in enumerate(("primary", "wearer-first", "gap-only", "protect March 31")):
        print(name)
        states = {}
        for date, _, _, sets in panel:
            allowed = sets[mode % 3] if mode != 3 or date != "31-03-2015" else []
            states[date] = {k: v for k, v in cache[date].items() if set(k) <= set(allowed)}
        show("below 2.20", search(states, 2.2))
        show("at most one", search(states, 1))
        for date in states:
            show("at most one without " + date, search(states, 1, date))


if __name__ == "__main__":
    main(sys.argv[1])
