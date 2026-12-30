"""Context extension of T-4240. Pass DATA and optionally --rows."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import log2
from pathlib import Path
import runpy
from statistics import mean
import sys

folder = Path(__file__).parent
src = runpy.run_path(str(folder / "check.py"))
ticks, clip = src["ticks"], src["category"]


@dataclass(frozen=True)
class Case:
    tag: str
    rec: str
    line: int
    context: str
    previous: int
    cue: int
    target: int
    history: float

    @property
    def day(self):
        return self.tag[:3]


selected = {}
cases = []
totals = Counter()
for (tag, rec), (own, _, clicks) in src["groups"].items():
    for index, (t, q, _) in enumerate(own):
        if not index:
            continue
        p = own[index-1][1]
        left = max(s for s in ticks[p] if s < t)
        if t-left > 30:
            continue
        totals[tag[:3]] += 1
        cue = max((x for x in clicks if left < x[0] < t), default=None)
        if cue is None:
            continue
        past = [clip(sum(s < t for s in ticks[j])) for start, j, _ in own[:index]
                if start >= t-60]
        stable = len(past) >= 2 and past[-1] == past[-2]
        recent = t-cue[0] <= cue[0]-left
        key = ("stable" if stable else "other") + ("-recent" if recent else "-early")
        y = src["classes"][q]
        selected[q] = cue[1]
        cases.append(Case(tag, rec, q, key, past[-1], cue[2], y,
                          (1+past.count(y))/(6+len(past))))
assert sum(totals.values()) == 991 and len(cases) == 547
keys = sorted({r.context for r in cases})


def fit(rows, base, signal, direct=False):
    # The terms outside the fitted cell cancel. Rows retain full date denominators.
    pairs = [(base(r), signal(r), totals[r.day]) for r in rows]
    if direct:
        def score(i):
            return sum(log2(((20-i)*p+i*h)/20)/n for p,h,n in pairs)
    else:
        def score(i):
            return sum(log2(1+i/20*(h/p-1))/n for p,h,n in pairs)
    return max(range(20), key=score)/20


def evaluate(days, fixed=False, direct=False, verbose=False):
    results = defaultdict(list)
    by_key = defaultdict(list)
    for day in sorted(days):
        train = [r for r in cases if r.day in days and r.day != day]
        test = [r for r in cases if r.day == day]
        cells = {k: [r for r in train if r.context == k] for k in keys}
        rep = {k: .5 if fixed else fit(rows, lambda r:r.history,
                                      lambda r:r.previous == r.target, direct)
               for k, rows in cells.items()}

        def base(r):
            u = rep[r.context]
            return u*(r.previous == r.target)+(1-u)*r.history

        def copy(r):
            return r.cue == r.target

        shared = fit(train, base, copy, direct)
        weights = {k: fit(rows, base, copy, direct) for k, rows in cells.items()}
        pool = defaultdict(list)
        for r in test:
            pool[r.tag,r.rec,r.context,r.previous].append(r.cue)
        if verbose:
            print("weights",day,shared,rep,weights)
        for r in test:
            cues = pool[r.tag,r.rec,r.context,r.previous]
            w = weights[r.context]
            p = base(r)

            def gain(weight, cue):
                return log2(((1-weight)*p+weight*(cue == r.target))/p)

            g = gain(w,r.cue)
            shifted = mean(gain(w,c) for c in cues)
            results[day].append((g,gain(shared,r.cue),shifted))
            by_key[r.context].append((copy(r),g,len(set(cues)) > 1))
            if verbose and "--rows" in sys.argv:
                print("case",day,r.line,r.context,r.previous,r.cue,r.target,p,w,g)
    if verbose:
        for k, items in sorted(by_key.items()):
            hits,gains,movable = zip(*items)
            print(k,len(items),sum(hits),mean(gains),sum(movable))
    daily = []
    for day in sorted(days):
        scores = [sum(x)/totals[day] for x in zip(*results[day])]
        if verbose:
            print(day,totals[day],len(results[day]),*scores)
        daily.append(scores)
    if verbose:
        print("pooled",sum(x[0] for rows in results.values() for x in rows)/sum(totals.values()))
    return tuple(map(mean,zip(*daily)))


days = set(totals)
main = evaluate(days, verbose=True)
print("adaptive",main)
print("fixed",evaluate(days, fixed=True))
for day in sorted(days):
    print("omit",day,evaluate(days-{day}))

# Independent floating timestamp reconstruction from T-3378.
audit = runpy.run_path(str(folder / "audit.py"))
calls, _ = audit["parent"]["read"](Path(sys.argv[1]))
sections = defaultdict(list)
for call in calls:
    sections[call.tag,call.section].append(call)
check = {}
for rows in sections.values():
    stream = [m for r in rows for m in audit["marks"](r)]
    own = sorted((r for r in rows if r.focal),key=lambda r:(r.start,r.row))
    for q in own:
        t = q.start
        _, features = audit["inputs"](stream,t,0)
        if not features or not features[1]:
            continue
        p,a,h = features
        last = {m.row:m for m in stream if m.focal and t-60 <= m.start and m.time < t}
        ordered = sorted(last.values(),key=lambda m:(m.start,m.row))
        stable = len(ordered)>1 and ordered[-2].label == p.label
        assert selected[q.row] == a.row
        check[q.row] = (stable,2*a.time >= t+p.time,p.label,a.label,q.label,
                        (h[q.label]+1)/(h.total()+6))
assert check == {r.line:(r.context.startswith("stable"),r.context.endswith("recent"),
                         r.previous,r.cue,r.target,r.history) for r in cases}
assert all(abs(a-b)<1e-12 for a,b in zip(main,evaluate(days,direct=True)))
print("verified",len(check))

# Post hoc only. No fitted forecast receives a final A class.
diagnostic = defaultdict(Counter)
for r in cases:
    final = src["classes"][selected[r.line]]
    if final != r.cue:
        assert ticks[selected[r.line]][-1] >= ticks[r.line][0]
    visible_hit = r.cue == r.target
    final_hit = final == r.target
    for date in (r.day, "all"):
        diagnostic[date,r.context.split("-")[1]].update(
            n=1, changed=int(final != r.cue), visible=int(visible_hit),
            final=int(final_hit), gained=int(final_hit and not visible_hit),
            lost=int(visible_hit and not final_hit))
for key, counts in sorted(diagnostic.items()):
    print(*key, dict(counts))
