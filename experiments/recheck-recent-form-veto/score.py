
"""Replay the registered form-veto test using a local S19A CSV."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random

# Use one thread for the simulation even on machines with threaded BLAS.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
KEYS = tuple(sorted(("1+1+3", "5R1", "4R2", "10i", "5R2", "6i", "8R", "5R3", "3D"))) + ("OTHER",)
TAGS = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133a 134a".split()
DATES = """2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26
2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 2016-05-12 2016-05-13""".split()
GROUPS = dict(zip(DATES, (0, 1, 2, 3, 4, 5, 6, 6, 7, 7, 8, 9, 10, 10)))
MISSING = {"", "nan", "none", "null"}


def num(s):
    try:
        result = float(s)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def integer(s):
    value = num(s)
    return int(value) if value is not None and value.is_integer() else None


def label(s):
    value = s.strip()
    return None if value.lower() in MISSING else value


@dataclass
class Mark:
    row: int
    day: str
    tag: str
    rec: str
    bout: str
    start: float
    end: float
    gaps: tuple
    side: int
    role: int
    identity: int
    expert: str
    tree: str
    disputed: bool = False

    @property
    def role_valid(self):
        return (self.side == 1 and self.role == 1) or (
            self.side == 0 and self.role is not None and self.role >= 2
        )

    @property
    def valid(self):
        return self.end is not None and not self.disputed


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("S19A checksum mismatch")
    marks = []
    for row, r in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))), 2):
        tag = r["Tag"].strip()
        day = (date(int(r["Date"].strip()[-4:]), 1, 1) +
               timedelta(days=int(tag[2:5])-1)).isoformat()
        supplied = r["Date"].strip().split("-")
        if len(supplied) == 3 and all(part.isdecimal() for part in supplied):
            if date(int(supplied[2]), int(supplied[1]), int(supplied[0])).isoformat() != day:
                raise ValueError("Inconsistent S19A date")
        count = integer(r["nClicks"])
        gaps = tuple(num(r[f"ICI{i}"]) for i in range(1, count)) if count and 3 <= count <= 41 else ()
        start = num(r["TsTo"])
        end = start + sum(gaps) if start is not None and gaps and all(
            gap is not None and gap > 0 for gap in gaps) else None
        marks.append(Mark(row, day, tag, r["REC"].strip(), r["Bout"].strip(), start, end,
                          gaps, integer(r["Focal"]), integer(r["Whale"]), integer(r["IDN"]),
                          label(r["guy_coda_type"]), label(r["decision_tree_coda_type"])))
    if set(DATES) != {m.day for m in marks}:
        raise ValueError("Unexpected S19A roster dates")
    copies = defaultdict(list)
    for m in marks:
        if m.side == 1 and m.end is not None:
            copies[m.day, len(m.gaps)].append(m)
    for same_size in copies.values():
        for i, left in enumerate(same_size):
            for right in same_size[i+1:]:
                if left.tag != right.tag and all(
                    abs(a-b) <= .002 for a, b in zip(left.gaps, right.gaps)
                ):
                    left.disputed = right.disputed = True
    return marks


def components(marks):
    sets = {group: {group} for group in set(GROUPS.values())}
    by_id = defaultdict(set)
    for m in marks:
        if m.side == 1 and m.role == 1 and m.identity and m.identity > 0 and m.identity != 9999:
            by_id[m.identity].add(GROUPS[m.day])
    for linked in by_id.values():
        united = set.union(*(sets[g] for g in linked))
        for g in united:
            sets[g] = united
    return {g: min(linked) for g, linked in sets.items()}


@dataclass
class Case:
    stream: tuple
    series: list
    prior: Mark
    cue: Mark
    target: Mark
    overlap: bool = False


def end_order(mark):
    return mark.end, mark.row


def strict(marks, kind):
    fixed = dict(zip(DATES, ("sw" + tag for tag in TAGS)))
    streams = defaultdict(list)
    ids = defaultdict(set)
    rejects = []
    cases = []
    for m in marks:
        if m.tag != fixed[m.day]:
            continue
        if m.side == 1 and m.role == 1 and m.identity and m.identity > 0:
            ids[m.tag].add(m.identity)
        streams[m.day, m.tag, m.rec, m.bout].append(m)
    if {key[:2] for key in streams} != set(fixed.items()):
        raise ValueError("Missing strict view")
    for key, series in sorted(streams.items()):
        if len(ids[key[1]]) != 1 or 9999 in ids[key[1]]:
            rejects.extend((m.row, "unknown_wearer") for m in series)
            continue
        if not key[2] or not label(key[3]) or (
            any(m.start is None for m in series) or len({m.start for m in series}) != len(series)
        ):
            rejects.extend((m.row, "invalid_stream") for m in series)
            continue
        series.sort(key=lambda m: m.start)
        previous = None
        for i, cue in enumerate(series):
            if cue.role_valid and cue.side == 1:
                previous = i
            if cue.side != 0 or not cue.role_valid:
                continue
            if not cue.valid or getattr(cue, kind) not in KEYS[:-1]:
                rejects.append((cue.row, "invalid_or_unnamed_cue"))
                continue
            if previous is None:
                rejects.append((cue.row, "no_prior_wearer"))
                continue
            p = series[previous]
            if not p.valid or not getattr(p, kind) or not 0 < cue.start - p.end <= 30:
                rejects.append((cue.row, "invalid_prior_or_gap"))
                continue
            prior_overlap = any(m.end is not None and m.end >= p.start for m in series[:previous])
            bad_neighbor = previous > 0 and series[previous-1].end is None
            cue_overlap = any(m.end is None or m.end >= cue.start for m in series[previous+1:i])
            if prior_overlap or bad_neighbor or cue_overlap:
                rejects.append((cue.row, "prior_or_cue_overlap"))
                continue
            if i+1 == len(series):
                rejects.append((cue.row, "no_next_mark"))
                continue
            x = series[i+1]
            wait = x.start - (cue.end + .5)
            if not 0 < wait <= 6:
                rejects.append((cue.row, "competing_start_or_horizon"))
                continue
            if not (x.side == 1 and x.role_valid and x.valid and getattr(x, kind)):
                rejects.append((cue.row, "next_mark_not_resolved_wearer"))
                continue
            overlap = i+2 < len(series) and series[i+2].start <= x.end
            if overlap:
                rejects.append((cue.row, "target_overlap"))
            cases.append(Case(key, series, p, cue, x, overlap))
    return cases, rejects


def broad(marks):
    streams = defaultdict(list)
    for m in marks:
        if m.valid and m.side in (0, 1):
            streams[m.day, m.tag, m.rec].append(m)
    by_tag = defaultdict(list)
    for key, series in sorted(streams.items()):
        side = [[m for m in sorted(series, key=end_order) if m.side == s] for s in (0, 1)]
        for own, other in (side, side[::-1]):
            for p, x in zip(own, own[1:]):
                if not 0 < x.start - p.end <= 30:
                    continue
                eligible = [m for m in other if m.end < x.start]
                if eligible and eligible[-1].end > p.end:
                    by_tag[key[:2]].append(Case(key, series, p, eligible[-1], x))
    selected = {}
    for day, tag in sorted(by_tag):
        score = len(by_tag[day, tag])
        if day not in selected or score > selected[day][0]:
            selected[day] = score, tag
    parent = [case for day, (_, tag) in sorted(selected.items()) for case in by_tag[day, tag]]
    cases, rejects = [], []
    for case in parent:
        if case.cue.expert in KEYS[:-1] and case.prior.expert and case.target.expert:
            cases.append(case)
        else:
            rejects.append((case.target.row, "missing_type_or_unnamed_cue"))
    return cases, rejects, len(parent)


def category(value):
    return value if value in KEYS[:-1] else "OTHER"


def feature(case, kind, is_strict, truncate=False):
    cue, x = case.cue, case.target
    series = case.series
    if truncate:
        series = [m for m in series if m.start < cue.start]
    completed = [m for m in series if m.valid and m.end < cue.start]
    if is_strict:
        completed = [m for m in completed if m.role_valid]
    own = sorted((m for m in completed if m.side == x.side and getattr(m, kind)), key=end_order)
    other = sorted((m for m in completed if m.side == cue.side and getattr(m, kind) and
                    (not is_strict or m.role == cue.role)), key=end_order)
    first = min((m.start for m in series), default=cue.start)
    age = cue.start - first
    count = sum(m.start >= cue.start-16 for m in completed)
    context = (x.side, int(count >= 4) + int(count >= 8), int(age >= 15) + int(age >= 60))
    latest = category(getattr(own[-1], kind)) if own else None

    def recent(history):
        return tuple(category(getattr(m, kind)) for m in reversed(history[-8:]) if cue.start-m.end <= 60)

    return context, (x.side, latest), recent(own), recent(other)


def probabilities(cases, targets, features, owners):
    rows = []
    for owner in sorted(set(owners)):
        all_types = Counter()
        ctx = defaultdict(Counter)
        transition = defaultdict(Counter)
        for j, (context, last, _, _) in enumerate(features):
            if owners[j] != owner and not cases[j].overlap:
                all_types[targets[j]] += 1
                ctx[context][targets[j]] += 1
                transition[last][targets[j]] += 1
        if not all_types:
            continue
        g = {k: (all_types[k]+1)/(all_types.total()+len(KEYS)) for k in KEYS}
        for j, (context, last, own, other) in enumerate(features):
            if owners[j] != owner:
                continue
            c = {k: (ctx[context][k]+12*g[k])/(ctx[context].total()+12) for k in KEYS}
            t = {k: (transition[last][k]+12*g[k])/(transition[last].total()+12) for k in KEYS}
            weights = [Counter(), Counter()]
            for seq, counter in zip((own, other), weights):
                for rank, k in enumerate(seq):
                    counter[k] += .8**rank
            h, a = [{k: (w[k]+c[k])/(w.total()+1) for k in KEYS} for w in weights]
            p = [.45*h[k]+.20*t[k]+.25*a[k]+.10*c[k] for k in KEYS]
            if abs(sum(p)-1) > 1e-12:
                raise ValueError("Unnormalized forecast")
            rows.append((j, p))
    return dict(rows)


def stream_key(case, is_strict):
    return case.stream + ((case.cue.role,) if is_strict else (case.cue.side,))


def evaluate_cases(cases, kind, is_strict, comp, keep_overlap=False):
    cases = [c for c in cases if keep_overlap or not c.overlap]
    features = [feature(c, kind, is_strict) for c in cases]
    if any(f != feature(c, kind, is_strict, True) for c, f in zip(cases, features)):
        raise ValueError("Cutoff reconstruction changed a feature")
    if any(f != feature(Case(c.stream, c.series + [c.cue], c.prior, c.cue, c.target),
                        kind, is_strict) for c, f in zip(cases, features)):
        raise ValueError("Mark at the feature cutoff changed a feature")
    targets = [category(getattr(c.target, kind)) for c in cases]
    owners = [comp[GROUPS[c.target.day]] for c in cases]
    p = probabilities(cases, targets, features, owners)
    blocks, lookup = {}, {}
    streams = {stream_key(c, is_strict): c.series for c in cases}
    for key, series in sorted(streams.items()):
        eligible = [m for m in sorted((m for m in series if m.valid), key=end_order)
                    if getattr(m, kind) in KEYS[:-1] and (
                        m.role_valid and m.role == key[-1] if is_strict else m.side == key[-1])]
        for start in range(0, len(eligible), 8):
            block = key + (start//8,)
            selected = eligible[start:start+8]
            blocks[block] = [KEYS.index(getattr(m, kind)) for m in selected]
            for pos, m in enumerate(selected):
                lookup[m.row] = block, pos
    out = []
    for j, c in enumerate(cases):
        block, pos = lookup[c.cue.row]
        out.append({
            "cue": c.cue.row, "target": c.target.row, "prior": c.prior.row,
            "day": c.target.day, "tag": c.target.tag, "component": owners[j],
            "group": GROUPS[c.target.day], "block": block, "pos": pos,
            "labels": blocks[block], "y": KEYS.index(targets[j]),
            "p": p.get(j), "features": features[j],
            "lag": c.target.start-c.cue.end, "after_prior": c.cue.start > c.prior.end,
            "disagree": getattr(c.prior, kind) in KEYS[:-1] and
            getattr(c.prior, kind) != getattr(c.cue, kind),
        })
    return sorted(out, key=lambda row: (row["group"], row["tag"], row["block"][2], row["target"]))


def metrics(rows, minimum, min_groups, turns=1999, calibrate=True):
    import numpy as np
    change = [r for r in rows if r["p"] is not None and len(set(r["labels"])) >= 2]
    summary = {"resolved": len(rows), "changeable": len(change)}
    if not change:
        return summary
    groups = sorted({r["group"] for r in change})
    comps = sorted({r["component"] for r in change})
    counts = Counter(r["group"] for r in change)
    blocks = {tuple(r["block"]): r["labels"] for r in change}
    schedule = sorted(blocks)
    block_idx = {block: i for i, block in enumerate(schedule)}
    indices = np.array([block_idx[tuple(r["block"])] for r in change])
    p = np.array([r["p"] for r in change])
    y = np.array([r["y"] for r in change])
    slot = np.array([r["pos"] for r in change])
    raw = np.array([r["labels"][r["pos"]] for r in change])
    freq = np.array([[r["labels"].count(k)/len(r["labels"]) for k in range(len(KEYS))]
                     for r in change])
    n = len(change)
    index = np.arange(n)
    expected_p = (freq*p).sum(axis=1)
    groups_row = np.array([r["group"] for r in change])
    comp_row = np.array([r["component"] for r in change])
    tag_row = np.array([r["tag"] for r in change])

    def weighted(mask):
        n_by = Counter(groups_row[mask])
        return np.array([1/(len(n_by)*n_by[g]) if keep else 0 for g, keep in zip(groups_row, mask)])

    weight = weighted(np.ones(n, dtype=bool))
    erase = [groups_row != g for g in groups] + [comp_row != c for c in comps] + [tag_row != "sw061b"]
    erase = np.array([weighted(m) for m in erase if m.any()])
    off = tag_row != "sw061b"
    labels = np.array([blocks[key]+[-1]*(8-len(blocks[key])) for key in schedule])
    lens = np.array([len(blocks[key]) for key in schedule])
    rng = random.Random(912026)
    offsets = np.array([[rng.randrange(int(k)) for k in lens] for _ in range(turns)])
    rotated = labels[indices, (slot+offsets[:, indices]) % lens[indices]]
    actual_p = p[index, raw]
    rotated_offset = ((expected_p - p[index, rotated])*weight).sum(axis=1)

    def effects(outcome):
        centered = (outcome == raw) - actual_p - freq[index, outcome] + expected_p
        value = float((centered*weight).sum())
        average_expected_match = (freq[index, outcome]*weight).sum()
        reference = ((rotated == outcome)*weight).sum(axis=1) + rotated_offset - average_expected_match
        tail = (1 + int((reference <= value + 1e-12).sum()))/(turns+1)
        stable = bool(erase.size and ((erase*centered).sum(axis=1) < 0).all())
        return centered, value, tail, stable, (float(reference.min()), float(reference.max()))

    effects_sample, d, pv, stable, limits = effects(y)
    eligible = n >= minimum and len(groups) >= min_groups and len(comps) >= 3 and off.any()
    summary.update({
        "groups": len(groups), "components": len(comps), "group_counts": dict(counts),
        "component_counts": dict(Counter(comp_row.tolist())),
        "observed_matches": int((raw == y).sum()), "mean_rotated_matches": float(freq[index, y].sum()),
        "actual_residual": float(((raw == y) - actual_p).dot(weight)),
        "rotation_residual": float((freq[index, y]-expected_p).dot(weight)),
        "D": d, "p": pv, "stable": stable, "rotation_range": limits,
        "pooled_D": float(effects_sample.mean()), "eligible": bool(eligible),
        "groups_D": {g: float(effects_sample[groups_row == g].mean()) for g in groups},
        "components_D": {c: float(effects_sample[comp_row == c].mean()) for c in comps},
        "calendar_delete_D": {g: float(effects_sample.dot(weighted(groups_row != g)))
                              for g in groups if (groups_row != g).any()},
        "component_delete_D": {c: float(effects_sample.dot(weighted(comp_row != c)))
                               for c in comps if (comp_row != c).any()},
        "off_sw061b_D": float(effects_sample.dot(weighted(off))) if off.any() else None,
        "disagree_changeable": sum(r["disagree"] for r in change),
        "lag_05_changeable": sum(r["lag"] >= .5 for r in change),
        "after_prior_changeable": sum(r["after_prior"] for r in change),
    })
    if calibrate and eligible:
        simulation = {}
        for condition, selected in (("full", change), ("off_sw061b", [r for r in change if r["tag"] != "sw061b"])):
            for stress in (False, True):
                simulation[condition+("_shared" if stress else "")] = calibrate_sample(
                    selected, minimum, min_groups, stress)
        summary["calibration"] = simulation
        passed = simulation["full"]["false_support"] <= .10 and simulation["full"]["recovery"] >= .80
        if passed and d <= -.025 and pv <= .05 and stable:
            summary["decision"] = "support"
        elif passed and d >= 0:
            summary["decision"] = "direction_fails"
        else:
            summary["decision"] = "inconclusive"
    else:
        summary["decision"] = "inconclusive" if calibrate else "diagnostic"
    return summary


def calibrate_sample(rows, minimum, min_groups, stress):
    import numpy as np
    groups = Counter(r["group"] for r in rows)
    comps = {r["component"] for r in rows}
    has_without = any(r["tag"] != "sw061b" for r in rows)
    supported = len(rows) >= minimum and len(groups) >= min_groups and len(comps) >= 3 and has_without
    if not rows:
        return {"covered": False, "false_support": 0.0, "recovery": 0.0}
    blocks = {tuple(r["block"]): r["labels"] for r in rows}
    schedule = sorted(blocks)
    idx = {key: i for i, key in enumerate(schedule)}
    block_row = [idx[tuple(r["block"])] for r in rows]
    rng = random.Random(912027)
    sim = random.Random(912026)
    shift = [[sim.randrange(len(blocks[key])) for key in schedule] for _ in range(199)]
    rotated = np.array([[r["labels"][(r["pos"] + turns[b]) % len(r["labels"])]
                         for r, b in zip(rows, block_row)] for turns in shift])
    p = np.array([r["p"] for r in rows])
    raw = np.array([r["labels"][r["pos"]] for r in rows])
    i = np.arange(len(rows))
    freq = np.array([[r["labels"].count(k)/len(r["labels"]) for k in range(len(KEYS))]
                     for r in rows])
    weight = np.array([1/(len(groups)*groups[r["group"]]) for r in rows])
    erase = []
    for key, levels in (("group", groups), ("component", comps), ("tag", ("sw061b",))):
        for level in sorted(levels):
            remaining = Counter(r["group"] for r in rows if r[key] != level)
            if remaining:
                erase.append([1/(len(remaining)*remaining[r["group"]]) if r[key] != level else 0
                              for r in rows])
    erase = np.array(erase)
    ep = (freq*p).sum(axis=1)
    match_p = p[i, raw]
    roffset = ((ep-p[i, rotated])*weight).sum(axis=1)
    rates = []
    for plant in (False, True):
        q = p.copy()
        if plant:
            q[i, raw] *= .5
            q /= q.sum(axis=1, keepdims=True)
        cdf = q.cumsum(axis=1)
        hits = 0
        for _ in range(200):
            if stress:
                shared = [rng.random() for _ in schedule]
                u = [shared[b] if rng.random() < .20 else rng.random() for b in block_row]
            else:
                u = [rng.random() for _ in rows]
            y = np.minimum((cdf <= np.array(u)[:, None]).sum(axis=1), len(KEYS)-1)
            center = (y == raw) - match_p - freq[i, y] + ep
            val = (center*weight).sum()
            ref = ((rotated == y)*weight).sum(axis=1) + roffset - (freq[i, y]*weight).sum()
            pv = (1 + (ref <= val + 1e-12).sum())/200
            if supported and val <= -.025 and pv <= .05 and erase.size and (
                (erase*center).sum(axis=1) < 0
            ).all():
                hits += 1
        rates.append(hits/200)
    return {"covered": bool(supported), "false_support": rates[0], "recovery": rates[1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    marks = load(args.input)
    comp = components(marks)
    s, sr = strict(marks, "expert")
    a, ar = strict(marks, "tree")
    b, br, parent = broad(marks)
    suites = {
        "strict": (evaluate_cases(s, "expert", True, comp), 40, 6, True),
        "broad": (evaluate_cases(b, "expert", False, comp), 200, 8, True),
        "tree": (evaluate_cases(a, "tree", True, comp), 40, 6, False),
        "flagged_role_removed": (evaluate_cases(
            [c for c in s if not (c.cue.rec == "sw061b00" and c.cue.role == 2)],
            "expert", True, comp), 40, 6, False),
    }
    primary = suites["strict"][0]
    strict_p = {r["target"]: r["p"] for r in primary}
    keep = evaluate_cases(s, "expert", True, comp, True)
    for row in keep:
        if row["target"] in strict_p:
            row["p"] = strict_p[row["target"]]
    suites["target_overlap_retained"] = (keep, 40, 6, False)
    suites["strict_disagreements"] = ([r for r in primary if r["disagree"]], 40, 6, False)
    broad_scored = suites["broad"][0]
    suites["broad_lag_05"] = ([r for r in broad_scored if r["lag"] >= .5], 200, 8, False)
    suites["broad_after_prior"] = ([r for r in broad_scored if r["after_prior"]], 200, 8, False)
    suites["broad_disagreements"] = ([r for r in broad_scored if r["disagree"]], 200, 8, False)
    strict_labels = {r["target"]: r["labels"][r["pos"]] == r["y"] for r in primary}
    tree_labels = {r["target"]: r["labels"][r["pos"]] == r["y"] for r in suites["tree"][0]}
    common = strict_labels.keys() & tree_labels.keys()
    report = {
        "rows": len(marks), "disputed": sum(m.disputed for m in marks), "parent": parent,
        "groups": comp, "strict_exclusions": dict(Counter(reason for _, reason in sr)),
        "broad_exclusions": dict(Counter(reason for _, reason in br)),
        "label_replay": {"common": len(common), "agree": sum(strict_labels[i] == tree_labels[i] for i in common)},
    }
    for name, (rows, min_n, min_g, calibrate) in suites.items():
        report[name] = metrics(rows, min_n, min_g, calibrate=calibrate)
    if args.cases:
        args.cases.write_text(json.dumps({
            "report": report, "strict_exclusions": sr, "tree_exclusions": ar, "broad_exclusions": br,
            "cases": {name: result[0] for name, result in suites.items()},
        }, ensure_ascii=False, allow_nan=False, separators=(",", ":"))+"\n", encoding="utf-8")
    print(json.dumps(report, allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
