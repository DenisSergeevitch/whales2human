"""Independently check T-518 source locators and refit by augmented least squares."""
import hashlib
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import rdata


def history(m, i, caller):
    h = m.loc[i-5:i]
    assert len(h) == 6 and h.ind.nunique() == 1 and h.valid.all()
    assert (h.datetime.diff().iloc[1:] == 60).all()
    z = h.depth_first.to_numpy(float)
    last = z[5] - z[4]
    s = h.fluken.iloc[:-1].to_numpy(float)
    r = h.BUZZ_pres.iloc[:-1].to_numpy(float)
    clicks = [r[:4].mean()] if caller else [r[4], r.mean()]
    return [z[5], last, abs(last), np.sign(last), z[4]-z[3], z[5]-z[0],
            s[4], s.mean(), *clicks]


def check(data, report):
    assert hashlib.sha256(data.read_bytes()).hexdigest() == (
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    source = rdata.read_rda(data)
    m = source["mtab"]
    m["valid"] = source["fitBool_baseline"]
    lines = report.read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("group,B,row,"))
    df = pd.read_csv(report, skiprows=start)
    assert df.row.nunique() == len(df) == 832
    rows = []
    for f in df.itertuples():
        i, j = f.row, f.repeat_row + 1
        a, b = history(m, j, True), history(m, i, False)
        assert 60 <= m.datetime[i] - m.datetime[j] < 120
        assert m.BUZZ_pres[j-2] == 1 and m.valid[i+1]
        assert b[0] >= 100 and abs(b[1]) >= 10
        gap = a[0] - b[0]
        rows.append([m.depth_first[i+1]-b[0], m.BUZZ_pres[j-1], a[1],
                     *b, *a, abs(gap), int(gap*b[1] > 0)])
    y, r, v, *features = np.array(rows, float).T
    x = np.array(features).T
    np.testing.assert_allclose([y, r, v], [df.change, df.repeat, df.v])
    for name, g in df.groupby("group"):
        train = df.group != name
        z = (x - x[train].mean(0)) / x[train].std(0)
        z = np.column_stack([z, np.ones(len(z))])
        penalty = np.sqrt(10)*np.eye(z.shape[1])[:-1]

        def solve(target, w):
            design = np.vstack([z[train]*w[:, None], penalty])
            rhs = np.r_[target*w, np.zeros(len(penalty))]
            return z @ np.linalg.lstsq(design, rhs, rcond=None)[0]

        p = solve(y[train], np.ones(train.sum()))
        logit = np.zeros(len(z))
        for _ in range(20):
            prob = 1/(1+np.exp(-logit[train]))
            w = prob*(1-prob)
            logit = solve(logit[train] + (r[train]-prob)/w, np.sqrt(w))
        q = 1/(1+np.exp(-logit))
        np.testing.assert_allclose([p[~train], q[~train]], [g.p, g.q], atol=1e-8)
        step = (r-q)*(v-p)
        gain = ((y-p)**2 - (y-p-.2*step)**2)[~train]
        np.testing.assert_allclose(gain, g.gain, atol=1e-6)
        print(name, len(g), int((gain < 0).sum()), gain.mean(),
              "slope", 2*((y-p)*step)[~train].mean())


if __name__ == "__main__":
    check(Path(sys.argv[1])/"Supplementary_data.Rdata", Path(sys.argv[2]))
