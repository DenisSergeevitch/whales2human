# <module_header>
#   <purpose>Selects and accounts frozen T02 next-role cue opportunities without inspecting outcomes during issuance</purpose>
#   <classifiers>
#     <domain>whale-communication</domain>
#     <layer>experiment</layer>
#     <tech>python-stdlib</tech>
#   </classifiers>
#   <invariants>
#     <inv id="INV-ROLE-01" req="REQ-ROLE-001" exp="EXP-ROLE-001" checks="SHA-verified S01 input yields deterministic plain-dict issued opportunities with complete funnel, censor and source-row accounting" proof="log:selection" />
#   </invariants>
#   <modulemap>
#     <symbol name="select">Returns the frozen issued-opportunity list in the shared plain-dict format</symbol>
#     <symbol name="print_accounting">Prints the complete selection funnel, outcome accounting and row locators</symbol>
#     <symbol name="main">Runs selection on one positional CSV path and delegates scoring to the adjacent consumer</symbol>
#   </modulemap>
#   <grep_summary>next role, split five, cue selection, sperm whale, SHA-256, source rows, censoring, cross-tag conflict</grep_summary>
#   <structure>▶ SHA+parse → ○ REC∋candidate: 〈seven frozen gates ? exclude/issue〉 → ◇ horizon quality → ⊕ plain dicts + accounting → ⚡ score consumer → ⎋ exit</structure>
#   <changes>implemented frozen selection, accounting, input hash verification and isolated CLI handoff</changes>
# </module_header>
"""Frozen T02 next-role selection. Times are exact integer nanoseconds internally."""
import csv
import hashlib
import runpy
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext
from itertools import combinations
from pathlib import Path

SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
NS = 1_000_000_000
MS = 1_000_000
HORIZON = 4 * NS
RECENT = 30 * NS
DATE_DEPLOYMENTS = {
    "2014-04-16": ("sw106a", "sw106b"),
    "2014-04-24": ("sw114a", "sw114b"),
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-02": ("sw061b",),
    "2015-03-19": ("sw078a", "sw078b", "sw078c"),
    "2015-03-26": ("sw085a",),
    "2015-03-31": ("sw090a", "sw090b"),
}
SELECTED = {date: min(deployments) for date, deployments in DATE_DEPLOYMENTS.items()}
DEPLOYMENT_DATE = {dep: date for date, deps in DATE_DEPLOYMENTS.items() for dep in deps}
GATES = (
    "five_click_prefix",
    "recent_wearer",
    "disputed_wearer_history",
    "overlap_through_fifth_click",
    "ambiguous_cue_mark",
    "possible_echo_or_copy",
    "nonoverlapping_forecast_windows",
)


@dataclass(frozen=True)
class Row:
    num: int
    rec: str
    dep: str
    date: str
    whale: int
    n: int
    start: int
    gaps: tuple
    clicks: tuple


def positive_int(text):
    value = int(text)
    if value <= 0:
        raise ValueError("not positive")
    return value


def nanoseconds(text):
    try:
        with localcontext() as context:
            context.prec = 50
            value = Decimal(text)
            scaled = value * NS
    except (InvalidOperation, ValueError) as error:
        raise ValueError("not decimal") from error
    if not value.is_finite():
        raise ValueError("not finite")
    if scaled != scaled.to_integral_value():
        raise ValueError("precision finer than 1 ns")
    return int(scaled)


def parse_row(raw, num):
    rec = raw.get("REC") or ""
    dep = rec[:6]
    date = DEPLOYMENT_DATE.get(dep)
    if date is None:
        return None, None
    try:
        n = positive_int(raw["nClicks"])
        whale = positive_int(raw["Whale"])
        start = nanoseconds(raw["TsTo"])
        gaps = []
        for index in range(1, n):
            gap = nanoseconds(raw[f"ICI{index}"])
            if gap <= 0:
                raise ValueError(f"ICI{index} not positive")
            gaps.append(gap)
    except (KeyError, TypeError, ValueError) as error:
        return None, (rec, num, str(error))
    clicks = [start]
    for gap in gaps:
        clicks.append(clicks[-1] + gap)
    return Row(num, rec, dep, date, whale, n, start, tuple(gaps), tuple(clicks)), None


def read_rows(path):
    path = Path(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != SHA256:
        raise ValueError(f"{path.name} differs from S01 revision 7228c8e")
    rows, malformed, total = [], defaultdict(list), 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for num, raw in enumerate(csv.DictReader(stream), 1):
            total += 1
            row, error = parse_row(raw, num)
            if error:
                malformed[error[0]].append((num, error[2]))
            elif row:
                rows.append(row)
    return rows, malformed, digest, total


def cross_tag_conflicts(rows):
    by_date = defaultdict(list)
    for row in rows:
        if row.whale == 1 and row.n >= 5:
            by_date[row.date].append(row)
    conflicted, pairs = set(), []
    for date, group in sorted(by_date.items()):
        for first, second in combinations(group, 2):
            if (first.dep != second.dep and first.n == second.n
                    and all(abs(a - b) < 2 * MS for a, b in zip(first.gaps, second.gaps))):
                conflicted.update((first.num, second.num))
                pairs.append((date, first.rec, first.num, second.rec, second.num))
    return conflicted, pairs


def clicks_between(times, low, high, skip):
    left = bisect_left(times, (low, -1))
    right = bisect_right(times, (high, 1_000_000_000))
    return any(num != skip for _, num in times[left:right])


def echo_copy(later, rows):
    if later.n < 5:
        return False
    return any(
        earlier.num != later.num
        and 0 < later.start - earlier.start <= 1_000 * MS
        and earlier.n >= 5
        and earlier.clicks[4] < later.start
        and all(abs(a - b) <= 2 * MS for a, b in zip(later.gaps[:4], earlier.gaps[:4]))
        for earlier in rows
    )


def wearer_history(rows, cue):
    prior = sorted((row for row in rows if row.whale == 1 and row.start < cue.start),
                   key=lambda row: (row.start, row.num))
    if len(prior) < 2:
        return None
    b1, b0 = prior[-2:]
    tied = (b0.start == b1.start or any(row.num not in (b0.num, b1.num)
                                        and row.start in (b0.start, b1.start) for row in rows))
    if tied or not 0 < cue.start - b0.start <= RECENT:
        return None
    return b1, b0


def split_flag(gaps):
    return int(
        all(200 * MS <= gap <= 320 * MS for gap in gaps[:2])
        and all(100 * MS <= gap <= 200 * MS for gap in gaps[2:4])
        and 10 * (gaps[0] + gaps[1]) >= 14 * (gaps[2] + gaps[3])
    )


def measure_outcome(a5, rows, times, conflicted):
    later = [row for row in rows if a5 < row.start <= a5 + HORIZON]
    if not later:
        return None, None, "no_start"
    first = min(row.start for row in later)
    tied = [row for row in later if row.start == first]
    target_num = min(row.num for row in tied)
    if len(tied) > 1:
        return target_num, None, "tied_start"
    target = tied[0]
    if clicks_between(times, target.start - 2 * MS, target.start + 2 * MS, target.num):
        return target_num, None, "ambiguous_target"
    if target.whale == 1 and target.num in conflicted:
        return target_num, None, "conflicting_target"
    if echo_copy(target, rows):
        return target_num, None, "echo_target"
    return target_num, int(target.whale == 1), "scored"


def features(cue, a5, b1, b0, rows):
    low = cue.start - RECENT
    gaps = cue.gaps[:4]
    return [
        (a5 - b0.start) / NS,
        (b0.start - b1.start) / NS,
        sum(row.whale == 1 and low <= row.start < cue.start for row in rows),
        sum(row.whale != 1 and low <= row.start < cue.start for row in rows),
        (a5 - cue.start) / MS,
        gaps[0] / MS,
        split_flag(gaps),
    ]


def select_detail(path):
    rows, malformed, digest, total = read_rows(path)
    conflicted, conflict_pairs = cross_tag_conflicts(rows)
    selected = [row for row in rows if row.dep == SELECTED[row.date]]
    by_rec = {}
    for row in selected:
        by_rec.setdefault(row.rec, []).append(row)
    rec_inventory = [
        {"date": group[0].date, "rec": rec, "rows": len(group), "scanned": rec not in malformed}
        for rec, group in by_rec.items()
    ]
    for rec in list(by_rec):
        if rec in malformed:
            del by_rec[rec]
    issued, exclusions = [], []
    gate_failures, primary = Counter(), Counter()
    candidate_count = 0
    for rec, rec_rows in by_rec.items():
        times = sorted((click, row.num) for row in rec_rows for click in row.clicks)
        candidates = [row for row in rec_rows if row.whale != 1]
        candidates.sort(key=lambda row: (row.clicks[4] if row.n >= 5 else row.start, row.num))
        candidate_count += len(candidates)
        last_issued_a5 = None
        for cue in candidates:
            failed = []
            a5 = cue.clicks[4] if cue.n >= 5 else None
            if cue.n < 5 or any(gap <= 0 for gap in cue.gaps[:4]):
                failed.append(0)
            history = wearer_history(rec_rows, cue)
            if history is None:
                failed.append(1)
            else:
                b1, b0 = history
                low = cue.start - RECENT
                disputed = (b0.num in conflicted or b1.num in conflicted or any(
                    row.whale == 1 and low <= row.start < cue.start and row.num in conflicted
                    for row in rec_rows))
                if disputed:
                    failed.append(2)
            if a5 is not None:
                if clicks_between(times, cue.start, a5, cue.num):
                    failed.append(3)
                if any(clicks_between(times, click - 2 * MS, min(click + 2 * MS, a5), cue.num)
                       for click in cue.clicks[:5]):
                    failed.append(4)
                if echo_copy(cue, rec_rows):
                    failed.append(5)
            if not failed and last_issued_a5 is not None and a5 <= last_issued_a5 + HORIZON:
                failed.append(6)
            if failed:
                primary[GATES[failed[0]]] += 1
                gate_failures.update(GATES[index] for index in failed)
                exclusions.append({"date": cue.date, "rec": rec, "cue": cue.num,
                                   "primary": GATES[failed[0]],
                                   "failed": [GATES[index] for index in failed]})
                continue
            last_issued_a5 = a5
            b1, b0 = history
            target, y, reason = measure_outcome(a5, rec_rows, times, conflicted)
            issued.append({
                "date": cue.date,
                "rec": rec,
                "cue": cue.num,
                "target": target,
                "y": y,
                "reason": reason,
                "x": features(cue, a5, b1, b0, rec_rows),
            })
    accounting = {
        "sha256": digest,
        "total_rows": total,
        "audit_rows": len(rows),
        "selected_rows": len(selected),
        "selected_recs": len(by_rec),
        "rec_inventory": rec_inventory,
        "malformed": malformed,
        "conflicted_rows": len(conflicted),
        "conflict_pairs": conflict_pairs,
        "candidates": candidate_count,
        "gate_failures": gate_failures,
        "primary": primary,
        "exclusions": exclusions,
        "issued": issued,
    }
    return issued, accounting


def select(path):
    """Return issued opportunities in the shared plain-dict format."""
    return select_detail(path)[0]


def print_accounting(accounting):
    print(f"S01 SHA-256 verified: {accounting['sha256']}")
    print("Development dates and deployments: " + "; ".join(
        f"{date}={SELECTED[date]} (audit {','.join(DATE_DEPLOYMENTS[date])})"
        for date in sorted(DATE_DEPLOYMENTS)))
    print(f"Rows: {accounting['total_rows']} data rows; {accounting['audit_rows']} in development-date deployments; "
          f"{accounting['selected_rows']} in selected deployments across {len(SELECTED)} dates")
    malformed_selected = sum(not entry["scanned"] for entry in accounting["rec_inventory"])
    print(f"Exact RECs scanned: {accounting['selected_recs']}; malformed selected RECs excluded: {malformed_selected}; "
          f"malformed development RECs reported: {len(accounting['malformed'])}")
    for rec, problems in sorted(accounting["malformed"].items()):
        print(f"  malformed {rec}: rows {','.join(str(num) for num, _ in problems)}")
    print(f"Cross-tag audit: {accounting['conflicted_rows']} role-1 rows in {len(accounting['conflict_pairs'])} conflicting pairs")
    pairs_by_date = defaultdict(list)
    for date, first_rec, first_num, second_rec, second_num in accounting["conflict_pairs"]:
        pairs_by_date[date].append(f"{first_rec}:{first_num}↔{second_rec}:{second_num}")
    for date in sorted(pairs_by_date):
        print(f"  conflict locators {date}: {'; '.join(pairs_by_date[date])}")
    print("Selection funnel:")
    print(f"  candidate nonwearer rows: {accounting['candidates']}")
    print("  failures by gate, counting every failed gate:")
    for gate in GATES:
        print(f"    {gate}: {accounting['gate_failures'][gate]}")
    print("  primary exclusions, first failed gate in frozen order:")
    for gate in GATES:
        print(f"    {gate}: {accounting['primary'][gate]}")
    print(f"  issued opportunities: {len(accounting['issued'])}")
    reasons = Counter(item["reason"] for item in accounting["issued"])
    scored = [item for item in accounting["issued"] if item["reason"] == "scored"]
    outcomes = Counter(item["y"] for item in scored)
    print("Outcome quality:")
    for reason in ("scored", "no_start", "tied_start", "ambiguous_target", "conflicting_target", "echo_target"):
        print(f"  {reason}: {reasons[reason]}")
    print(f"  scored roles: wearer y=1 {outcomes[1]}, nonwearer y=0 {outcomes[0]}")
    events = defaultdict(lambda: {"issued": [], "excluded": []})
    for item in accounting["issued"]:
        events[(item["date"], item["rec"])]["issued"].append(item)
    for item in accounting["exclusions"]:
        events[(item["date"], item["rec"])]["excluded"].append(item)
    print("Date support:")
    for date in sorted(DATE_DEPLOYMENTS):
        inventory = [entry for entry in accounting["rec_inventory"] if entry["date"] == date]
        date_issued = [item for item in accounting["issued"] if item["date"] == date]
        date_excluded = [item for item in accounting["exclusions"] if item["date"] == date]
        date_scored = sum(item["reason"] == "scored" for item in date_issued)
        print(f"  {date}: selected rows {sum(entry['rows'] for entry in inventory)}; "
              f"RECs {sum(entry['scanned'] for entry in inventory)}/{len(inventory)} scanned; "
              f"candidates {len(date_issued) + len(date_excluded)}; issued {len(date_issued)}; "
              f"scored {date_scored}; censored {len(date_issued) - date_scored}; excluded {len(date_excluded)}")
    print("Exact-REC accounting with source-row locators:")
    for entry in sorted(accounting["rec_inventory"], key=lambda item: (item["date"], item["rec"])):
        date, rec = entry["date"], entry["rec"]
        event = events[(date, rec)]
        state = "scanned" if entry["scanned"] else "malformed-excluded"
        issued_part = "; ".join(
            f"{item['cue']}→{item['target'] if item['target'] is not None else '-'}:{item['reason']}:"
            f"{'-' if item['y'] is None else item['y']}" for item in event["issued"]) or "-"
        rec_scored = sum(item["reason"] == "scored" for item in event["issued"])
        print(f"  {date} {rec} ({state}, {entry['rows']} rows): "
              f"candidates {len(event['issued']) + len(event['excluded'])}; "
              f"issued {len(event['issued'])}; scored {rec_scored}; "
              f"censored {len(event['issued']) - rec_scored}; excluded {len(event['excluded'])}")
        print(f"    issued cue→target:reason:y rows: {issued_part}")
        by_reason = defaultdict(list)
        for item in event["excluded"]:
            by_reason[item["primary"]].append(item["cue"])
        for gate in GATES:
            if by_reason[gate]:
                print(f"    excluded {gate} rows: {','.join(map(str, by_reason[gate]))}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: python3 -I {Path(__file__).as_posix()} CSV")
    issued, accounting = select_detail(sys.argv[1])
    print_accounting(accounting)
    score = runpy.run_path(str(Path(__file__).with_name("next_role_score.py")))
    score["report"](issued, sorted(DATE_DEPLOYMENTS))


if __name__ == "__main__":
    main()
