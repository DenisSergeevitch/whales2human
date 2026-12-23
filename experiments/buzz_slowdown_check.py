"""Independently reconstruct and verify the primary slowdown forecasts."""
import argparse
import hashlib
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

TRAIN = {"05-199": ("199a", "199b", "199c"), "17-182": ("182a", "182b"), "17-186": ("186a", "186b")}
TEST = {"19-1": ("241a", "241b"), "19-3": ("244a", "245a"), "19-8": ("255b", "255c"), "19-9": ("259a", "259b")}
STOP = {"17-182": "2017-07-01T22:18", "17-186": "2017-07-06T04:12"}
PINS = {"Manuscript_mtab_etab.Rd": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
        "Supplementary_data.Rdata": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"}
SIGN = np.array([1., -1., -1., 1.])


def load(folder, transfer):
    name = "Supplementary_data.Rdata" if transfer else "Manuscript_mtab_etab.Rd"
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"checksum mismatch: {name}")
    data = rdata.read_rda(path)
    m = data["mtab"]
    if transfer:
        fields = ["datetime", "depth_first", "fluken", "BUZZ_pres"]
        m["use"] = data["fitBool_baseline"]
    else:
        fields = ["Start_UTC", "depth_first", "fl_rate", "nBUZZ"]
        m["use"] = True
    tags = {}
    groups = TEST if transfer else TRAIN
    for group, names in groups.items():
        for name in names:
            label = "sw" + group[:2] + "_" + name
            key = "ind" if transfer else "Tag_ID"
            g = m[m[key] == label]
            tm, depth, stroke, buzz = g[fields].to_numpy(dtype=float, na_value=np.nan).T
            assert len(g) > 5
            assert np.all(np.diff(tm) == 60)
            assert np.all(np.diff(g.index) == 1)
            assert datetime.fromtimestamp(tm[0], UTC).strftime("%j") == name[:3]
            use = g.use.to_numpy(dtype=bool)
            if group in STOP:
                end = datetime.fromisoformat(STOP[group]).replace(tzinfo=UTC).timestamp()
                use = use & (tm <= end)
            valid = np.isfinite(buzz)
            if transfer:
                assert set(buzz[valid]) <= {0, 1}
            else:
                buzz = np.where(valid, (buzz > 0).astype(float), np.nan)
            tags[name] = (tm, g.index.to_numpy(), depth, stroke, buzz, use)
    return tags


def covered(tag, i):
    tm, _, depth, stroke, buzz, use = tag
    return (5 <= i < len(tm) and use[i-5:i+1].all()
            and np.isfinite(depth[i-5:i+1]).all()
            and np.isfinite(stroke[i-5:i]).all()
            and np.isfinite(buzz[i-5:i]).all())


def history(tag, i, donor=False):
    _, _, depth, stroke, buzz, _ = tag
    z = depth[i-5:i+1]
    delta = np.diff(z)
    s = stroke[i-5:i]
    b = buzz[i-5:i]
    clicks = [b[:-1].mean()] if donor else [b[-1], b.mean()]
    return [z[-1], delta[-1], abs(delta[-1]), np.sign(delta[-1]),
            delta[-2], z[-1]-z[0], s[-1], s.mean(), *clicks]


def reconstruct(tags, groups):
    """Forward join each eligible A cue boundary to B at +60 through <120 s."""
    rows = []
    for group, names in groups.items():
        for source, recipient in zip(names, names[1:] + names[:1]):
            a = tags[source]
            b = tags[recipient]
            # With exact 60 s spacing the window has at most one B boundary.
            for cue_minute in range(len(a[0]) - 1):
                cue_boundary = cue_minute + 1
                if not covered(a, cue_boundary):
                    continue
                lo = np.searchsorted(b[0], a[0][cue_boundary] + 60, side="left")
                hi = np.searchsorted(b[0], a[0][cue_boundary] + 120, side="left")
                for i in range(lo, hi):
                    if not covered(b, i):
                        continue
                    step = b[2][i] - b[2][i-1]
                    if b[2][i] < 100 or abs(step) < 10 or b[4][i-1] != 0:
                        continue
                    if i + 1 >= len(b[0]) or not b[5][i+1]:
                        continue
                    if not np.isfinite([b[2][i+1], b[4][i]]).all():
                        continue
                    gap = a[2][cue_boundary] - b[2][i]
                    x = history(b, i) + history(a, cue_boundary, True)
                    x += [abs(gap), float(gap * step > 0)]
                    buzz = int(b[4][i])
                    slow = int(2 * abs(b[2][i+1]-b[2][i]) <= abs(step))
                    rows.append({"group": group, "A": source, "B": recipient,
                                 "ar": str(a[1][cue_minute]), "br": str(b[1][i]),
                                 "x": int(a[4][cue_minute]), "y": 2*buzz+slow,
                                 "features": np.asarray(x)})
    return rows


def predict(train, test, width):
    fit = np.asarray([r["features"][:width] for r in train])
    scale = fit.std(axis=0)
    scale[scale == 0] = 1
    labels = np.array([r["y"] for r in train])
    pred = []
    for row in test:
        query = row["features"][:width]
        distances = np.sum(((fit-query)/scale)**2, axis=1)
        neighbors = np.argsort(distances, kind="stable")[:40]
        p = (1 + np.bincount(labels[neighbors], minlength=4)) / 44
        q = np.mean([train[k]["x"] for k in neighbors])
        pred.append((p, q))
    return pred


def verify(folder, casefile):
    train = reconstruct(load(folder, False), TRAIN)
    test = reconstruct(load(folder, True), TEST)
    got = pd.read_csv(casefile, dtype={"ar": str, "br": str})
    required = ["group", "A", "B", "ar", "br", "x", "y", "q"]
    required += [f"{m}{i}" for m in ("H", "C", "F") for i in range(4)]
    required += [m+s for m in ("H", "C", "F") for s in ("", "joint", "pick", "miss")]
    missing = [column for column in required if column not in got]
    assert not missing, f"missing output columns: {missing}"
    assert len(got) == len(test), f"case count differs: {len(got)} versus {len(test)}"
    h = predict(train, test, 10)
    c = predict(train, test, 21)
    actual = []
    for i, row in enumerate(test):
        g = got.iloc[i]
        for key in ("group", "A", "B", "ar", "br"):
            assert str(g[key]) == str(row[key]), f"case {i}: {key} differs"
        assert g.x == row["x"] and g.y == row["y"], f"case {i}: cue or outcome differs"
        hp = h[i][0]
        cp, q = c[i]
        assert abs(g.q-q) < 1e-12, f"case {i}: neighbour buzz fraction"
        delta = .5 * (row["x"]-q) * cp.min()
        fp = cp + delta * SIGN
        actual.append((hp, cp, fp))
        y = np.eye(4)[row["y"]]
        for name, p in zip(("H", "C", "F"), (hp, cp, fp)):
            observed = g[[f"{name}{k}" for k in range(4)]].to_numpy(float)
            np.testing.assert_allclose(observed, p, rtol=0, atol=2e-10,
                                       err_msg=f"case {i}: {name} probabilities")
            loss = 1 + p @ p - 2*p[row["y"]]
            joint = (p[3]-y[3])**2
            miss = int(np.argmax(p) != row["y"])
            assert np.isclose(g[name], loss, rtol=0, atol=2e-10), f"case {i}: {name} loss"
            assert np.isclose(g[name+"joint"], joint, rtol=0, atol=2e-10), f"case {i}: {name}joint loss"
            assert int(g[name+"pick"]) == int(np.argmax(p)), f"case {i}: {name} pick"
            assert int(g[name+"miss"]) == miss, f"case {i}: {name} miss"
    print("verified", len(test), "eligible cases from", len(train), "training cases")
    scores = pd.DataFrame({"group": [r["group"] for r in test],
                           "B": [r["B"] for r in test],
                           "y": [r["y"] for r in test]})
    for pi, name in enumerate("HCF"):
        p = np.asarray([row[pi] for row in actual])
        scores[name] = np.sum((p-np.eye(4)[scores.y.to_numpy()])**2, axis=1)
        scores[name+"joint"] = (p[:, 3]-(scores.y.to_numpy()==3))**2
    for group in [*sorted(scores.group.unique()), "overall"]:
        sub = scores if group == "overall" else scores[scores.group == group]
        pair = sub.groupby("B")[[(m+s) for m in ("H", "C", "F") for s in ("", "joint")]].mean()
        mean = pair.mean()
        print(group, {key: round(float(val), 12) for key, val in mean.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    verify(args.input, args.cases)


if __name__ == "__main__":
    main()
