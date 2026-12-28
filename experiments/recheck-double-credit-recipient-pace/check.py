"""Reconstruct the private case ledger with direct comparisons and scalar loss checks."""
import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal as D
from functools import cache
from itertools import product
import json
from math import isclose
from pathlib import Path
import runpy
import sqlite3
from statistics import mean, median

# Share the frozen inputs, role/date parsing and immutable row type. Do not
# load the scorer's matcher, eligibility, summary or forecast machinery.
source = runpy.run_path(str(Path(__file__).with_name("score.py")))
read_inputs, MAIN, CALIBRATION, RELEASE = (
    source[key] for key in ("read_inputs", "MAIN", "CALIBRATION", "RELEASE")
)
DELTA = D(".002")
SHIFTS = (-5, -2, 2, 5)


def same_prefix(a, b, gap_limit=DELTA, equal=False):
    if len(a.marks) < 5 or len(b.marks) < 5:
        return False
    differences = [abs((a.marks[i] - a.marks[i - 1]) - (b.marks[i] - b.marks[i - 1]))
                   for i in range(1, 5)]
    return all(d <= gap_limit if equal else d < gap_limit for d in differences)


def pace(row):
    return 1000 * (row.marks[4] - row.start)


def group(row):
    return row.rec, row.bout


def locator(row):
    return row.line if row else None


def compare_locator(found, expected, location):
    if isinstance(expected, dict) and isinstance(found, dict):
        if set(found) != set(expected):
            raise AssertionError(f"Fields differ at {location}: {set(found) ^ set(expected)}")
        for key in expected:
            compare_locator(found[key], expected[key], f"{location}.{key}")
    elif isinstance(expected, list) and isinstance(found, list):
        if len(found) != len(expected):
            raise AssertionError(f"Length differs at {location}")
        for index, (one, two) in enumerate(zip(found, expected, strict=True)):
            compare_locator(one, two, f"{location}[{index}]")
    elif isinstance(expected, float) and isinstance(found, (int, float)):
        if not isclose(found, expected, rel_tol=0, abs_tol=1e-9):
            raise AssertionError(f"Value mismatch at {location}")
    elif found != expected:
        raise AssertionError(f"Value mismatch at {location}")


class Recount:
    def __init__(self, tables):
        self.rows = {(r.release, r.line): r for table in tables for r in table}
        self.tag_rows = {
            (i, tag): [r for r in tab if r.rec[:6] == tag]
            for i, tab in enumerate(tables)
            for tag in {r.rec[:6] for r in tab}
        }
        self.rec_rows = defaultdict(list)
        for row in self.rows.values():
            self.rec_rows[(row.release, row.rec)].append(row)
        self.alternate = self.join_in_sql()
        groups = list(MAIN.values()) + list(CALIBRATION.values())
        keys = {(seq[0], tag) for seq in groups for tag in seq[1:]}
        self.neighbors = defaultdict(list)
        self.by_pair = {}
        self.shifts = {}
        for a, b in keys:
            pairs, shifts = self.role_blind_pairs(a, b)
            self.by_pair[(a, b)] = pairs
            self.shifts[(a, b)] = shifts
            for r, s in pairs:
                self.neighbors[r].append(s)
                self.neighbors[s].append(r)

    def join_in_sql(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE marks(release INTEGER,line INTEGER,tag TEXT,ts TEXT,day TEXT)")
        db.executemany(
            "INSERT INTO marks VALUES (?,?,?,?,?)",
            [(r.release, r.line, r.rec[:6], r.start_text, r.day) for r in self.rows.values()],
        )
        query = """
          WITH unique_marks AS (
            SELECT release, line, tag, ts, day FROM marks
            GROUP BY release, tag, ts HAVING count(*) = 1
          )
          SELECT a.line, b.line FROM unique_marks a
          JOIN unique_marks b ON a.tag=b.tag AND a.ts=b.ts AND a.day=b.day
          WHERE a.release=0 AND b.release=1 AND a.day<>''
        """
        joins = {}
        for line_a, line_b in db.execute(query):
            a, b = self.rows[(0, line_a)], self.rows[(1, line_b)]
            if a.start is not None:
                joins[a] = b
                joins[b] = a
        db.close()
        return joins

    def role_blind_pairs(self, tag_a, tag_b):
        a_rows = [r for r in self.tag_rows.get((0, tag_a), ()) if len(r.marks) >= 5]
        b_rows = [r for r in self.tag_rows.get((0, tag_b), ()) if len(r.marks) >= 5]
        candidates = [(a, b, a.start - b.start) for a, b in product(a_rows, b_rows)
                      if same_prefix(a, b)]
        supported = []
        shifts = {str(shift): 0 for shift in SHIFTS}
        for a, b, offset in candidates:
            support_a = set()
            support_b = set()
            for p, q, lag in candidates:
                if p != a and q != b and abs(lag - offset) <= D(".5"):
                    support_a.add(p)
                    support_b.add(q)
            if len(support_a) < 2 or len(support_b) < 2:
                continue
            supported.append((a, b))
            if (a.role, b.role) == (True, True):
                for shift in SHIFTS:
                    shifts[str(shift)] += sum(
                        abs(lag - offset - shift) <= D(".5")
                        for p, q, lag in candidates if (p == a) != (q == b)
                    )
        return supported, shifts

    def paired_export(self, r):
        s = self.alternate.get(r)
        if s and r.role is not None and s.role == r.role and same_prefix(r, s, D(".001"), True):
            return s
        return None

    def paired_tag(self, row, label):
        peers = tuple(p for p in self.neighbors[row] if p.tag == label)
        if len(peers) != 1:
            return None
        peer, = peers
        if tuple(p for p in self.neighbors[peer] if p.tag == row.tag) != (row,):
            return None
        r2, p2 = self.paired_export(row), self.paired_export(peer)
        if r2 is None or p2 is None or not same_prefix(r2, p2):
            return None
        return peer

    @staticmethod
    def uncrowded_in(row, record, pad):
        if len(row.marks) < 5:
            return False
        end = row.marks[4]
        finish = end + pad
        end_limit = RELEASE.get(row.tag)
        if finish < 0 or (end_limit is not None and finish > end_limit - 30):
            return False
        for other in record:
            if other.line == row.line:
                continue
            t = other.start
            if t is None:
                return False
            if t > finish:
                continue
            if row.start - 16 <= t < row.start:
                if other.count != len(other.marks):
                    return False
                if any(row.start <= tick <= finish for tick in other.marks):
                    return False
                if (t >= row.start - 1 and len(other.marks) >= 5
                        and other.marks[4] <= finish and same_prefix(row, other)):
                    return False
            for tick in other.marks:
                if tick <= finish:
                    distances = [abs(tick - hit) for hit in row.marks[:5]]
                    if min(distances) <= DELTA or row.start <= tick <= end:
                        return False
        return True

    @cache
    def uncrowded(self, row, pad=D(0)):
        return self.uncrowded_in(row, self.rec_rows[(row.release, row.rec)], pad)

    @staticmethod
    def latest_in(anchor, want, record):
        many = [row for row in record if row.start is not None
                and 0 < anchor.start - row.start <= 16
                and (row.role is None or row.role is want) and group(row) == group(anchor)]
        recent = sorted(many, key=lambda row: row.start, reverse=True)[:2]
        if not recent or recent[0].role is not want:
            return None
        if len(recent) == 2 and recent[0].start == recent[1].start:
            return None
        return recent[0]

    def prior(self, anchor, want):
        paired = self.paired_export(anchor)
        one = self.latest_in(anchor, want, self.rec_rows[(0, anchor.rec)])
        two = self.latest_in(paired, want, self.rec_rows[(1, paired.rec)])
        if one is None or two is None or self.paired_export(one) != two:
            return None
        if self.uncrowded(one) and self.uncrowded(two):
            if one.marks[4] < anchor.start and two.marks[4] < paired.start:
                return one
        return None

    def successor(self, anchor):
        end = anchor.marks[4]
        records = self.tag_rows[(anchor.release, anchor.tag)]
        if any(row.rec == anchor.rec and row.start is None for row in records):
            return "unknown-target-clock", None
        if any(row != anchor and row.rec == anchor.rec and row.role is not False
               and anchor.start <= row.start <= end for row in records if row.start is not None):
            return "target-already-started", None
        next_rows = sorted(
            (row for row in records if row.start is not None and row.role is not False
             and 0 < row.start - end <= 16),
            key=lambda row: row.start,
        )
        if not next_rows:
            return "no-marked-target", None
        first = next_rows[0]
        if len(next_rows) > 1 and first.start == next_rows[1].start:
            return "tied-target", None
        if group(first) != group(anchor):
            return "target-outside-group", first
        if first.role is None:
            return "target-role-unknown", first
        if len(first.marks) < 5:
            return "short-target", first
        if not self.uncrowded(first, DELTA):
            return "competing-target", first
        return "target", first

    def successor_pair(self, row):
        s, r = self.successor(row)
        s2, r2 = self.successor(self.paired_export(row))
        if s == "target" and s2 != "target":
            s = "retag-" + s2
        if s == "target" and self.paired_export(r) != r2:
            s = "target-crosswalk"
        return s, r, r2

    def check_past_pulses(self, x_a, x_b):
        alt_a, alt_b = map(self.paired_export, (x_a, x_b))
        history = [[], []]
        for there in self.rec_rows[(0, x_b.rec)]:
            if len(there.marks) < 5 or there.marks[4] >= x_b.start or there.role is None:
                continue
            here = self.paired_tag(there, x_a.tag)
            if (here is None or here.role != (not there.role)
                    or len(here.marks) < 5 or here.marks[4] >= x_a.start
                    or here.rec != x_a.rec):
                continue
            alt_here, alt_there = map(self.paired_export, (here, there))
            if (group(alt_here) == group(alt_a) and group(alt_there) == group(alt_b)
                    and alt_here.marks[4] < alt_a.start and alt_there.marks[4] < alt_b.start
                    and alt_here.ipi is not None and alt_there.ipi is not None
                    and all(self.uncrowded(row) for row in (there, here, alt_here, alt_there))):
                history[there.role].append((alt_here.ipi, alt_there.ipi))
        lengths = list(map(len, history))
        if min(lengths) < 10:
            return "insufficient-history", lengths
        if alt_a.ipi is None or alt_b.ipi is None:
            return "missing-anchor-ipi", lengths

        decisions = []
        for omitted_side, omitted_index in (
            [(-1, -1)] + [(side, index) for side, values in enumerate(history)
                          for index in range(len(values))]
        ):
            columns = [[], []]
            for side, values in enumerate(history):
                kept = [item for index, item in enumerate(values)
                        if (side, index) != (omitted_side, omitted_index)]
                columns[side] = [median(column) for column in zip(*kept)]
            preferences = []
            for view, anchor in enumerate((alt_a, alt_b)):
                diff = abs(anchor.ipi - columns[1][view]) - abs(anchor.ipi - columns[0][view])
                preferences.append("A" if diff > D(".05") else "B" if diff < -D(".05") else "?")
            decisions.append(preferences[0] if preferences[0] == preferences[1] else "?")
        if decisions[0] == "?":
            return "discordant-or-small-margin", lengths
        if len(set(decisions)) != 1:
            return "unstable-preference", lengths
        return decisions[0], lengths

    def main_case(self, day, a, b):
        retag_a, retag_b = map(self.paired_export, (a, b))
        case = {"day": day, "anchor": b.line, "peer": a.line,
                "retag_anchor": locator(self.alternate.get(b)),
                "retag_peer": locator(self.alternate.get(a))}
        if self.paired_tag(b, a.tag) != a:
            return dict(case, status="ambiguous-pair-or-crosswalk")
        if not all(self.uncrowded(row) for row in (a, b, retag_a, retag_b)):
            return dict(case, status="unclean-prefix")
        past_a, past_b = self.prior(b, False), self.prior(b, True)
        if past_a is None or past_b is None:
            record = self.rec_rows[(0, b.rec)]
            return dict(case, status="history-missing-or-ambiguous",
                        s01_history_a=locator(self.latest_in(b, False, record)),
                        s01_history_b=locator(self.latest_in(b, True, record)))
        for prior, focal in ((past_a, True), (past_b, False)):
            far = self.paired_tag(prior, a.tag)
            if far is None or far.role is not focal or far.rec != a.rec:
                return dict(case, status="history-peer-uncertain")
            far2 = self.paired_export(far)
            if (group(far2) != group(retag_a) or far.marks[4] >= a.start
                    or far2.marks[4] >= retag_a.start
                    or not self.uncrowded(far) or not self.uncrowded(far2)):
                return dict(case, status="history-peer-uncertain")
        preference, counts = self.check_past_pulses(a, b)
        x, last_a, last_b = map(pace, (b, past_a, past_b))
        case.update(known_release=b.tag in RELEASE, past_a=past_a.line, past_b=past_b.line,
                    cutoff=str(b.marks[4]), exemplar_counts=counts, preference=preference,
                    forecasts=list(map(float, [last_b, (last_b + x) / 2, x, (x + last_a) / 2])),
                    shift_ms=str(abs(past_b.span - past_a.span) / 2))
        status, y, y2 = self.successor_pair(b)
        case.update(status=status, target=locator(y), retag_target=locator(y2))
        if status != "target":
            return case
        far_y = self.paired_tag(y, a.tag)
        if far_y is None or far_y.role is not False or far_y.rec != a.rec:
            return dict(case, status="target-peer-uncertain")
        far_y2 = self.paired_export(far_y)
        if (group(far_y2) != group(retag_a) or far_y.start <= a.marks[4]
                or far_y2.start <= retag_a.marks[4]
                or not self.uncrowded(far_y, DELTA) or not self.uncrowded(far_y2, DELTA)):
            return dict(case, status="target-peer-uncertain")
        return dict(case, target_peer=far_y.line, outcome=float(pace(y)))

    def credited_twice(self, row):
        return row.role is True and True in [p.role for p in self.neighbors[row]]

    def calibration_candidates(self, day, tag):
        candidates = [row for row in self.tag_rows[(0, tag)] if row.role is False]
        by_rec_cutoff = Counter((r.rec, r.marks[4]) for r in candidates if len(r.marks) >= 5)
        used = set()
        for x in sorted(candidates, key=lambda r: (r.marks[4] if len(r.marks) >= 5
                                                  else D("Infinity"), r.line)):
            case = {"day": day, "anchor": x.line}
            x2 = self.paired_export(x)
            if x2 is None or not self.uncrowded(x) or not self.uncrowded(x2):
                yield dict(case, status="short-unclean-or-unlinked-anchor"), x, None
                continue
            if by_rec_cutoff[(x.rec, x.marks[4])] != 1:
                yield dict(case, status="tied-cutoff"), x, None
                continue
            history = self.prior(x, True)
            if history is None or self.credited_twice(history) or same_prefix(history, x):
                yield dict(case, status="history-missing-or-ambiguous"), x, None
                continue
            if history in used:
                yield dict(case, status="repeat-history"), x, None
                continue
            used.add(history)
            yield case, x, history

    def peer_support(self, roles, tag):
        local = [self.paired_tag(r, tag) for r in roles]
        if not all(local) or [r.role for r in local] != [False, True, False]:
            return False
        alt = [self.paired_export(row) for row in local]
        for rows in (local, alt):
            p, x, y = rows
            if (len(set(map(group, rows))) != 1 or p.marks[4] >= x.start or x.marks[4] >= y.start
                    or not self.uncrowded(p) or not self.uncrowded(x) or not self.uncrowded(y, DELTA)):
                return False
        return True

    def future_perturbation(self, x, past, want=True):
        for anchor, previous in ((x, past), (self.paired_export(x), self.paired_export(past))):
            cutoff = anchor.marks[4]
            record = self.rec_rows[(anchor.release, anchor.rec)]
            cropped = []
            for row in record:
                if row.start is not None and row.start > cutoff:
                    continue
                marks = tuple(mark if mark <= cutoff else mark + 60 for mark in row.marks)
                cropped.append(replace(row, marks=marks))
            revised = self.latest_in(anchor, want, cropped)
            if locator(revised) != previous.line or pace(revised) != pace(previous):
                raise AssertionError("Changed pre-cutoff history under future perturbation")
            if not self.uncrowded_in(anchor, cropped, D(0)):
                raise AssertionError("Changed issue decision under future perturbation")

    def calibration_sets(self, day, tags):
        by_block = defaultdict(list)
        for case, x, p in self.calibration_candidates(day, tags[0]):
            if p is None:
                yield case
            else:
                by_block[(x.rec, x.start // 60)].append((x, p, case))
        for trials in by_block.values():
            ordered = sorted(trials, key=lambda pair: (pair[0].start, pair[0].line))
            for index, (x, p, case) in enumerate(ordered):
                shifted = ordered[(index + 1) % len(ordered)][0]
                status, y, y2 = self.successor_pair(x)
                if status == "target" and self.credited_twice(y):
                    status = "target-double-credit"
                case.update(status=status, target=locator(y), retag_target=locator(y2),
                            cutoff=str(x.marks[4]), past=p.line, persistence=float(pace(p)),
                            cue=float(pace(x)), borrow=float((pace(p) + pace(x)) / 2),
                            rotated=float((pace(p) + pace(shifted)) / 2),
                            rotated_anchor=shifted.line, movable=len(ordered) > 1)
                if status == "target":
                    case.update(outcome=float(pace(y)),
                                complementary=any(self.peer_support((p, x, y), tag)
                                                  for tag in tags[1:]))
                self.future_perturbation(x, p)
                yield case

    def cases(self):
        prim = [self.main_case(day, a, b) for day, tags in MAIN.items()
                for a, b in self.by_pair[tags] if (a.role, b.role) == (True, True)]
        for case in prim:
            if "forecasts" in case:
                x = self.rows[(0, case["anchor"])]
                self.future_perturbation(x, self.rows[(0, case["past_a"])], want=False)
                self.future_perturbation(x, self.rows[(0, case["past_b"])])
        cal = [case for day, tags in CALIBRATION.items() for case in self.calibration_sets(day, tags)]

        def key(row):
            return row["day"], row["anchor"], row.get("peer", 0)

        return sorted(prim, key=key), sorted(cal, key=key)


def scalar_average(rows, value):
    values = {date: [value(row) for row in rows if row["day"] == date]
              for date in {r["day"] for r in rows}}
    return mean(map(mean, values.values())) if values else None


def broad_scores(rows):
    return dict(
        n=len(rows), days=len({r["day"] for r in rows}),
        mae_h_c_rotated=[scalar_average(rows, lambda r, k=k: abs(r[k] - r["outcome"]))
                         for k in ("persistence", "borrow", "rotated")],
        complementary=sum(r["complementary"] for r in rows),
    )


def primary_scores(rows):
    def losses(r):
        return [abs(r["outcome"] - f) for f in r["forecasts"]]

    def deltas(row):
        a, b, c, d = losses(row)
        return [a - b, c - d]

    def constrained(row):
        values = deltas(row)
        if row["preference"] in ("A", "B"):
            return [values["AB".index(row["preference"])]]
        return values

    wins = [deltas(row) for row in rows]
    preferred = [r for r in rows if r["preference"] in ("A", "B")]
    return dict(
        n=len(rows), days=len({r["day"] for r in rows}),
        mae_h_a_c_a_h_b_c_b=[scalar_average(rows, lambda r, j=j: losses(r)[j])
                             for j in range(4)],
        switches=sum(min(v) < 0 < max(v) for v in wins),
        ties=sum(0 in v for v in wins),
        gain_range=[scalar_average(rows, lambda r, f=f: f(deltas(r))) for f in (min, max)],
        gain_range_conditioned_on_ipi=[scalar_average(rows, lambda r, f=f: f(constrained(r)))
                                       for f in (min, max)],
        ipi_preferred_gain=scalar_average(preferred, lambda r: constrained(r)[0]),
    )


def biggest(rows):
    days = Counter(r["day"] for r in rows)
    ordered = sorted(days, key=lambda day: (-days[day], day))
    return ordered[0] if ordered else None


def one_per_y(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["day"], row["target"])].append(row)
    kept = []
    for candidates in groups.values():
        earliest = min(D(c["cutoff"]) for c in candidates)
        tied = [c for c in candidates if D(c["cutoff"]) == earliest]
        if len(tied) == 1:
            kept.extend(tied)
    return kept


def section_review(reckoning, primary):
    """Count the label inventory in the exact S01 sections containing double credits."""
    sections = defaultdict(set)
    for case in primary:
        anchor = reckoning.rows[0, case["anchor"]]
        sections[anchor.rec].add(anchor)
    by_tag = defaultdict(Counter)
    for rec, anchors in sections.items():
        rows = reckoning.rec_rows[0, rec]
        counts = by_tag[rec[:6]]
        counts["sections"] += 1
        counts["rows"] += len(rows)
        counts["wearer_credits"] += sum(row.role is True for row in rows)
        counts["double_credits"] += len(anchors)
        counts["prior_double_credit"] += sum(
            any(anchor.start - 16 <= row.start < anchor.start for row in anchors)
            for anchor in anchors
        )
        counts["prior_other_voice"] += sum(
            any(row.role is False and row.start is not None and anchor.start - 16 <= row.start < anchor.start
                for row in rows)
            for anchor in anchors
        )
    return by_tag


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("s01", "s19a", "cases"):
        parser.add_argument(label, type=Path)
    args = parser.parse_args()
    reckoning = Recount(read_inputs((args.s01, args.s19a)))
    primary, calibration = reckoning.cases()
    expected = json.loads(args.cases.read_text(encoding="utf-8"))
    compare_locator(primary, expected["primary"], "primary")
    compare_locator(calibration, expected["calibration"], "calibration")
    shifts = {day: reckoning.shifts[tags] for day, tags in MAIN.items()}
    compare_locator(shifts, expected["shifted_partners"], "shifted_partners")

    a = [c for c in primary if "outcome" in c]
    b = [c for c in calibration if "outcome" in c]
    max_a, max_b = biggest(a), biggest(b)
    issued = [c for c in primary if "forecasts" in c]
    movements = [D(c["shift_ms"]) for c in issued]
    summary = {
        "primary": {
            "candidates": len(primary), "candidate_anchors": len({c["anchor"] for c in primary}),
            "statuses": dict(Counter(c["status"] for c in primary)),
            "candidate_count_by_date": dict(Counter(c["day"] for c in primary)),
            "stages_by_date": {day: dict(Counter(c["status"] for c in primary if c["day"] == day))
                               for day in MAIN},
            "shifted_partners": shifts,
            "issued": len(issued), "known_release": sum(c["known_release"] for c in issued),
            "preferences": dict(Counter(c["preference"] for c in issued)),
            "missing_local_s01_history": dict(
                A=sum(c.get("status") == "history-missing-or-ambiguous"
                      and c.get("s01_history_a") is None for c in primary),
                B=sum(c.get("status") == "history-missing-or-ambiguous"
                      and c.get("s01_history_b") is None for c in primary),
            ),
            "shift_max_ms": float(max(movements)) if movements else None,
            "shifts_at_least_five_ms": sum(delta >= 5 for delta in movements),
            "paired": primary_scores(a), "largest_paired_date": max_a,
            "without_largest": primary_scores([c for c in a if c["day"] != max_a]),
            "one_per_target": primary_scores(one_per_y(a)),
        },
        "calibration": {
            "candidates": len(calibration), "issued": sum("cutoff" in c for c in calibration),
            "statuses": dict(Counter(c["status"] for c in calibration)),
            "count_by_date": dict(Counter(c["day"] for c in b)),
            "all": broad_scores(b), "movable": broad_scores([c for c in b if c["movable"]]),
            "largest_date": max_b, "without_largest": broad_scores([c for c in b if c["day"] != max_b]),
        },
    }
    compare_locator(summary, expected["summary"], "summary")
    print(f"Independent SQL/direct recount agrees for {len(primary)} paired-source candidates, "
          f"{len(calibration)} calibration rows and {len(a) + len(b)} scored forecasts "
          f"including per-date losses. Future perturbations passed on the issued cases.")
    print(json.dumps({"posthoc_section_review": section_review(reckoning, primary)}, sort_keys=True))


if __name__ == "__main__":
    main()
