"""Recount nominal cases from depth segments and refit with scipy."""
import csv
import math
import runpy
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit

score = runpy.run_path(str(Path(__file__).with_name("score.py")))


def recount(tags, names):
    # Work forward from shallow rows. Segment index and eligibility
    # are determined before touching the gap mark or target.
    cases, entry = {}, {}
    for b, a in (names, names[::-1]):
        t, d = tags[b], tags[a]
        for k in range(6, len(t.t)):
            j = int(np.argmin(abs(d.t-t.t[k])))
            if j < 6 or abs(t.t[k]-d.t[j]) > 300:
                continue
            features, ages, states = [], [], []
            for r, i in ((t, k), (d, j)):
                z = r.z[i-6:i]
                m = r.mark[i-6:i-1]
                f = r.stroke[i-6:i-1]
                if (not all(r.base[i-6:i+1]) or not np.isfinite([*z, *m, *f, r.mark[i]]).all()
                        or z[-1] < 20):
                    break
                features.append([z[-1], *[z[-1]-z[p] for p in (-2, 0)], f[-1],
                                 sum(f)/5, m[-1], m[-2], sum(m)])
                before = np.flatnonzero(r.z[:i] < 20)
                s = before[-1] if len(before) else None
                if s is None or not np.isfinite(r.z[s:i]).all():
                    ages.append(None)
                    states.append("unknown")
                    continue
                ages.append(i-s-2)
                past = r.mark[s:i-1]
                if not all(r.base[s:i-1]) or not np.isfinite(past).all():
                    states.append("unknown")
                elif sum(past) == 0:
                    states.append("clear")
                else:
                    states.append("latest" if past[-1] else "older")
            if len(features) != 2:
                continue
            h, g = features
            gap = [abs(h[0]-g[0]), (t.t[k]-d.t[j])/10]
            key = b, int(t.row[k]), a
            assert key not in cases
            cases[key] = (h + g[:5] + [sum(d.mark[j-6:j-2]), g[6]] + gap,
                          g[5], t.mark[k], states[0])
            if (states[0] != "clear" or None in ages
                    or not np.isfinite([t.mark[k-1], t.z[k]]).all()):
                continue
            u, v = ages
            x = h + [math.log(1+u)] + g[:5] + [sum(d.mark[j-6:j-3])] + gap + [
                math.log(1+v), abs(u-v)]
            y = int(t.mark[k]-t.mark[k-1] == 1 and t.z[k] >= 20)
            sync = abs(t.t[k-u-1]-d.t[j-v-1]) <= 600
            entry[key] = x, g[5], y, g[6], sync
    return cases, entry


def refit(train, test, n, outcome):
    x = np.array([r[0][:n] for r in train.values()])
    y = np.array([r[outcome] for r in train.values()])
    sd = x.std(0)
    sd[sd < 1e-10] = 1
    mu = x.mean(0)
    z = np.c_[np.ones(len(x)), (x-mu)/sd]
    result = least_squares(lambda b: z.T @ (expit(z@b)-y) + 10*np.r_[0., b[1:]],
                           np.zeros(n+1), xtol=1e-13)
    assert np.max(abs(result.fun)) < 1e-8
    test_x = np.array([r[0][:n] for r in test.values()])
    return (test_x-mu)/sd @ result.x[1:] + result.x[0]


def check(folder):
    tags, _ = score["inputs"](folder)
    side = score["side"]
    # Rebuild repair by position within each deployment in table order.
    starts = {}
    with score["REFERENCE"].open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if int(row["add_starts_per_row"]):
                starts.update(dict.fromkeys(range(int(row["first_row"]), int(row["last_row"])+1),
                                            row["deployment"][-4:]))
    raw = score["source"]["read"](folder, False)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        all_rows = score["rdata"].read_rda(folder / "Supplementary_data.Rdata")["mtab"]
    for tag in set(starts.values()):
        positions = np.flatnonzero(all_rows.ind == "sw19_"+tag)+1
        assert np.array_equal(all_rows.index.to_numpy(int)[positions-1], raw[tag].row)
        for i, pos in enumerate(positions):
            if pos in starts:
                assert starts[pos] == tag and raw[tag].mark[i] == 0
                raw[tag].mark[i] = 1
        np.testing.assert_equal(tags[tag].mark, raw[tag].mark)
    train, first, primary = {}, {}, {}
    early = [(n, side["windows"](tags, n)) for n in side["EARLY"].values()]
    for names, windows in early:
        full, entry = recount(raw, names)
        train.update(full)
        first.update(entry)
        primary.update(score["audit"](tags, names, windows)[0])
    assert primary.keys() == first.keys()
    for names in side["LATE"].values():
        records = side["windows"](tags, names)
        actual, savings = score["audit"](tags, names, records, side["design"](early))
        full, entry = recount(raw, names)
        early_starts = []
        for (b, row, a), (_, _, marked, state) in full.items():
            if marked and state == "clear":
                k = np.flatnonzero(raw[b].row == row).item()
                if raw[b].mark[k-1] == 1:
                    early_starts.append((b, int(raw[b].row[k-1]), row))
        print("gap repeats", names, len(early_starts), "example", min(early_starts))
        assert full.keys() == side["design"]([(names, records)]).keys()
        assert actual.keys() == entry.keys()
        for key in actual:
            assert entry[key][1:] == actual[key][1:]
        h = refit(train, full, 8, 2)
        q = expit(refit(train, full, 17, 1))
        d = h + math.log(1.5)*(np.array([r[1] for r in full.values()])-q)
        delta = np.zeros(4)
        for i, (_, _, y, state) in enumerate(full.values()):
            sign = 2*y-1
            delta[score["STATES"].index(state)] += math.log(expit(sign*d[i])/expit(sign*h[i]))
        np.testing.assert_allclose(delta/len(full), savings, atol=1e-9, rtol=0)
        own = refit(first, entry, 9, 2)
        shared = refit(first, entry, 19, 2)
        updates = [math.log(1.5)*(np.array([r[i] for r in entry.values()])
                                  - expit(refit(first, entry, 19, i))) for i in (1, 3)]
        expected = expit(np.array([own, shared, shared+updates[0], shared+updates[1],
                                   own+updates[0], own+updates[1]]).T)
        observed = expit(score["predict"](primary, {k: actual[k] for k in entry}))
        np.testing.assert_allclose(expected, observed, atol=1e-9, rtol=0)
        print("verified", names, len(full), len(entry), expected.size, "max p", observed.max())


if __name__ == "__main__":
    check(Path(sys.argv[1]))
