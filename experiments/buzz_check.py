"""Independent T-148 check. Compare --details logs with raw epoch times and augmented least squares."""
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rdata


def ticks(s):
    return int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 10)


def events(table, group, cycle, end):
    # Scan A forward and enumerate the unique B grid time in the allowed window.
    selected = table[table.Tag_ID.str.startswith(group)]
    grids = {tag[-1]: {round(r.Start_UTC * 10): r for r in rows.itertuples()}
             for tag, rows in selected.groupby("Tag_ID")}
    cases = {}
    for src, dest in zip(cycle, cycle[1:]):
        a, b = grids[src], grids[dest]
        for s, call in a.items():
            if not (call.nBUZZ > 0 or (call.RC_prop > 0 and call.nBUZZ == call.BUZZ_prop == 0)):
                continue
            t = s + 900 + (min(b) - s - 900) % 600
            if t + 600 > end:
                continue
            try:
                c, d = a[s-600], a[s-1200]
                y, l, m, n = (b[t-600*k] for k in range(4))
                b[t+600]
            except KeyError:
                continue
            if y.depth_first < 100 or l.RC_prop <= 0:
                continue
            if not all(np.isfinite([r.depth_mean, r.depth_first, r.pitch_mean, r.nBUZZ,
                                    r.fl_rate, r.BUZZ_prop, r.RC_prop]).all()
                       for r in (c, d, call, l, m, n)):
                continue
            x = [l.fl_rate, m.fl_rate, n.fl_rate, l.nBUZZ + m.nBUZZ + n.nBUZZ,
                 l.RC_prop, y.depth_first, y.depth_first - l.depth_first,
                 y.depth_first - n.depth_first, abs(l.pitch_mean), l.pitch_mean,
                 c.nBUZZ + d.nBUZZ, c.RC_prop + d.RC_prop, call.fl_rate, call.pitch_mean,
                 call.depth_mean - c.depth_mean, call.depth_mean, abs(y.depth_first - call.depth_mean)]
            key = (y.Tag_ID, y.Index+1, call.Tag_ID, call.Index+1)
            cases[key] = x, (t-s-600)/10, int(call.nBUZZ > 0), y.fl_rate
    return cases


def check(train, cases, report, table):
    x, _, cue, y = map(np.array, zip(*train.values()))
    v, lag, label, actual = map(np.array, zip(*cases.values()))

    def solve(k):
        center = x[:, :k].mean(0)
        spread = x[:, :k].std(0)
        z = (x[:, :k] - center) / spread
        design = np.vstack([z, np.eye(k) * np.sqrt(30)])
        target = np.column_stack([y, cue])
        rhs = np.vstack([target - target.mean(0), np.zeros((k, 2))])
        beta = np.linalg.lstsq(design, rhs, rcond=None)[0]
        return target.mean(0) + ((v[:, :k] - center) / spread) @ beta

    own = solve(10)[:, 0]
    base, p = solve(17).T
    residual = label - np.clip(p, 0, 1)
    new = base + residual / 2
    diff = (actual - base)**2 - (actual - new)**2
    expected = np.column_stack([lag, label, actual, own, base, residual, new, diff])
    got = {}
    for line in Path(report).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("trial "):
            _, b, i, a, j, *nums = line.split()
            key = (b, int(i), a, int(j))
            if key in got:
                raise ValueError("Duplicate trial")
            got[key] = list(map(float, nums))
    if cases.keys() != got.keys():
        raise ValueError(f"Unmatched pairs: {len(cases.keys() ^ got.keys())}")
    logged = np.array([got[k] for k in cases])
    np.testing.assert_allclose(expected, logged, atol=1e-8, rtol=0)
    print("matched", len(got), "max difference", np.max(np.abs(expected - logged)))
    starts = table.nBUZZ.to_numpy()[[j-1 for _, _, _, j in cases]]
    for group in sorted({b[:-1] for b, *_ in cases}):
        ids = np.array([b for b, *_ in cases])
        masks = [ids == tag for tag in sorted(set(ids)) if tag.startswith(group)]
        print(group, "MSE C/F", *(np.mean([np.mean((actual[m] - fit[m])**2)
                                           for m in masks]) for fit in (base, new)))
        # Descriptive breakdown added after scoring. No model refit.
        differences = []
        for mask in masks:
            regular, buzz = (actual[mask & (label == k)] for k in (0, 1))
            print(ids[mask][0], "starts", int(starts[mask].sum()), "strokes/minutes regular buzz",
                  *(f"{int(x.sum())}/{len(x)}" for x in (regular, buzz)))
            differences.append(buzz.mean() - regular.mean())
        print(group, "mean within-wearer contrast", np.mean(differences))


if __name__ == "__main__":
    source = Path(sys.argv[1])
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"):
        raise ValueError("Unexpected input")
    # Leave POSIXct values as raw seconds since the Unix epoch.
    m = rdata.read_rda(source)["mtab"].reset_index(drop=True)
    train = events(m, "sw05_199", "abca", ticks("2005-07-20"))
    check(train, train, sys.argv[2], m)
    if len(sys.argv) > 3:
        test = events(m, "sw17_182", "aba", ticks("2017-07-02 00:54"))
        test.update(events(m, "sw17_186", "aba", ticks("2017-07-06 08:32")))
        check(train, test, sys.argv[3], m)
