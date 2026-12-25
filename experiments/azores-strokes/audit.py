"""Additional checks on T-958, restricted to the two published drawings."""

from bisect import bisect_left
from dataclasses import replace
from pathlib import Path
from statistics import mean
from unittest.mock import patch
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figures import MIN, PANELS, read
from replay import DAYS, EPS, direction, evaluate, date_scores


def part(panel, lo, hi):
    """Clip data to [lo,hi) while keeping the declared axes for eligibility."""
    i, j = bisect_left(panel.x, lo), bisect_left(panel.x, hi)
    marks = {
        name: [x - lo for x in times[bisect_left(times, lo) : bisect_left(times, hi)]]
        for name, times in panel.marks.items()
    }
    return replace(
        panel, x=[v - lo for v in panel.x[i:j]], depths=panel.depths[i:j], marks=marks
    )


def hide(panels, tag, expected):
    """Rebuild each decision knowing the axes but without either later trace."""
    a = tag[:3] + ("a" if tag.endswith("b") else "b")
    start, length = PANELS[tag][:2]
    actual = {x.grid: x for x in expected}
    checked = changed = removed = 0
    for k, i in enumerate(range(0, length, 4)):
        b = i * MIN
        cut = (i + start - PANELS[a][0] - 16) * MIN
        past = {
            who: tuple(part(p, 0, end) for p in panels[who])
            for who, end in [(tag, b), (a, cut)]
        }
        rows, _ = direction(past, tag)
        new = next((r for r in rows if r.grid == k), None)
        checked += 1
        if k not in actual:
            assert new is None
            continue
        old = actual[k]
        assert new is not None and (new.flag, new.own, new.extra) == (
            old.flag,
            old.own,
            old.extra,
        )
        assert new.rate == new.future == 0 and not new.follow
        changed += int(old.rate != new.rate)
        removed += int(old.future != new.future)
    return dict(grids=checked, changed_outcomes=changed, changed_future_controls=removed)


def trimmed(panels, minutes):
    guard = minutes * MIN
    axes = {
        k: (start + minutes, n - 2 * minutes, *spec) for k, (start, n, *spec) in PANELS.items()
    }
    assert min(axis[1] for axis in axes.values()) > 0

    def clip(p):
        return replace(part(p, guard, p.end - guard), end=p.end - 2 * guard)

    short = {k: tuple(map(clip, w)) for k, w in panels.items()}
    # Translate both axes equally. Keep the original time of day and grid phase.
    with patch.dict(PANELS, axes):
        pred, support, ok, _ = evaluate(short, grid=(-minutes) % 4)
    return dict(by_tag=support, supported=ok, dates=date_scores(pred))


def shifts(panels, base, delta):
    pred, _, ok, _ = evaluate(panels, shifts=(delta, delta))
    report = {}
    for tag, p in sorted(pred.items()):
        now = {r.grid: r.flag for r in p.rows}
        old = {r.grid: r.flag for r in base[tag].rows}
        common = now.keys() & old.keys()
        flip = [k for k in sorted(common) if now[k] != old[k]]
        report[tag] = dict(
            lost=len(old) - len(common), new=len(now) - len(common), reversed=flip
        )
    return dict(by_tag=report, supported=ok, dates=date_scores(pred))


def runs(pred):
    rng = np.random.Generator(np.random.PCG64(958))
    draws = np.zeros(9999)
    groups = movable = changeable = 0
    for _, p in sorted(pred.items()):
        grid = np.array([v.grid for v in p.rows])
        assert np.all(np.diff(grid) > 0)
        for run in np.split(np.arange(len(grid)), np.where(np.diff(grid) > 1)[0] + 1):
            r, e = p.r[run], p.error[run]
            gain = np.array(
                [np.dot(np.roll(r, j), e) - 0.25 * np.dot(r, r) for j in range(len(r))]
            )
            if len(run) > 1:
                offsets = rng.integers(0, len(run), size=draws.size)
                groups += 1
                movable += len(run)
                if np.ptp(r) > EPS:
                    changeable += len(run)
            else:
                offsets = 0
            draws += gain[offsets] / (len(grid) * len(pred))
    observed = mean(p.gain() for p in pred.values())
    return dict(
        runs=groups,
        movable=movable,
        changeable=changeable,
        observed=observed,
        tail=(1 + int(np.count_nonzero(draws >= observed - EPS))) / (1 + draws.size),
    )


def audit(panels):
    base, _, ok, _ = evaluate(panels)
    assert ok and len(base) == 4
    original = trimmed(panels, 0)
    assert original["dates"] == date_scores(base)
    perturb = {tag: hide(panels, tag, p.rows) for tag, p in sorted(base.items())}
    changes = {}
    for day in DAYS:
        for flag in (0, 1):
            rows = [
                r
                for k, p in base.items()
                if k.startswith(day)
                for r in p.rows
                if r.flag == flag
            ]
            changes[day + "/" + str(flag)] = dict(
                n=len(rows),
                missing=sum(not r.follow for r in rows),
                before=mean(r.prior_change for r in rows),
                at_issue=mean(r.own[2] - r.own[1] for r in rows),
            )
    return dict(
        removed=perturb,
        movement=changes,
        guards={m: trimmed(panels, m) for m in (5, 30)},
        extremes={m: shifts(panels, base, m) for m in (-300, 300)},
        local=runs(base),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Retain assertions")
    print(json.dumps(audit(read(Path(sys.argv[1]))), indent=1, allow_nan=False))
