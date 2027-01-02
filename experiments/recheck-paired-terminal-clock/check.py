"""Independently recount the paired terminal-clock audit using rational times."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
from statistics import median
import subprocess

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
BLOB = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
DEVICES = {"119": ("a", "b"), "078": ("a", "c"), "090": ("a", "b"), "091": ("a", "b")}
VIEWS = {"119a", "078a", "090b", "091b"}
STAMP = {"119": {"29-04-2014"}, "078": {"19-03-2015", "19-מרץ-2015"},
         "090": {"31-03-2015", "31-מרץ-2015"}, "091": {"01-04-2015"}}
GROUP = {"119": "2014-04-29", "078": "2015-03-19",
         "090": "2015-03-31/04-01", "091": "2015-03-31/04-01"}


def read_value(s):
    try:
        return Q(s)
    except (ValueError, ZeroDivisionError):
        return None


def read_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S19A release")
    rows, devices, blocks, missing = {}, defaultdict(list), defaultdict(list), []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            tag = raw["Tag"][2:]
            if tag[:3] not in DEVICES or tag[3:] not in DEVICES[tag[:3]]:
                continue
            assert raw["Date"] in STAMP[tag[:3]], (tag, raw["Date"])
            start = read_value(raw["TsTo"])
            if start is None or start < 0:
                missing.append(line)
                continue
            n = read_value(raw["nClicks"])
            n = int(n) if n is not None and n.denominator == 1 else 0
            gaps = tuple(read_value(raw[f"ICI{i}"]) for i in range(1, n)) if 1 <= n <= 41 else ()
            valid = 1 <= n <= 41 and all(gap is not None and gap > 0 for gap in gaps)
            times = tuple(accumulate((start, *gaps))) if valid else ()
            pulses = [read_value(raw[f"IPI{i}"]) for i in range(1, min(n, 40) + 1)]
            pulses = sorted(p for p in pulses if p is not None and 0 < p < 65535)
            rows[line] = dict(start=start, end=times[-1] if times else start, times=times,
                              gaps=gaps if valid else (), wearer=read_value(raw["Focal"]),
                              role=read_value(raw["Whale"]), rec=raw["REC"], bout=raw["Bout"],
                              pulse=median(pulses) if len(pulses) >= 3 else None, tag=tag)
            devices[tag].append(line)
            blocks[tag, raw["REC"], raw["Bout"]].append(line)
    return rows, devices, blocks, missing


def limits():
    data = subprocess.check_output(["git", "cat-file", "blob", BLOB]).decode("utf-8-sig")
    return {r["tag"][-4:]: tuple(read_value(r[k]) for k in ("on_whale_s", "off_whale_s"))
            for r in csv.DictReader(data.splitlines())}


def on_tag(windows, tag, low, high):
    if tag == "091a" and low < 6432 <= high:
        return False
    first, last = windows.get(tag, (None, None))
    return first is not None and last is not None and first <= low <= high < last


def outside(row):
    role = row["role"]
    return row["wearer"] == 0 and role is not None and role.denominator == 1 and role >= 2


def build_edges(rows, devices, bounds):
    links, counts, failures, references = {}, {}, [], set()
    for prefix, endings in DEVICES.items():
        ta, tb = [prefix + end for end in endings]
        left, right = devices[ta], devices[tb]
        right_by_n = defaultdict(list)
        for b in right:
            right_by_n[len(rows[b]["times"])].append(b)
        edges = {}
        for a in left:
            x = rows[a]
            n = len(x["times"])
            if n >= 4:
                for b in right_by_n[n]:
                    y = rows[b]
                    residual = max(abs(v - w) for v, w in zip(x["gaps"][:-1], y["gaps"][:-1]))
                    if residual <= Q(2, 1000):
                        edges[a, b] = y["start"] - x["start"]
        totals = Counter((t + Q(1, 2)) // 1 for t in edges.values())
        high = max(totals.values(), default=0)
        centres = [c for c, n in totals.items() if n == high and high >= 5]
        either = set().union(*edges)
        references.update(set(left + right) - either)
        if len(centres) == 1:
            sets = []
            for offset in (centres[0], centres[0] - 30, centres[0] + 30):
                forward, reverse = defaultdict(set), defaultdict(set)
                for (a, b), delay in edges.items():
                    if offset - Q(3, 2) <= delay <= offset + Q(3, 2):
                        forward[a].add(b)
                        reverse[b].add(a)
                sets.append([(a, b) for a in forward for b in forward[a]
                             if len(forward[a]) == len(reverse[b]) == 1])
        else:
            sets = [[], [], []]
        counts[f"{ta}/{tb}"] = [len(edges), *map(len, sets)]
        candidate = dict(sets[0] + [(b, a) for a, b in sets[0]])
        sorted_times = defaultdict(list)
        starts = Counter()
        for i in left + right:
            row = rows[i]
            key = (row["tag"], row["rec"])
            starts[key, row["start"]] += 1
            sorted_times[key].extend((t, i) for t in row["times"])

        def competes(i):
            row = rows[i]
            key = (row["tag"], row["rec"])
            if starts[key, row["start"]] > 1:
                return True
            return any(other != i and any(abs(t - u) <= Q(2, 1000) for u in row["times"])
                       for t, other in sorted_times[key])

        for i in left + right:
            row = rows[i]
            if not outside(row) or len(row["times"]) != 5:
                continue
            j = candidate.get(i)
            if j is None:
                reason = "unlinked"
            elif rows[j]["wearer"] != 1:
                reason = "source_credit"
            elif competes(i) or competes(j):
                reason = "competing_cross_view_mark"
            elif not rows[j]["rec"] or not rows[j]["bout"] or not on_tag(
                    bounds, rows[j]["tag"], rows[j]["start"], rows[j]["end"]):
                reason = "mate_attachment_or_block"
            else:
                links[i] = j
                continue
            failures.append((i, reason))
    return links, counts, failures, references


def screen(rows, indices, bounds):
    cues, failures = {}, []
    for i in indices:
        r = rows[i]
        if not outside(r) or len(r["times"]) != 5:
            continue
        earlier = [j for j in indices if rows[j]["wearer"] == 1 and rows[j]["times"]
                   and rows[j]["end"] < r["start"] <= rows[j]["start"] + 30
                   and on_tag(bounds, r["tag"], rows[j]["start"], rows[j]["end"])]
        if not r["rec"] or not r["bout"]:
            cause = "missing_block"
        elif len(earlier) < 2:
            cause = "prior_cadence"
        else:
            a, b = earlier[-2:]
            period = rows[b]["start"] - rows[a]["start"]
            if not Q(1, 10) <= period <= 15:
                cause = "prior_period"
            elif not on_tag(bounds, r["tag"], rows[a]["start"], r["end"]):
                cause = "attachment_or_clock"
            elif any(j != i and max(r["start"], rows[j]["start"]) <= min(r["end"], rows[j]["end"])
                     and (rows[j]["wearer"] != 1 or not rows[j]["times"] or rows[j]["start"] <= r["start"])
                     for j in indices):
                cause = "competing_mark"
            else:
                since = r["start"] - rows[b]["start"]
                turns = since // period + 1
                phase = (2 * since // period) % 2
                earlier_a = [j for j in indices if outside(rows[j]) and rows[j]["role"] == r["role"]
                             and len(rows[j]["times"]) == 5 and rows[j]["end"] < r["start"]
                             and on_tag(bounds, r["tag"], rows[j]["start"], rows[j]["end"])]
                donor = earlier_a[-1] if earlier_a else None
                cues[i] = (period, phase, rows[b]["start"] + turns * period, turns, a, donor)
                continue
        failures.append((i, cause))
    return cues, failures


def disposition(rows, i, cue, block, bounds):
    x = rows[i]
    future = [j for j in block if rows[j]["start"] > x["start"]]
    if not future:
        return "missing_followup", None
    j = future[0]
    y = rows[j]
    if len(future) > 1 and rows[future[1]]["start"] == y["start"]:
        cause = "tied_next"
    elif not y["times"] or y["wearer"] not in {0, 1}:
        cause = "unclear_next"
    elif y["wearer"] == 0:
        cause = "other_next"
    elif not on_tag(bounds, x["tag"], rows[cue[4]]["start"], y["start"]):
        cause = "attachment_or_clock_followup"
    elif y["start"] <= x["end"]:
        cause = "marked_B_before_end"
    elif y["start"] > x["end"] + 8:
        cause = "late_next"
    else:
        cause = "scored"
    return cause, j


def clock_comparisons(rows, cues, indices, bounds, edges=None):
    strata = defaultdict(list)
    for i, cue in cues.items():
        phase = cue[1]
        if edges is None:
            mate = None
        elif i in edges:
            mate = rows[edges[i]]
        else:
            continue
        block = tuple(mate[k] for k in ("tag", "rec", "bout")) if mate else ()
        strata[rows[i]["role"], phase, block].append(i)
    candidates = []
    for items in strata.values():
        last_paired = None
        for a, b in zip(items, items[1:]):
            if a == last_paired:
                continue
            gap = rows[b]["start"] - rows[a]["start"]
            if (rows[a]["end"] < rows[b]["start"] and gap <= 30
                    and 2 * max(cues[a][0], cues[b][0]) <= 3 * min(cues[a][0], cues[b][0])):
                candidates.append((a, b))
                last_paired = b
    taken = set()
    for a, b in sorted(candidates, key=lambda pair: (rows[pair[1]]["start"], pair[0])):
        left, right = (disposition(rows, i, cues[i], indices, bounds) for i in (a, b))
        reasons = [left[0], right[0]]
        targets = [i for i in (left[1], right[1]) if i is not None]
        mate_ids = [edges[a], edges[b]] if edges is not None else []
        status = "scored" if reasons == ["scored", "scored"] else "unscored"
        if mate_ids:
            first, second = [rows[i] for i in mate_ids]
            if first["end"] >= second["start"] or not on_tag(
                    bounds, first["tag"], first["start"], second["end"]):
                status = "mate_overlap_or_clock"
        if status == "scored":
            if len(set(targets)) < 2 or not taken.isdisjoint(targets):
                status = "reused_endpoint"
            else:
                taken.update(targets)
        yield ([a, b], targets, reasons, mate_ids, status)


def pulse_ok(rows, cue, mate, devices, references):
    med = []
    for i in (mate, cue):
        row = rows[i]
        values = [rows[j]["pulse"] for j in devices[row["tag"]]
                  if j in references and rows[j]["wearer"] == 1 and rows[j]["times"]
                  and rows[j]["pulse"] is not None and rows[j]["end"] < row["start"]]
        if len(values) < 10:
            return False
        med.append(median(values))
    a, b = med
    x, y = rows[cue]["pulse"], rows[mate]["pulse"]
    return (abs(a - b) >= Q(1, 10) and x is not None and y is not None
            and all(abs(v - a) < abs(v - b) and 8 * abs(v - (a+b)/2) <= a+b for v in (x, y)))


def envelope(y, x, z, epsilon, rate):
    xr = (x - 2 * epsilon, x + 2 * epsilon)
    zr = (z - 2 * epsilon - rate, z + 2 * epsilon + rate)
    lo, hi = y - 2 * epsilon, y + 2 * epsilon
    values = []
    for a0, b0 in product(xr, zr):
        for t in (lo, hi, min(hi, max(lo, a0)), min(hi, max(lo, b0))):
            for a, b in product((*xr, min(xr[1], max(xr[0], t))),
                                (*zr, min(zr[1], max(zr[0], t)))):
                values.append(abs(t-b) - abs(t-a))
    return min(values), max(values)


def error_distribution(weights):
    dist = Counter({0: 1})
    for w in weights:
        new = Counter()
        for x, count in dist.items():
            new[x - w] += count
            new[x + w] += count
        dist = new
    return dist


def calibration(predictions, first, second):
    models = tuple(predictions)
    distributions = [error_distribution([1, -1]) for _ in models]
    distributions[models.index("pace")] = error_distribution([-first-1, first, second+1, -second])
    final = {}
    for error in (0, 1, 5):
        results = {mode: [0, 0, 0] for mode in models}
        key = {0: "0", 1: "0.001", 5: "0.005"}[error]
        dims = [error_distribution([1, -1]), *distributions] if error else [
            Counter({0: 1}) for _ in range(len(models) + 1)]
        for vector in product(*(d.items() for d in dims)):
            weight = 1
            for _, count in vector:
                weight *= count
            errors = [Q(error * v, 1000) for v, _ in vector]
            for planted in models:
                value = predictions[planted] + errors[0]
                distances = [abs(value - predictions[m] - e) for m, e in zip(models, errors[1:])]
                own = models.index(planted)
                rest = min(v for i, v in enumerate(distances) if i != own)
                category = 0 if distances[own] < rest else 1 if distances[own] == rest else 2
                results[planted][category] += weight
        final[key] = results
    return final


def comparison_values(rows, cues, ab, target, mates):
    a, b = ab
    end = rows[b]["end"] - rows[a]["end"]
    beginning = rows[b]["start"] - rows[a]["start"]
    observed = rows[target[1]]["start"] - rows[target[0]]["start"]
    own = cues[b][2] - cues[a][2]
    found = dict(end=abs(observed-end), start=abs(observed-beginning), pace=abs(observed-own),
                 duration_delta=end-beginning)
    c, d = cues[a][-1], cues[b][-1]
    if c and d:
        found["donor"] = abs(observed - beginning - (rows[d]["end"] - rows[d]["start"])
                             + (rows[c]["end"] - rows[c]["start"]))
    models = dict(end=end, start=beginning, pace=own)
    if mates:
        i, j = mates
        emission = rows[j]["end"] - rows[i]["end"]
        models["emission"] = emission
        found["emission"] = abs(observed-emission)
        found["lag_delta"] = end-emission
        for ppm, error in ((50, Q(1,1000)), (100, Q(5,1000))):
            rate = abs(emission) * ppm / 1_000_000
            found[f"leverage_{ppm}"] = max(Q(0), abs(end-emission)-4*error-rate)
            found[f"end_gain_{ppm}"] = envelope(observed, end, emission, error, rate)
    found["calibration"] = calibration(models, cues[a][3], cues[b][3])
    return found


def normalized(data):
    if isinstance(data, dict):
        return {k: normalized(v) for k, v in data.items()}
    if isinstance(data, (tuple, list)):
        return tuple(normalized(v) for v in data)
    if isinstance(data, str):
        return read_value(data) if read_value(data) is not None else data
    return data


def verify(path, case_file):
    rows, devices, blocks, missing = read_rows(path)
    bounds = limits()
    edges, counts, rejects, references = build_edges(rows, devices, bounds)
    result = {"local": [], "proxy": [], "local_gates": [], "invalid_time": missing,
              "cross_gates": rejects, "cross_links": counts, "cue_roster": {}}
    for block, indices in sorted(blocks.items()):
        tag = block[0]
        indices.sort(key=lambda i: (rows[i]["start"], i))
        cues, screened = screen(rows, indices, bounds)
        result["local_gates"].extend(screened)
        for mode in ("local", "proxy"):
            if mode == "local" and tag not in VIEWS:
                continue
            opportunities = list(clock_comparisons(
                rows, cues, indices, bounds, edges if mode == "proxy" else None))
            nominated = {line for ab, *_ in opportunities for line in ab}
            roster = result["cue_roster"].setdefault(mode, [])
            for cue in cues:
                if mode == "proxy" and cue not in edges:
                    continue
                cause, target = disposition(rows, cue, cues[cue], indices, bounds)
                roster.append((cue, tag, cause, target, cue in nominated))
            for ab, targets, reasons, mates, status in opportunities:
                row = dict(cues=ab, targets=targets, members=reasons, mates=mates,
                           stage=status, group=GROUP[tag[:3]], view=tag)
                if mode == "proxy":
                    row["pulse_size_support"] = all(pulse_ok(rows, i, j, devices, references)
                                                    for i, j in zip(ab, mates))
                if status == "scored":
                    row["metrics"] = comparison_values(rows, cues, ab, targets, mates)
                result[mode].append(row)
    if case_file:
        saved = json.loads(case_file.read_text(encoding="utf-8"))
        for field, actual in result.items():
            if field in {"local_gates", "cross_gates"}:
                assert sorted(normalized(saved[field])) == sorted(normalized(actual)), field
            else:
                assert normalized(saved[field]) == normalized(actual), field
    print("Independent input rows", len(rows), "cross-view links", counts)
    for mode in ("local", "proxy"):
        pairs = result[mode]
        scored = [r["metrics"] for r in pairs if r["stage"] == "scored"]
        sums = {metric: sum(row[metric] for row in scored)
                for metric in ("end", "start", "pace", "emission", "donor")
                if scored and all(metric in row for row in scored)}
        print(mode, "stages", dict(Counter(r["stage"] for r in pairs)), "error sums (s)", sums)
    if case_file:
        print("All nominated pairs, endpoints, exclusions, metric bounds and calibration tallies agree.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    verify(args.retag, args.cases)


if __name__ == "__main__":
    main()
