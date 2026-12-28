"""Recheck causal cutoffs, split isolation and arithmetic on the two original files."""

from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import DEG, collect, forecast, issue
from read_tags import MAIN, CLOSE, archive, close_pair, wrap
from score import ceiling, gain, losses, rotations, take, weights


def corrupt(x, t):
    """Disturb every unfinished row and replace all later ends with a buzz starting at t."""
    keep = x.end <= t
    return replace(x, h=np.where(keep, x.h, np.nan), p=np.where(keep, x.p, np.nan),
                   z=np.where(keep, x.z, np.nan), baseline=x.baseline ^ ~keep,
                   sonar=x.sonar ^ ~keep, audited=x.audited ^ ~keep,
                   buzz=np.vstack([x.buzz[x.buzz[:, 1] <= t], [t, t + 2000, -1]]))


def cutoffs(tracks, groups):
    checked = 0
    for group in groups:
        keys = group.split()
        pair = {k: tracks[k] for k in keys}
        for a, b in zip(keys, keys[1:] + keys[:1]):
            for i, t in enumerate(pair[b].end):
                old = issue(group[:3], pair, a, b, i)
                changed = {k: corrupt(x, t) for k, x in pair.items()}
                assert old == issue(group[:3], changed, a, b, i), (a, b, i)
                checked += 1
    print("unchanged decisions including abstentions", checked)


def fit_checks(rows, f):
    for group in np.unique(f["g"]):
        test = f["g"] == group
        # Perturb every answer in the group. Its own forecasts must stay fixed.
        moved = [(c, status, y + (c.group == group), p) for c, status, y, p in rows]
        np.testing.assert_array_equal(f["pred"][test], forecast(moved)["pred"][test])

        # An alternative fit using one complex response and augmented least squares.
        train = ~test & (f["g"] != "241") & np.isfinite(f["y"])
        h = f["pred"][:, 0]
        y = np.exp(1j * (f["y"][train] - h[train]))
        for col, field in enumerate(("own", "context"), 1):
            x = np.array([getattr(c, field) for c in f["case"]])
            scale = x[train].std(axis=0)
            scale[np.ptp(x[train], axis=0) == 0] = 1
            x = (x - x[train].mean(axis=0)) / scale
            k = x.shape[1]
            design = np.vstack([x[train], np.sqrt(10) * np.eye(k)])
            coef = np.linalg.lstsq(design, np.r_[y - y.mean(), np.zeros(k)], rcond=None)[0]
            direct = h[test] + np.angle(y.mean() + x[test] @ coef)
            assert np.max(abs(wrap(direct - f["pred"][test, col]))) < 1e-10
    print("seven isolated fits and complex regressions agree")


def from_last_heading(tracks, shift):
    """Reproduce @abarsegov's stronger comparison on the six main groups (audit.md)."""
    pairs = [(c, y) for c, status, y, _ in collect(tracks, shift=shift) if status == "graded"]
    cases, y = zip(*pairs)
    group = np.array([c.group for c in cases])
    recent = np.array([c.recent for c in cases])
    arc = wrap(np.array([c.h_a - c.h_b for c in cases]))
    turn = np.array(y) - [c.h_b for c in cases]
    gate = (20 * DEG <= abs(arc)) & (abs(arc) <= 160 * DEG)
    step = 10 * DEG * np.sign(arc) * gate
    error = np.array([turn, turn - step * recent, turn - step * ~recent, turn - step])
    w = weights(group)
    loss = (1 - np.cos(error)) @ w
    cost = 100 * (loss[1] / loss[0] - 1)
    print("from last heading", shift, len(cases), "updates", sum(gate & recent),
          sum(gate & ~recent), "loss", *np.round(loss, 8), "cost_pct", round(float(cost), 5))
    if not shift:
        selected = w * gate * recent
        c = selected @ np.cos(turn)
        s = selected @ (np.sin(turn) * np.sign(arc))
        print("direct C S", *np.round([c, s], 9), "degrees", *np.round(abs(wrap(error)) @ w / DEG, 5))
        assert c > 0 and s < 0 and (gate & recent).sum() == 92
        np.testing.assert_allclose(loss, [.327760, .337049, .325332, .334621], rtol=0, atol=5e-7)
    return cost


def main(data):
    tracks, _, marks = archive(data / "experiment_clean.RData")
    plots, passed = close_pair(data / "appendix-b.pdf", tracks, marks)
    assert passed
    cutoffs(tracks, MAIN)
    cutoffs(plots[0], CLOSE)
    rows = collect(tracks) + collect(plots[0], CLOSE)
    f = forecast(rows)
    fit_checks(rows, f)
    scored = np.isfinite(f["y"])
    close = f["g"] == "241"
    assert (len(rows), scored.sum(), (scored & close).sum()) == (231, 230, 26)
    f = take(f, scored & ~close)
    assert (f["r"].sum(), (f["r"] & f["gate"]).sum()) == (116, 87)
    l = losses(f)
    np.testing.assert_allclose(l[:, 3] + l[:, 4], l[:, 5] + l[:, 2], atol=1e-14)
    c, s, best = ceiling(f)
    assert c > 0 and s < 0 and best == 0
    d = 10 * DEG
    assert abs(gain(f) - (c * (np.cos(d) - 1) + s * np.sin(d))) < 1e-12
    np.testing.assert_allclose(weights(f["g"]) @ l, [
        .32775992, .35013454, .36493087, .37132273, .36005801, .36644987], rtol=0, atol=6e-9)
    assert rotations(f) == 789
    costs = [from_last_heading(tracks, t) for t in (0, -15000, 15000)]
    np.testing.assert_allclose(costs, [2.83, 3.32, .71], rtol=0, atol=.005)
    print("T-3943 checks passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
