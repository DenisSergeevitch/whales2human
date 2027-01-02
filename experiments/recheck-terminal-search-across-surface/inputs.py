"""Verify the published S2648R adaptations and join their minute clocks."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from gzip import decompress
from hashlib import sha256
from io import StringIO
from subprocess import check_output

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
EXTRACT = "experiments/dc-blackfish-audit/extract"
FILES = (
    (f"{EXTRACT}/s2648r_audit_rc_buzz.csv.gz", "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"),
    (f"{EXTRACT}/s2648r_mtabs_c2b.csv.gz", "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77"),
    ("experiments/tagged-course/norway/headings.csv.gz", "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b"),
)
TAGS = sorted("""
sw05_196a sw05_199a sw05_199b sw05_199c sw08_152a sw09_141a sw09_142a
sw09_153a sw09_160a sw10_147a sw10_149a sw10_150a sw16_126a sw16_130a
sw16_131a sw16_134a sw16_134b sw16_135a sw16_136a sw17_179a sw17_180a
sw17_182a sw17_182b sw17_184a sw17_186a sw17_186b sw17_188a sw17_191a
""".split())
LINKS = tuple(map(set, (
    ("sw05_199a", "sw05_199b", "sw05_199c"),
    ("sw16_134a", "sw16_134b", "sw16_135a", "sw16_136a"),
    ("sw17_182a", "sw17_182b"),
    ("sw17_186a", "sw17_186b"),
)))
MINUTE = 60_000
DAY = 86_400_000
MISSING = {"", "na", "nan", "none", "null"}


def rows(file):
    path, digest = file
    blob = check_output(["git", "show", f"{BASE}:{path}"])
    if sha256(blob).hexdigest() != digest:
        raise ValueError(f"Digest mismatch: {path}")
    return csv.DictReader(StringIO(decompress(blob).decode("utf-8")))


def number(value):
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        return None
    return parsed if parsed.is_finite() else None


def millis(value):
    parsed = number(value)
    return None if parsed is None else round(parsed * 1000)


def utc_millis(value):
    try:
        return round(datetime.fromisoformat(value).replace(tzinfo=UTC).timestamp() * 1000)
    except ValueError:
        return None


@dataclass(frozen=True)
class Minute:
    least: Decimal
    mean: Decimal


@dataclass
class Deployment:
    offset: int
    anchor: int
    conflict: float
    bad_rc: float
    joined: set
    minutes: dict
    search: list
    issues: Counter


def align(events, minutes, headings):
    counts = Counter()
    anchors = [(e, u) for _, e, u, _ in events if e is not None and e >= 0 and u is not None]
    if not anchors:
        return None, "missing audit clock"
    anchor, first_utc = min(anchors, key=lambda pair: pair[0])
    offset = first_utc - anchor
    conflict = min((e for e, u in anchors if abs(u - e - offset) > 1000), default=float("inf"))

    search, bad_rc = [], float("inf")
    for label, start, utc, duration in events:
        if label != "RC":
            continue
        if start is None or start < 0:
            if utc is None:
                return None, "RC start unplaceable"
            bad_rc = min(bad_rc, utc - offset)
        elif duration is None or duration <= 0:
            bad_rc = min(bad_rc, start)
        else:
            search.append((start, start + duration))

    htimes = [utc for utc, *_ in headings]
    sonar = min((utc for utc, _, flag, _ in headings if flag == "yes"), default=float("inf"))
    duplicates = Counter(start for start, *_ in minutes)
    used, joined, covered = set(), set(), {}
    for start, mean, session, nf in sorted(minutes, key=lambda row: row[0]):
        counts["minute rows"] += 1
        nf_number = number(nf)
        if nf in MISSING:
            counts["NF Active missing"] += 1
        elif nf == "false" or nf_number == 0:
            counts["NF Active inactive"] += 1
        elif nf_number is not None and 0 < nf_number < 1:
            counts["NF Active positive fraction"] += 1
        elif nf_number == 1:
            counts["NF Active unit value"] += 1
        else:
            counts["NF Active other encoding"] += 1
        if duplicates[start] != 1:
            counts["duplicate elapsed minute"] += 1
            continue
        target = offset + start
        left = bisect_left(htimes, target - 1000)
        right = bisect_right(htimes, target + 1000)
        if right - left != 1 or left in used:
            counts["minute UTC missing or ambiguous"] += 1
            continue
        used.add(left)
        joined.add(start)
        utc, least, flag, heading_session = headings[left]
        if least is None or mean is None:
            counts["missing depth"] += 1
        elif utc >= sonar or flag != "no":
            counts["sonar or unsupported flag"] += 1
        elif session != "Baseline" or heading_session != "Baseline":
            counts["non-baseline session"] += 1
        elif nf not in MISSING | {"false"} and nf_number != 0:
            counts["NF Active or unsupported level"] += 1
            if nf_number is not None and 0 < nf_number < 1:
                counts["NF Active excluded positive fraction"] += 1
            elif nf_number == 1:
                counts["NF Active excluded unit value"] += 1
            else:
                counts["NF Active excluded other encoding"] += 1
        else:
            covered[start] = Minute(least, mean)
            counts["covered minute"] += 1
    return Deployment(offset, anchor, conflict, bad_rc, joined, covered, sorted(set(search)), counts), None


def load():
    events, minutes, headings = (defaultdict(list) for _ in range(3))
    audit_ids, elapsed_ids, heading_ids = set(), set(), set()
    for row in rows(FILES[0]):
        audit_ids.add(row["ind"])
        if row["ind"] in TAGS:
            events[row["ind"]].append((row["label"], millis(row["sfromtot"]), millis(row["GMTtime"]),
                                       millis(row["duration"])))
    for row in rows(FILES[1]):
        elapsed_ids.add(row["ind"])
        start = millis(row["sfromtot"])
        if row["ind"] in TAGS and start is not None and start >= 0:
            minutes[row["ind"]].append((start, number(row["depth_mean"]), row["Session"],
                                        row["NF Active"].strip().lower()))
    for row in rows(FILES[2]):
        heading_ids.add(row["tag"])
        utc = utc_millis(row["start_utc"])
        if row["tag"] in TAGS and utc is not None:
            headings[row["tag"]].append((utc, number(row["least_depth_m"]), row["sonar"], row["session"]))

    deployments, exclusions, dates = {}, {}, {}
    for tag in TAGS:
        if not minutes[tag] or not headings[tag]:
            exclusions[tag] = "missing exact deployment view"
            continue
        h = sorted(headings[tag], key=lambda row: row[0])
        date_start = (h[0][0] - 1000) // DAY
        date_end = (h[-1][0] + MINUTE + 1000) // DAY
        dates[tag] = set(range(date_start, date_end + 1))
        deployment, reason = align(events[tag], minutes[tag], h)
        if deployment is None:
            exclusions[tag] = reason
        else:
            deployments[tag] = deployment

    groups = {}
    remaining = set(dates)
    while remaining:
        group = {min(remaining)}
        while True:
            days = set().union(*(dates[tag] for tag in group))
            known = set().union(*(link for link in LINKS if link & group))
            larger = group | {tag for tag in remaining if dates[tag] & days or tag in known}
            if larger == group:
                break
            group = larger
        key = (min(days), min(group))
        groups.update((tag, key) for tag in group)
        remaining -= group
    common = (audit_ids & elapsed_ids & heading_ids) - {""}
    inventory = {"all_exact_shared": len(common), "planned_candidates": len(TAGS),
                 "inside_cohort": len(common.intersection(TAGS)),
                 "outside_cohort": len(common.difference(TAGS)),
                 "cohort_missing_view": len(set(TAGS) - common)}
    return deployments, groups, exclusions, inventory
