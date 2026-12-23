"""T-934. Fixed forecasts, absolute error. See experiments/README.md for pins."""
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import third_gap as tg

PINS = {
    "return_time.py": "f22e780e730770389ba0453321699dfbbe707851b5fd468a6318103b2cad69f1",
    "opening_contour.py": "290cf9c524f4a035a0fd4203745d8c308797ad4122a7f1a1f306b8134d9cab83",
    "timely.py": "2009514d69f1eca9b433388827ad75402d3e3835e800f83546399a877171b4b2",
    "beam-pace.md": "d17756e7a28cb45a35526e3abf4542d15312918617528667b767306fd0ede973",
}


def report(name, rows, full=True):
    # Columns: date, target, control error, updated error, max saving.
    groups = defaultdict(list)
    assert len({r[1] for r in rows}) == len(rows)
    for day, _, b, a, cap in rows:
        assert abs(b-a) <= cap + 1e-12
        groups[day].append((b, a, cap))
    daily = {d: tuple(map(mean, zip(*v))) for d, v in sorted(groups.items())}
    b, a, m = map(mean, zip(*daily.values()))
    print(name, len(rows), len(groups), "base updated gain cap",
          *(f"{float(x):.9f}" for x in (b, a, b-a, m)))
    if full:
        for d, (b, a, cap) in daily.items():
            omit = mean(v[2] for day, v in daily.items() if day != d)
            print(d, len(groups[d]), "gain cap omit-fixed",
                  *(f"{float(x):.9f}" for x in (b-a, cap, omit)))
        for pick in (min, max):
            d, row, b, a, _ = pick(rows, key=lambda r: r[2]-r[3])
            print("example", d, row, float(b), float(a))
    return float(m)


def contour(oc, csv):
    cases, stats = oc.sample(*oc.parse(csv, False), "primary")
    print("364 selection", stats)
    assert len(cases) == 65
    print("reused as earlier B", len({c.rows[-1] for c in cases} & {c.rows[1] for c in cases}))
    for drop in [None, *sorted({c.day for c in cases})]:
        kept = [c for c in cases if c.day != drop]
        errors, (b, a, _), _ = oc.score(kept, verify=True)
        assert max(abs(a)) < 1
        rows = [(c.day, c.rows[-1], e[1], e[2], abs(p-q))
                for c, e, p, q in zip(kept, errors, b, a, strict=True)]
        report(f"364 drop={drop}", rows, drop is None)
    # Counterexample to extending a frozen bound to arbitrary refits.
    toy = [replace(c, truth=c.features[-1]) for c in cases]
    e, (b, a, _), _ = oc.score(toy, verify=True)
    report("364 synthetic perfect copying, refit", [
        (c.day, c.rows[-1], r[1], r[2], abs(u-v))
        for c, r, u, v in zip(toy, e, b, a, strict=True)], False)


def returns(rt, csv):
    clips, disputes = rt.read(csv)
    counts = Counter()
    events = [e for clip in clips.values() for e in rt.opportunities(clip, disputes, counts)]
    print("23 selection", counts)
    rows = []
    for day in sorted({e.day for e in events}):
        train = [e for e in events if e.day != day]
        fits = [rt.fit(train, k) for k in (6, 7)]
        for e in events:
            if e.day == day:
                b, a = [np.clip(np.dot(e.x[:len(w)], w)+c, 0, 8) for w, c in fits]
                rows.append((day, e.rows[-1], 1000*abs(b-e.wait),
                             1000*abs(a-e.wait), 1000*abs(a-b)))
    assert len(rows) == 83
    report("23", rows)


def timely(tm, path):
    pool, tests = tg.screen(tg.read(path))
    assert (len(pool), len(tests)) == (849, 293)
    base = tg.baseline(pool, tests)
    rows, groups = [], defaultdict(lambda: defaultdict(list))
    for r in tests:
        if r.ratio is None or r.lead < 20*tm.MS:
            e = tm.error(r, base)
            rows.append((r.b.tag, r.b.key, e, e, F(0)))
        else:
            groups[r.b.rec][r.a].append(r)
    for uses in groups.values():
        # Keep the original matching margins. Average losses, never forecasts.
        def limit(a):
            deadline = min(r.b.clicks[2] for r in uses[a]) - 20*tm.MS
            return F(2*(deadline-a.clicks[2]), sum(a.gaps[:2]))
        slots = sorted(uses, key=lambda a: (limit(a), a.key))
        ratios = list(map(tm.ratio, slots))
        matrix, _ = tm.marginals(list(map(limit, slots)), ratios)
        for i, a in enumerate(slots):
            for r in uses[a]:
                def forecast(v):
                    p = round(base[r.b.key]*tm.MS)
                    t = F(sum(r.b.gaps[:2]), 2)*min(tm.HIGH, max(tm.LOW, v))
                    return min(500*tm.MS, (3*p+t)/4)/tm.MS
                predictions = list(map(forecast, ratios))
                losses = [tm.error(r, base, v) for v in ratios]
                control = sum(w*e for w, e in zip(matrix[i], losses))
                cap = sum(w*abs(q-predictions[i]) for w, q in zip(matrix[i], predictions))
                rows.append((r.b.tag, r.b.key, control, losses[i], cap))
    report("390", rows)


def beam(page):
    # Published UTC counts after the waveform test. No access to raw audio needed.
    daily, negative = {}, {}
    for line in page.read_text().splitlines():
        if not line.startswith(("| Jul ", "| Aug ", "| Oct ", "| Nov ")):
            continue
        d, _, _, n, w, h, _, b, a = [v.strip() for v in line.strip("|").split("|")]
        if not int(n):
            continue
        n, w, h = map(int, (n, w, h))
        daily[d] = n, w, F(28*w, n)
        # Upper bound on total loss increases. Allow rounding at both ends.
        negative[d] = min(28*(w-h), 28*h - n*(F(b)-F(a)-F(".001")))
        print(d, n, w, "count cap", float(daily[d][2]))
    n, w, caps = zip(*daily.values())
    assert (len(n), sum(n), sum(w), max(w)) == (12, 480, 19, 7)
    omit = [(sum(caps)-c)/11 for c in caps]
    print("423 count cap, omit range", mean(caps), *map(float, (mean(caps), min(omit), max(omit))))
    # Opposite minus Shared constrains the original displacement (see report).
    loss = mean(negative[d]/daily[d][0] for d in daily)
    tight = F("77.573") - F("77.360") + F(".001") + 2*loss
    print("423 tighter cap, omit bound", float(tight), float(tight*12/11))
    # Row-weight sensitivity. Opposite + Shorten - 2*Shared is nonnegative.
    excess = F("77.573") + F("77.182") - 2*F("77.360") + F(".002")
    pooled = F("56.769") - F("56.649") + F(".001")
    pooled += (len(n)*max(n)*excess + 2*sum(negative.values()))/sum(n)
    print("423 pooled count cap, tighter", float(F(28*sum(w), sum(n))), float(pooled))


if __name__ == "__main__":
    root, src = map(Path, sys.argv[1:])
    for name, h in PINS.items():
        if hashlib.sha256((src/name).read_bytes()).hexdigest() != h:
            raise ValueError("Wrong source revision for "+name)

    def load(name):
        return SimpleNamespace(**runpy.run_path(str(src/name)))

    csv = root/"S01/sperm-whale-dialogues.csv"
    contour(load("opening_contour.py"), csv)
    returns(load("return_time.py"), csv)
    timely(load("timely.py"), root/"S19A/dswp-2014-2016-retagged-maor-2025.csv")
    beam(src/"beam-pace.md")
