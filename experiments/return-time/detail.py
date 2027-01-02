"""Exploratory breakdown after the planned comparison. No rule changes."""
from dataclasses import replace
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s
from departure import terminal


def keys(rows):
    return {(r.direction, r.tick) for r in rows}


def details(days):
    rows, _ = s.panel(days)
    for shift in (-5, 5):
        other, _ = s.panel(days, shift)
        print("cut", shift, "lost", len(keys(rows)-keys(other)), "added", len(keys(other)-keys(rows)))

    ordered, pred, history, b_only = [], [], [], []
    def own(r):
        # B pressure, B acoustic history, B previous duration terms.
        return replace(r, x=np.r_[r.x[12:27], r.x[30:33]])
    for day, train, test in s.folds(rows):
        ordered.extend(test)
        pred.extend(s.predict(train, test, 'gap')[0])
        history.extend(s.predict(train, test, None)[0])
        b_only.extend(s.predict(list(map(own, train)), list(map(own, test)), None)[0])

    w = s.weights(ordered)
    y = np.array([r.wait for r in ordered])
    back = np.array([r.end-r.tick <= 900 for r in ordered])
    age = np.array([r.gap for r in ordered])
    error = np.abs(y-pred)
    saved = np.abs(y-history)-error
    print("constant 900 MAE", f"{w@(900-y):.5f}", "B features only", f"{w@abs(y-b_only):.5f}")
    print("condition count dates spells returns weight conditional saving contribution seconds")
    for title, hit in [('returned', back), ('capped', ~back), ('under10', age < 10),
                       ('10to30', (age >= 10) & (age < 30)), ('30plus', age >= 30)]:
        pick = [r for r, keep in zip(ordered, hit) if keep]
        mass = w[hit].sum()
        gain = w[hit]@saved[hit]
        print(title, len(pick), len(set(r.day for r in pick)), s.stats(pick)[1],
              sum(back[hit]), f'{mass:.6f}', f'{gain/mass:.5f}', f'{gain:.5f}')

    print("gap >=30 by date, rows, returns, contribution")
    for day in sorted(set(r.day for r in ordered)):
        mask = (age >= 30) & np.array([r.day == day for r in ordered])
        print(day, sum(mask), sum(back[mask]), f'{w[mask]@saved[mask]:.5f}')

    tags = {t.name: t for _, _, _, animals in days for t in animals}
    climbs = {k: terminal(t.z, 10) for k, t in tags.items()}
    recipient = {a.name: b.name for _, _, _, animals in days for a, b in
                 [animals[:2], animals[:2][::-1]]}
    clocks = []
    a_rising = resumed = 0
    unique = {}
    for r in ordered:
        if r.gap < 30:
            continue
        a, b = tags[r.direction], tags[recipient[r.direction]]
        u = r.tick + (b.offset-a.offset)//s.US - 15
        last_tick = (a.t[a.t.searchsorted(u*s.US, 'right')-1] // s.US)
        a_rising += int(a.z[last_tick-10] - a.z[last_tick] >= 5)
        resumed += int(a.t.searchsorted(r.tick*s.US + b.offset - a.offset, 'right')
                       > a.t.searchsorted(u*s.US, 'right'))
        key = (a.name, a.t[a.t.searchsorted(u*s.US, 'right')-1])
        a_final = climbs[a.name].get(a.beg[last_tick])
        b_final = climbs[b.name].get(r.start)
        unique.setdefault(key, []).append((
            a.z[last_tick-10] - a.z[last_tick] >= 5,
            a_final is not None, a_final is not None and a_final[0] <= last_tick,
            b_final is not None, b_final is not None and 0 < b_final[0]-r.tick <= 120))
        if b_final is None:
            continue
        onset = b_final[0]
        last = u-r.gap+(a.offset-b.offset)/s.US
        clocks.append([onset-r.tick, onset-last])
    delta = np.asarray(clocks)
    print("with terminal climb in same spell", len(clocks), "by decision", sum(delta[:, 0] <= 0),
          "by last mark", sum(delta[:, 1] <= 0), "next 120s",
          sum((delta[:, 0] > 0) & (delta[:, 0] <= 120)))


    print("A rising >=5m before last mark", a_rising, "A resumed by decision", resumed)
    print("earliest crossing s", min(y))
    print("unique last marks", len(unique), "A rising, A classified, A already on final rise,"
          " B classified, B starts within 120s",
          *np.sum([np.any(v, axis=0) for v in unique.values()], axis=0))
    print("RMSE base and fresh", *(f'{np.sqrt(w@((y-p)**2)):.5f}' for p in (history, pred)))
    own_score = s.score(list(map(own, rows)))
    print("B features only, MAE history and fresh", *(f'{own_score[:, j].mean():.5f}' for j in (1, 3)))
    for cap in (600, 300):
        shorter = [replace(r, wait=min(r.wait, cap)) for r in rows]
        err = []
        for day, train, test in s.folds(shorter):
            target = np.array([r.wait for r in test])
            err.append([s.weights(test)@abs(target-s.predict(train, test, extra)[0].clip(0, cap))
                        for extra in (None, 'gap')])
        print("cap", cap, "MAE base and fresh", *(f'{v:.5f}' for v in np.mean(err, axis=0)))


if __name__ == '__main__':
    details(s.load(sys.argv[1]))
