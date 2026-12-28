"""Recount eligible forecasts with direct DFTs and a separate case loop."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import groupby
from math import log10
from pathlib import Path
import runpy
from statistics import fmean, median
import struct

# Share only input verification and the exact-PCM crop map with the recount.
primary = runpy.run_path(str(Path(__file__).with_name("score.py")))
np = primary["np"]
D = Decimal
phase = np.exp(-2j * np.pi * np.outer(np.arange(61), np.arange(240)) / 240)
taper = (1 - np.cos(2 * np.pi * np.arange(240) / 239)) / 2


def window(raw, frame):
    values = np.array(struct.unpack_from("<480h", raw, 4 * (frame - 120))).reshape(240, 2)
    if abs(values).max() >= 32735:
        return None
    coeff = phase @ ((values - values.mean(axis=0)) * taper[:, None])
    squared = coeff.real ** 2 + coeff.imag ** 2
    return np.array([squared[8:25].sum(axis=0), squared[32:61].sum(axis=0)])


def rebuild(audio, table):
    crops, extra, counts = primary["read_inputs"](audio, table)
    addresses, unresolved, inconsistent, overlap_info = primary["overlap"](crops, independent=True)
    nodes = {}
    by_rec = defaultdict(list)
    by_component = defaultdict(list)
    component_recs = defaultdict(set)
    for crop in crops:
        root, start = addresses[crop.clip]
        component_recs[root].add(crop.rec)
        for ordinal, time in enumerate(crop.times, 1):
            frame = int(((time - crop.origin) * 120_000).to_integral_value())
            key = crop.line, ordinal
            nodes[key] = crop, time, frame, root, start + frame
            by_rec[crop.rec].append(key)
            by_component[root].append((start + frame, key))

    keep = set()
    for items in by_component.values():
        block = 0
        last = None
        numbered = []
        for coordinate, key in sorted(items):
            if last is not None:
                block += coordinate - last > 240
            numbered.append((block, key))
            last = coordinate
        for _, cluster in groupby(numbered, key=lambda pair: pair[0]):
            keep.add(min(key for _, key in cluster))

    measured, excluded = {}, {}
    for key, (crop, time, frame, root, address) in nodes.items():
        rec = crop.rec
        if not crop.complete:
            reason = "incomplete"
        elif root in inconsistent or any(hi > frame - 1320 and lo <= frame + 360
                                         for lo, hi in unresolved[crop.clip]):
            reason = "overlap"
        elif frame < 1320 or frame + 120 > crop.frames:
            reason = "edge"
        else:
            contacts = [nodes[other][1] for other in by_rec[rec] if nodes[other][3:] !=
                        (root, address)] + extra[rec]
            if any(D("-.003") <= t - time <= D(".003") or
                   D("-.013") <= t - time <= D("-.007") for t in contacts):
                reason = "other_mark"
            else:
                current = window(crop.raw, frame)
                ambient = window(crop.raw, frame - 1200)
                if current is None or ambient is None:
                    reason = "rail"
                elif ambient.min() <= 0 or (current - 4 * ambient).min() < 0:
                    reason = "noise"
                elif key not in keep:
                    reason = "duplicate"
                else:
                    db = [[10 * log10(value) for value in row] for row in current]
                    measured[key] = (db[1][1] - db[0][1]) - (db[1][0] - db[0][0]), 10 * log10(
                        sum(current.flatten())
                    )
                    continue
        excluded[key] = reason

    fixed = {}
    for rec in by_rec:
        within = [nodes[k][1] for k in by_rec[rec] if k in measured]
        if not within:
            continue
        training = {k: value[0] for k, value in measured.items()
                    if nodes[k][1] < min(within) and rec not in component_recs[nodes[k][3]]}
        if len(training) >= 20 and len({nodes[k][0].rec for k in training}) >= 2:
            fixed[rec] = median(training.values())

    cases = {}
    for key, (crop, time, frame, root, _) in nodes.items():
        line, ordinal = key
        target = line, ordinal + 1
        if target not in nodes:
            continue
        gap = nodes[target][1] - time
        if not D(".006") < gap <= D(1):
            cases[key] = {"status": "gap"}
            continue
        if key not in measured:
            cases[key] = {"status": "previous_" + excluded[key]}
            continue
        options = [q for q in by_rec[crop.rec] if q[0] != line and q in measured
                   and nodes[q][3] != root and time - 30 <= nodes[q][1] < time
                   and abs(measured[q][1] - measured[key][1]) <= 3]
        if not options:
            cases[key] = {"status": "no_donor"}
            continue
        ranking = sorted(options, key=lambda q: (time - nodes[q][1], q))
        donor = ranking[0]
        if target not in measured:
            cases[key] = {"status": "target_" + excluded[target], "donor": donor}
            continue
        target_tilt = measured[target][0]
        cases[key] = case = {"status": "scored", "donor": donor, "rec": crop.rec,
                             "errors": [abs(measured[q][0] - target_tilt) for q in (key, donor)]}
        comparison = next((q for q in ranking if nodes[q][0].focal == crop.focal), None)
        if comparison is not None:
            case["role_donor"] = comparison
            case["role_error"] = abs(measured[comparison][0] - target_tilt)
        if crop.rec in fixed:
            case["fixed_error"] = abs(fixed[crop.rec] - target_tilt)
    return cases, counts, overlap_info, Counter(excluded.values())


def average(cases, case_type):
    grouped = defaultdict(lambda: defaultdict(list))
    for (line, ordinal), info in cases.items():
        if info["status"] != "scored":
            continue
        values = info["errors"]
        if case_type == "role":
            if "role_error" not in info:
                continue
            values = values[0], info["role_error"]
        elif case_type == "fixed":
            if "fixed_error" not in info:
                continue
            values = *values, info["fixed_error"]
        grouped[info["rec"]][line].append(values)
    cells = {}
    for rec, codas in grouped.items():
        cells[rec] = list(map(fmean, zip(*(list(map(fmean, zip(*rows))) for rows in codas.values()))))
    return (list(map(fmean, zip(*cells.values()))) if cells else []), cells, grouped


def comparable(a, b):
    return len(a) == len(b) and all(abs(x - y) < 1e-8 for x, y in zip(a, b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    observed, log = primary["run"](args.audio, args.s19a)
    cases, counts, overlap, excluded = rebuild(args.audio, args.s19a)
    assert dict(counts) == observed["input_counts"]
    assert dict(overlap) == observed["overlap"]
    assert dict(excluded) == observed["excluded"]
    assert len(cases) == len(log)
    for entry in log:
        independently = cases[entry["previous"]]
        for field in ("status", "donor", "role_donor"):
            assert entry.get(field) == independently.get(field), (entry, independently)
        assert comparable(entry.get("errors", []), independently.get("errors", []))
        for field in ("role_error", "fixed_error"):
            assert (field in entry) == (field in independently)
            if field in entry:
                assert abs(entry[field] - independently[field]) < 1e-8
    averages, cells, grouped = average(cases, "primary")
    assert comparable(observed["errors"], averages)
    for rec, values in cells.items():
        assert comparable(observed["by_rec"][rec]["errors"], values)
        assert observed["by_rec"][rec]["codas"] == len(grouped[rec])
        assert observed["by_rec"][rec]["targets"] == sum(map(len, grouped[rec].values()))
        if len(cells) > 1:
            omitted = fmean(cell[1] - cell[0] for key, cell in cells.items() if key != rec)
            assert abs(omitted - observed["omissions"][rec]) < 1e-8
    assert comparable(observed["role_errors"], average(cases, "role")[0])
    assert comparable(observed["fixed_errors"], average(cases, "fixed")[0])
    counts_by_status = Counter(case["status"] for case in cases.values())
    targets = counts_by_status["scored"]
    codas = sum(len(group) for group in grouped.values())
    sufficient = targets >= 60 and codas >= 20 and len(cells) >= 4
    lead = bool(averages) and averages[1] - averages[0] >= .5 and all(
        fmean(cell[1] - cell[0] for key, cell in cells.items() if key != rec) > 0 for rec in cells
    ) if sufficient else False
    verdict = ("lead" if lead else "failed") if sufficient else "insufficient"
    assert (targets, codas, verdict) == (observed["targets"], observed["codas"], observed["status"])
    print(f"Independent direct DFT: {len(cases)} transitions, {targets} scores, {codas} codas, "
          f"{len(cells)} RECs, {verdict}, errors {averages}")


if __name__ == "__main__":
    main()
