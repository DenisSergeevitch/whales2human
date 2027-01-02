"""Frozen paired and calibration pressure forecasts; see plan.md."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
import math
import os
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
import rdata


MIN = 600
DAY = 864000
DIGESTS = (
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
)
PAIRS = {
    "199": ("sw05_199a", "sw05_199b", "sw05_199c"),
    "182": ("sw17_182a", "sw17_182b"),
    "186": ("sw17_186a", "sw17_186b"),
    "241": ("sw19_241a", "sw19_241b"),
    "244-245": ("sw19_244a", "sw19_245a"),
    "255": ("sw19_255b", "sw19_255c"),
    "259": ("sw19_259a", "sw19_259b"),
}
EXPECTED = dict(zip(PAIRS, [0, 3, 3, 3, 2, 0, 0]))
LATE_GROUP = {
    "241a": "241", "241b": "241", "243a": "243", "244a": "244-245", "245a": "244-245",
    "248b": "248", "250a": "250", "253b": "253", "253c": "253", "254a": "254",
    "255b": "255", "255c": "255", "255d": "255", "259a": "259", "259b": "259",
}
MODES = {"CAS", "HPAS", "MPAS"}


@dataclass(frozen=True, order=True)
class Pass:
    start: int
    stop: int
    mode: str
    tag: str


@dataclass(frozen=True)
class Minute:
    row: int
    depth: float
    mark: float
    level: float


def decode(path, archive):
    if sha256(Path(path).read_bytes()).hexdigest() != DIGESTS[archive]:
        raise ValueError(f"Unexpected archive digest for {Path(path).name}")
    constructors = {
        **rdata.conversion.DEFAULT_CLASS_MAP,
        "POSIXct": lambda values, attrs: values,
        "POSIXt": lambda values, attrs: values,
    }
    return rdata.read_rda(path, constructor_dict=constructors)


def normalize_mark(value, archive):
    if not math.isfinite(value):
        return math.nan
    if archive == 0 and value >= 0:
        return float(value > 0)
    return value if archive == 1 and value in (0, 1) else math.nan


def load(paths):
    rows, passes, focal = {}, defaultdict(list), {}
    for archive, path in enumerate(paths):
        data = decode(path, archive)
        table = data["mtab"]
        tag, time, mark, level = (
            ("Tag_ID", "Start_UTC", "nBUZZ", "SELmax") if archive == 0
            else ("ind", "datetime", "BUZZ_pres", "SEL_max_incr")
        )
        pressure = table["depth_first"].to_numpy(dtype=float, na_value=np.nan)
        marks = table[mark].to_numpy(dtype=float, na_value=np.nan)
        levels = table[level].to_numpy(dtype=float, na_value=np.nan)
        ticks = np.rint(10 * table[time].to_numpy(dtype=float)).astype(np.int64)
        for index, name in enumerate(table[tag].astype(str)):
            series = rows.setdefault(name, {})
            instant = int(ticks[index])
            if instant in series:
                raise ValueError(f"Repeated clock on {name}")
            series[instant] = Minute(
                index + 1, float(pressure[index]), normalize_mark(float(marks[index]), archive),
                float(levels[index]),
            )
        if archive == 0:
            for row in data["etab"].itertuples():
                if row.Session not in MODES:
                    continue
                session = Pass(round(row.Start_UTC * 10), round(row.End_UTC * 10), row.Session, row.Tag_ID)
                passes[session.tag].append(session)
                if row.Focal == True and session.tag.startswith(("sw16_", "sw17_")):
                    key = (session.tag, session.mode)
                    focal[key] = min(focal.get(key, session), session)
        else:
            for name in (tag for tag in rows if tag.startswith("sw19_")):
                active = sorted(tick for tick, minute in rows[name].items() if minute.level > 0)
                for tick in active:
                    if not passes[name] or passes[name][-1].stop != tick:
                        passes[name].append(Pass(tick, tick + MIN, "PAS", name))
                    else:
                        last = passes[name][-1]
                        passes[name][-1] = Pass(last.start, tick + MIN, last.mode, name)
    for name in rows:
        if len({tick % MIN for tick in rows[name]}) != 1:
            raise ValueError(f"Minute lattice disagrees on {name}")
    return rows, passes, sorted(focal.values())


def chosen_passes(passes):
    matched = {}
    for group, members in PAIRS.items():
        pairs = []
        for a, b in combinations(members, 2):
            for left, right in product(passes[a], passes[b]):
                if left.mode != right.mode:
                    continue
                if all(35 * MIN <= p.stop - p.start <= 45 * MIN for p in (left, right)) and (
                    abs(left.start - right.start) <= 2 * MIN and abs(left.stop - right.stop) <= 2 * MIN
                ):
                    pairs.append((left, right))
        matched[group] = sorted(pairs)
    found = {group: len(pairs) for group, pairs in matched.items()}
    if found != EXPECTED:
        raise ValueError(f"Session count differs from #342: {found}")
    return matched


def ticks_at_or_before(phase, limit):
    return limit - (limit - phase) % MIN


def shifts(rows, delta):
    return {instant + delta: minute for instant, minute in rows.items()}


def history(rows, depth_end, cue):
    depth_times = (depth_end, depth_end - MIN, depth_end - 2 * MIN)
    mark_times = (cue, cue - MIN, cue - 2 * MIN)
    if not all(tick in rows for tick in (*depth_times, *mark_times)):
        return "history_gap"
    d0, d1, d2 = (rows[tick].depth for tick in depth_times)
    if not all(map(math.isfinite, (d0, d1, d2))):
        return "missing_depth"
    m0, m1, m2 = (rows[tick].mark for tick in mark_times)
    if not all(map(math.isfinite, (m0, m1, m2))):
        return "missing_mark"
    return [d0, d0 - d1, d1 - d2, abs(d0 - d1), (m1 + m2) / 2]


def early_groups(focal, rows):
    first = {}
    for p in sorted(focal):
        first.setdefault(p.tag, p.start // DAY)
    labels = {tag: str(day) for tag, day in first.items()}
    for a, b in combinations(sorted(first), 2):
        shared = max(min(rows[a]), min(rows[b])) <= min(max(rows[a]), max(rows[b]))
        if shared or first[a] == first[b] or {a[-4:-1], b[-4:-1]} in ({"182"}, {"186"}):
            old, new = max(labels[a], labels[b]), min(labels[a], labels[b])
            labels = {tag: new if label == old else label for tag, label in labels.items()}
    return labels


def window(rows, pair, group, session, nominal_start, nominal_stop, shift=0,
           calibration=False, use_both=True):
    b = pair[-1]
    a = pair[0]
    source_tag = min(p.tag for p in pair)
    delta_b = shift if b.tag == source_tag else 0
    delta_a = shift if a.tag == source_tag else 0
    b_rows = shifts(rows[b.tag], delta_b)
    a_rows = shifts(rows[a.tag], delta_a)
    a_phase, b_phase = next(iter(a_rows)) % MIN, next(iter(b_rows)) % MIN
    left = max(a.start + delta_a, b.start + delta_b)
    right = min(a.stop + delta_a, b.stop + delta_b)
    nominal_phase = next(iter(rows[b.tag])) % MIN
    first = nominal_start + (nominal_phase - nominal_start) % MIN
    later = int(b.tag.startswith("sw19_"))
    for nominal_t in range(first, nominal_stop - MIN + 1, 3 * MIN):
        t = nominal_t + delta_b
        key = f"{session}:{b.tag}:{nominal_t}"
        record = {"key": key, "group": group, "session": session, "t": nominal_t}
        if not (left <= t and t + MIN <= right):
            yield dict(record, reason="target_outside")
            continue
        bc = ticks_at_or_before(b_phase, t - 2 * MIN)
        ac = ticks_at_or_before(a_phase, t - 2 * MIN)
        if bc < left or (use_both and ac < left):
            yield dict(record, reason="cue_outside")
            continue
        if t not in b_rows or t + MIN not in b_rows:
            yield dict(record, reason="target_gap")
            continue
        bh = history(b_rows, t, bc)
        a_depth = ticks_at_or_before(a_phase, t)
        ah = history(a_rows, a_depth, ac) if use_both else []
        if isinstance(bh, str) or isinstance(ah, str):
            yield dict(record, reason=bh if isinstance(bh, str) else ah)
            continue
        next_depth = b_rows[t + MIN].depth
        if not math.isfinite(next_depth):
            yield dict(record, reason="missing_target")
            continue
        levels = [a_rows[ac].level, b_rows[bc].level] if use_both else [b_rows[bc].level]
        if any(not math.isfinite(value) or (later and value <= 0) for value in levels):
            yield dict(record, reason="missing_level")
            continue
        elapsed = (t - left) / MIN
        x = ah + bh + [b_rows[bc].mark, later, int(b.mode == "CAS"), int(b.mode == "HPAS"),
                       elapsed, min(elapsed, 20)]
        exposure = levels if calibration else [*(levels if not later else (0, 0)),
                                                *(levels if later else (0, 0))]
        future_time = t + 2 * MIN + (a_phase - t) % MIN
        future = a_rows.get(future_time) if use_both and future_time + MIN <= right else None
        mark = a_rows[ac].mark if use_both else None
        yield dict(record, reason="ok", x=x, exposure=exposure, mark=mark,
                   future=future.mark if future and math.isfinite(future.mark) else None,
                   y=abs(next_depth - b_rows[t].depth - bh[1]),
                   b_row=b_rows[t].row, a_cue=a_rows[ac].row if use_both else None,
                   b_cue=b_rows[bc].row, archive=later, b_history_first=bc - 2 * MIN,
                   a_history_first=ac - 2 * MIN if use_both else None,
                   a_history_last=a_depth if use_both else None)


def opportunities(paths):
    rows, passes, focal = load(paths)
    matched = chosen_passes(passes)
    out = {}
    for shift in (0, -200, 200):
        panel = []
        for group, sessions in matched.items():
            for number, (a, b) in enumerate(sessions, 1):
                start, stop = max(a.start, b.start), min(a.stop, b.stop)
                for left, right in ((a, b), (b, a)):
                    panel.extend(window(rows, (left, right), group, f"{group}/{number}", start, stop, shift))
        out[f"pair_{shift}"] = panel

    early = early_groups(focal, rows)
    for archive in (0, 1):
        out[f"matched_cal_{archive}"] = [
            dict(record, fold=(early.get(a.tag, early.get(b.tag)) if archive == 0 else group))
            for group, sessions in matched.items()
            for number, (a, b) in enumerate(sessions, 1)
            if int(b.tag.startswith("sw19_")) == archive
            for left, right in ((a, b), (b, a))
            for record in window(rows, (left, right), group, f"{group}/{number}",
                                 max(a.start, b.start), min(a.stop, b.stop), calibration=True, use_both=False)
        ]
    later = [p for tag in LATE_GROUP for p in sorted(passes[f"sw19_{tag}"])
             if 35 * MIN <= p.stop - p.start <= 45 * MIN]
    for archive, sessions in enumerate((focal, later)):
        out[f"wide_{archive}"] = [
            record for n, p in enumerate(sessions, 1)
            for record in window(rows, (p,), early[p.tag] if archive == 0 else LATE_GROUP[p.tag[5:]],
                                 f"W{archive}/{n}", p.start, p.stop, calibration=True, use_both=False)
        ]
    return out


def ridge_fit(train, y_train, test):
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    x = (train - center) / scale
    z = (test - center) / scale
    coef = np.linalg.solve(x.T @ x + 20 * np.eye(x.shape[1]), x.T @ (y_train - y_train.mean()))
    return np.maximum(0, y_train.mean() + z @ coef)


def engineered(record, comparison):
    x = record["x"]
    if comparison in ("D", "D+A", "D+F"):
        x = x + record["exposure"]
    if comparison == "D+A" or comparison == "A":
        x = x + [record["mark"]]
    if comparison == "D+F":
        x = x + [record["future"]]
    return x


def grouped(values, records):
    sessions = defaultdict(list)
    groups = defaultdict(list)
    for x, row in zip(values, records):
        sessions[(row["group"], row["session"])].append(float(x))
    for (group, _), x in sorted(sessions.items()):
        groups[group].append(mean(x))
    return {group: mean(x) for group, x in groups.items()}


def losses(records, models, fit=ridge_fit):
    grouping = np.array([row["group"] for row in records])
    if len(set(grouping)) < 3:
        return {"rows": len(records), "eligible": False}
    y = np.array([row["y"] for row in records])
    summary = {"rows": len(records), "eligible": True, "models": {}, "case_losses": {}}
    for comparison in models:
        if comparison == "zero":
            error = y
        else:
            x = np.asarray([engineered(row, comparison) for row in records], dtype=float)
            pred = np.zeros(len(records))
            for group in sorted(set(grouping)):
                test = grouping == group
                pred[test] = fit(x[~test], y[~test], x[test])
            error = np.abs(y - pred)
        by_group = grouped(error, records)
        summary["models"][comparison] = {"overall": mean(by_group.values()), "groups": by_group}
        summary["case_losses"][comparison] = error.tolist()
    return summary


def calibrated_matches(records, training, fit):
    if len({row["group"] for row in training}) < 3:
        return {"rows": len(records), "eligible": False}
    summary = {"rows": len(records), "eligible": bool(records), "models": {}, "case_losses": {}}
    for model in ("H", "D") if records else ():
        truth = np.array([row["y"] for row in records])
        error = np.zeros(len(records))
        for fold in sorted({row["fold"] for row in records}):
            if fold is None:
                raise ValueError("No matching calibration training group")
            train = [r for r in training if r["group"] != fold]
            test = np.array([row["fold"] == fold for row in records])
            x = np.array([engineered(row, model) for row in train])
            y = np.array([row["y"] for row in train])
            z = np.array([engineered(row, model) for row, keep in zip(records, test) if keep])
            error[test] = np.abs(truth[test] - fit(x, y, z))
        by_group = grouped(error, records)
        summary["models"][model] = {"overall": mean(by_group.values()), "groups": by_group}
        summary["case_losses"][model] = error.tolist()
    return summary


def utc_tick(value):
    from datetime import datetime
    return round(datetime.fromisoformat(value).timestamp() * 10)


BAD_PERIODS = {
    "sw19_244a": (utc_tick("2019-09-02T15:51:00+00:00"), utc_tick("2019-09-02T20:15:00+00:00")),
    "sw19_255b": (utc_tick("2019-09-12T11:04:00+00:00"), utc_tick("2019-09-12T18:42:00+00:00")),
}


def marked_period_clean(record):
    group, receiver, _ = record["key"].split(":")
    a = next(tag for tag in PAIRS[group.split("/")[0]] if tag != receiver)
    t = record["t"]
    for name, first, last in ((receiver, record["b_history_first"], t + MIN),
                              (a, record["a_history_first"], record["a_history_last"])):
        if name in BAD_PERIODS:
            start, stop = BAD_PERIODS[name]
            if first < stop and start <= last:
                return False
    return True


def report(panels, fit=ridge_fit):
    valid = {key: [r for r in rows if r["reason"] == "ok"] for key, rows in panels.items()}
    pair = valid["pair_0"]
    common = set.intersection(*({r["key"] for r in valid[p]} for p in ("pair_0", "pair_-200", "pair_200")))
    linked_future = [r for r in pair if r["future"] is not None]
    panel = {
        "primary": (pair, ("zero", "H", "D", "A", "D+A")),
        "known-gap exclusion": ([r for r in pair if marked_period_clean(r)], ("D", "D+A")),
        "future": (linked_future, ("D", "D+A", "D+F")),
    }
    for shift in (0, -200, 200):
        panel[f"common_{shift}"] = ([r for r in valid[f"pair_{shift}"] if r["key"] in common], ("D", "D+A"))
    for key in ("wide_0", "wide_1"):
        panel[key] = (valid[key], ("zero", "H", "D"))
    summaries = {key: losses(records, models, fit) for key, (records, models) in panel.items()}
    for key, (records, _) in panel.items():
        summaries[key]["keys"] = [record["key"] for record in records]
    for archive in (0, 1):
        key = f"matched_cal_{archive}"
        summaries[key] = calibrated_matches(valid[key], valid[f"wide_{archive}"], fit)
        summaries[key]["keys"] = [record["key"] for record in valid[key]]
    return summaries


def show(panels, summaries):
    for name, rows in panels.items():
        print(name, dict(sorted(Counter(r["reason"] for r in rows).items())))
        if name != "pair_0":
            continue
        buckets = defaultdict(Counter)
        for record in rows:
            label = record["reason"] if record["reason"] != "ok" else f"A={int(record['mark'])}"
            buckets[record["session"]][label] += 1
        for session, counts in sorted(buckets.items()):
            print(session, dict(sorted(counts.items())))
    for name, summary in summaries.items():
        print(name, f"n={summary['rows']}", end=" ")
        if not summary["eligible"]:
            print("coverage only")
            continue
        for model, metrics in summary["models"].items():
            print(f"{model}={metrics['overall']:.6f}", end=" ")
        print()
        if name == "primary":
            mo = summary["models"]
            gains = {}
            for group in mo["D"]["groups"]:
                print(group, *(f"{label}={metrics['groups'][group]:.6f}"
                               for label, metrics in mo.items()))
                gains[group] = mo["D"]["groups"][group] - mo["D+A"]["groups"][group]
            if len(gains) > 1:
                for group in gains:
                    without = mean(value for key, value in gains.items() if key != group)
                    print(f"Without {group}: gain {without:+.6f} m")
            affected = summary["case_losses"]
            pairs = list(zip(affected["D"], affected["D+A"]))
            print("Added mark", sum(before > after for before, after in pairs), "better,",
                  sum(before < after for before, after in pairs), "worse,",
                  sum(before == after for before, after in pairs), "tied")

    common = set(summaries["common_0"]["keys"])
    nominal = {r["key"]: r for r in panels["pair_0"] if r["key"] in common}
    for shift in (-200, 200):
        comparable = [r for r in panels[f"pair_{shift}"] if r["key"] in common]
        changed_rows = sum(r["a_cue"] != nominal[r["key"]]["a_cue"] for r in comparable)
        changed_marks = sum(r["mark"] != nominal[r["key"]]["mark"] for r in comparable)
        print(f"{shift / 10:+g} s: {changed_rows} A cue rows and {changed_marks} marks changed")


def arguments():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("s148m", type=Path)
    cli.add_argument("s160w", type=Path)
    cli.add_argument("cases", type=Path)
    return cli.parse_args()


def main():
    args = arguments()
    panels = opportunities((args.s148m, args.s160w))
    summaries = report(panels)
    args.cases.write_text(json.dumps({"panels": panels, "summaries": summaries}, allow_nan=False), encoding="utf-8")
    show(panels, summaries)


if __name__ == "__main__":
    main()
