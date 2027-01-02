"""Recount the same Norwegian time intervals in three releases. No sound or locations."""
import csv
import gzip
import hashlib
import io
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copies

EXTRACT = HERE.parent / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
AUDIT = "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHIFTS = (0, -10, 10)
EDGE, CLICK = Decimal(".005"), Decimal(".1")


def verify(path, digest):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"input differs: {path}")


def intervals(rows, unique=True):
    """Stable order within tag. Keep the uncertain buzz as a barrier."""
    seen, previous, first = set(), {}, {}
    for r in sorted(rows, key=lambda x: (x["ind"], Decimal(x["sfromtot"]))):
        tag, t, label = r["ind"], Decimal(r["sfromtot"]), r["label"]
        key = tag, t, label
        if unique and key in seen:
            continue
        seen.add(key)
        if r.get("ExposureType") in copies.SONAR:
            first.setdefault(tag, t)
        after = previous.get(tag) == "BUZZ"
        previous[tag] = label
        if label not in ("RC", "BUZZ"):
            continue
        dur = Decimal(r["duration"])
        kind = label
        if label == "RC" and "ClickN" in r:
            n = Decimal(r["ClickN"])
            kind = "fragment" if n <= 5 or n > 5 * dur else "other"
        yield dict(tag=tag, label=label, start=t, end=t+dur, kind=kind, after=after,
                   bp=r.get("ExposureType") == "BP" and t < first.get(tag, Decimal("Infinity")),
                   original=r.get("label_orig", ""))


def match(left, right, shift):
    """Mark matches in place. Count candidates in both directions before accepting a link."""
    index = defaultdict(list)
    for j, b in enumerate(right):
        index[b["tag"], b["label"]].append((b["start"], j))
    used = Counter()
    for a in left:
        t = a["start"] + shift
        group = index[a["tag"], a["label"]]
        lo = bisect_left(group, (t - EDGE,))
        hi = bisect_right(group, (t + EDGE, len(right)))
        hits = [j for _, j in group[lo:hi] if abs(right[j]["end"] - a["end"] - shift) <= EDGE]
        a["start_only"] = hi > lo and not hits
        a["hits"] = hits
        used.update(hits)
    for a in left:
        hits = a["hits"]
        a["match"] = len(hits) == 1 and used[hits[0]] == 1
        a["ambiguous"] = bool(hits) and not a["match"]
        a["raw"] = right[hits[0]]["original"] if a["match"] else ""


def inventory(name, left, right):
    match(left, right, 0)
    totals = Counter(a["kind"] for a in left)
    found = Counter(a["kind"] for a in left if a["match"])
    print(name, *(f"{k} {found[k]}/{totals[k]}" for k in ("fragment", "other", "BUZZ")))


def transferred(left, right):
    """Post hoc reverse lookup on shared tags. Keep unmatched RC explicitly unknown."""
    tags = {a["tag"] for a in left}
    links = {a["hits"][0]: i for i, a in enumerate(left) if a["match"]}
    for j, b in enumerate(right):
        if b["tag"] in tags and b["label"] == "RC":
            i = links.get(j)
            same_buzz = (i is not None and i > 0 and left[i]["after"] and b["after"]
                         and links.get(j-1) == i-1)
            yield b, left[i]["kind"] if i is not None else "unknown", same_buzz


def reverse_check(left, right):
    result = list(transferred(left, right))
    print("S2648R shared tags: scope n fragment other unknown same-previous-buzz")
    for name, group in (("all", result), ("after", [x for x in result if x[0]["after"]])):
        count = Counter(k for b, k, same in group)
        print(name, len(group), count["fragment"], count["other"], count["unknown"],
              sum(same for b, k, same in group))


def summary(name, group):
    f = [a for a in group if a["kind"] == "fragment"]
    print(name, len(f), sum(a["match"] for a in f), sum(a["start_only"] for a in f),
          sum(a["ambiguous"] for a in f), sum(a["match"] and a["after"] for a in f),
          sum(a["after"] for a in f))


def edge_counts(group, times):
    def hits(a, shift):
        start, end = a["start"] + shift, a["end"] + shift
        i = bisect_left(times, start - CLICK)
        j = bisect_right(times, end + CLICK) - 1
        first = i < len(times) and times[i] <= start + CLICK
        return first, first and j > i and times[j] >= end - CLICK

    covered = [a for a in group if times and times[0] <= a["start"]-10-CLICK and a["end"]+10+CLICK <= times[-1]]
    counts = [[hits(a, shift) for a in covered] for shift in SHIFTS]
    return [len(group), len(covered), *(sum(x[k] for x in c) for k in (0, 1) for c in counts)]


def click_check(path, left):
    verify(path, CLICKS)
    # The pinned file groups rows by tag. Only one list needs to be in memory.
    tags = sorted({a["tag"] for a in left})
    wanted = {f'"{t}"'.encode(): t for t in tags}
    counts = {}
    with open(path, "rb") as stream:
        next(stream)
        for key, block in groupby((line.split() for line in stream), key=lambda r: r[2]):
            if key not in wanted:
                continue
            tag = wanted.pop(key)
            times = sorted({Decimal(r[1].decode()) for r in block})
            for kind in ("fragment", "other"):
                group = [a for a in left if a["tag"] == tag and a["kind"] == kind and a["after"]]
                counts[tag, kind, False] = edge_counts(group, times)
                counts[tag, kind, True] = edge_counts([a for a in group if a["bp"]], times)
            del times
    if wanted:
        raise ValueError("missing S429C tag")
    print("S429C after BUZZ: tag kind total covered start(0,-10,+10) both(0,-10,+10)")
    for pre in (False, True):
        for kind in ("fragment", "other"):
            totals = []
            for tag in tags:
                c = counts[tag, kind, pre]
                if not pre:
                    print(tag, kind, *c)
                totals.append(c)
            print("BP-before" if pre else "all", kind, *map(sum, zip(*totals)))


def inputs(source):
    """Pinned reference tables with duplicates removed, for use by other audits."""
    verify(source, copies.SHA)
    with open(source) as f:
        left = list(intervals(csv.DictReader(f)))
    verify(EXTRACT, AUDIT)
    with gzip.open(EXTRACT, "rt") as f:
        right = list(intervals(csv.DictReader(f)))
    return left, right


def classify(source):
    """Yield each RC on the 15 shared tags, its S299R class and previous-buzz agreement."""
    left, right = inputs(source)
    match(left, right, 0)
    yield from transferred(left, right)


def audit_tables(source):
    left, right = inputs(source)
    inventory("unique", left, right)
    reverse_check(left, right)
    print("fragment counts: group n matched start-only ambiguous matched-after-buzz after-buzz")
    summary("all", left)
    summary("BP-before", [a for a in left if a["bp"]])
    for day in sorted({a["tag"][:-1] for a in left}):
        summary(day, [a for a in left if a["tag"][:-1] == day])
        summary("omit-"+day, [a for a in left if a["tag"][:-1] != day])
    for kind in ("fragment", "other", "BUZZ"):
        print(kind, "label_orig", sorted(Counter(a["raw"] for a in left if a["kind"] == kind and a["match"]).items()))
    # Post hoc: how often does the earlier control fall back inside the preceding buzz?
    for kind in ("fragment", "other"):
        pairs = [(prev, a) for prev, a in zip(left, left[1:]) if a["kind"] == kind and a["after"]]
        inside = sum(prev["start"] <= a["start"]-10 and a["end"]-10 <= prev["end"] for prev, a in pairs)
        print(kind, "both shifted edges inside preceding BUZZ", inside, "of", len(pairs))
    for shift in SHIFTS[1:]:
        match(left, right, shift)
        summary(f"shift{shift:+}", left)
    with open(source) as f:
        raw = list(intervals(csv.DictReader(f), False))
    inventory("raw-left", raw, right)
    summary("raw-left", raw)
    with gzip.open(EXTRACT, "rt") as f:
        inventory("raw-both", raw, list(intervals(csv.DictReader(f), False)))
    head, rows, at = copies.table(source)
    chosen = copies.chosen(rows, at, None)
    for kind in copies.KINDS:
        data = copies.copy(head, rows, at, chosen, kind)
        inventory(kind, list(intervals(csv.DictReader(io.StringIO(data.decode())))), right)
    return left


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: overlap.py Supplement_data.csv [clall.txt]")
    left = audit_tables(sys.argv[1])
    if len(sys.argv) == 3:
        click_check(sys.argv[2], left)
