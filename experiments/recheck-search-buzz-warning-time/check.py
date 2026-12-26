"""Recount S299R timing with exact fractions and direct event searches."""

from collections import Counter
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, median
from subprocess import run
import sys
from tempfile import TemporaryDirectory

GROUPS = (
    ("sw16_126a",), ("sw16_130a",), ("sw16_131a",),
    ("sw16_134a", "sw16_134b"), ("sw16_135a",), ("sw16_136a",),
    ("sw17_180a",), ("sw17_182a", "sw17_182b"), ("sw17_184a",),
    ("sw17_186a", "sw17_186b"), ("sw17_188a",), ("sw17_191a",),
)


def parse(text):
    try:
        return Fraction(text)
    except ValueError:
        return None


def endpoint(mark):
    if mark[0] is None or mark[1] is None or mark[1] <= 0:
        return None
    return mark[0] + mark[1]


def find_successor(anchor, marks, cutoff, label, marked_margin):
    start = anchor[0]
    finish = endpoint(anchor)
    if finish is None or anchor not in marks:
        return "invalid_anchor", None
    if any(mark[0] is None for mark in marks):
        return "unknown_start", None
    if any(mark[0] == start and mark != anchor for mark in marks):
        return "anchor_collision", None
    prior = [endpoint(mark) for mark in marks if mark[0] < start]
    if any(stop is None or stop > start for stop in prior):
        return "earlier_overlap", None
    later = [mark for mark in marks if mark[0] > start]
    if not later:
        return "no_successor", None
    earliest = min(mark[0] for mark in later)
    matching = [mark for mark in later if mark[0] == earliest]
    if len(matching) != 1:
        return "successor_collision", None
    successor = matching[0]
    marked_margin.append(earliest - finish)
    stop = endpoint(successor)
    if stop is None:
        return "invalid_successor", None
    if earliest < finish:
        return "successor_overlap", None
    if successor[2] not in ("BUZZ", "RC"):
        return "unknown_label", None
    if successor[2] != label:
        return "label_disagreement", None
    if successor[3] != "BP" or (
        cutoff is not None and (earliest >= cutoff or max(stop, finish) > cutoff)
    ):
        return "outside_baseline", None
    return "resolved", earliest - finish


def recount(source):
    if sha256(source.read_bytes()).hexdigest() != "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d":
        raise ValueError("unexpected source digest")
    with source.open(encoding="utf-8", newline="") as stream:
        records = csv.reader(stream)
        fields = {field: index for index, field in enumerate(next(records))}
        data = list(enumerate(records, 1))

    entries = []
    boundaries = {"BUZZ": [], "RC": []}
    counts = {"empty_marks": 0, "duplicate_marks": 0, "nonfinite_start": 0}
    for group in GROUPS:
        for tag in group:
            marks = set()
            seen = set()
            tag_rows = []
            exposures = []
            for locator, values in data:
                if values[fields["ind"]] != tag:
                    continue
                start, duration = (parse(values[fields[key]]) for key in ("sfromtot", "duration"))
                label = values[fields["label"]]
                exposure = values[fields["ExposureType"]]
                click_count = parse(values[fields["ClickN"]])
                mark = (start, duration, label, exposure, click_count)
                tag_rows.append((locator, values, mark))
                if start is not None and exposure in ("CAS", "HPS", "MPS"):
                    exposures.append(start)
                if click_count == 0 and duration is not None and 0 <= duration <= Fraction(1, 10**9):
                    counts["empty_marks"] += 1
                    continue
                if start is None:
                    counts["nonfinite_start"] += 1
                elif mark in marks:
                    counts["duplicate_marks"] += 1
                marks.add(mark)
            if not tag_rows:
                raise ValueError(f"missing expected deployment {tag}")
            cutoff = min(exposures) if exposures else None
            for locator, values, mark in tag_rows:
                start, duration, label, exposure, _ = mark
                target = values[fields["nextLabel"]]
                if label != "RC" or exposure != "BP" or target not in ("BUZZ", "RC"):
                    continue
                if start is None or (cutoff is not None and start >= cutoff):
                    continue
                if duration is None or duration <= 0:
                    continue
                opening, typical = (parse(values[fields[key]]) for key in ("ICI_first", "ICI_med"))
                if any(value is None or not Fraction(1, 5) <= value <= Fraction(5, 2)
                       for value in (opening, typical)):
                    continue
                if any(parse(values[fields[key]]) is None for key in (
                    "depth_last", "vspeed_mean", "pitch_mean", "odba_rms", "fluken", "zpeak0",
                )):
                    continue
                key = (mark, target, opening, typical)
                duplicate = key in seen
                seen.add(key)
                marked_margin = []
                reason, gap = find_successor(mark, marks, cutoff, target, marked_margin)
                if marked_margin:
                    boundaries[target].append((reason, marked_margin[0]))
                entries.append((locator, group[0][:-1], target, duplicate, reason, gap))
    return sorted(entries), {key: value for key, value in counts.items() if value}, boundaries


def require(actual, expected, context):
    if actual != expected:
        raise ValueError(f"mismatch for {context}")


def timing(rows):
    leads = [row[-1] for row in rows if row[-1] is not None]
    misses = len(rows) - len(leads)
    success = len([value for value in leads if value >= 1])
    result = {
        "n": len(rows),
        "unresolved": misses,
        "on_time": success,
        "late": len(leads) - success,
        "exactly_zero": leads.count(0),
        "positive": len([value for value in leads if value > 0]),
        "two_seconds": len([value for value in leads if value >= 2]),
        "stress_minus_0.2": len([value for value in leads if value >= Fraction(6, 5)]),
        "stress_plus_0.2": len([value for value in leads if value >= Fraction(4, 5)]),
        "min_seconds": float(min(leads)) if leads else None,
        "median_seconds": float(median(leads)) if leads else None,
        "max_seconds": float(max(leads)) if leads else None,
    }
    if rows:
        result["bounds"] = [str(Fraction(count, len(rows))) for count in (success, success + misses)]
    return result


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check.py SOURCE")
    source = Path(sys.argv[1])
    entries, counts, boundaries = recount(source)
    scorer = Path(__file__).with_name("score.py")
    with TemporaryDirectory(dir=source.resolve().parent) as private_directory:
        details = Path(private_directory) / "rows.json"
        proc = run([sys.executable, "-I", str(scorer), str(source), "--private-details", str(details)],
                   check=True, text=True, stdout=-1)
        reported = json.loads(proc.stdout)
        from_primary = json.loads(details.read_text(encoding="utf-8"))
    require(len(from_primary), len(entries), "eligible row count")
    for row, reference in zip(from_primary, entries, strict=True):
        gap = None if row[-1] is None else Fraction(row[-1])
        require((*row[:-1], gap), reference, "private row index " + str(reference[0]))
    require(reported["accounting"], counts, "whole-archive accounting")
    for label in ("BUZZ", "RC"):
        rows = [entry for entry in entries if entry[2] == label]
        claim = reported["labels"][label]
        groups = [group[0][:-1] for group in GROUPS]
        per_group = {group: timing([row for row in rows if row[1] == group]) for group in groups}
        require(claim["pooled"], timing(rows), f"{label} pooled counts and bounds")
        require(claim["categories"], Counter(row[4] for row in rows), f"{label} categories")
        require(claim["unique_parent"], timing([row for row in rows if not row[3]]), f"{label} unique parents")
        require(claim["by_group"], per_group, f"{label} group counts")
        require(claim["equal_group_bounds"], [
            str(mean(Fraction(info["bounds"][index]) for info in per_group.values() if info["n"]))
            for index in (0, 1)
        ], f"{label} equal-group bounds")
        require(claim["leave_one_group_out"], {
            group: timing([row for row in rows if row[1] != group])["bounds"] for group in groups
        }, f"{label} deletion bounds")
        pooled = claim["pooled"]
        print(f"{label}: {pooled['on_time']}/{pooled['n']} meet one second; {pooled['unresolved']} unresolved")
        signed = boundaries[label]
        within_ns = [(reason, gap) for reason, gap in signed if abs(gap) <= Fraction(1, 10**9)]
        breakdown = Counter(
            f"{reason}:{'zero' if gap == 0 else 'positive' if gap > 0 else 'negative'}"
            for reason, gap in within_ns
        )
        print(f"  Shared marked boundary within 1 ns: {len(within_ns)}/{len(rows)}"
              f" ({len(signed)} assessable); {dict(sorted(breakdown.items()))}")
        other = [gap for _, gap in signed if abs(gap) > Fraction(1, 10**9)]
        if other:
            print(f"  Remaining marked margins: {len(other)},"
                  f" {float(min(other)):.6g} to {float(max(other)):.6g} s")
        magnitudes = [-gap for reason, gap in signed if reason == "successor_overlap"]
        if magnitudes:
            near_zero = sum(gap <= Fraction(1, 10**9) for gap in magnitudes)
            print(f"  Post-score diagnostic: {near_zero}/{len(magnitudes)} successor overlaps"
                  f" within 1e-9 s; largest {float(max(magnitudes)):.3g} s")
    print(f"INDEPENDENT_CHECK PASS: {len(entries)} exact case classifications and leads, all group bounds")


if __name__ == "__main__":
    main()
