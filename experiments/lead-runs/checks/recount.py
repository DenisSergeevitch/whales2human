"""Clean-room S19A recount. Usage: python3 recount.py path/to/sw103a.csv."""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal, InvalidOperation
from itertools import combinations
from statistics import median

MIN_RETURN, MAX_PAIR, MAX_RETURN = map(Decimal, ("0.5", "1.5", "8"))
MAX_ICI_DELTA, MAX_OFFSET_SPREAD = map(Decimal, ("0.002", "0.020"))
MAX_IPI_RANGE, MIN_IPI_DISTANCE = map(Decimal, ("0.05", "0.10"))
MONTHS = {"מרץ": "03", "מאי": "05"}


@dataclass(frozen=True)
class Start:
    time: Decimal | None
    role: int
    count: int
    gaps: tuple | None
    ipis: tuple
    valid: bool


def number(value):
    try:
        n = Decimal(value)
        return n if n.is_finite() else None
    except (InvalidOperation, TypeError):
        return None


def read(path):
    blocks, sizes = defaultdict(list), defaultdict(Counter)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            day, month, year = row["Date"].strip().split("-")
            date = (
                datetime.strptime(
                    f"{day}-{MONTHS.get(month, month)}-{year}", "%d-%m-%Y"
                )
                .date()
                .isoformat()
            )
            tag, rec = row["Tag"].strip(), row["REC"].strip()
            sizes[date][tag] += 1
            t = number(row["TsTo"])
            role, n = (number(row[k]) for k in ("Whale", "nClicks"))
            role = int(role) if role is not None and role == int(role) else 0
            n = int(n) if n is not None and n == int(n) else 0
            gaps = tuple(number(row.get(f"ICI{i}")) for i in range(1, min(n, 41)))
            if n > 41 or any(x is None or x <= 0 for x in gaps):
                gaps = None
            ipis = (
                tuple(
                    x
                    for i in range(1, n + 1)
                    if (x := number(row.get(f"IPI{i}"))) is not None and 1 <= x <= 8
                )
                if n <= 40
                else ()
            )
            blocks[date, tag, rec].append(
                Start(
                    t,
                    role,
                    n,
                    gaps,
                    ipis,
                    t is not None and role >= 1 and n >= 2 and gaps is not None,
                )
            )
    return blocks, sizes


def order(starts, ties="reject", keep_long=False):
    # A missing onset has no secure position. The supplied CSV has none.
    if any(x.time is None for x in starts):
        return [], "unknown time"
    multiplicity = Counter(x.time for x in starts)
    tied = {t for t, n in multiplicity.items() if n > 1}
    if tied and ties == "reject":
        return [], "tie"
    rows = [
        replace(x, valid=False) if x.time in tied else x
        for x in sorted(starts, key=lambda x: x.time)
    ]
    if keep_long:
        rows = [
            replace(x, valid=True)
            if x.count > 41 and x.role >= 1 and x.time not in tied
            else x
            for x in rows
        ]
    return rows, None


def pair(x, y):
    return x.valid and y.valid and x.role != y.role and 0 < y.time - x.time <= MAX_PAIR


def follow(rows, i, voices):
    if i >= len(rows):
        return None, "block_end"
    previous = rows[i - 1].time
    for x in rows[i : i + 2]:
        if not x.valid:
            return None, "invalid_or_tie"
        if x.role not in voices:
            return None, "extra_voice"
        delta = x.time - previous
        if delta <= MIN_RETURN:
            return None, "too_early"
        if delta > MAX_RETURN:
            return None, "too_late"
    if i + 1 >= len(rows):
        return None, "single_at_end"
    x, y = rows[i : i + 2]
    if not pair(x, y):
        return None, "same_voice" if x.role == y.role else "pair_gap"
    return (x.role, y.role), None


def opening_pairs(rows):
    i = 0
    while i + 1 < len(rows):
        if pair(*rows[i : i + 2]):
            yield i
            i += 2
        else:
            i += 1


def switches(rows):
    for i in opening_pairs(rows):
        a, b = (x.role for x in rows[i : i + 2])
        voices = (a, b)
        second, _ = follow(rows, i + 2, voices)
        if second != (b, a):
            continue
        subsequent, stop = [], None
        for j in (i + 4, i + 6, i + 8):
            roles, stop = follow(rows, j, voices)
            if stop:
                break
            subsequent.append(roles == second)
        yield i, subsequent, stop


def update(c, flags, first_reason, short_opening):
    c["changes"] += 1
    c["opening_at_most_500ms"] += int(short_opening)
    for k in range(1, 4):
        if len(flags) >= k:
            c[f"covered_{k}"] += 1
            if all(flags[:k]):
                c[f"continued_{k}"] += 1
    if len(flags) >= 2:
        c["fully_observed"] += 1
        c["primary_positive" if all(flags[:2]) else "primary_negative"] += 1
    elif flags and not flags[0]:
        c["early_order_failure"] += 1
    else:
        c["censored"] += 1
        c[f"censor:{first_reason}"] += 1
        c[
            "right_censored_at_block_end"
            if first_reason in ("block_end", "single_at_end")
            else "protocol_break_without_completed_reversion"
        ] += 1
    if flags and not flags[0]:
        c["immediate_reversion"] += 1
    if len(flags) >= 2 and flags[0] and not flags[1]:
        c["late_reversion"] += 1
    if len(flags) < 2:
        c[f"incomplete:{first_reason}"] += 1


def pulse_screen(rows):
    """Test baseline and every single valid-pulse deletion."""
    ipis = [x.ipis for x in rows]
    if any(len(p) < 2 for p in ipis):
        return {"medians": None, "status": "incomplete"}

    def passes(values):
        grouped = defaultdict(list)
        for x, value in zip(rows, values):
            grouped[x.role].append(value)
        low, high = sorted(grouped.values(), key=median)
        stable = all(max(g) - min(g) <= MAX_IPI_RANGE for g in (low, high))
        primary = stable and all(
            abs(values[i] - values[i + 1]) > MIN_IPI_DISTANCE
            for i in range(0, len(values), 2)
        )
        return primary, primary and min(high) - max(low) > MIN_IPI_DISTANCE

    medians = [median(p) for p in ipis]
    primary, strong = passes(medians)
    leave_one = Counter()
    for i, pulse in enumerate(ipis):
        for j in range(len(pulse)):
            if len(pulse) == 2:
                leave_one["incomplete"] += 1
            else:
                values = medians.copy()
                values[i] = median(pulse[:j] + pulse[j + 1 :])
                a, b = passes(values)
                leave_one["strong" if b else "base_only" if a else "fails"] += 1
    return {
        "medians": medians,
        "status": "strong" if strong else "base_only" if primary else "fails",
        "valid_ipis": list(map(len, ipis)),
        "leave_one": dict(leave_one),
    }


def same_gaps(x, y):
    return (
        x.count == y.count >= 4
        and x.gaps is not None
        and y.gaps is not None
        and all(abs(a - b) <= MAX_ICI_DELTA for a, b in zip(x.gaps, y.gaps))
    )


def compare(window, date, tag, rec, rows_by_block, raw_blocks):
    key = (date, tag, rec)
    primary = rows_by_block[key]
    same_day = {k: v for k, v in rows_by_block.items() if k[0] == date}
    raw_date = {k: v for k, v in raw_blocks.items() if k[0] == date}
    from_any_here = [x for k, rows in raw_date.items() if k[1] == tag for x in rows]
    alternates = sorted({k[1] for k in same_day if k[1] != tag})
    result = {}
    for other in alternates:
        checks = Counter()
        evidence = []
        coherent = []
        result[other] = {
            "counts": checks,
            "strict_windows": evidence,
            "coherent_windows": coherent,
        }
        from_any_there = [
            x for k, rows in raw_date.items() if k[1] == other for x in rows
        ]
        for alternate_key, other_block in same_day.items():
            if alternate_key[1] != other:
                continue
            checks["alternate_blocks"] += 1
            forward = [
                [j for j, y in enumerate(other_block) if same_gaps(x, y)]
                for x in window
            ]
            checks["max_calls_with_candidates"] = max(
                checks["max_calls_with_candidates"], sum(bool(hits) for hits in forward)
            )
            if not all(forward):
                continue
            checks["all_have_candidates"] += 1
            for start in forward[0]:
                indices = list(range(start, start + len(window)))
                if not all(j in hits for j, hits in zip(indices, forward)):
                    continue
                picked = [other_block[j] for j in indices]
                alignment = describe_alignment(window, other_block, indices)
                if alignment["offset_spread"] > MAX_OFFSET_SPREAD:
                    continue
                alignment.update(
                    {
                        "rec": alternate_key[2],
                        "forward_hits": list(map(len, forward)),
                        "reciprocal_hits": [
                            sum(same_gaps(x, y) for x in primary) for y in picked
                        ],
                        "pulse": pulse_screen(picked),
                    }
                )
                coherent.append(alignment)
                checks["coherent_contiguous"] += 1
                checks["coherent_reextracted"] += int(
                    alignment["same_partition"] and alignment["reextracted"]
                )
            if any(len(hits) != 1 for hits in forward):
                continue
            indices = [hits[0] for hits in forward]
            picked = [other_block[j] for j in indices]
            if len(set(indices)) != len(window):
                continue
            if any(sum(same_gaps(x, y) for x in primary) != 1 for y in picked):
                continue
            checks["unique_reciprocal"] += 1
            alignment = describe_alignment(window, other_block, indices)
            if alignment["offset_spread"] > MAX_OFFSET_SPREAD:
                continue
            checks["offset_coherent"] += 1
            global_unique = all(
                sum(same_gaps(x, y) for y in from_any_there) == 1 for x in window
            ) and all(sum(same_gaps(x, y) for x in from_any_here) == 1 for y in picked)
            checks["matched"] += int(
                alignment["same_partition"] and alignment["reextracted"]
            )
            checks["global_matched"] += int(
                alignment["same_partition"]
                and alignment["reextracted"]
                and global_unique
            )
            alignment.update({"rec": alternate_key[2], "global_unique": global_unique})
            evidence.append(alignment)
    return result


def describe_alignment(window, other, indices):
    picked = [other[j] for j in indices]
    offsets = [y.time - x.time for x, y in zip(window, picked)]
    same_partition = all(
        (a.role == b.role) == (c.role == d.role)
        for (a, c), (b, d) in combinations(zip(window, picked), 2)
    )
    contiguous = indices == list(range(indices[0], indices[0] + len(window)))
    n_returns = (len(window) - 4) // 2
    reextracted = contiguous and any(
        i == indices[0] and len(flags) >= n_returns and all(flags[:n_returns])
        for i, flags, _ in switches(other)
    )
    return {
        "onsets": [y.time for y in picked],
        "offset_spread": max(offsets) - min(offsets),
        "contiguous": contiguous,
        "same_partition": same_partition,
        "reextracted": reextracted,
    }


def score(blocks, selected, ties, keep_long=False, details=False):
    by_block, excluded = {}, []
    for key, starts in blocks.items():
        rows, reason = order(starts, ties, keep_long)
        if reason:
            excluded.append((key, reason, len(starts)))
        else:
            by_block[key] = rows
    all_counts, two_counts = Counter(), Counter()
    per_date = defaultdict(Counter)
    cases, incomplete, matching = [], [], defaultdict(Counter)
    for (date, tag, rec), rows in sorted(by_block.items()):
        if tag != selected[date]:
            continue
        two_labels = len({x.role for x in blocks[date, tag, rec] if x.role >= 1}) == 2
        for i, flags, stop in switches(rows):
            short_opening = rows[i + 1].time - rows[i].time <= MIN_RETURN
            update(all_counts, flags, stop, short_opening)
            update(per_date[date], flags, stop, short_opening)
            if two_labels:
                update(two_counts, flags, stop, short_opening)
            if len(flags) < 2 and details:
                incomplete.append(
                    {
                        "date": date,
                        "tag": tag,
                        "rec": rec,
                        "onset": rows[i].time,
                        "observed_followups": flags,
                        "reason": stop,
                    }
                )
            if not details:
                continue
            for k in range(1, len(flags) + 1):
                if not all(flags[:k]):
                    break
                length = 4 + 2 * k
                window = rows[i : i + length]
                views = compare(window, date, tag, rec, by_block, blocks)
                summary = matching[length]
                summary["total"] += 1
                summary["with_alternate_tag"] += bool(views)
                summary["fingerprint_eligible"] += all(
                    x.count >= 4 and x.gaps is not None for x in window
                )
                for name in (
                    "all_have_candidates",
                    "matched",
                    "global_matched",
                    "coherent_reextracted",
                ):
                    summary[name] += bool(
                        any(v["counts"][name] for v in views.values())
                    )
                if length != 8:
                    continue
                cases.append(
                    {
                        "date": date,
                        "tag": tag,
                        "rec": rec,
                        "two_labels": two_labels,
                        "familiar": date == "2015-03-26",
                        "onsets": [x.time for x in window],
                        "a_b": [x.role for x in window[:2]],
                        "elapsed": window[-1].time - window[0].time,
                        "opening_at_most_500ms": short_opening,
                        "pulse": pulse_screen(window),
                        "alternate": views,
                    }
                )
    return {
        "all": all_counts,
        "two_label_blocks": two_counts,
        "per_date": per_date,
        "excluded_selected": [x for x in excluded if x[0][1] == selected[x[0][0]]],
        "primary_locators": cases,
        "incomplete_locators": incomplete,
        "matching_by_length": dict(matching),
    }


def test():
    def make(t, r):
        return Start(Decimal(str(t)), r, 5, (Decimal(".1"),) * 4, (), True)

    rows = [make(t, r) for t, r in zip((0, 1.5, 2, 3.5, 4.1, 5.6), (1, 2, 2, 1, 2, 1))]
    assert pair(*rows[:2])
    assert follow(rows, 2, (1, 2)) == (None, "too_early")
    rows[2:4] = [make("2.0001", 2), make("3.5001", 1)]
    assert list(switches(rows)) == [(0, [True], "block_end")]
    rows[4:6] = [make("10.0001", 2), make("11.5001", 1)]
    assert follow(rows, 4, (1, 2)) == ((2, 1), None)
    rows[-1] = make("11.5002", 1)
    assert follow(rows, 4, (1, 2)) == (None, "too_late")
    rows[-1] = make("11.5", 3)
    assert follow(rows, 4, (1, 2)) == (None, "extra_voice")
    rows[1] = replace(rows[1], valid=False)
    assert list(opening_pairs(rows)) == [2, 4]
    tied = [make(0, 1), make(0, 2)]
    assert order(tied) == ([], "tie")
    assert all(not x.valid for x in order(tied, "split")[0])
    assert same_gaps(make(0, 1), replace(make(0, 2), gaps=(Decimal(".102"),) * 4))
    assert not same_gaps(
        make(0, 1), replace(make(0, 2), gaps=(Decimal(".102001"),) * 4)
    )


def main(path):
    test()
    blocks, sizes = read(path)
    selected = {
        date: min(tags, key=lambda t: (-tags[t], t)) for date, tags in sizes.items()
    }
    primary = score(blocks, selected, "reject", details=True)
    for c in (
        primary["all"],
        primary["two_label_blocks"],
        *primary["per_date"].values(),
    ):
        assert (
            c["fully_observed"] + c["early_order_failure"] + c["censored"]
            == c["changes"]
        )
        assert c["primary_positive"] + c["primary_negative"] == c["fully_observed"]
        assert c["continued_2"] == c["primary_positive"]
    cases = primary["primary_locators"]
    assert len(cases) == primary["all"]["primary_positive"]
    print(
        json.dumps(
            {
                "selected_tags_by_date": selected,
                "rows_by_date_and_tag": sizes,
                "primary": primary,
                "sensitivity_split_ties": score(blocks, selected, "split"),
                "sensitivity_long_kept": score(
                    blocks, selected, "reject", keep_long=True
                ),
            },
            default=str,
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main(sys.argv[1])
