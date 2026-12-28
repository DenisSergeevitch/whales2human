"""Independently recount the pre-cue mapping funnel for the pinned archive.

The scorer does not enter endpoint scoring when no map qualifies. This replay
fails if a map qualifies because an independent endpoint check would be needed.
"""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = (("sw119a", "sw119b"), ("sw078a", "sw078c"),
         ("sw090a", "sw090b"), ("sw091a", "sw091b"))
EMPTY = Decimal(0)


def parse(text):
    try:
        value = Decimal(text)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def integral(value):
    return value is not None and value == value.to_integral_value()


def seconds(number):
    return number.quantize(Decimal("0.000000001"))


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong S19A version")
    tags = {tag for pair in PAIRS for tag in pair}
    views = defaultdict(list)
    inconsistent_focal = []
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["Tag"] not in tags:
                continue
            start = seconds(Decimal(row["TsTo"]))
            count = parse(row["nClicks"])
            gap_columns = [f"ICI{i}" for i in range(1, 41)
                           if count is not None and count > i]
            picks = [start]
            for column in gap_columns:
                raw_gap = parse(row[column])
                if raw_gap is None or seconds(raw_gap) <= EMPTY:
                    break
                picks.append(picks[-1] + seconds(raw_gap))
            bout = parse(row["Bout"])
            rec = row["REC"].strip()
            good = integral(count) and 4 <= count <= 41 and len(picks) == count
            role = parse(row["Whale"])
            flag = parse(row["Focal"])
            usable_role = integral(role) and role > 0 and flag == (role == 1)
            if flag == 1 and not usable_role:
                inconsistent_focal.append(line)
            views[row["Tag"]].append({
                "loc": line, "scope": (rec, bout) if rec and integral(bout) else None,
                "picks": picks, "first": start, "last": picks[-1], "ok": good,
                "role": int(role) if usable_role else None,
            })
    if inconsistent_focal:
        raise AssertionError(f"Inconsistent Focal==1 rows: {inconsistent_focal}")
    return views


def fingerprint(train):
    return tuple(b-a for a, b in zip(train["picks"], train["picks"][1:]))


def census(views, tolerance, corridor):
    decisions = {}
    for tag_a, tag_b in PAIRS:
        by_tag = {tag: sorted(views[tag], key=lambda r: (r["first"], r["loc"]))
                  for tag in (tag_a, tag_b)}
        marks_at = {tag: defaultdict(set) for tag in by_tag}
        start_counts = {tag: Counter(row["first"] for row in rows) for tag, rows in by_tag.items()}
        prior = {}
        for tag, rows in by_tag.items():
            for row in rows:
                for pick in row["picks"]:
                    marks_at[tag][pick].add(row["loc"])
            for row in rows:
                prior[tag, row["loc"]] = [
                    other for other in rows if row["scope"] and other["scope"] == row["scope"]
                    and other["ok"] and row["first"] - 60 <= other["first"]
                    and other["last"] < row["first"]
                ]

        def clean(tag, row, horizon):
            if start_counts[tag][row["first"]] != 1:
                return False
            bands = sorted((pick - Decimal(".002"), min(horizon, pick + Decimal(".002")))
                           for pick in row["picks"])
            return not any(
                labels - {row["loc"]} and any(low <= time <= high for low, high in bands)
                for time, labels in marks_at[tag].items()
                if bands[0][0] <= time <= bands[-1][1]
            )

        def comparable(left, right):
            if not (left["ok"] and right["ok"]):
                return False
            ll, rr = fingerprint(left), fingerprint(right)
            return len(ll) == len(rr) and max(abs(a-b) for a, b in zip(ll, rr)) <= tolerance

        shapes = set()
        first_rows = {row["loc"]: row for row in by_tag[tag_a]}
        second_rows = {row["loc"]: row for row in by_tag[tag_b]}
        for left, right in product(first_rows.values(), second_rows.values()):
            if comparable(left, right):
                shapes.add((left["loc"], right["loc"]))

        pair_history = {}
        support_a, support_b = defaultdict(list), defaultdict(list)
        for i, j in sorted(shapes):
            first, second = first_rows[i], second_rows[j]
            offset = second["first"] - first["first"]
            left_window = {r["loc"] for r in prior[tag_a, i] if clean(tag_a, r, first["last"])}
            right_window = {r["loc"] for r in prior[tag_b, j] if clean(tag_b, r, second["last"])}
            local_edges = {(u, v) for u, v in shapes if u in left_window and v in right_window
                           and abs(second_rows[v]["first"] - first_rows[u]["first"] - offset) <= corridor}
            left_counts, right_counts = (Counter(e[index] for e in local_edges) for index in (0, 1))
            retained = [(u, v) for u, v in local_edges if left_counts[u] == right_counts[v] == 1]
            if len(retained) < 2:
                continue
            pair_history[i, j] = retained
            support_a[i].append(j)
            support_b[j].append(i)

        for left_tag, right_tag, left_support, right_support, flip in (
            (tag_a, tag_b, support_a, support_b, False),
            (tag_b, tag_a, support_b, support_a, True),
        ):
            other_rows = {row["loc"]: row for row in by_tag[right_tag]}
            for cue in by_tag[left_tag]:
                if cue["role"] != 1:
                    continue
                i = cue["loc"]
                key = (f"{left_tag[2:]}>{right_tag[2:]}", i)
                options = left_support[i]
                if not cue["ok"] or cue["scope"] is None:
                    decisions[key] = "invalid cue"
                elif not options:
                    decisions[key] = "no clock-supported cue"
                elif len(options) > 1 or len(right_support[options[0]]) > 1:
                    decisions[key] = "ambiguous cue"
                else:
                    j = options[0]
                    peer = other_rows[j]
                    if peer["role"] is None or peer["role"] == 1:
                        decisions[key] = "conflicting cue credit"
                        continue
                    if not (clean(left_tag, cue, cue["last"]) and clean(right_tag, peer, peer["last"])):
                        decisions[key] = "cue collision or tie"
                        continue
                    history = pair_history[j, i] if flip else pair_history[i, j]
                    roles = Counter((first_rows[u]["role"], second_rows[v]["role"]) for u, v in history)
                    if flip:
                        roles = Counter({(b, a): n for (a, b), n in roles.items()})
                    roles = {k: n for k, n in roles.items() if None not in k}
                    newest = {}
                    for previous in reversed(prior[left_tag, i]):
                        if previous["role"] not in (None, 1):
                            newest.setdefault(previous["role"], previous["first"])
                    selected = list(newest)[:2]
                    if len(selected) < 2:
                        decisions[key] = "fewer than two"
                    elif any(start_counts[left_tag][newest[role]] != 1 for role in selected):
                        decisions[key] = "prior onset tie"
                    else:
                        label = "mapped"
                        for wanted in selected:
                            outgoing = [(b, n) for (a, b), n in roles.items() if a == wanted]
                            if not outgoing:
                                label = "incomplete map"
                                break
                            if len(outgoing) > 1:
                                label = "conflicting map"
                                break
                            candidate, copies = outgoing[0]
                            if candidate == peer["role"] or any(
                                b == candidate and a != wanted for a, b in roles
                            ):
                                label = "conflicting map"
                                break
                            if copies < 2:
                                label = "incomplete map"
                                break
                        decisions[key] = label
    return decisions


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    views = load(args.retag)
    prior_cases = (json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None)
    expected = {
        "primary": (311, 72, 9, 91, 7, 5, 2),
        "strict": (317, 72, 8, 87, 6, 5, 2),
    }
    tags = ("no clock-supported cue", "conflicting cue credit", "cue collision or tie",
            "fewer than two", "incomplete map", "conflicting map", "invalid cue")
    for label, limits in {"primary": (".002", ".100"), "strict": (".001", ".050")}.items():
        result = census(views, *map(Decimal, limits))
        counts = Counter(result.values())
        assert counts["mapped"] == 0, "An independent endpoint scan is required"
        assert len(result) == 497 and counts == Counter(dict(zip(tags, expected[label])))
        if prior_cases is not None:
            locator_stages = {(row["direction"], row["a"]): row["status"] for row in prior_cases[label]}
            assert result == locator_stages
        print(label, len(result), dict(sorted(counts.items())))
    print("PASS: independent pre-cue mapping census")


if __name__ == "__main__":
    main()
