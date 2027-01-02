"""Replay the single-tag and dual-tag coda timing audit."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median, mean
import json
import subprocess

D = Decimal
TABLE_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ATTACHMENT = "ae798904cb481f66eba65af4ebf4f6c482e9cdde"
TAGS = (("119a", "119b"), ("078a", "078c"), ("090a", "090b"), ("091a", "091b"))
VIEWS = ("119a", "078a", "090b", "091b")
GROUP = {"119": "2014-04-29", "078": "2015-03-19",
         "090": "2015-03-31/04-01", "091": "2015-03-31/04-01"}
DAY = {"119": {"29-04-2014"}, "078": {"19-03-2015", "19-מרץ-2015"},
       "090": {"31-03-2015", "31-מרץ-2015"}, "091": {"01-04-2015"}}
MS = D(".001")


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    bout: str
    role: int
    focal: int
    start: Decimal
    clicks: tuple
    ipi: Decimal | None

    @property
    def end(self):
        return self.clicks[-1] if self.clicks else self.start


@dataclass(frozen=True)
class Cue:
    mark: Mark
    period: Decimal
    phase: int
    pace: Decimal
    pace_steps: int
    prior: tuple
    donor: Mark | None


def number(value):
    try:
        parsed = D(value)
        return parsed if parsed.is_finite() else None
    except InvalidOperation:
        return None


def integer(value):
    parsed = number(value)
    return int(parsed) if parsed is not None and parsed == int(parsed) else -1


def load(path):
    if sha256(path.read_bytes()).hexdigest() != TABLE_HASH:
        raise ValueError("S19A SHA-256 differs from the frozen release")
    tags = {tag for pair in TAGS for tag in pair}
    blocks = defaultdict(list)
    invalid = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in tags:
                continue
            if row["Date"] not in DAY[tag[:3]]:
                raise ValueError(f"Unregistered date at source line {line}")
            start = number(row["TsTo"])
            if start is None or start < 0:
                invalid.append(line)
                continue
            count = integer(row["nClicks"])
            clicks = []
            if 1 <= count <= 41:
                clicks.append(start)
                for i in range(1, count):
                    gap = number(row[f"ICI{i}"])
                    if gap is None or gap <= 0:
                        clicks.clear()
                        break
                    clicks.append(clicks[-1] + gap)
            pulse = [v for i in range(1, max(1, min(count, 40)) + 1)
                     if (v := number(row[f"IPI{i}"])) is not None and 0 < v < 65535]
            mark = Mark(line, tag, row["REC"], row["Bout"], integer(row["Whale"]),
                        integer(row["Focal"]), start, tuple(clicks),
                        median(pulse) if len(pulse) >= 3 else None)
            blocks[tag, mark.rec, mark.bout].append(mark)
    for marks in blocks.values():
        marks.sort(key=lambda mark: (mark.start, mark.line))
    return blocks, invalid


def attachment():
    raw = subprocess.check_output(["git", "cat-file", "blob", ATTACHMENT])
    return {row["tag"][-4:]: (number(row["on_whale_s"]), number(row["off_whale_s"]))
            for row in csv.DictReader(raw.decode("utf-8-sig").splitlines())}


def attached(tag, start, end, attach):
    low, high = attach.get(tag, (None, None))
    return (low is not None and high is not None and low <= start <= end < high
            and not (tag == "091a" and start < 6432 <= end))


def outside(mark):
    return mark.focal == 0 and mark.role >= 2


def local_cues(marks, attach):
    candidates, failures = [], []
    for mark in marks:
        if not outside(mark) or len(mark.clicks) != 5:
            continue
        if not mark.rec or not mark.bout:
            failures.append((mark.line, "missing_block"))
            continue
        previous = [m for m in marks if m.focal == 1 and m.clicks
                    and mark.start - 30 <= m.start and m.end < mark.start
                    and attached(m.tag, m.start, m.end, attach)]
        if len(previous) < 2:
            failures.append((mark.line, "prior_cadence"))
            continue
        first, second = previous[-2:]
        period = second.start - first.start
        if not D(".10") <= period <= 15:
            failures.append((mark.line, "prior_period"))
            continue
        if not attached(mark.tag, first.start, mark.end, attach):
            failures.append((mark.line, "attachment_or_clock"))
            continue
        if any(m.line != mark.line and m.start <= mark.end and mark.start <= m.end
               and not (m.focal == 1 and m.clicks and mark.start < m.start)
               for m in marks):
            failures.append((mark.line, "competing_mark"))
            continue
        elapsed = mark.start - second.start
        steps = int(elapsed // period) + 1
        phase = int((elapsed % period) * 2 // period)
        donor = next((m for m in reversed(marks) if outside(m) and m.role == mark.role
                      and len(m.clicks) == 5 and m.end < mark.start
                      and attached(m.tag, m.start, m.end, attach)), None)
        candidates.append(Cue(mark, period, phase, second.start + steps * period,
                              steps, (first, second), donor))
    return candidates, failures


def outcome(cue, marks, attach):
    mark = cue.mark
    later = [m for m in marks if m.start > mark.start]
    if not later:
        return "missing_followup", None
    target = later[0]
    if len(later) > 1 and later[1].start == target.start:
        return "tied_next", target
    if not target.clicks or target.focal not in (0, 1):
        return "unclear_next", target
    if target.focal != 1:
        return "other_next", target
    if not attached(mark.tag, cue.prior[0].start, target.start, attach):
        return "attachment_or_clock_followup", target
    if target.start <= mark.end:
        return "marked_B_before_end", target
    if target.start > mark.end + 8:
        return "late_next", target
    return "scored", target


def pair_cues(cues, marks, attach, links=None):
    strata = defaultdict(list)
    for cue in cues:
        mate = links.get(cue.mark.line) if links is not None else None
        if links is not None and mate is None:
            continue
        other = (mate.tag, mate.rec, mate.bout) if mate else ()
        strata[cue.mark.role, cue.phase, other].append(cue)
    nominations = []
    for group in strata.values():
        i = 0
        while i < len(group) - 1:
            left, right = group[i:i + 2]
            compatible = (right.mark.start > left.mark.end
                          and right.mark.start - left.mark.start <= 30
                          and max(left.period, right.period) <= D("1.5") * min(left.period, right.period))
            if compatible:
                nominations.append((left, right))
            i += 2 if compatible else 1
    used = set()
    records = []
    for left, right in sorted(nominations, key=lambda pair: (pair[1].mark.start, pair[0].mark.line)):
        pair = (left, right)
        stages, targets = zip(*(outcome(cue, marks, attach) for cue in pair))
        mate = [links[c.mark.line] for c in pair] if links is not None else []
        stage = "scored" if stages == ("scored", "scored") else "unscored"
        if mate and (mate[1].start <= mate[0].end
                     or not attached(mate[0].tag, mate[0].start, mate[1].end, attach)):
            stage = "mate_overlap_or_clock"
        target_lines = [t.line for t in targets if t]
        if stage == "scored":
            if len(set(target_lines)) != 2 or used.intersection(target_lines):
                stage = "reused_endpoint"
            else:
                used.update(target_lines)
        records.append(dict(cues=[c.mark.line for c in pair], targets=target_lines,
                            members=list(stages), mates=[m.line for m in mate], stage=stage,
                            view=left.mark.tag, group=GROUP[left.mark.tag[:3]]))
        if stage == "scored":
            records[-1]["metrics"] = metrics(pair, targets, mate)
    return records


def change(values):
    return values[1] - values[0]


def loss_envelope(outcome, terminal, source, noise, drift):
    # These are differences of two marks of each kind. Their perturbations
    # span intervals independently, except for the shared outcome difference.
    end_lo, end_hi = terminal - 2 * noise, terminal + 2 * noise
    src_lo, src_hi = source - 2 * noise - drift, source + 2 * noise + drift
    lo, hi = outcome - 2 * noise, outcome + 2 * noise
    probes = [lo, hi] + [v for v in (end_lo, end_hi, terminal, src_lo, src_hi, source) if lo <= v <= hi]

    def extrema(value, left, right):
        minimum = max(D(0), left - value, value - right)
        maximum = max(abs(value - left), abs(value - right))
        return minimum, maximum

    bounds = []
    for value in probes:
        amin, amax = extrema(value, end_lo, end_hi)
        smin, smax = extrema(value, src_lo, src_hi)
        bounds.append((smin - amax, smax - amin))
    return min(v[0] for v in bounds), max(v[1] for v in bounds)


def metrics(cues, targets, mates):
    start = change([cue.mark.start for cue in cues])
    terminal = change([cue.mark.end for cue in cues])
    actual = change([target.start for target in targets])
    pace = change([cue.pace for cue in cues])
    result = {"end": abs(actual - terminal), "start": abs(actual - start),
              "pace": abs(actual - pace), "duration_delta": terminal - start}
    if all(cue.donor for cue in cues):
        donor = change([cue.donor.end - cue.donor.start for cue in cues])
        result["donor"] = abs(actual - start - donor)
    planted = {"end": terminal, "start": start, "pace": pace}
    calibration_args = [cues[0].pace_steps, cues[1].pace_steps]
    if mates:
        emission = change([m.end for m in mates])
        result["emission"] = abs(actual - emission)
        result["lag_delta"] = terminal - emission
        planted["emission"] = emission
        for ppm, error in [(50, MS), (100, 5 * MS)]:
            drift = D(ppm) * abs(emission) / 1_000_000
            result[f"leverage_{ppm}"] = max(D(0), abs(terminal - emission) - 4 * error - drift)
            result[f"end_gain_{ppm}"] = loss_envelope(actual, terminal, emission, error, drift)
    result["calibration"] = calibrated(planted, calibration_args)
    return result


def calibrated(planted, steps):
    # Signs of each constituent observed start/end, plus both own prior starts.
    # The pre-cue cadence period count remains fixed on this roster.
    models = list(planted)
    first, second = steps
    bench = {}
    for error in (D(0), MS, 5 * MS):
        votes = {model: [0, 0, 0] for model in models}
        shifts = (D(0),) if not error else (-error, error)
        for signs in product(shifts, repeat=10 + 2 * ("emission" in models)):
            response = signs[1] - signs[0]
            delta = {"end": signs[3] - signs[2], "start": signs[5] - signs[4],
                     "pace": (1 + second) * signs[9] - second * signs[8]
                             - (1 + first) * signs[7] + first * signs[6]}
            if "emission" in models:
                delta["emission"] = signs[11] - signs[10]
            for model, prediction in planted.items():
                distances = {name: abs(prediction + response - expected - delta[name])
                             for name, expected in planted.items()}
                alternative = min(loss for name, loss in distances.items() if name != model)
                verdict = (distances[model] > alternative) - (distances[model] < alternative)
                votes[model][verdict + 1] += 1
        bench[str(error)] = votes
    return bench


def links_for(left, right):
    pairs, all_candidates = [], set()
    for a in left:
        if len(a.clicks) < 4:
            continue
        for b in right:
            if len(a.clicks) != len(b.clicks):
                continue
            if all(abs((a.clicks[i] - a.clicks[i-1]) - (b.clicks[i] - b.clicks[i-1])) <= 2 * MS
                   for i in range(1, len(a.clicks) - 1)):
                lag = b.start - a.start
                pairs.append((a, b, lag))
                all_candidates.update((a.line, b.line))
    hist = Counter(int((v + D(".5")).to_integral_value(rounding=ROUND_FLOOR)) for _, _, v in pairs)
    best = hist.most_common(2)
    if not best or best[0][1] < 5 or len(best) > 1 and best[0][1] == best[1][1]:
        return {}, all_candidates, [len(pairs), 0, 0, 0]
    center = best[0][0]

    def unique(offset):
        selected = [(a, b) for a, b, lag in pairs if abs(lag - offset) <= D("1.5")]
        counts = Counter(m.line for pair in selected for m in pair)
        return [(a, b) for a, b in selected if counts[a.line] == counts[b.line] == 1]

    keep = unique(center)
    return ({m.line: n for a, b in keep for m, n in ((a, b), (b, a))},
            all_candidates, [len(pairs), len(keep), len(unique(center-30)), len(unique(center+30))])


def shared_marks(mark, marks):
    return any(other.line != mark.line and other.rec == mark.rec
               and (other.start == mark.start
                    or any(abs(a-b) <= 2*MS for a in mark.clicks for b in other.clicks))
               for other in marks)


def paired(blocks, attach):
    by_tag = defaultdict(list)
    for (tag, _, _), group in blocks.items():
        by_tag[tag].extend(group)
    links, audits, failures = {}, {}, []
    no_candidates = set()
    for a, b in TAGS:
        paired_links, any_candidate, audit = links_for(by_tag[a], by_tag[b])
        audits[f"{a}/{b}"] = audit
        no_candidates.update(m.line for tag in (a, b) for m in by_tag[tag] if m.line not in any_candidate)
        for mark in by_tag[a] + by_tag[b]:
            if not outside(mark) or len(mark.clicks) != 5:
                continue
            mate = paired_links.get(mark.line)
            if mate is None:
                failures.append((mark.line, "unlinked"))
            elif mate.focal != 1:
                failures.append((mark.line, "source_credit"))
            elif shared_marks(mark, by_tag[mark.tag]) or shared_marks(mate, by_tag[mate.tag]):
                failures.append((mark.line, "competing_cross_view_mark"))
            elif not attached(mate.tag, mate.start, mate.end, attach) or not mate.rec or not mate.bout:
                failures.append((mark.line, "mate_attachment_or_block"))
            else:
                links[mark.line] = mate
    return by_tag, links, no_candidates, audits, failures


def pulse_pass(cue, mate, by_tag, eligible):
    medians = []
    for tag, limit in ((mate.tag, mate.start), (cue.tag, cue.start)):
        reference = [m.ipi for m in by_tag[tag] if m.focal == 1 and m.clicks
                     and m.ipi is not None and m.line in eligible and m.end < limit]
        if len(reference) < 10:
            return False
        medians.append(median(reference))
    a, b = medians
    if abs(a-b) < D(".10") or cue.ipi is None or mate.ipi is None:
        return False
    middle = (a+b)/2
    return all(abs(v-a) < abs(v-b) and abs(v-middle) <= middle/4 for v in (cue.ipi, mate.ipi))


def run(path):
    blocks, invalid = load(path)
    attach = attachment()
    by_tag, links, eligible, link_stats, cross_failures = paired(blocks, attach)
    result = dict(local=[], proxy=[], local_gates=[], invalid_time=invalid,
                  cross_gates=cross_failures, cross_links=link_stats, cue_roster={})
    marks = {m.line: m for group in blocks.values() for m in group}
    for (tag, _, _), group in sorted(blocks.items()):
        cues, failures = local_cues(group, attach)
        result["local_gates"].extend(failures)
        for mode in ("local", "proxy"):
            if mode == "local" and tag not in VIEWS:
                continue
            records = pair_cues(cues, group, attach, links if mode == "proxy" else None)
            result[mode].extend(records)
            nominated = {line for row in records for line in row["cues"]}
            roster = result["cue_roster"].setdefault(mode, [])
            for cue in cues:
                if mode == "proxy" and cue.mark.line not in links:
                    continue
                stage, target = outcome(cue, group, attach)
                roster.append((cue.mark.line, cue.mark.tag, stage, target.line if target else None,
                               cue.mark.line in nominated))
    for row in result["proxy"]:
        row["pulse_size_support"] = all(pulse_pass(marks[c], marks[m], by_tag, eligible)
                                        for c, m in zip(row["cues"], row["mates"]))
    return result


def summarize(result):
    print("Paired links (prefix candidates / unique / earlier decoy / later decoy)")
    for tag, counts in result["cross_links"].items():
        print(tag, *counts)
    print("Unlocated starts", len(result["invalid_time"]))
    print("Local gates", dict(Counter(stage for _, stage in result["local_gates"])))
    print("Cross-view gates", dict(Counter(stage for _, stage in result["cross_gates"])))
    for mode in ("local", "proxy"):
        records = result[mode]
        print(mode, "eligible cues", len(result["cue_roster"].get(mode, [])),
              dict(Counter(row[2] for row in result["cue_roster"].get(mode, []))))
        print(mode, "stages", dict(Counter(r["stage"] for r in records)))
        print(mode, "constituents", dict(Counter(v for r in records for v in r["members"])))
        totals = defaultdict(list)
        for group in sorted(set(GROUP.values())):
            scored = [r for r in records if r["group"] == group and r["stage"] == "scored"]
            values = [r["metrics"] for r in scored]
            print(mode, group, "scored", len(values), "of", sum(r["group"] == group for r in records))
            if not values:
                continue
            for field in ("end", "start", "pace", "emission"):
                if field in values[0]:
                    loss = mean(v[field] for v in values) * 1000
                    totals[field].append(loss)
                    print(" ", field, round(loss, 6), "ms")
            common = [v for v in values if "donor" in v]
            if common:
                print("  historical duration common", len(common),
                      {f: str(round(mean(v[f] for v in common)*1000, 6))
                       for f in ("end", "start", "pace", "donor")})
            if mode == "proxy":
                print("  leverage ≥10 ms", sum(v["leverage_50"] >= D(".010") for v in values),
                      "pulse size support", sum(r["pulse_size_support"] for r in scored))
        if totals:
            print(mode, "group-equal ms", {f: str(round(mean(v), 6)) for f, v in totals.items()})
        report_controls(records)
        print(mode, "physical eligible", 0)


def report_controls(records):
    scored = [r for r in records if r["stage"] == "scored"]
    measurements = [r["metrics"] for r in scored]
    if not measurements:
        return
    for comparator in ("start", "pace", "donor", "emission"):
        differences = [row[comparator] - row["end"] for row in measurements if comparator in row]
        if differences:
            print(" End vs", comparator, "wins / ties / losses",
                  sum(d > 0 for d in differences), sum(d == 0 for d in differences),
                  sum(d < 0 for d in differences))
    for omitted in sorted(set(GROUP.values())):
        kept = defaultdict(list)
        for row in scored:
            if row["group"] != omitted:
                kept[row["group"]].append(row["metrics"])
        print(" Omit", omitted, "pairs", sum(len(v) for v in kept.values()))
        for comparator in ("start", "pace", "donor", "emission"):
            group_losses = []
            for group in kept.values():
                common = [r for r in group if comparator in r]
                if common:
                    group_losses.append(mean(r[comparator] - r["end"] for r in common))
            if group_losses:
                print("  End gain vs", comparator, round(1000 * mean(group_losses), 6), "ms")
    for error, reference in measurements[0]["calibration"].items():
        print(" Planted input mark error", error, "s, wins / ties / losses", {
            key: [sum(r["calibration"][error][key][i] for r in measurements) for i in range(3)]
            for key in reference})
    if "lag_delta" in measurements[0]:
        print(" Largest absolute terminal lag change (ms)", 1000 * max(
            abs(r["lag_delta"]) for r in measurements))
        for ppm in (50, 100):
            low, high = zip(*(r[f"end_gain_{ppm}"] for r in measurements))
            print(" End gain bounds at", ppm, "ppm (ms)", round(1000 * mean(low), 6),
                  round(1000 * mean(high), 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    result = run(args.retag)
    summarize(result)
    if args.cases:
        args.cases.write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str) + "\n",
                              encoding="utf-8")


if __name__ == "__main__":
    main()
