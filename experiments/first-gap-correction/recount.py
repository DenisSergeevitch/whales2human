"""Recount the two supported full panels from the S06 sensors.

Share T-936's S19A candidate list and T-2647's fitted matrices. Independently
apply the angle transform, select sensor windows and fit the two radius tests.
No May, restricted panels, other acceleration outcomes or confidence limits.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat

MODES = ("raw", "whole", "both", "pitch", "head", "whole+cut")
PINS = {
    "motion_transfer_test_windows.py": "0a4ec2e78820309b467dc2e5adbe1e0331042f314f479e7e06fa274fb96c866d",
    "translator/sensors.sha256": "5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35",
    "nose-axis/stays.csv": "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82",
}


def checked(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"wrong version of {path.name}")
    return path


def angles(sensor, ticks, stays):
    """Rotate the two vectors only in each corrected interval.

    Pitch by atan2 and heading by the two horizontal projections, multiplying
    both projections by |a| * hypot(a_y, a_z) to remove the denominators.
    Preserve the stored precision on assignment, like T-2669.
    """
    fixed = np.stack([sensor[k][ticks] for k in ("pitch", "roll", "head")], axis=1)
    crossed = False
    for start, stop, matrix in stays:
        j = (ticks >= start) & (ticks < stop)
        crossed |= any(0 < edge < len(sensor["A"]) and edge in ticks for edge in (start, stop))
        if not j.any():
            continue
        a, b, c = matrix @ sensor["A"][ticks[j]].T
        u, v, w = matrix @ sensor["M"][ticks[j]].T
        h = np.hypot(b, c)
        if np.any(h == 0):
            raise ValueError("undefined roll")
        fixed[j, 0] = np.arctan2(a, h)
        fixed[j, 1] = np.arctan2(b, c)
        fixed[j, 2] = np.arctan2((w*b-v*c)*np.hypot(a, h), u*h*h-a*(b*v+c*w))
    return fixed, crossed


def features(p, a, depth, posture, acc):
    old = acc[60:121]
    steps = np.diff(old, axis=0)
    radii = np.linalg.norm(old[1:]-old[0], axis=1)
    lengths = np.linalg.norm(steps, axis=1)
    total = lengths.sum()
    area = np.linalg.norm(np.cross(steps[1:], steps[:-1]), axis=1).sum()
    scale = lengths[1:] @ lengths[:-1]
    future = acc[121:]
    reach = np.linalg.norm(future-future[0], axis=1).max()
    path = np.linalg.norm(np.diff(future, axis=0), axis=1).sum()
    span = np.log(sum(a.gaps[:3])/1e7)
    x = [np.log((a.start-p.start)/1e7), np.log(sum(p.gaps[:3])/1e7), span,
         np.log(p.gaps[0]/1e7), np.log1p(total), np.log1p(lengths.max()),
         radii.max()/total if total else 0., 1-radii[-1]/total if total else 1.,
         area/scale if scale else 0., np.mean(radii[30:] <= np.median(radii[:30]))]
    for k, y in enumerate((depth, *posture.T)):
        z = y[60:121]
        if k == 3:
            x.extend((np.sin(z[-1]), np.cos(z[-1])))
        else:
            x.append(np.degrees(z[-1]) if k else z[-1])
        delta = np.diff(z)
        if k:
            delta = np.degrees(np.angle(np.exp(1j*delta)))
        x.extend((delta.sum(), abs(delta).sum()))
    gaps = np.log(np.asarray(a.gaps[:3])/1e7)
    history = x + [np.log(sum(a.gaps[1:3])/1e7)]
    order = x + [span**2, *sorted(gaps)]
    models = [history, history+[gaps[0]], order] + [order+[t] for t in gaps]
    return models, reach/path if path else 0.


def samples(exp, source):
    pinned = {key: checked(exp/key, val) for key, val in PINS.items()}
    src = run_path(str(pinned["motion_transfer_test_windows.py"]))
    days = src["read"](source)
    pins = {name[5:9]: (name, h) for h, name in map(str.split,
            pinned["translator/sensors.sha256"].read_text().splitlines())}
    fixes = defaultdict(list)
    with pinned["nose-axis/stays.csv"].open(newline="") as f:
        for row in csv.DictReader(f):
            if row["drifts"] == "1" or float(row["off"]) >= 20:
                ticks = [int(row[k])*10 for k in ("from_s", "to_s")]
                mat = np.array(list(map(float, list(row.values())[6:]))).reshape(3, 3)
                fixes[row["tag"]].append((*ticks, mat))
    output = defaultdict(list)
    for date, records in sorted(days.items()):
        for rec in sorted(records):
            tag = rec[2:]
            if tag not in src["TAGS"]+src["ALT"]:
                continue
            name, digest = pins[tag]
            mat = checked(source/"S06"/name, digest)
            fields = ("p", "pitch", "roll", "head", "A", "M")
            d = loadmat(mat, variable_names=["fs", *fields], squeeze_me=True)
            if d["fs"] != 10:
                raise ValueError(name)
            stop = min(*(len(d[k]) for k in fields), 10*(src["END"].get(tag, 10**8)-30))
            last = defaultdict(lambda: -10**9)
            for q, p, a in src["anchors"](records, rec):
                ticks = np.arange(-120, 62)+q//1_000_000
                if ticks[0] < 0 or ticks[-1] >= stop:
                    continue
                fixed, crossed = angles(d, ticks, fixes[name[:9]])
                raw = np.stack([d[k][ticks] for k in fields[1:4]], axis=1)
                acc = d["A"][ticks].astype(float)
                depth = d["p"][ticks].astype(float)
                for mode in MODES:
                    if q-last[mode] < 61_000_000 or (crossed and mode == "whole+cut"):
                        continue
                    pitch = mode in ("both", "pitch")
                    head = mode in ("both", "head") and tag not in ("106b", "114b", "119b")
                    mask = np.full(3, mode.startswith("whole")) | [pitch, False, head]
                    z = np.where(mask, fixed, raw).astype(float)
                    if not all(np.isfinite(m).all() for m in (acc, depth, z)):
                        continue
                    last[mode] = q
                    output[mode].append((date, tag, p.row, a.row, tag in src["ALT"],
                                         *features(p, a, depth, z, acc)))
    return output


def predict(x, y, train, test):
    # Centred ridge via singular values, no normal equations.
    spread = x[train].std(0)
    z = (x-x[train].mean(0))/np.where(spread < 1e-12, 1., spread)
    u, s, vt = np.linalg.svd(z[train], full_matrices=False)
    mean = y[train].mean()
    beta = vt.T @ ((s/(s*s+10)) * (u.T @ (y[train]-mean)))
    return mean + z[test] @ beta, beta[-1], z[test, -1]


def daily(rows):
    days, tags, _, _, alternate, designs, y = zip(*rows)
    models = [np.array(m) for m in zip(*designs)]
    counts = Counter(tags)
    days, tags, alt, y = map(np.asarray, (days, tags, alternate, y))
    for name, member in (("original", ~alt), ("alternate", alt)):
        panel = member & [counts[t] >= 2 for t in tags]
        for d in sorted(set(days[panel])):
            train = (~alt) & (days != d)
            test = panel & (days == d)
            estimates = [predict(m, y, train, test) for m in models]
            pred = [a for a, b, c in estimates]
            pred.append(np.mean(pred[3:6], axis=0))
            loss = abs(np.stack(pred)-y[test]).mean(1)
            p, slope, cue = estimates[1]
            donors = []
            for j, t in enumerate(tags[test]):
                use = (tags[test] == t)
                use[j] = False
                donors.append(abs(p[j]+slope*(cue[use]-cue[j])-y[test][j]).mean())
            median = abs(np.median(y[train])-y[test]).mean()
            yield name, d, int(test.sum()), np.r_[loss, estimates[3][1], median,
                                                 np.mean(donors), slope]


def reference(logs, mode):
    """Compare day-level values to unmodified T-921 and T-936 output files."""
    known = {}
    for study in ("921", "936"):
        for line in (logs/f"{study}-{mode}.out").read_text().splitlines():
            r = line.split()
            if study == "921" and r[:2] == ["date", "all"] and r[3] == "radius":
                panel = r[2]
            elif study == "936" and r[:3] == ["date", "nearest", "all"] and r[3] != "omitted":
                panel = r[3]
            else:
                continue
            key = study, panel, r[4], int(r[5])
            if key in known:
                raise ValueError(f"duplicate reference date {key}")
            known[key] = np.array(r[6:], float)
    return known


def additional_outputs(logs, mode):
    """Apply T-921's full-panel retirement gate to all four published outputs."""
    scores = {}
    for line in (logs/f"921-{mode}.out").read_text().splitlines():
        r = line.split()
        if r[:2] == ["mean", "all"]:
            panel, measure = r[2:4]
            if int(r[4]) < 30 or int(r[5]) < 5:
                raise ValueError("unsupported panel")
            cue, history, median, donor, slope = map(float, r[-5:])
            scores[measure, panel] = (history-cue, donor-cue, median-cue, slope)
    for key in ("radius", "return", "cross", "revisit"):
        screen = [scores[key, panel] for panel in ("original", "alternate")]
        outcome = "retire" if min(map(min, screen)) <= 0 else "survives retirement gate"
        print("T-921 scorer", mode, key, outcome,
              "history, donor, median gains and slope per panel",
              *(f"{z:+.9f}" for row in screen for z in row))


def main(root, source, logs):
    data = samples(root/"experiments", source)
    print("date mode panel day n old_history old_first unordered first second third",
          "ensemble first_slope old_median old_substitution old_slope")
    print("columns gains mode panel n dates T-921(history substitution median)",
          "T-936(unordered second third ensemble)")
    for mode in MODES:
        if mode != "whole+cut" and [r[:4] for r in data[mode]] != [r[:4] for r in data["raw"]]:
            raise ValueError("window keys changed")
        if logs:
            ref = reference(logs, mode)
            differences = []
        groups = defaultdict(list)
        for panel, date, n, metrics in daily(data[mode]):
            print("date", mode, panel, date, n, *(f"{x:.10f}" for x in metrics))
            groups[panel].append((n, metrics))
            if logs:
                for study, ours in [("921", metrics[[1, 0, 8, 9, 10]]), ("936", metrics[:8])]:
                    chk = ref.pop((study, panel, date, n))
                    np.testing.assert_allclose(chk, ours, rtol=0, atol=1e-9)
                    differences.extend(abs(chk-ours))
        if logs:
            if ref:
                raise ValueError("unmatched published rows")
            print("checked", mode, len(differences), "max error", max(differences))
            additional_outputs(logs, mode)
        for panel, vals in groups.items():
            n, metrics = zip(*vals)
            avg = np.mean(metrics, axis=0)
            gains = np.r_[avg[[0, 9, 8]]-avg[1], avg[[2, 4, 5, 6]]-avg[3]]
            print("gains", mode, panel, sum(n), len(n), *(f"{x:+.10f}" for x in gains))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path, help="repository root")
    cli.add_argument("inputs", type=Path, help="contains S19A/retag.csv and S06/")
    cli.add_argument("--against", type=Path, help="folder with 921-MODE.out and 936-MODE.out")
    args = cli.parse_args()
    main(args.root, args.inputs, args.against)
