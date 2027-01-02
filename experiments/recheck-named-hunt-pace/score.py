import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from hashlib import file_digest, sha1
from itertools import groupby
import json
from math import cos, isfinite, log, log1p, pi, sin
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np

CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WEAR = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
YEARS = {106: 2014, 114: 2014, 119: 2014, 103: 2016, 115: 2016,
         133: 2016, 134: 2016}


@dataclass(frozen=True)
class Tag:
    whale: str
    day: date
    clock: float | None


@dataclass(frozen=True)
class Case:
    tag: str
    whale: str
    day: date
    group: date
    cutoff: float
    features: tuple
    target: float | None


def verified(paths):
    clicks, retag, deployments = map(Path, paths)
    for file, expected in ((clicks, CLALL), (retag, RETAG)):
        with file.open("rb") as src:
            if file_digest(src, "sha256").hexdigest() != expected:
                raise ValueError(f"Input digest mismatch: {file.name}")
    raw = deployments.read_bytes()
    if sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() != WEAR:
        raise ValueError("Deployment table Git blob mismatch")


def unique_mode(values):
    first = Counter(values).most_common(2)
    if first and (len(first) == 1 or first[0][1] > first[1][1]):
        return first[0][0]
    return None


def clock_value(text):
    try:
        if ":" in text:
            h, m, s = map(float, text.split(":"))
            if 0 <= h < 24 and 0 <= m < 60 and 0 <= s < 60:
                return round(h * 3600 + m * 60 + s, 3)
        else:
            fraction = float(text)
            if 0 <= fraction < 1:
                return round(fraction * 86400, 3)
    except ValueError:
        return None
    return None


def metadata(path):
    wearers, clocks, families = defaultdict(list), defaultdict(set), defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as src:
        for row in csv.DictReader(src):
            raw = row["Tag"]
            clock = clock_value(row["TagOnTime"])
            if clock is not None:
                clocks[raw].add(clock)
            if row["Focal"] not in ("", "0", "0.0"):
                wearers[raw].append(row["IDN"])
                if row["Unit"]:
                    families[row["IDN"]].append(row["Unit"])
    tags = {}
    for raw, candidates in wearers.items():
        whale = unique_mode(candidates)
        if whale in (None, "", "0", "0.0", "9999"):
            continue
        ordinal = int(raw[2:5])
        year = YEARS.get(ordinal, 2015)
        day = date(year, 1, 1) + timedelta(days=ordinal - 1)
        tag = f"sw{year - 2000}_{raw[2:]}"
        if tag == "sw16_134a":
            tag += "d"
        clock = next(iter(clocks[raw])) if len(clocks[raw]) == 1 else None
        tags[tag] = Tag(whale, day, clock)
    return tags, {whale: unique_mode(units) for whale, units in families.items()}


def load_clicks(path, tags):
    picked = defaultdict(list)
    with open(path, encoding="ascii") as src:
        next(src)
        for line in src:
            _, elapsed, raw_tag, depth = line.split()
            tag = raw_tag.strip('"')
            if tag in tags and isfinite(t := float(elapsed)):
                picked[tag].append((t, float(depth) if depth != "NA" else np.nan))
    return picked


def parts(times):
    return np.split(np.arange(len(times)), np.flatnonzero(np.diff(times) > 300) + 1)


def log_gaps(times, depth=None, *, filter_near=True):
    if len(times) < 3:
        return np.empty(0)
    keep = np.r_[True, np.diff(times) > .02] if filter_near else slice(None)
    times = times[keep]
    gaps = np.diff(times)
    eligible = (gaps > .3) & (gaps < 1.5)
    if depth is not None:
        depth = depth[keep]
        deep = np.isfinite(depth) & (depth >= 150)
        eligible &= deep[:-1] & deep[1:]
    if len(gaps) < 2:
        return np.empty(0)
    logs = np.log(np.where(eligible, gaps, 1))
    adjacent = eligible[1:] & eligible[:-1] & (np.abs(np.diff(logs)) < .12)
    return logs[np.r_[adjacent, False] | np.r_[False, adjacent]]


def member(rows):
    times = np.array(sorted(t for t, _ in rows))
    return any(len(idx) >= 500 and len(log_gaps(times[idx])) >= 15
               for idx in parts(times))


def deployment_bounds(path):
    masks = {}
    with open(path, newline="", encoding="utf-8-sig") as src:
        for row in csv.DictReader(src):
            on, off = row["on_whale_s"], row["off_whale_s"]
            if on and off and 0 <= float(on) < float(off) < float("inf"):
                masks[row["tag"]] = float(on), float(off)
    if "sw16_134a" in masks:
        masks["sw16_134ad"] = masks["sw16_134a"]
    return masks


def groups(tags, masks):
    days = sorted({t.day for t in tags.values()})
    links = {m.day for tag, m in tags.items()
             if m.clock is None or (tag in masks and m.clock + masks[tag][1] >= 86400)}
    out = {}
    for day in days:
        previous = day - timedelta(days=1)
        out[day] = out[previous] if previous in links and previous in out else day
    return out


def worn(rows, on, off):
    sorted_rows = sorted((t, z) for t, z in rows if on <= t < off)
    values = []
    for time, repeated in groupby(sorted_rows, key=lambda row: row[0]):
        known = {z for _, z in repeated if isfinite(z)}
        values.append((time, known.pop() if len(known) == 1 else np.nan))
    return np.array(values, dtype=float).reshape(-1, 2).T


def pace(times, depths, start, first, last, need):
    if len(times) == 0:
        return None
    keep = np.r_[True, np.diff(times) > .02]
    times, depths = times[keep], depths[keep]
    paces = []
    for minute in range(first, last):
        a, b = np.searchsorted(times, [start + 60 * minute, start + 60 * (minute + 1)])
        gaps = log_gaps(times[a:b], depths[a:b], filter_near=False)
        if len(gaps) >= 15:
            paces.append(float(np.median(gaps)))
    return float(np.mean(paces)) if len(paces) >= need else None


def context(t, z, start, pt, pz, clock):
    if len(pt) == 0 or pt[-1] + 300 >= start + 600:
        return None, "no_completed_previous"
    last_pace = pace(pt, pz, pt[0], 5, 10, 3)
    if last_pace is None:
        return None, "previous_pace"
    current_pace = pace(t, z, start, 5, 10, 3)
    if current_pace is None:
        return None, "current_pace"
    a, b, c = np.searchsorted(t, [start + 480, start + 540, start + 600])
    depths = [d[np.isfinite(d) & (d >= 150)] for d in (z[a:b], z[b:c])]
    if min(map(len, depths)) < 15:
        return None, "current_depth"
    early, late = map(np.median, depths)
    angle = 0 if clock is None else (clock + start + 600) * 2 * pi / 86400
    return (last_pace, log1p(start + 600 - pt[-1]), current_pace, log(late),
            float(late - early) / 60, 0 if clock is None else sin(angle),
            0 if clock is None else cos(angle), int(clock is None)), "forecast"


def make_cases(rows, tags, masks, group_for):
    cases, tally, date_counts = [], Counter(), defaultdict(Counter)
    guards = 0
    for tag, meta in sorted(tags.items()):
        group = group_for[meta.day]
        counts = date_counts[group]
        counts["tags"] += 1
        if tag not in masks:
            counts["tag_without_wear"] += 1
            continue
        if meta.clock is None:
            counts["tag_without_clock"] += 1
        on, off = masks[tag]
        times, depths = worn(rows[tag], on, off)
        previous_t = previous_z = np.empty(0)
        for number, idx in enumerate(parts(times)):
            if not len(idx):
                continue
            t, z = times[idx], depths[idx]
            start = t[0]
            counts["worn_runs"] += 1
            if number == 0 and start - on < 300:
                counts["left_truncated_first"] += 1
                continue
            cutoff = start + 600
            prefix = t < cutoff
            if off <= cutoff or t[prefix][-1] < cutoff - 300:
                counts["ended_before_cutoff"] += 1
            else:
                features, code = context(t[prefix], z[prefix], start, previous_t,
                                         previous_z, meta.clock)
                counts[code] += 1
                if features is not None:
                    # Re-run cutoff selection after removing every actual future mark
                    # and adding adversarial marks, including one at the cutoff.
                    altered_t = np.r_[t[prefix], cutoff, cutoff + 1]
                    altered_z = np.r_[z[prefix], 0, 1000]
                    keep = altered_t < cutoff
                    if context(altered_t[keep], altered_z[keep], start, previous_t,
                               previous_z, meta.clock)[0] != features:
                        raise AssertionError("Post-cutoff marks changed context")
                    guards += 1
                    target = None
                    if start + 1200 <= off and t[-1] >= start + 1200:
                        target = pace(t, z, start, 10, 20, 8)
                    counts["target" if target is not None else "target_unobserved"] += 1
                    cases.append(Case(tag, meta.whale, meta.day, group,
                                      cutoff, features, target))
            previous_t, previous_z = t, z
    for counts in date_counts.values():
        tally.update(counts)
    return cases, tally, date_counts, guards


def fit(rows):
    repeated = Counter(c.group for c in rows)
    weights = np.array([1 / repeated[c.group] for c in rows])
    x = np.array([c.features for c in rows])
    y = np.array([c.target for c in rows])
    center = np.average(x, axis=0, weights=weights)
    spread = np.sqrt(np.average((x - center) ** 2, axis=0, weights=weights))
    spread[np.ptp(x, axis=0) == 0] = 1
    standardized = (x - center) / spread
    average = np.average(y, weights=weights)
    design = standardized.T * weights
    scale = np.linalg.solve(design @ standardized + np.eye(x.shape[1]),
                            design @ (y - average))
    return lambda features: float(average + ((features - center) / spread) @ scale)


def evaluate(cases, families, end_dates, retrospective=False):
    observed = [c for c in cases if c.target is not None]
    tally = Counter()
    results = []
    for group in sorted({c.group for c in observed}):
        targets = [c for c in observed if c.group == group]
        train = [c for c in observed if c.group != group and
                 (retrospective or end_dates[c.group] < group)]
        if len({c.group for c in train}) < 4:
            tally["training_groups_missing"] += len(targets)
            continue
        predict = fit(train)

        @lru_cache(None)
        def inner(skip):
            return fit([c for c in train if c.group != skip])

        by_name = defaultdict(lambda: defaultdict(list))
        for reference in train:
            by_name[reference.whale][reference.day].append(reference)

        for case in targets:
            base = predict(case.features)
            refs = {}
            for whale, archive in by_name.items():
                dates = [d for d, hunts in archive.items() if len(hunts) >= 2]
                if not dates:
                    continue
                if retrospective:
                    day = min(dates, key=lambda d: (abs(d - case.day), d))
                else:
                    day = max(dates)
                hunts = sorted(archive[day], key=lambda c: (-c.cutoff, c.tag))[:2]
                correction = .5 * np.mean([r.target - inner(r.group)(r.features) for r in hunts])
                refs[whale] = (day, float(correction))
            if case.whale not in refs:
                tally["true_history_missing"] += 1
                continue
            day, correction = refs[case.whale]
            family = families.get(case.whale)
            wrong = [(w, base + shift) for w, (d, shift) in sorted(refs.items())
                     if w != case.whale and d.year == day.year and abs((d - day).days) <= 60]
            same = [p for w, p in wrong if family and families.get(w) == family]
            tally["three_way" if wrong else "wrong_history_missing"] += 1
            results.append((case, base, base + correction, wrong, same))
    return results, tally


def support(rows):
    return len(rows), len({r[0].group for r in rows}), len({r[0].whale for r in rows})


def errors(rows, decoys=None):
    dates = defaultdict(list)
    for case, base, true, wrong, same in rows:
        losses = [abs(case.target - p) for p in (base, true)]
        if decoys is not None:
            candidates = [p for _, p in wrong] if decoys == "all" else same
            losses.append(float(np.mean([abs(case.target - p) for p in candidates])))
        dates[case.group].append(losses)
    return np.mean([np.mean(m, axis=0) for m in dates.values()], axis=0) if dates else None


def gains(losses):
    return [float(losses[i] - losses[1]) for i in (0, 2)]


def section(label, rows, tally):
    print(label, "history gaps", json.dumps(tally, sort_keys=True))
    matched = [r for r in rows if r[3]]
    family = [r for r in rows if r[4]]
    for name, chosen, decoy in (("true history", rows, None), ("three-way", matched, "all"),
                                ("same-family", family, "family")):
        value = errors(chosen, decoy)
        print(name, "hunts/groups/wearers", *support(chosen), "MAE",
              " ".join(f"{v:.6f}" for v in value) if value is not None else "unavailable")
    if not matched:
        return "open: no matched support"
    for group in sorted({r[0].group for r in matched}):
        chosen = [r for r in matched if r[0].group == group]
        print("date", group, "n", len(chosen), "MAE",
              " ".join(f"{v:.6f}" for v in errors(chosen, "all")))
    leave = []
    for field in ("group", "whale"):
        for value in sorted({getattr(r[0], field) for r in matched}):
            reduced = [r for r in matched if getattr(r[0], field) != value]
            if reduced:
                leave.append(gains(errors(reduced, "all")))
    contrast = gains(errors(matched, "all"))
    print("gains", *(f"{g:+.6f}" for g in contrast))
    if leave:
        print("leave-group/whale min/max gain versus context and wrong:",
              *(f"{min(c):+.6f}/{max(c):+.6f}" for c in zip(*leave)))
    _, dates, whales = support(matched)
    if dates < 4 or whales < 3:
        return "open: insufficient matched support"
    if min(contrast) <= 0:
        return "increment defeated on this panel"
    if min(contrast) >= .01 and leave and min(min(x) for x in leave) > 0:
        return "exploratory positive"
    return "open: small or leverage-sensitive gain"


def inventory(paths):
    verified(paths)
    tags, families = metadata(paths[1])
    rows = load_clicks(paths[0], tags)
    tags = {tag: meta for tag, meta in tags.items() if member(rows[tag])}
    masks = deployment_bounds(paths[2])
    group_for = groups(tags, masks)
    return rows, tags, masks, group_for, families


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs=3, metavar="INPUT")
    parser.add_argument("--cases", type=Path, help="optional private per-case JSON")
    args = parser.parse_args()
    rows, tags, masks, group_for, families = inventory(args.inputs)
    print("panel", len(tags), "tags;", len({(t.whale, t.day) for t in tags.values()}),
          "whale-days;", len(group_for), "dates;", len(set(group_for.values())), "groups")
    cases, tally, date_counts, guard = make_cases(rows, tags, masks, group_for)
    for day, counts in sorted(date_counts.items()):
        print(day, json.dumps(counts, sort_keys=True))
    print("coverage", json.dumps(tally, sort_keys=True), "prefix guards", guard)
    end_dates = {g: max(d for d in group_for if group_for[d] == g) for g in group_for.values()}
    prospective, exclusions = evaluate(cases, families, end_dates)
    verdict = section("prospective", prospective, exclusions)
    print("prospective verdict:", verdict)
    diagnostic = []
    if verdict.startswith("open: insufficient") or verdict.startswith("open: no matched"):
        diagnostic, exclusions = evaluate(cases, families, end_dates, retrospective=True)
        section("retrospective diagnostic", diagnostic, exclusions)
    if args.cases:
        for label, records in (("prospective", prospective), ("retrospective", diagnostic)):
            for case, base, true, wrong, same in records:
                if not all(isfinite(p) for p in (base, true, *[v for _, v in wrong], *same)):
                    raise AssertionError(f"Non-finite {label} forecast")
        payload = {
            label: [{"tag": c.tag, "whale": c.whale, "group": str(c.group), "cutoff": c.cutoff,
                     "observed": c.target, "context": b, "true_name": n, "wrong_names": w}
                    for c, b, n, w, _ in records]
            for label, records in (("prospective", prospective), ("retrospective", diagnostic))
        }
        args.cases.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
