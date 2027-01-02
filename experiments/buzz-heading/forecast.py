"""One decision per B minute. Keep the issue, observation and fit separate."""

from collections import Counter
from dataclasses import dataclass

import numpy as np

from read_tags import MAIN, MIN, wrap

DEG = np.pi / 180
MODELS = ("straight", "own", "context", "recent_forecast", "older", "always")


@dataclass(frozen=True)
class Issue:
    group: str
    a: str
    b: str
    t: int
    recent: bool
    events: tuple
    age: int
    total: int
    overlap: tuple
    last_turn: float
    before: float | None
    h_a: float
    h_b: float
    own: tuple
    context: tuple


def history(x, i):
    v = slice(i - 4, i + 1)
    if i < 4 or x.end[i] - x.end[i - 4] != 4 * MIN:
        return "short"
    if not x.audited[v].all():
        return "audit"
    if not np.isfinite([x.h[v], x.p[v], x.z[v]]).all():
        return "missing"
    if x.z[i] < 100:
        return "shallow"
    if abs(x.p[i]) > 60 * DEG:
        return "steep"


def circle(turn):
    return np.sin(turn), np.cos(turn)


def motion(x, i):
    h, z = x.h, x.z
    return (*circle(h[i] - h[i-1]), *circle(h[i-1] - h[i-2]),
            *circle(h[i] - h[i-4]), x.p[i], z[i], z[i] - z[i-1], z[i] - z[i-4])


def issue(group, pair, a, b, i):
    """The caller's motion ends at u. The recipient's ends at t."""
    A, B = pair[a], pair[b]
    t = B.end[i]
    for x in pair.values():
        k = x.end.searchsorted(t, side="right")
        if not x.baseline[:k].all():
            return "session"
        if x.sonar[x.end.searchsorted(t - 60 * MIN):k].any():
            return "sonar"
    j = A.end.searchsorted(t - 15000, side="right") - 1
    if j < 0 or t - A.end[j] >= 75000:
        return "no_A"
    for role, track, idx in (("B", B, i), ("A", A, j)):
        reason = history(track, idx)
        if reason:
            return f"{role}_{reason}"

    u = A.end[j]
    age = u - A.buzz[:, 1]
    recent = (0 <= age) & (age < MIN)
    older = (3 * MIN <= age) & (age < 4 * MIN)
    if recent.any() == older.any():
        return "both" if recent.any() else "neither"
    chosen = A.buzz[recent | older]
    past = B.buzz[B.buzz[:, 1] <= t]
    overlaps = np.zeros(len(past), bool)
    for start, end, _ in chosen:
        if np.any((abs(past[:, 0] - start) <= 1000) & (abs(past[:, 1] - end) <= 1000)):
            return "shared"
        overlaps |= (past[:, 0] < end) & (past[:, 1] > start)

    total = np.sum((age >= 0) & (age < 5 * MIN))
    last = t - past[:, 1]
    own = (*motion(B, i), np.sum(last < MIN), np.sum((MIN <= last) & (last < 5 * MIN)))
    context = (*own, *motion(A, j), len(chosen), total - len(chosen),
               *circle(A.h[j] - B.h[i]), *circle(A.h[j-4] - B.h[i-4]),
               abs(A.z[j] - B.z[i]), (t - u) / 1000)
    k = B.end.searchsorted(chosen[:, 0].min(), side="right") - 1
    before = None
    if k >= 1 and np.isfinite(B.h[k-1:k+1]).all():
        before = wrap(B.h[k] - B.h[k-1])
    return Issue(group, a, b, t, bool(recent.any()), tuple(chosen[:, 2]),
                 t - chosen[:, 1].max(), total, tuple(past[overlaps, 2]),
                 wrap(B.h[i] - B.h[i-1]), before, A.h[j], B.h[i], own, context)


def observe(pair, b, i):
    """Post-issue exclusions. A row ending at t+120 s touches no part of the target."""
    B = pair[b]
    t = B.end[i]
    if i + 1 == len(B.end) or B.end[i+1] != t + MIN:
        return "absent", np.nan, np.nan
    for x in pair.values():
        v = slice(x.end.searchsorted(t, side="right"), x.end.searchsorted(t + 2 * MIN))
        if not x.baseline[v].all():
            return "session", np.nan, np.nan
        if x.sonar[v].any():
            return "sonar", np.nan, np.nan
    if not B.audited[i+1]:
        return "audit", np.nan, np.nan
    if not np.isfinite(B.h[i+1]):
        return "missing", np.nan, np.nan
    return "graded", B.h[i+1], B.p[i+1]


def collect(tracks, groups=MAIN, shift=0, report=False):
    """The 199 cycle uses three directions. Other groups use both."""
    rows = []
    for group in groups:
        keys = group.split()
        for a, b in zip(keys, keys[1:] + keys[:1]):
            pair = {k: tracks[k] for k in keys}
            if shift:
                pair[a] = pair[a].shifted(shift)
            counts = Counter()
            for i in range(len(pair[b].end)):
                case = issue(group[:3], pair, a, b, i)
                if isinstance(case, str):
                    counts[case] += 1
                    continue
                status, y, pitch = observe(pair, b, i)
                counts[("R_" if case.recent else "O_") + status] += 1
                rows.append((case, status, y, pitch))
            if report:
                print("screen", a, b, sum(counts.values()),
                      *(f"{k}={v}" for k, v in sorted(counts.items())))
    return rows


def ridge(train, test, y):
    """Fit the two components of a unit vector. Use training means and scales only."""
    center, sd = train.mean(axis=0), train.std(axis=0)
    sd[np.ptp(train, axis=0) == 0] = 1
    x = (train - center) / sd
    intercept = y.mean(axis=0)
    coef = np.linalg.solve(x.T @ x + 10 * np.eye(x.shape[1]), x.T @ (y - intercept))
    sine, cosine = (intercept + ((test - center) / sd) @ coef).T
    return np.where((sine == 0) & (cosine == 0), 0, np.arctan2(sine, cosine))


def forecast(rows):
    """All issued forecasts, including those that cannot be graded."""
    cases, status, y, pitch = zip(*rows)
    g = np.array([c.group for c in cases])
    recent = np.array([c.recent for c in cases])
    straight = np.array([c.h_b for c in cases])
    y = np.array(y)
    fits = []
    for name in ("own", "context"):
        x = np.array([getattr(c, name) for c in cases])
        prediction = straight.copy()
        for held in np.unique(g):
            test = g == held
            train = (~test) & (g != "241") & np.isfinite(y)
            target = np.column_stack(circle(y[train] - straight[train]))
            prediction[test] += ridge(x[train], x[test], target)
        fits.append(wrap(prediction))
    own, context = fits
    arc = wrap(np.array([c.h_a for c in cases]) - context)
    gate = (abs(arc) >= 20 * DEG) & (abs(arc) <= 160 * DEG)
    step = 10 * DEG * gate * np.sign(arc)
    predictions = np.column_stack((straight, own, context, wrap(context + step * recent),
                                   wrap(context + step * ~recent), wrap(context + step)))
    return dict(case=np.array(cases), status=np.array(status), g=g, r=recent, y=y,
                pitch=np.array(pitch), arc=arc, gate=gate, pred=predictions)
