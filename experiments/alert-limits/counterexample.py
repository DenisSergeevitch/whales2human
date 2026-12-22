"""In-memory S01 stress witness. Never writes a modified source table."""
from fractions import Fraction as F
from itertools import accumulate, pairwise
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import DAYS, SEC, forecasts, groups, load, panel, score, write
from refit import WINNER
from steps import best, FIX


def scale(intervals, duration):
    clock = [round(F(t*duration, sum(intervals))) for t in accumulate(intervals, initial=0)]
    gaps = tuple(b-a for a, b in pairwise(clock))
    assert min(gaps) > 0 and sum(gaps) == duration
    return gaps


def witness(source, out):
    recs = load(source)
    old, issued, original_audit = panel(recs)
    calls = {c.row: c for v in recs.values() for c in v}
    edits = []
    for r in old:
        flip = int(r.ids[4] in WINNER)
        if flip == r.y:
            continue
        c, prev = calls[r.ids[4]], calls[r.ids[2]]
        span = round(F(3, 4)*prev.span) if flip else prev.span
        after = scale(c.gaps[:2], span)+scale(c.gaps[2:], sum(c.gaps)-span)
        changed = c._replace(gaps=after)
        assert c.end == changed.end and len(after) == len(c.gaps)
        calls[c.row] = changed
        edits.append(dict(target=c.row, old_y=r.y, new_y=flip,
                          before_ms=c.span*1000/SEC, synthetic_ms=span*1000/SEC))
    new, later, audit = panel({rec: [calls[c.row] for c in v] for rec, v in recs.items()})
    assert issued.keys() == later.keys() and original_audit == audit
    print("changed issued inputs", [(ids, issued[ids], later[ids]) for ids in issued if issued[ids] != later[ids]])
    assert new == [r._replace(y=int(r.ids[4] in WINNER)) for r in old]
    assert len(edits) == 8
    write(out/"witness.csv", edits)
    full = list(forecasts(new))
    peak, v, _ = best(full)
    print("witness peak", float(peak), float(v))
    trials = []
    for name, step in (("protocol", FIX), ("hindsight", peak)):
        by_day = groups(full, lambda f: f[0].day)
        wins = sum(score(block, step)[2] > 0 for block in by_day.values())
        print(name, "wins", wins)
        for tag in ["none", "overlap", *DAYS]:
            subset = [r for r in new if r.day != tag and (tag != "overlap" or not r.overlap)]
            b, u, g, s = score(list(forecasts(subset)), step)
            trials.append(dict(step=name, omit=tag, n=len(subset), base=b, update=u, gain=g, rotation=s))
    write(out/"synthetic.csv", trials)


if __name__ == "__main__":
    witness(*map(Path, sys.argv[1:]))
