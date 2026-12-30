"""Date removal including all training fits. See date-plan.md and dates.md."""
from collections import defaultdict
from math import exp, expm1
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enclose import cdf, ticks
from middle import Window, up, S, generate, readers, setup
from middle_check import Fit


def independent(t, r, w, check):
    # When both clocks are still pending, C is first with probability
    # v/(u+v) among first arrivals in this constant-rate piece.
    old = (0, 0)
    risk = lo = hi = 0
    x = value = 0.
    for a, b, u, v in zip(t, t[1:], *r):
        if a >= 3:
            break
        assert b <= 3
        i, j = ticks(u), ticks(v)
        if i+j:
            risk += (ticks(b)-ticks(a))*(i+j)
            new = cdf(risk)
            lo += max(0, new[0]-old[1])*j//(i+j)
            hi += up((new[1]-old[0])*j, i+j)
            old = new
            step = (b-a)*(u+v)
            value += exp(-x)*(-expm1(-step))*v/(u+v)
            x += step
    low, high = lo*S//w.d[1], up(hi*S, w.d[0])
    assert low-100 <= S*value/check.d <= high+100
    return low, high


def scores(t, r):
    w, check = Window(t, r), Fit(t, r)
    out = []
    for eps in (0, S):
        a, b = w.sharp(eps)
        low, high = a*S//w.d[1], up(b*S, w.d[0])
        assert low-100 <= S*check.early(eps/S) <= high+100
        out.append((low, high))
    out.append(independent(t, r, w, check))
    return out


def sum_by_date(day):
    count = [0, 0]
    mean = [0, 0]
    for cases in day.values():
        l = sum(row[0] for row in cases)
        h = sum(row[1] for row in cases)
        count[0] += l
        count[1] += h
        mean[0] += l//len(cases)
        mean[1] += up(h, len(cases))
    return count, (100*mean[0]//len(day), up(100*mean[1], len(day)))


def overview(both):
    # Both readers must have the same strict sign for a verdict.
    lo = min(pair[0] for pair in both)
    hi = max(pair[1] for pair in both)
    assert hi-lo < S//100000
    return f"{lo//10**9/1e6:.6f}..{up(hi,10**9)/1e6:.6f}"


def trial(study, q, omit, hist, cases, at_line):
    from score import rates
    keep = set(study.dates)-{omit}
    clocks = {tag: q.train(tag, [r for r in hist if r[0][:3] in keep],
                           [r for r in cases if r[0][:3] in keep])
              for tag in q.VIEWS if tag[:3] in keep}
    day = [[defaultdict(list) for _ in range(3)] for _ in range(2)]
    n = y = 0
    for k in study.cases:
        if not k.cue or k.date not in keep:
            continue
        tag, _, cue, active, wait, outcome, _ = at_line[k.line]
        event = int(k.y and k.next.t <= k.t+4)
        assert cue and tag == k.tag[2:] and k.y == outcome
        assert event == int(outcome and wait <= 3)
        n += 1
        y += event
        a = rates(k, study.clocks(k.date, omit))
        t, r, _ = q.curves(active, clocks[tag])
        for results, data in zip(day, (a, (t, r.T))):
            for by_date, (low, high) in zip(results, scores(*data)):
                by_date[k.date].append((low-S*event, high-S*event))
    if omit is None:
        assert (n, y) == (266, 41)
    assert all(set(g) == keep for row in day for g in row)
    rows = [[sum_by_date(d) for d in reader] for reader in day]
    intervals = [overview(pair) for col in zip(*rows) for pair in zip(*col)]
    print(omit or 'all', n, y, *intervals, flush=True)


def run(args, temp, name):
    from score import P
    rows = list(readers(args, temp, name))
    q = rows[-1][2]
    original, _ = P.read_s19a(temp)
    P.mark_disputed(original)
    study = P.Study([v for v in original if v.tag in P.FIRST])
    hist, cases = q.choices(temp)
    at_line = {r[1]: r for r in cases}
    assert len(at_line) == len(cases) == len(study.all)
    assert len(study.dates) == 13 and set(study.dates) == {v[:3] for v in q.VIEWS}
    print(name, "omit n early gap0_count gap0_date_pp gap1_count gap1_date_pp ind_count ind_date_pp")
    for omit in [None]+list(study.dates):
        trial(study, q, omit, hist, cases, at_line)


if __name__ == "__main__":
    args = setup()
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            if name in ("both", "s01-time"):
                run(args, temp, name)
