"""Independently rebuild nominal issues using only T-4291's primitive reader."""

import csv
import sys
from fractions import Fraction
from math import isfinite
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "buzz-wait"))
from archive import read


def history(minutes, events, t):
    depths = [d for s, d, ok in minutes if t-240000 < s <= t-60000 and ok]
    if len(depths) != 3 or depths[-1] < 100:
        return
    if not all(map(isfinite, depths)):
        return
    # Throw away the suffix. An interval ongoing at t has no known end.
    rc, bursts = [], []
    for s, e, k in events:
        if s < t:
            (rc if k == "RC" else bursts).append((s, min(e, t)))
    return depths, rc, bursts


def state(a, b, t):
    if not a or not b:
        return
    da, ra, ba = a
    db, rb, bb = b
    if not any(end > t-60000 for _, end in ra):
        return
    start = t
    for s, e in sorted(rb, reverse=True):
        if e >= start:
            start = s
    if t-start < 5000 or any(e > t-10000 for _, e in bb):
        return
    sa = [s for s, _ in ba if s >= t-180000]
    sb = [s for s, _ in bb if s >= t-180000]
    if any(abs(x-y) <= 2000 for x in sa for y in sb):
        return
    dz = db[-1] - db[0]
    phase = (dz > 30) - (dz < -30)
    last_end = max([t-180000] + [e for _, e in bb])
    z = (da[-1], db[-1], min(t-start, 180000), t-last_end)
    recent = any(0 < t-e <= 30000 for _, e in ba)
    stale = any(120000 < t-e <= 150000 for _, e in ba)
    return phase, z, recent, stale


def prediction(prior, now):
    n, k = len(prior), sum(v[-1] < 30000 for v in prior)
    pooled = Fraction(k+2, n+4)
    yield n
    yield k
    yield float(pooled)
    for j in (2, 3):
        groups = [[v[-1] < 30000 for v in prior if v[j] == c] for c in (0, 1)]
        off, on = [Fraction(sum(g)+1, len(g)+2) for g in groups]
        q = (on if now[j] else off) if all(groups) and on > off else pooled
        yield float(q)


def insertion_test(t, u, age, bursts, limit, wait):
    # Keep the existing record. Would a 1 ms burst at u+h make the
    # last-ten-seconds or last-buzz-age condition fail at t?
    ends = [e for s, e, k in bursts if k == "BUZZ" and s < t]
    for h in {0, limit-1, limit, 29999, wait}:
        if 0 <= h < 30000:
            last = max([u+h+1, *ends])
            allowed = t-last >= 10000 and abs(min(180000, t-last)-age) <= 60000
            assert allowed == (h < limit), (t, u, age, h, limit)


def check_direction(m, e, i, j, rows):
    first = m[j][0][0]
    past, used, kept, earlier = {}, set(), 0, 0
    no_copy, whole = 0, 0
    for t in range(first, first + 60000*len(m[j]), 30000):
        now = state(history(m[i], e[i], t), history(m[j], e[j], t), t)
        if not now:
            continue
        row = rows.pop((i, j, (t-first)//1000))
        assert tuple(map(int, (row["recent"], row["stale"]))) == now[2:]
        wait = min([30000] + [s-t for s, _, k in e[j] if k == "BUZZ" and s >= t])
        complete = all(sum(max(0, min(t+30000, s+60000) - max(t, s))
                           for s, _, ok in m[tag] if ok) == 30000 for tag in (i, j))
        assert row["wait_ms"] == (str(wait) if complete else "")
        distances = {}
        for u, previous in past.items():
            if now[0] != previous[0] or t-u > 900000:
                continue
            d = [abs(x-y)/r for x, y, r in zip(now[1], previous[1], (100, 100, 30000, 60000))]
            if max(d) <= 1:
                distances[u] = sum(d)
        prior = [past[u] for u in distances if past[u][-1] is not None]
        fields = ("n", "k", "pooled", "now", "old")
        assert list(prediction(prior, now)) == [float(row[k]) for k in fields]
        past[t] = (*now, wait if complete else None)
        candidates = [u for u in distances if not past[u][2] and u not in used]
        if not now[2] or not candidates:
            assert not row["control_s"]
            continue
        u = min(candidates, key=lambda x: (distances[x], -x))
        used.add(u)
        y = past[u][-1]
        if not complete or y is None:
            assert not row["control_s"]
            continue
        age = past[u][1][-1]
        matched = ("control_s", "control_ms", "age_ms")
        assert ((u-first)//1000, y, age) == tuple(int(row[k]) for k in matched)
        limit = int(row["limit_ms"])
        assert 0 <= limit <= 30000
        insertion_test(t, u, age, e[j], limit, wait)
        # Recount by directly moving each observed start to the earlier window.

        def allowed(h):
            return h < 30000 and t-(u+h+1) >= 10000 and t-(u+h+1) >= age-60000

        kept += allowed(wait)
        earlier += allowed(y)
        assert allowed(y) == (y < 30000)
        # Post-score check by transplanting the actual interval into B's
        # history, then asking the eligibility and age rules again.
        if allowed(wait):
            durations = [v-s for s, v, k in e[j] if k == "BUZZ" and s == t+wait]
            for step, d in enumerate((1, min(durations))):
                altered = e[j] + [(u+wait, u+wait+d, "BUZZ")]
                trial = state(history(m[i], e[i], t), history(m[j], altered, t), t)
                ok = trial is not None and abs(trial[1][-1] - age) <= 60000
                if step == 0:
                    no_copy += ok
                else:
                    whole += ok
    return len(past), len(used), kept, earlier, no_copy, whole


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    minutes, events = read(sys.argv[1])
    # No positive-duration BUZZ? on this pinned panel. Stop if that changes.
    assert not any(k == "BUZZ?" for es in events.values() for _, _, k in es)
    with open(sys.argv[2], encoding="utf-8", newline="") as src:
        data = list(csv.DictReader(src))
    rows = {(r["A"], r["B"], int(r["issue_s"])): r for r in data}
    assert len(rows) == len(data)
    directions = [("199a", "199b"), ("199b", "199c"), ("199c", "199a")]
    for pair in ("182a 182b", "186a 186b", "244a 245a", "255b 255c", "259a 259b"):
        a, b = pair.split()
        directions.extend([(a, b), (b, a)])
    checks = [check_direction(minutes, events, a, b, rows) for a, b in directions]
    assert not rows
    print("verified issues, matches, retained starts, controls, copy screen, whole marks:",
          *map(sum, zip(*checks)))
