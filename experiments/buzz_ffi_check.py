"""Reconstruct depth lines directly from PDF operators and solve the score equations."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pypdf
from scipy.optimize import root
from scipy.special import expit

from . import buzz_ffi as ffi

# Baseline panel -> first time tick (minutes UTC or relative to exposure), metres per tick.
TICKS = {94: (-270, 100), 110: (-270, 50), 132: (-540, 500), 148: (-270, 500),
         184: (660, 200), 197: (660, 200), 220: (375, 200), 222: (855, 500),
         232: (1185, 200), 300: (450, 500), 313: (495, 500), 333: (675, 200),
         335: (1155, 200)}


def raw(pdf, no, black):
    # Within this panel the grid, curves and overlay share the same transform.
    s = pdf.pages[no-1].get_contents().get_data().decode("latin1").split("0.873047 G")[5]
    grid = s.split("0.148926 G")[0]
    lines = re.findall(r"^([-\d.]+) ([-\d.]+) m\n([-\d.]+) ([-\d.]+) l\nS", grid, re.M)
    gx = [float(x) for x, y, a, b in lines if x == a]
    gy = [float(y) for x, y, a, b in lines if y == b]
    start, dy = TICKS[no]
    tx = np.polyfit(gx, 60*start + np.arange(len(gx))*(1800 if no < 180 else 900), 1)
    depth = np.polyfit(gy, np.arange(len(gy))*dy, 1)
    before, after = s.split("1 0 1 RG", 1)
    # Longest path before the overlay is the pressure trace.
    trace = max(before.split("\nS"), key=lambda a: a.count(" l\n"))
    if not black:
        trace += "\n"+re.split("RG|rg", after)[0]
    pts = re.findall(r"^([-\d.]+) ([-\d.]+) [ml]$", trace, re.M)
    x, y = np.array(pts, float).T
    x, ix = np.unique(x, return_index=True)
    return np.polyval(tx, x), np.polyval(depth, y[ix])


def recount(pdf, bundle, gap, black):
    tracks, frames, panels = bundle
    results = {}
    for b, pages in panels.items():
        for no, versions in pages:
            x, y = raw(pdf, no, black)
            for independent, observed in zip((x, y), versions[black]):
                np.testing.assert_allclose(independent, observed, rtol=0, atol=.02)
            for row in frames[frames.B == b].itertuples():
                t = ffi.timing(tracks, b, row.b_row)
                if x[0] > t-240 or x[-1] < t+60:
                    continue
                start = np.searchsorted(x, t-240, "right")-1
                end = np.searchsorted(x, t+60)
                if max(np.diff(x[start:end+1])) > gap:
                    continue

                def window(a, z):
                    return y[np.searchsorted(x, t+a, "right")-1:np.searchsorted(x, t+z, "right")]

                past = window(-120, -60)
                now = window(-60, 0)
                direction = 1 if now[-1] > now[0] else -1
                if now[-1] < 100 or min((v[-1]-v[0])*direction for v in (past, now)) < 20:
                    continue
                tail = direction*window(-15, 0)
                if tail[-1]-tail[0] < 3 or max(tail)-tail[-1] > 2:
                    continue
                future = direction*window(0, 60)
                back = max(future)-future[-1]
                finish = direction*window(45, 60)[0]-future[-1]
                results[row.b_row] = back, finish, int(back >= 10 and finish >= 3)
    return results


def scores(train, test):
    forecast = ffi.level.forecast(train, test)
    for field, target, name in [("own", "y", "B_only"), ("both", "y", "history"), ("both", "z", "q")]:
        design, new = [np.c_[np.ones(len(g)), np.stack(g[field])] for g in (train, test)]

        def residual(b):
            return design.T @ (expit(design @ b)-train[target].to_numpy()) + np.r_[0., 4*b[1:]]

        fit = root(residual, np.zeros(design.shape[1]), method="lm")
        assert fit.success and np.max(abs(fit.fun)) < 1e-7
        np.testing.assert_allclose(expit(new @ fit.x), forecast[name], atol=1e-8, rtol=0)
    odds = forecast.history/(1-forecast.history)
    for value, name in [(test.z, "cue"), (test.y, "best"), (test.older, "older")]:
        revised = odds*1.5**(value-forecast.q)
        prob = revised/(1+revised)
        loss = -np.log(np.where(test.y, prob, 1-prob))
        if name == "cue":
            np.testing.assert_allclose(loss, forecast.cue_loss, atol=1e-8, rtol=0)
        forecast[name+"_loss"] = loss
    return forecast


def check_lags(g, tracks):
    # Slice the original minutes by position, then average by wearer and date.
    losses = []
    for r in g.itertuples():
        flags, rows = tracks[r.A][3:5]
        j = np.flatnonzero(rows == r.cue_row).item()
        recent = flags[j-4:j+1][::-1]
        odds = r.B_only/(1-r.B_only)*1.5**(np.r_[recent, recent.mean()]-r.q)
        loss = -np.log(np.where(r.y, odds, 1)/(1+odds))
        assert abs(loss[0]-r.cue_loss) < 1e-10
        losses.append(loss)
    dates = pd.DataFrame(losses).groupby([g.pair.to_numpy(), g.B.to_numpy()]).mean()
    print("lags check", len(g), *dates.groupby(level=0).mean().mean())


if __name__ == "__main__":
    path, folder = map(Path, sys.argv[1:])
    modern, early = ffi.inputs(path, folder)
    pdf = pypdf.PdfReader(path)
    for gap, black in [(3, False), (6.1, True)]:
        frames = []
        for bundle in (modern, early):
            reported = ffi.analyze(*bundle, gap, black, 0, False)
            check = recount(pdf, bundle, gap, black)
            actual = reported.set_index("b_row")
            assert set(check) == set(actual.index)
            for trial in reported.itertuples():
                flags, rows = bundle[0][trial.A][3:5]
                j = trial.cue_row-rows[0]
                assert flags[j] == trial.z and flags[j-4:j].mean() == trial.older
            for k, (back, finish, event) in check.items():
                assert actual.loc[k, "y"] == event
            deltas = np.abs(actual.loc[list(check), ["back", "finish"]].to_numpy()
                            - np.array(list(check.values()))[:, :2])
            print("differences > .1 m and maximum by measure", (deltas > .1).sum(axis=0),
                  deltas.max(axis=0).round(4))
            print("independent", len(check), sum(v[2] for v in check.values()))
            frames.append(reported)
        for pre in (False, True):
            for own in (False, True):
                parts = [scores(a, b) for a, b in ffi.split(pd.concat(frames, ignore_index=True), pre, own)]
                for g, tag_data in zip([pd.concat(parts[:-1]), parts[-1]], (modern, early)):
                    fields = ["B_only_loss", "history_loss", "cue_loss", "best_loss"]
                    if own:
                        fields.append("older_loss")
                        check_lags(g, tag_data[0])
                    losses = g.groupby(["pair", "B"])[fields]
                    print("scores", len(g), pre, own, losses.mean().groupby(level=0).mean()
                          .mean().round(8).tolist())
