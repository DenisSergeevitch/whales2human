"""Post hoc. Change only the clock, keeping the comparison rows fixed."""
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from score import Data, FORK, S, delta, fmt, pairs


def run(root):
    d = Data(root)
    rows = d.entries()
    panel = [(c, rr) for c, rr in pairs(rows) if rr]
    print("starts, blocks, tags, wearers, dates")
    for group in [rows, [r for r in rows if r.third]]:
        print(len(group), len({r.block for r in group}), len({r.b.tag for r in group}),
              len({r.who for r in group}), len({r.day for r in group}))
    for c, rr in pairs(rows, local=True, test="any"):
        if c.who == FORK:
            print(c.day, "local k", c.k, "vs", sorted(r.k for r in rr))
            print("next marks through wearer in 12 s")
            for r in d.blocks[c.block]:
                if c.t < r.start <= c.t+12*S:
                    role = {d.slot[c.a.line]: "earlier", d.slot[c.x.line]: "entrant"}
                    print(fmt(F(r.start-c.t, S)), "B" if r.focal else role[d.slot[r.line]])
                    if r.focal:
                        break
    seq = list(check.decisions(list(check.blocks(root))))
    dec = {c.x.line: c for c in seq}
    shifted = {c.x.line: {r.x.line for r in rr} for c, rr in pairs(d.entries(move=True))}
    wait, left = {}, {}
    for c, rr in panel:
        ids = {r.x.line for r in rr}
        assert ids == {r.x.line for r in check.candidates(dec[c.x.line], seq)}
        other = shifted[c.x.line]
        print(c.day, "R kept lost added", len(ids & other), len(ids-other), len(other-ids))
        for r in [c]+rr:
            w = d.value(r, "wait")
            twin = dec[r.x.line]
            independent = check.outcomes(twin, 12)
            assert w == (independent[2] if independent else None)
            rem = F(r.b.end-r.t, S)
            assert r.b.complete and 0 < rem < 4
            inside = [q.focal for q in d.blocks[r.block] if r.t < q.start <= r.b.end]
            assert all(f == 0 for f in inside)
            print(" C" if r.third else " R", "remaining", fmt(rem), "other starts",
                  len(inside), "capped", fmt(w))
            for k, h in [("two", 2), ("Y", 4), ("six", 6), ("eight", 8), ("end", 4)]:
                v = d.value(r, k)
                second = check.outcomes(twin, h, k == "end")
                assert v == (second[0] if second else None)
                assert v == (int(w <= h+(rem if k == "end" else 0)) if w is not None else None)
            if w is not None:
                wait[r], left[r] = w, rem
    assert len({c.day for c, _ in panel}) == len(panel)
    for name, sub in [("all", panel), ("FORK", [(c, rr) for c, rr in panel if c.who == FORK])]:
        fixed = [(c, [r for r in rr if r in wait]) for c, rr in sub]
        assert all(c in wait and rr for c, rr in fixed)
        flat = [r for c, rr in fixed for r in [c]+rr]
        assert len(flat) == len(set(flat))
        for mode, low, high in [("seconds", 2, 8), ("fraction", 0, 1)]:
            end = mode == "fraction"
            cuts = {r: (wait[r]-4)/left[r] if end else wait[r] for r in flat}
            grid = sorted({low, high, 1 if end else 4} |
                          {v for v in cuts.values() if low <= v <= high})
            print(name, mode, "inclusive lower bound, contrast, additions")
            for x in grid:
                change = mean(int(cuts[c] <= x)-mean(F(cuts[r] <= x) for r in rr)
                              for c, rr in fixed)
                if not end:
                    time = check.D(x.numerator)/check.D(x.denominator)
                    assert F(time) == x
                    rebuilt = [(dec[c.x.line], [dec[r.x.line] for r in rr]) for c, rr in fixed]
                    assert change == check.effect(rebuilt, time)[3]
                if x == (0 if end else 4):
                    assert change == delta(d, sub, "Y")
                if end and x == 1:
                    assert change == delta(d, sub, "end")
                print(fmt(x), fmt(change), *[r.b.tag+("-C" if r.third else "-R")
                                             for r in flat if cuts[r] == x])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
