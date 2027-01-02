"""Rebuild the full case inventory from archive indices and refit by augmented least squares."""
from collections import defaultdict
from itertools import combinations, groupby, product
import json
import math
from pathlib import Path
import runpy
from statistics import mean


api = runpy.run_path(str(Path(__file__).with_name("score.py")))
import numpy as np


def inputs(path, archive):
    raw = api["decode"](path, archive)
    keys = (("Tag_ID", "Start_UTC", "depth_first", "nBUZZ", "SELmax") if archive == 0 else
            ("ind", "datetime", "depth_first", "BUZZ_pres", "SEL_max_incr"))
    frame = raw["mtab"].loc[:, list(keys)].copy()
    frame.columns = ["tag", "seconds", "depth", "mark", "level"]
    frame.insert(0, "locator", range(1, len(frame) + 1))
    frame["tick"] = np.rint(frame.seconds.to_numpy(dtype=float) * 10).astype(np.int64)
    for field in ("depth", "mark", "level"):
        frame[field] = frame[field].to_numpy(dtype=float, na_value=np.nan)
    if archive == 0:
        finite = np.isfinite(frame.mark) & (frame.mark >= 0)
        frame.loc[finite, "mark"] = 1 * (frame.loc[finite, "mark"] > 0)
        frame.loc[~finite, "mark"] = np.nan
    else:
        frame.loc[~frame.mark.isin((0, 1)), "mark"] = np.nan

    tracks = {}
    schedule = defaultdict(list)
    focal = []
    for tag, rows in frame.groupby("tag", observed=True):
        tracks[tag] = rows.set_index("tick").sort_index()
        if archive == 1:
            ticks = sorted(int(t) for t in rows.loc[rows.level > 0, "tick"])
            for _, seq in groupby(enumerate(ticks), key=lambda item: item[1] - 600 * item[0]):
                run = [tick for _, tick in seq]
                schedule[tag].append((run[0], run[-1] + 600, "PAS", tag))
    if archive == 0:
        table = raw["etab"]
        table = table.loc[table.Session.isin(("CAS", "HPAS", "MPAS"))]
        for name, start, stop, mode, selected in table[
            ["Tag_ID", "Start_UTC", "End_UTC", "Session", "Focal"]
        ].itertuples(index=False, name=None):
            entry = (round(start * 10), round(stop * 10), mode, name)
            schedule[name].append(entry)
            if selected == True and name.startswith(("sw16_", "sw17_")):
                focal.append(entry)
        focal = [min(items) for _, items in groupby(sorted(focal, key=lambda p: (p[3], p[2])),
                                                  key=lambda p: (p[3], p[2]))]
    return tracks, schedule, sorted(focal)


def matched_sessions(schedule):
    out = {}
    for encounter, members in api["PAIRS"].items():
        out[encounter] = sorted(
            (a, b) for i, j in combinations(members, 2)
            for a, b in product(schedule[i], schedule[j])
            if a[2] == b[2] and max(abs(a[0] - b[0]), abs(a[1] - b[1])) <= 1200
            and min(a[1] - a[0], b[1] - b[0]) >= 21000
            and max(a[1] - a[0], b[1] - b[0]) <= 27000
        )
    found = {k: len(v) for k, v in out.items()}
    assert found == api["EXPECTED"], found
    return out


def training_groups(focal, tracks):
    tags = {p[3]: int(min(q[0] for q in focal if q[3] == p[3]) // 864000) for p in focal}
    allies = {tag: {tag} for tag in tags}
    for a, b in combinations(tags, 2):
        ai, bi = tracks[a].index, tracks[b].index
        if tags[a] == tags[b] or (ai[0] <= bi[-1] and bi[0] <= ai[-1]) or a[-4:-1] == b[-4:-1] in ("182", "186"):
            united = allies[a] | allies[b]
            for tag in united:
                allies[tag] = united
    return {tag: str(min(tags[r] for r in related)) for tag, related in allies.items()}


def group_features(rows, depth, cue):
    depth_values = rows.depth.reindex([depth - 1200, depth - 600, depth]).tolist()
    mark_values = rows.mark.reindex([cue - 1200, cue - 600, cue]).tolist()
    if any(t not in rows.index for t in (depth - 1200, depth - 600, depth, cue - 1200, cue - 600, cue)):
        return "history_gap", []
    if any(not math.isfinite(value) for value in depth_values):
        return "missing_depth", []
    if any(not math.isfinite(value) for value in mark_values):
        return "missing_mark", []
    p, q, r = depth_values
    return "", [r, r - q, q - p, abs(r - q), mean(mark_values[:2])]


def issue_windows(tracks, a, b, group, session, offset, donor, calibration):
    start, stop = max(a[0], b[0]), min(a[1], b[1])
    earlier_tag = min(a[3], b[3])
    a_shift = offset if a[3] == earlier_tag else 0
    b_shift = offset if b[3] == earlier_tag else 0
    a_data, b_data = tracks[a[3]].copy(deep=False), tracks[b[3]].copy(deep=False)
    a_data.index = a_data.index + a_shift
    b_data.index = b_data.index + b_shift
    left, right = max(a[0] + a_shift, b[0] + b_shift), min(a[1] + a_shift, b[1] + b_shift)
    a_phase, b_phase = int(a_data.index[0]) % 600, int(b_data.index[0]) % 600
    nominal = int(b_data.index[0]) - b_shift
    starts = [value for value in range(start, stop - 599) if (value - nominal) % 600 == 0][::3]
    later = int(b[3].startswith("sw19_"))
    for original in starts:
        t = original + b_shift
        out = {"key": f"{session}:{b[3]}:{original}", "group": group, "session": session, "t": original}
        a_cue = next(x for x in range(t - 1200, t - 1800, -1) if x % 600 == a_phase)
        b_cue = next(x for x in range(t - 1200, t - 1800, -1) if x % 600 == b_phase)
        a_depth = next(x for x in range(t, t - 600, -1) if x % 600 == a_phase)
        if t < left or t + 600 > right:
            yield dict(out, reason="target_outside")
            continue
        if min(a_cue, b_cue) < left and donor or b_cue < left:
            yield dict(out, reason="cue_outside")
            continue
        if t not in b_data.index or t + 600 not in b_data.index:
            yield dict(out, reason="target_gap")
            continue
        error_b, history_b = group_features(b_data, t, b_cue)
        error_a, history_a = group_features(a_data, a_depth, a_cue) if donor else ("", [])
        if error_b or error_a:
            yield dict(out, reason=error_b or error_a)
            continue
        target = float(b_data.at[t + 600, "depth"])
        if not math.isfinite(target):
            yield dict(out, reason="missing_target")
            continue
        levels = ([float(a_data.at[a_cue, "level"])] if donor else []) + [float(b_data.at[b_cue, "level"])]
        if not all(math.isfinite(v) and (later == 0 or v > 0) for v in levels):
            yield dict(out, reason="missing_level")
            continue
        b_mark = float(b_data.at[b_cue, "mark"])
        elapsed = (t - left) / 600
        result = dict(out, reason="ok", x=history_a + history_b + [
            b_mark, later, int(b[2] == "CAS"), int(b[2] == "HPAS"), elapsed, min(elapsed, 20)],
            exposure=levels if calibration else ([0, 0] + levels if later else levels + [0, 0]),
            mark=None, future=None, y=abs((target - history_b[0]) - history_b[1]),
            b_row=int(b_data.at[t, "locator"]), b_cue=int(b_data.at[b_cue, "locator"]),
            a_cue=None, archive=later, b_history_first=b_cue - 1200,
            a_history_first=None, a_history_last=None,
        )
        if donor:
            f = next(x for x in range(t + 1200, t + 1800) if x % 600 == a_phase)
            future = a_data.at[f, "mark"] if f + 600 <= right and f in a_data.index else np.nan
            result.update(a_cue=int(a_data.at[a_cue, "locator"]), mark=float(a_data.at[a_cue, "mark"]),
                          future=float(future) if math.isfinite(future) else None,
                          a_history_first=a_cue - 1200, a_history_last=a_depth)
        yield result


def recount(paths):
    first, s1, focal = inputs(paths[0], 0)
    second, s2, _ = inputs(paths[1], 1)
    tracks = {**first, **second}
    passes = defaultdict(list, {**s1, **s2})
    matched = matched_sessions(passes)
    fold = training_groups(focal, tracks)
    reconstructed = {}
    for offset in (0, -200, 200):
        reconstructed[f"pair_{offset}"] = [
            row for group, sessions in matched.items()
            for i, (a, b) in enumerate(sessions, 1)
            for sender, receiver in ((a, b), (b, a))
            for row in issue_windows(tracks, sender, receiver, group, f"{group}/{i}", offset, True, False)
        ]
    for archive in (0, 1):
        reconstructed[f"matched_cal_{archive}"] = [
            dict(row, fold=fold.get(a[3], fold.get(b[3])) if archive == 0 else group)
            for group, sessions in matched.items()
            for i, (a, b) in enumerate(sessions, 1)
            if int(b[3].startswith("sw19_")) == archive
            for sender, receiver in ((a, b), (b, a))
            for row in issue_windows(tracks, sender, receiver, group, f"{group}/{i}", 0, False, True)
        ]
    lategroup = api["LATE_GROUP"]
    later = [p for tag in lategroup for p in sorted(passes[f"sw19_{tag}"]) if 21000 <= p[1] - p[0] <= 27000]
    for archive, sessions in enumerate((focal, later)):
        reconstructed[f"wide_{archive}"] = [
            row for i, p in enumerate(sessions, 1)
            for row in issue_windows(tracks, p, p, fold[p[3]] if archive == 0 else lategroup[p[3][5:]],
                                     f"W{archive}/{i}", 0, False, True)
        ]
    return reconstructed


def augmented(train, y, test):
    mu = np.mean(train, axis=0)
    sigma = np.sqrt(np.mean((train - mu) ** 2, axis=0))
    good = sigma != 0
    x = (train[:, good] - mu[good]) / sigma[good]
    z = (test[:, good] - mu[good]) / sigma[good]
    first = np.column_stack((np.ones(len(train)), x))
    penalty = np.column_stack((np.zeros(good.sum()), np.sqrt(20) * np.eye(good.sum())))
    coef = np.linalg.lstsq(np.vstack((first, penalty)), np.r_[y, np.zeros(good.sum())], rcond=None)[0]
    return np.clip(coef[0] + z @ coef[1:], 0, None)


def compare(a, b):
    if isinstance(a, dict):
        assert a.keys() == b.keys(), (a.keys(), b.keys())
        for key in a:
            compare(a[key], b[key])
    elif isinstance(a, list):
        assert len(a) == len(b), (len(a), len(b))
        for x, y in zip(a, b):
            compare(x, y)
    elif isinstance(a, float) and isinstance(b, (int, float)):
        assert math.isclose(a, b, rel_tol=0, abs_tol=2e-9), (a, b)
    else:
        assert a == b, (a, b)


def verify_equal_weights(summaries, cases):
    lookup = {record["key"]: record for rows in cases.values() for record in rows}
    for panel, result in summaries.items():
        for model, errors in result.get("case_losses", {}).items():
            selected = sorted((lookup[key]["group"], lookup[key]["session"], error)
                              for key, error in zip(result["keys"], errors))
            groups = {}
            for group, group_rows in groupby(selected, key=lambda r: r[0]):
                per_pass = [mean(row[2] for row in rows)
                            for _, rows in groupby(group_rows, key=lambda r: r[1])]
                groups[group] = mean(per_pass)
            compare(result["models"][model]["groups"], groups)
            compare(result["models"][model]["overall"], mean(groups.values()))


def main():
    args = api["arguments"]()
    expected = json.loads(args.cases.read_text(encoding="utf-8"))
    panels = recount((args.s148m, args.s160w))
    compare(expected["panels"], panels)
    summaries = api["report"](panels, augmented)
    compare(expected["summaries"], summaries)
    verify_equal_weights(summaries, panels)
    print(f"Verified {sum(map(len, panels.values()))} case records, {len(summaries)} panels, "
          "all held losses and group and pass weights (absolute tolerance 2e-9).")


if __name__ == "__main__":
    main()
