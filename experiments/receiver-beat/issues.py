"""Make one prediction row per overdue B mark. Grade and inspect the witness separately."""
from collections import Counter

import numpy as np

from directions import FS, MS, cones, copied, link, separated

OWN = "period recent spread level change angle prior_size overdue fraction".split()
SHARED = "sav wil density active activity strength nearest projected".split()
GATE = 32 * MS


def near(times, t, radius=GATE):
    i = times.searchsorted(t - radius)
    j = times.searchsorted(t + radius, side="right")
    return range(i, j)


def elapsed(cone):
    """For each mark use the five completed gaps and the preceding grades only."""
    t = cone.marks.t
    gap = np.diff(t)
    five = np.lib.stride_tricks.sliding_window_view(gap, 5)
    p = np.sort(five, axis=1)[:, 2]
    error = abs(five - p[:, None]).max(axis=1)
    reg = (five.min(1) >= 5600) & (five.max(1) <= 19200) & (5 * error <= p)
    # First five marks cannot carry a period.
    regular = np.r_[np.zeros(5, bool), reg]
    periods = np.r_[np.zeros(5, int), p]
    past = regular[:-1] & (5 * gap >= 8 * periods[:-1])
    doubles = past & (5 * gap >= 9 * periods[:-1]) & (5 * gap <= 11 * periods[:-1])
    return regular, periods, np.r_[0, past.cumsum()], np.r_[0, doubles.cumsum()]


def inputs(raw, h, group, counts):
    """Compute features without using any grades at or beyond this issue."""
    if len(group) < 2:
        return
    history = raw.window(h - 30 * FS, h)
    density = np.count_nonzero(history.quality & history.fit)
    for k, B in enumerate(group):
        peers = []
        for j, A in enumerate(group):
            if k == j:
                continue
            if not separated(A, B):
                counts["angle_veto"] += 1
            elif copied(A, B):
                counts["copy_veto"] += 1
            else:
                peers.append((j, A))
        marks, times = B.marks, B.marks.t
        regular, periods, prev, returned = elapsed(B)
        for i in range(B.n, times.searchsorted(h + 10 * FS)):
            counts["anchors"] += 1
            if not peers:
                counts["no_peer"] += 1
                continue
            if not regular[i]:
                counts["irregular"] += 1
                continue
            b, p = times[i], periods[i]
            if i + 1 < len(times) and 5 * (times[i+1] - b) < 8 * p:
                counts["not_due"] += 1
                continue

            active, levels, aims, angles = [], [], [], []
            for j, A in peers:
                t = A.marks.t
                lo = t.searchsorted(b - 5 * FS)
                hi = t.searchsorted(b, side="right")
                if hi - lo < 3 or b - t[hi - 1] > 2 * FS:
                    continue
                active.append(j)
                levels.extend(A.marks.level[lo:hi])
                age = b + p - t[hi - 1]
                aims.append(abs(age - max(1, round(age / A.median)) * A.median))
                angles.append(np.rad2deg(np.arccos(np.clip(B.centre @ A.centre, -1, 1))))
            if not active:
                counts["inactive"] += 1
                continue

            due = b + p

            def flag(at):
                return min(((abs(a - at), a, j, group[j].marks.row[q])
                            for j in active for q in near(group[j].marks.t, at)
                            for a in [group[j].marks.t[q]]), default=None)

            c = flag(due)
            counts["issued"] += 1
            yield dict(h=h // FS, B=k, seed=B.seed, anchor=marks.row[i], b=b, p=p,
                       period=p / FS, recent=(b - times[i-1]) / p,
                       spread=max(abs(np.diff(times[i-5:i+1]) - p)) / p,
                       level=marks.level[i], change=marks.level[i] - marks.level[i-5:i].mean(),
                       angle=np.rad2deg(np.arccos(np.clip(marks.u[i] @ B.centre, -1, 1))),
                       prior_size=B.n, overdue=prev[i], fraction=(returned[i]+1)/(prev[i]+2),
                       density=density, active=len(active), activity=len(levels),
                       strength=np.mean(levels), nearest=min(angles), projected=min(aims) / FS,
                       C=int(c is not None), early=int(flag(due - 100 * MS) is not None),
                       late=int(flag(due + 100 * MS) is not None), G=int(bool(near(raw.t, due))),
                       A=c[2] if c else -1, a=c[1] if c else -1,
                       arow=c[3] if c else -1, aseed=group[c[2]].seed if c else -1)


def grade(r, group):
    m = group[r["B"]].marks
    i = m.t.searchsorted(r["b"], side="right")
    if i == len(m.t):
        return dict(y=0, outcome="absent", next_row=-1, gap=-1)
    gap, p = m.t[i] - r["b"], r["p"]
    if 5 * gap < 8 * p:
        raise ValueError("Target inside history")
    hit = int(9 * p <= 5 * gap <= 11 * p)
    return dict(y=hit, outcome="on" if hit else "early" if 5*gap < 9*p else "late",
                next_row=m.row[i], gap=gap)


def witness(r, links):
    """The other recording is never used to select or predict an overdue return."""
    out = dict(linked=0, lag=0, anchor_seen=0, first=0, before=0, after=0,
               minus=0, plus=0, wrow=-1, residual=0, both=0, lag_a=0,
               wa=0, projected_close=0, reverse=0, a_error=0, w_arow=-1)
    if r["B"] not in links:
        return out
    B, lag = links[r["B"]]
    due = r["b"] + r["p"] + lag
    t = B.marks.t
    out.update(linked=1, lag=lag, anchor_seen=len(near(t, r["b"] + lag, 8 * MS)))
    for field, offset in zip(("first", "before", "after", "minus", "plus"), (0,-100,100,-8,8)):
        out[field] = len(near(t, due + offset * MS))
    if out["first"]:
        q = min(near(t, due), key=lambda x: abs(t[x] - due))
        out.update(wrow=B.marks.row[q], residual=t[q] - due)
    if r["A"] not in links:
        return out
    A, lag_a = links[r["A"]]
    if not separated(A, B):
        return out
    u = A.marks.t
    ia = near(u, r["a"] + lag_a, 8 * MS)
    out.update(both=1, lag_a=lag_a, wa=len(ia))
    if ia:
        j = min(ia, key=lambda x: abs(u[x] - r["a"] - lag_a))
        out.update(a_error=u[j] - r["a"] - lag_a, w_arow=A.marks.row[j])
        if out["first"]:
            delta = t[q] - lag - r["a"]
            out.update(projected_close=int(abs(delta) <= 8 * MS),
                       reverse=int(delta * (t[q] - u[j]) < 0))
    return out


def events(view, raw, counts, second=None):
    """All marks relative to file start or start of common coverage."""
    others = None
    d, shift = view.seconds, 0
    if second is not None:
        w, others = second
        start = max(view.start, w.start)
        d = min(view.end, w.end) - start
        shift = start - view.start
        raw = raw.aligned(shift * FS, d * FS)
        others = others.aligned((start - w.start) * FS, d * FS)
    else:
        raw = raw.window(0, d * FS)
    counts["views"] += 1
    counts["detections"] += len(raw.t)
    for sec in range(30, d - 12, 10):
        h = sec * FS
        group = cones(raw, h, counts)
        if others is not None and len(group) >= 2:
            remote = cones(others, h, Counter())
            links = link(group, remote)
            counts["links"] += len(links)
            counts["rotated"] += len(link(group, remote, h))
        for x in inputs(raw, h, group, counts):
            result = grade(x, group)
            counts["outcome_" + result["outcome"]] += 1
            row = dict(unit=view.unit, stamp=view.stamp, kind=view.kind,
                       shared=int(view.shared_day), shift=shift,
                       sav=int(view.unit.startswith("SAV")), wil=int(view.unit.startswith("WIL")),
                       **x, **result)
            if others is not None:
                row.update(other=w.stamp, **witness(x, links))
            yield row
