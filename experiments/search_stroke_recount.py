"""T01 #1104. Independent UTC-keyed recount with augmented least squares."""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

EXPECTED = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
MINUTE = pd.Timedelta(seconds=60)
FIELDS = ["depth_first", "pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]
PAIRS = {
    "2005-07-18": [("sw05_199", "a", "b"), ("sw05_199", "b", "c"),
                   ("sw05_199", "c", "a")],
    "2017-07-01": [("sw17_182", "a", "b"), ("sw17_182", "b", "a")],
    "2017-07-05": [("sw17_186", "a", "b"), ("sw17_186", "b", "a")],
}


def load(source):
    source = Path(source)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f"unexpected mtab digest {digest}")
    m = pyreadr.read_r(str(source), use_objects=["mtab"])["mtab"].copy()
    m["locator"] = np.arange(1, len(m) + 1)
    return m


def ridge(train_x, train_y, test_x, penalty=20):
    mu, sd = train_x.mean(0), train_x.std(0)
    sd[sd == 0] = 1
    a, b = (train_x - mu) / sd, (test_x - mu) / sd
    # Explicit unpenalized intercept via augmented least squares.
    design = np.column_stack((np.ones(len(a)), a))
    penalty_rows = np.diag(np.r_[0., np.full(a.shape[1], np.sqrt(penalty))])
    augmented = np.vstack((design, penalty_rows))
    response = np.r_[train_y, np.zeros(penalty_rows.shape[0])]
    beta = np.linalg.lstsq(augmented, response, rcond=None)[0]
    return np.column_stack((np.ones(len(b)), b)) @ beta


def features(h, a, target):
    # h/a are ordered minute records; newest is the last record.
    b = h[-1]
    hvec = [target.depth_first, target.depth_first-b.depth_first,
            target.depth_first-h[-3].depth_first, b.pitch_mean,
            b.fl_rate, h[-2].fl_rate, h[-3].fl_rate,
            abs(b.fl_rate-h[-2].fl_rate), b.RC_prop,
            b.BUZZ_prop, b.nBUZZ]
    newest, second, third, fourth = a[-1], a[-2], a[-3], a[-4]
    cvec = hvec + [newest.depth_first,
            newest.depth_first-second.depth_first,
            abs(newest.depth_first-target.depth_first), newest.pitch_mean,
            newest.fl_rate, abs(newest.fl_rate-second.fl_rate),
            newest.BUZZ_prop, second.BUZZ_prop,
            abs(newest.BUZZ_prop-second.BUZZ_prop), newest.nBUZZ,
            second.nBUZZ, (newest.RC_prop+second.RC_prop)/2,
            (third.RC_prop+fourth.RC_prop)/2]
    d = abs(newest.RC_prop-second.RC_prop)
    return np.asarray(hvec, float), np.asarray(cvec, float), d


def minute_map(m, tag):
    g = m[m.Tag_ID == tag].sort_values("Start_UTC")
    assert g.Start_UTC.diff().dropna().eq(MINUTE).all()
    offsets = g.Start_UTC - pd.to_timedelta(g.sfromtot, unit="s")
    assert offsets.nunique() == 1
    return {r.Start_UTC: r for r in g.itertuples(index=False)}


def complete(rows):
    return all(x is not None and x.Session == "Baseline" and
               all(np.isfinite(getattr(x, f)) for f in FIELDS) for x in rows)


def verify(test):
    """Match every issued pair and forecast against the scorer's --cases stream."""
    expected = test.set_index(["row", "donor"])[["D", "y", "Hpred", "Cpred", "update"]]
    assert expected.index.is_unique
    seen = set()
    for line in sys.stdin:
        if not line.startswith("case "):
            continue
        token = line.split()
        key = int(token[2]), int(token[3])
        assert key not in seen, key
        actual = [float(token[k]) for k in (5, 7, 8, 9, 11)]
        np.testing.assert_allclose(actual, expected.loc[key].to_numpy(), atol=1e-9,
                                   rtol=0, err_msg=str(key))
        seen.add(key)
    assert seen == set(expected.index), "Missing or unexpected case keys"
    print("verified paired forecasts", len(seen))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mtab", help="S148M Manuscript_mtab_etab.Rd")
    parser.add_argument("--verify", action="store_true", help="read the scorer's --cases on stdin")
    args = parser.parse_args()
    m = load(args.mtab)
    rows = []
    for day, pairs in PAIRS.items():
        for deploy, atag, btag in pairs:
            a = minute_map(m, deploy + atag)
            b = minute_map(m, deploy + btag)
            origin = min(a)
            for t, target in b.items():
                if target.Session != "Baseline" or not (100 <= target.depth_first < np.inf):
                    continue
                bt = [b.get(t-MINUTE*k) for k in range(6, 0, -1)]
                # Round down to A's grid, anchored at its first recorded minute.
                j = (t - pd.Timedelta(seconds=90) - origin) // MINUTE
                cue = [a.get(origin+MINUTE*k) for k in range(j-3, j+1)]
                if not complete(bt) or not complete(cue) or cue[-1].depth_first < 100:
                    continue
                h, c, d = features(bt, cue, target)
                if not np.isfinite(target.fl_rate):
                    continue
                rows.append(dict(day=day, direction=f"{atag}->{btag}", row=target.locator,
                                 donor=cue[-1].locator, y=abs(target.fl_rate-bt[-1].fl_rate),
                                 D=d, Hx=h, Cx=c))
    frame = pd.DataFrame(rows)
    if frame.empty:
        print("no eligible paired rows")
        return
    train = frame[frame.day == "2005-07-18"]
    test = frame[frame.day != "2005-07-18"].copy()
    if len(train) < 100:
        print("training support insufficient", len(train))
        return
    hx, cx, dy = np.vstack(train.Hx), np.vstack(train.Cx), train.D.to_numpy()
    hp = np.maximum(0, ridge(hx, train.y.to_numpy(), np.vstack(test.Hx)))
    cp = np.maximum(0, ridge(cx, train.y.to_numpy(), np.vstack(test.Cx)))
    dp = np.clip(ridge(cx, dy, np.vstack(test.Cx)), 0, 60)
    test["Hpred"], test["Cpred"] = hp, cp
    test["update"] = cp * (1 + (test.D.to_numpy()-dp)/60/4)
    test["opposite"] = cp * (1 - (test.D.to_numpy()-dp)/60/4)
    if args.verify:
        verify(test)
    print("eligible scored rows", len(frame), "fit", len(train))
    for day, g in test.groupby("day", sort=True):
        print("DATE", day, "n", len(g))
        print("  D classes D>=5 / D<5", int((g.D >= 5).sum()), int((g.D < 5).sum()))
        losses = g[["Hpred", "Cpred", "update", "opposite"]].sub(g.y, axis=0)**2
        by_direction = losses.groupby(g.direction).mean()
        print(by_direction.assign(n=g.direction.value_counts()).to_string(float_format="%.8f"))
        print("  equal-direction MSE", *by_direction.mean().round(8))
        print("  worst update errors at B rows", *g.loc[losses["update"].nlargest(2).index, "row"])


if __name__ == "__main__":
    main()
