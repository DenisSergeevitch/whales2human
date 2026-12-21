"""W04 overlap and 600 ms rejoining sensitivity audit.

The opening and peer rules are frozen in w04-overlap-plan.md.  This module
uses only the Python standard library; source CSVs stay outside the checkout.
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import accumulate, product
from pathlib import Path

HASHES = {
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
EPS = 1e-9


@dataclass(frozen=True)
class Coda:
    row: int
    date: str
    tag: str
    rec: str
    role: str
    nclicks: int
    gaps: tuple[float, ...]
    times: tuple[float, ...]

    @property
    def sharp(self):
        return opening(self.gaps) is True

    @property
    def reached7(self):
        return self.nclicks >= 7


@dataclass(frozen=True)
class Case:
    sharp: Coda
    peers: tuple[Coda, ...]
    expected: Fraction


def opening(gaps):
    """Return sharp/mild, or None when the frozen W04 gates fail."""
    if len(gaps) < 3:
        return None
    if min(gaps[:2]) < .220 or not .015 <= gaps[2] < .160:
        return None
    return 3 * gaps[2] < (gaps[0] + gaps[1]) / 2


def duplicate_view(coda, retained):
    """Whether coda duplicates a retained row by the frozen 2 ms rule."""
    for old in retained:
        if coda.date != old.date or coda.nclicks != old.nclicks:
            continue
        if len(coda.gaps) != len(old.gaps):
            continue
        if max((abs(a - b) for a, b in zip(coda.gaps, old.gaps)), default=0) < .002:
            return True
    return False


def overlap_rows(rows):
    """Rows whose first-to-last click intervals strictly overlap in one REC."""
    groups = defaultdict(list)
    for row in rows:
        groups[row.rec].append(row)
    flagged = set()
    for group in groups.values():
        for i, left in enumerate(group):
            for right in group[i + 1:]:
                if left.row == right.row:
                    continue
                if max(left.times[0], right.times[0]) < min(left.times[-1], right.times[-1]) - EPS:
                    flagged.update((left.row, right.row))
    return flagged


def joined_counts(rows, same_role=False):
    """Unique click counts after chaining rows less than 600 ms apart.

    Only later rows can extend a target chain.  Overlapping rows join too;
    a set of rounded click times prevents double-counting their shared marks.
    """
    groups = defaultdict(list)
    for row in rows:
        key = (row.rec, row.role) if same_role else row.rec
        groups[key].append(row)
    result = {}
    for group in groups.values():
        ordered = sorted(group, key=lambda row: (row.times[0], row.row))
        for target in ordered:
            times = {round(t, 9) for t in target.times}
            end = target.times[-1]
            for candidate in ordered:
                if candidate.row == target.row:
                    continue
                if (candidate.times[0], candidate.row) <= (target.times[0], target.row):
                    continue
                if candidate.times[0] - end >= .600 - EPS:
                    break
                times.update(round(t, 9) for t in candidate.times)
                end = max(end, candidate.times[-1])
            result[target.row] = len(times)
    return result


def match(groups, outcome=None):
    """Match sharp rows to the frozen same-date mild-peer comparison."""
    outcome = outcome or (lambda coda: coda.reached7)
    cases, mild = [], []
    for date in sorted(groups):
        for coda in groups[date]:
            if not coda.sharp:
                mild.append(coda)
                continue
            peers = sorted(
                (peer for peer in groups[date] if not peer.sharp and
                 all(coda.gaps[i] / 1.15 <= peer.gaps[i] <= coda.gaps[i] * 1.15
                     for i in (0, 1))),
                key=lambda peer: (sum(math.log(coda.gaps[i] / peer.gaps[i]) ** 2
                                      for i in (0, 1)), peer.row),
            )[:3]
            expected = (Fraction(sum(bool(outcome(peer)) for peer in peers), len(peers))
                        if peers else Fraction(0))
            cases.append(Case(coda, tuple(peers), expected))
    return cases, mild


def load(path, source):
    """Load retained unique rows, all valid rows, and eligible W04 openings."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[source]:
        raise ValueError(f"{path} differs from the pinned {source} release")
    counts = Counter()
    valid, eligible, all_valid = [], [], []
    seen = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag not in DATES:
                continue
            try:
                nclicks = int(row["nClicks"])
            except (TypeError, ValueError):
                counts["bad_nClicks"] += 1
                continue
            if nclicks < 4:
                continue
            counts["rows_ge4"] += 1
            try:
                gaps = tuple(float(row[f"ICI{i}"]) for i in range(1, nclicks))
                start = float(row["TsTo"])
            except (KeyError, TypeError, ValueError):
                counts["missing_ici_or_start"] += 1
                continue
            if any(gap <= 0 for gap in gaps):
                counts["nonpositive_internal_gap"] += 1
                continue
            date = DATES[tag]
            coda = Coda(row=row_number, date=date, tag=tag, rec=row["REC"],
                        role=row.get("Whale", ""), nclicks=nclicks, gaps=gaps,
                        times=tuple(start + t for t in accumulate(gaps, initial=0)))
            all_valid.append(coda)
            previous = seen[date, nclicks]
            if any(old.tag != tag and duplicate_view(coda, [old]) for old in previous):
                counts["duplicate_views"] += 1
                continue
            previous.append(coda)
            valid.append(coda)
            kind = opening(gaps)
            if kind is None:
                counts["outside_w04_gates"] += 1
                continue
            counts["sharp" if kind else "mild"] += 1
            eligible.append(coda)
    groups = defaultdict(list)
    for coda in eligible:
        groups[coda.date].append(coda)
    return groups, valid, counts, all_valid


def summarize(cases, mild, outcome=None):
    outcome = outcome or (lambda coda: coda.reached7)
    matched = [case for case in cases if case.peers]
    observed = sum(bool(outcome(case.sharp)) for case in matched)
    expected = sum((case.expected for case in matched), Fraction(0))
    difference = Fraction(observed) - expected
    by_date = defaultdict(lambda: [0, 0, Fraction(0)])
    for case in matched:
        values = by_date[case.sharp.date]
        values[0] += 1
        values[1] += bool(outcome(case.sharp))
        values[2] += case.expected
    differences = {date: values[1] - values[2] for date, values in by_date.items()}
    names = sorted(differences)
    values = [differences[name] for name in names]
    tail = sum(sum(sign * value for sign, value in zip(signs, values)) >= difference
               for signs in product((-1, 1), repeat=len(values))) if values else 0
    p = Fraction(tail, 2 ** len(values)) if values else Fraction(1)
    return {
        "cases": cases, "mild": mild, "matched": matched, "observed": observed,
        "expected": expected, "difference": difference, "dates": by_date,
        "differences": differences, "sign_flip_p": p,
        "leave_one_out": {name: difference - differences[name] for name in names},
        "raw_sharp": (sum(bool(outcome(case.sharp)) for case in cases), len(cases)),
        "raw_mild": (sum(bool(outcome(coda)) for coda in mild), len(mild)),
        "changed_sharp": sum(bool(outcome(case.sharp)) != case.sharp.reached7 for case in cases),
        "changed_mild": sum(bool(outcome(coda)) != coda.reached7 for coda in mild),
        "outcome": outcome,
    }


def verdict(result):
    matched = result["matched"]
    observed, expected = result["observed"], result["expected"]
    difference = result["difference"]
    if difference <= 1 or observed <= Fraction(5, 4) * expected:
        return "annotation-sensitive"
    if (len(matched) >= 10 and len(result["dates"]) >= 4 and
            observed >= 2 * expected and difference >= 3):
        largest = max(result["differences"].values())
        if difference - largest > 0:
            return "annotation-robust"
    return "inconclusive"


def fraction(value):
    return f"{float(value):.4f}"


def print_result(label, result, details=False):
    matched = result["matched"]
    print(f"  {label}: matched {result['observed']}/{len(matched)} vs "
          f"{fraction(result['expected'])} expected; O-E={fraction(result['difference'])}; "
          f"abstained={len(result['cases']) - len(matched)}; "
          f"raw sharp={result['raw_sharp'][0]}/{result['raw_sharp'][1]}, "
          f"mild={result['raw_mild'][0]}/{result['raw_mild'][1]}")
    if label.startswith("rejoined"):
        print(f"    changed outcomes: sharp={result['changed_sharp']}/{len(result['cases'])}, "
              f"mild={result['changed_mild']}/{len(result['mild'])}")
    if label.startswith("disjoint"):
        print(f"    verdict={verdict(result)}; whole-date sign-flip p={fraction(result['sign_flip_p'])}")
    for date in sorted(result["dates"]):
        n, hits, reference = result["dates"][date]
        print(f"    {date}: {hits}/{n} vs {fraction(reference)}; "
              f"O-E={fraction(result['differences'][date])}; "
              f"leave-out={fraction(result['leave_one_out'][date])}")
    if details:
        outcome = result["outcome"]
        for case in result["cases"]:
            print(f"      row={case.sharp.row} date={case.sharp.date} tag={case.sharp.tag} "
                  f"rec={case.sharp.rec} n={case.sharp.nclicks} peers="
                  f"{[(p.row, bool(outcome(p))) for p in case.peers]} expected={case.expected}")


def run_source(label, path, details=False):
    groups, valid, counts, all_valid = load(path, label)
    print(f"{label}: {dict(counts)}; valid unique rows={len(valid)}; "
          f"all valid rows={len(all_valid)}; eligible={sum(map(len, groups.values()))}")
    annotated = summarize(*match(groups))
    print_result("as annotated", annotated, details)

    for label, partners in (("disjoint", all_valid),
                            ("disjoint retained-partner sensitivity", valid)):
        flagged = overlap_rows(partners)
        eligible_flagged = sum(coda.row in flagged for rows in groups.values() for coda in rows)
        disjoint_groups = {date: [coda for coda in rows if coda.row not in flagged]
                           for date, rows in groups.items()}
        result = summarize(*match(disjoint_groups))
        print(f"  {label} overlap flags: partners={len(partners)}, "
              f"flagged={len(flagged)}, eligible={eligible_flagged}")
        print_result(label, result, details)

    same = joined_counts(valid, same_role=True)
    any_voice = joined_counts(valid, same_role=False)
    same_result = summarize(*match(groups, lambda coda: same[coda.row] >= 7),
                            lambda coda: same[coda.row] >= 7)
    any_result = summarize(*match(groups, lambda coda: any_voice[coda.row] >= 7),
                           lambda coda: any_voice[coda.row] >= 7)
    print_result("rejoined same-Whale", same_result, details)
    print_result("rejoined any-voice", any_result, details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path)
    parser.add_argument("--s19a", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if not args.s01 and not args.s19a:
        parser.error("provide --s01 and/or --s19a")
    if args.s01:
        run_source("s01", args.s01, args.details)
    if args.s19a:
        run_source("s19a", args.s19a, args.details)


if __name__ == "__main__":
    main()
