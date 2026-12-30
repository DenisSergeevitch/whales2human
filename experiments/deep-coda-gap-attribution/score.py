"""Measure how each recorded endpoint contributes to vertical gap closure."""

from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import math
from pathlib import Path
from statistics import mean
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import settings as cfg

cfg.prepare_imports()
import s06


@dataclass(frozen=True)
class Coda:
    row: int
    start: float
    end: float
    intervals: tuple


@dataclass
class Record:
    depth: np.ndarray
    rate: float

    @property
    def last(self):
        return (len(self.depth) - 1) / self.rate

    def sample(self, second):
        return float(self.depth[round(second * self.rate)])


def require_pin(path, expected, git_blob=False):
    if git_blob and not path.exists():
        data = subprocess.check_output(["git", "cat-file", "blob", expected], cwd=cfg.ROOT)
    else:
        data = path.read_bytes()
    if git_blob:
        data = data.replace(b"\r\n", b"\n")
        digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    else:
        digest = hashlib.sha256(data).hexdigest()
    if digest != expected:
        raise ValueError(f"Unexpected version of {path.name}: {digest}")


def read_codas(csv_path):
    codas = {tag: [] for tag in cfg.WEAR}
    flagged_tags = 0
    with csv_path.open(newline="", encoding="utf-8-sig") as stream:
        for rownum, fields in enumerate(csv.DictReader(stream), 2):
            tag = cfg.csv_tag.get(fields["Tag"])
            if tag is None:
                continue
            flagged_tags += rownum in cfg.FLAGS
            try:
                count = float(fields["nClicks"])
                start = float(fields["TsTo"])
                if float(fields["Focal"]) != 1 or not 2 <= count <= 41:
                    continue
                if not count.is_integer() or not math.isfinite(start):
                    continue
                intervals = tuple(float(fields[f"ICI{k}"]) for k in range(1, int(count)))
            except (KeyError, ValueError, TypeError):
                continue
            if not all(math.isfinite(value) and value > 0 for value in intervals):
                continue
            try:
                duration = float(fields["Duration"])
            except (ValueError, TypeError):
                duration = math.nan
            if not math.isfinite(duration) or duration <= 0:
                duration = sum(intervals)
            end = start + duration
            if end > start and math.isfinite(end):
                codas[tag].append(Coda(rownum, start, end, intervals))
    return codas, flagged_tags


def read_records(folder):
    require_pin(cfg.ROOT / "tools/s06.py", cfg.S06_READER, git_blob=True)
    require_pin(cfg.ROOT / "experiments/behaviour-labels/deployments.csv",
                cfg.DEPLOYMENTS, git_blob=True)
    records = {}
    for tag, digest in cfg.DIGESTS.items():
        path = folder / f"{tag}prh10.mat"
        require_pin(path, digest)
        data = s06.loadmat(str(path), variable_names=["p", "fs"],
                          repair=("faults", "end", "compass"), blame="acc")
        rate = float(data["fs"].item())
        depth = data["p"].ravel()
        if not math.isfinite(rate) or rate <= 0 or len(depth) == 0:
            raise ValueError(f"Invalid S06 record for {tag}")
        records[tag] = Record(depth, rate)
    return records


def same_intervals(a, b):
    return len(a.intervals) == len(b.intervals) and all(
        abs(Decimal(str(x)) - Decimal(str(y))) <= Decimal("0.002")
        for x, y in zip(a.intervals, b.intervals)
    )


def covered(tag, record, decision):
    first = decision - 90.0
    last = decision + 60.0
    on, off = cfg.WEAR[tag]
    if not (0 <= first <= last <= record.last and on <= first and last < off):
        return False
    indices = slice(round(first * record.rate), round(last * record.rate) + 1)
    return bool(np.isfinite(record.depth[indices]).all())


def conflicting_ids(a_codas, b_codas, offset):
    offset = Decimal(str(offset))
    conflicts = set()
    for a in a_codas:
        start_a = Decimal(str(a.start))
        for b in b_codas:
            if same_intervals(a, b):
                start_b_on_a = Decimal(str(b.start)) + offset
                if abs(start_a - start_b_on_a) <= 2:
                    conflicts.update((a.row, b.row))
    return conflicts


def screens(codas, records, shift, masked=True, offset_adjustments=None):
    eligible = {}
    counts = {}
    offset_adjustments = offset_adjustments or {}
    for date, tag_a, tag_b, nominal, edge in cfg.PAIRS:
        counts[date] = Counter()
        offset = nominal + edge * shift + offset_adjustments.get(date, 0)
        conflicts = conflicting_ids(codas[tag_a], codas[tag_b], offset)
        for caller, other, delta in ((tag_a, tag_b, -offset), (tag_b, tag_a, offset)):
            c_record, r_record = records[caller], records[other]
            for cue in codas[caller]:
                gates = counts[date]
                gates["listed"] += 1
                if masked and cue.row in cfg.FLAGS:
                    continue
                gates["unmasked"] += 1
                if cue.row in conflicts:
                    continue
                gates["no_conflict"] += 1
                start = cue.start + delta
                t_c, t_r = cue.end, cue.end + delta
                if not 0 <= start <= t_r <= r_record.last:
                    continue
                gates["mapped"] += 1
                if not covered(caller, c_record, t_c) or not covered(other, r_record, t_r):
                    continue
                gates["window"] += 1
                c_depth, r_depth = c_record.sample(t_c), r_record.sample(t_r)
                if min(c_depth, r_depth) < 5.0:
                    continue
                gates["deep"] += 1
                if abs(c_depth - r_depth) < 10.0:
                    continue
                gates["gap"] += 1
                eligible[(date, cue.row)] = (c_record, t_c, r_record, t_r)
    return counts, eligible


def components(c_before, c_now, c_after, r_before, r_now, r_after, floor):
    c_prior = 2 * c_now - c_before
    r_prior = 2 * r_now - r_before
    if floor:
        c_prior, r_prior = max(0.0, c_prior), max(0.0, r_prior)
    gap = abs(c_now - r_now)
    both = gap - abs(c_prior - r_prior)
    caller = gap - abs(c_after - r_prior)
    other = gap - abs(c_prior - r_after)
    observed = gap - abs(c_after - r_after)
    caller_share = ((caller - both) + (observed - other)) / 2
    other_share = ((other - both) + (observed - caller)) / 2
    if not math.isclose(caller_share + other_share, observed - both, abs_tol=1e-9):
        raise ValueError("Endpoint attribution does not add to residual closure")
    before = abs(c_before - r_before) - gap
    crossed = (c_now - r_now) * (c_after - r_after) < 0
    return (both, caller, other, observed, caller_share, other_share, before, crossed)


def scores(windows, floor):
    by_cue = {}
    for key, (caller, c_end, other, r_end) in windows.items():
        by_cue[key] = components(
            *(caller.sample(c_end + h) for h in (-60, 0, 60)),
            *(other.sample(r_end + h) for h in (-60, 0, 60)),
            floor,
        )
    return by_cue


def class_of(values):
    both, caller, other, observed = (value >= 10.0 for value in values[:4])
    if not observed:
        return "below"
    if both and caller:
        return "both_and_caller"
    if both:
        return "continuation_only"
    if caller:
        return "caller_only"
    if other:
        return "other_suffices"
    return "joint_required"


def describe(rows):
    classes = Counter(class_of(values) for values in rows)
    closers = [values for values in rows if values[3] >= 10.0]
    print(f"eligible={len(rows)} observed_closers={len(closers)}", end="")
    for key in ("both_and_caller", "continuation_only", "caller_only",
                "other_suffices", "joint_required"):
        print(f" {key}={classes[key]}", end="")
    print(f" earlier_closers={sum(values[6] >= 10.0 for values in closers)}"
          f" crossed={sum(values[7] for values in rows)}"
          f" crossed_closers={sum(values[7] for values in closers)}")
    return rows, closers


def average(rows):
    return tuple(mean(column) for column in zip(*rows))[:len(cfg.METRICS)]


def format_values(values):
    return " ".join(f"{name}={value:.3f}" for name, value in zip(cfg.METRICS, values))


def report_means(by_date):
    for sample, name in enumerate(("all", "closers")):
        date_means = {}
        for date, subsets in by_date.items():
            if subsets[sample]:
                date_means[date] = average(subsets[sample])
                print(f"  {name} {date} {format_values(date_means[date])}")
        pooled = [row for subsets in by_date.values() for row in subsets[sample]]
        if pooled:
            print(f"  {name} cue_pooled {format_values(average(pooled))}")
        for omitted in (None, *by_date):
            retained = [m for date, m in date_means.items() if date != omitted]
            if retained:
                print(f"  {name} equal_date omit={omitted or 'none'}"
                      f" {format_values(average(retained))}")


def run(csv_path, folder):
    require_pin(csv_path, cfg.S19A)
    codas, flagged_tags = read_codas(csv_path)
    records = read_records(folder)
    strict_counts = {}
    results = {}
    for shift in (-1, 0, 1):
        strict_counts[shift], windows = screens(codas, records, shift)
        results[shift] = scores(windows, floor=True)
        if shift == 0:
            results["unclipped"] = scores(windows, floor=False)
    unmasked, _ = screens(codas, records, 0, masked=False)
    duplicate_shapes = sum(
        same_intervals(left, right)
        for _, tag_a, tag_b, _, _ in cfg.PAIRS
        for left in codas[tag_a]
        for right in codas[tag_b]
    )
    if not results[0]:
        raise ValueError("No eligible nominal-clock coda windows")
    return strict_counts, unmasked, duplicate_shapes, flagged_tags, results


def report(counts, unmasked, duplicates, flagged, results):
    print(f"flagged_rows_on_six_tags={flagged} cross_tag_interval_matches={duplicates}")
    for label, panel in (("nominal", counts[0]), ("unmasked_screen_only", unmasked),
                         ("early", counts[-1]), ("late", counts[1])):
        for date, gates in panel.items():
            print(f"screen {label} {date} " + " ".join(f"{g}={gates[g]}" for g in cfg.GATES))
    dates = [date for date, *_ in cfg.PAIRS]
    for variant, values in results.items():
        print(f"variant={variant}")
        groups = {}
        for date in dates:
            print(f"  {date} ", end="")
            groups[date] = describe([v for (group, _), v in values.items() if group == date])
        print("  pooled ", end="")
        describe(list(values.values()))
        if variant == 0:
            report_means(groups)

    nominal = results[0]
    for name, panels in (("camera", [results[k] for k in (-1, 0, 1)]),
                         ("unclipped", [nominal, results["unclipped"]])):
        common = set.intersection(*(set(panel) for panel in panels))
        for date in ("all", *dates):
            local = [key for key in common if date == "all" or key[0] == date]
            nominal_n = sum(date == "all" or key[0] == date for key in nominal)
            union_n = sum(date == "all" or key[0] == date
                          for key in set.union(*(set(panel) for panel in panels)))
            stable = [key for key in local if len({class_of(panel[key]) for panel in panels}) == 1]
            changed = len(local) - len(stable)
            classes = Counter(class_of(nominal[key]) for key in stable)
            print(f"agreement {name} {date} nominal={nominal_n} union={union_n}"
                  f" common={len(local)} class_changed={changed}"
                  f" stable_closers={len(stable) - classes['below']}"
                  f" stable_explained={classes['both_and_caller'] + classes['continuation_only'] + classes['caller_only']}"
                  f" stable_other_suffices={classes['other_suffices']}"
                  f" stable_joint_required={classes['joint_required']}")
            if date == "all":
                for i, panel in enumerate(panels, 1):
                    print(f"  common panel={i} ", end="")
                    describe([panel[key] for key in local])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: score.py RETAG_CSV S06_DIR")
    report(*run(Path(sys.argv[1]), Path(sys.argv[2])))
