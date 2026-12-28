"""Synthetic controls, a separate fit and checks at actual issue times."""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracks


def clicks(minute, bearing, label, step=.6):
    gaps = np.resize([step*.98, step*1.02], 51)  # 50 pairs after conditioning on one gap
    t = 60*minute + 2 + np.r_[0, gaps.cumsum()]
    return np.column_stack([t, np.tile([bearing, 0, 16, .9, 3, 1, 0, 0, label, 0], (len(t), 1))])


def main():
    past = np.vstack([clicks(m, angle, i) for m in (0, 1)
                      for i, angle in enumerate([179 if m else -179, 50])])
    future = np.vstack([clicks(2, -179, 0, .8), clicks(2, 51, 1)])
    cutoff = future[:1].copy()
    cutoff[0, 0] = 120

    def decisions(data):
        totals = Counter()
        w = tracks.minutes(data, 180, totals)
        return [r[-1] for r in tracks.issue(*w[:2], totals)], list(tracks.observations(w, totals))

    original, absent = decisions(past)
    with_later, known = decisions(np.vstack([past, cutoff, future]))
    assert original == with_later and len(original) == 2
    assert all(r["b2"] is None for r in absent)
    assert all(r["agree"] == 1 for r in known)
    assert np.allclose(sorted(np.exp(r["b2"]) for r in known), [.6, .8])
    # A different future, different retrospective labels, and a cutoff event.
    disturbed = np.vstack([past, cutoff, future])
    disturbed[:, 9:11] = [-1, 1]
    disturbed[disturbed[:, 0] > 120, 1] += 90
    changed, lost = decisions(disturbed)
    assert original == changed and all(r["status"] == "missing" for r in lost)
    assert not decisions(np.vstack([clicks(m, a, i) for m in (0, 1)
                                    for i, a in enumerate([0, 19])]))[0]
    print("Cutoff, wraparound, missing outcome, changed labels and 19-degree rival passed.")


def recount(path):
    """Separate implementation in original units. Penalty on slopes times training SD."""
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len({(r["recorder"], r["recording"], r["t"], r["bi"]) for r in rows}) == len(rows)
    assert all(bool(r["b2"]) == (r["status"] == "scored") for r in rows)

    def design(r):
        u, v, s, t = [float(r[k]) for k in ("b0", "b1", "a0", "a1")]
        return [1, v, v*v, v-u, abs(v-u), float(r["jb0"]), float(r["jb1"]),
                np.log(float(r["kb0"])), np.log(float(r["kb1"])), float(r["lb1"]),
                float(r["height"]), float(r["step"]), float(r["n"]), float(r["la1"]),
                np.log(float(r["ka1"])), float(r["angle"]), abs(t-s), float(r["ja1"]), abs(t-v)]

    x = np.array([design(r) for r in rows])
    y = np.array([abs(float(r["b2"])-float(r["b1"])) if r["b2"] else np.nan for r in rows])
    days = [r["day"] for r in rows]
    counts = Counter(d for d, val in zip(days, y) if np.isfinite(val))
    w = np.array([1/counts[d] if np.isfinite(v) else 0 for d, v in zip(days, y)])
    site = np.array([r["site"] for r in rows])
    assert set(site) == {"BLE", "NEC"}
    assert set(d for d, s in zip(days, site) if s == "BLE").isdisjoint(
        d for d, s in zip(days, site) if s == "NEC")
    losses = []
    for col, name in enumerate(["base", "H1", "H2", "H3"]):
        design_matrix = x[:, :16] if not col else np.column_stack((x[:, :16], x[:, 15+col]))
        errors = []
        for s in ("BLE", "NEC"):
            train, apply = (site != s) & (w > 0), site == s
            weight = w[train] / sum(w[train])
            a = design_matrix[train]
            sd = np.sqrt(np.average((a-weight@a)**2, weights=weight, axis=0))
            sd[sd < 1e-12] = 1
            sd[0] = 0
            lhs = np.vstack((a*np.sqrt(weight[:, None]), .1*np.diag(sd)))
            rhs = np.r_[y[train]*np.sqrt(weight), np.zeros(a.shape[1])]
            beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
            p = np.clip(design_matrix[apply]@beta, 0, np.log(2/.35))
            stored = np.array([float(r[name]) for r in rows if r["site"] == s])
            np.testing.assert_allclose(p, stored, rtol=0, atol=1e-9)
            ok = w[apply] > 0
            errors.append(np.average((p[ok]-y[apply][ok])**2, weights=w[apply][ok]))
        losses.append(np.mean(errors))
        print(name, "mean squared error", f"{losses[-1]:.10f}")
    print("Verified", len(rows), "issued,", counts.total(), "scored,", len(counts), "scored days.")
    return rows


def cutoff(data, rows):
    """Challenge first and last files per deployment without any later detections."""
    checked = 0
    for rec in tracks.inputs(data):
        part = [r for r in rows if r["recorder"] == rec]
        keys = sorted({r["recording"] for r in part})
        chosen = {keys[0], keys[-1]}
        for key, clicks in tracks.read_clicks(data / (rec+".parquet")):
            if key not in chosen:
                continue
            file_rows = [r for r in part if r["recording"] == key]
            for t in sorted({int(r["t"]) for r in file_rows}):
                end = 60*(t+1)
                prefix = clicks[clicks[:, 0] < end]
                extra = prefix[-1].copy()
                extra[0] = end
                changed = np.vstack([prefix, extra])
                changed[:, 9:11] = [-1, 1]
                prev, now = tracks.minutes(changed, end, Counter())[-2:]
                got = {r["bi"]: r for *_, r in tracks.issue(prev, now, Counter())}
                known = {int(r["bi"]): r for r in file_rows if int(r["t"]) == t}
                assert got.keys() == known.keys()
                for i, row in got.items():
                    np.testing.assert_allclose(list(row.values()), [float(known[i][k]) for k in row],
                                               atol=1e-9, rtol=0)
                checked += len(got)
            chosen.remove(key)
            if not chosen:
                break
        assert not chosen
    print("Unchanged decisions after truncation and label replacement:", checked)


if __name__ == "__main__":
    main()
    if len(sys.argv) > 1:
        rows = recount(Path(sys.argv[1]))
        if len(sys.argv) > 2:
            cutoff(Path(sys.argv[2]), rows)
