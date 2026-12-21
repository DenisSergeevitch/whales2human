"""T02 two-tag check. Had the first call's opening gap arrived before a close second start?

Follows theories/current/two-tag-order.md as committed before any count.
Standard library only. Row numbers count the header as row one.

    python3 -I experiments/two_tag_order.py DIALOGUES.csv            # report and compare with the table
    python3 -I experiments/two_tag_order.py DIALOGUES.csv --write    # regenerate the table
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import accumulate, combinations, pairwise
from math import comb
from pathlib import Path

TABLE = Path(__file__).with_name("two-tag-starts.csv")
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29", "061": "2015-03-02",
         "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31", "091": "2015-04-01",
         "097": "2015-04-07", "100": "2015-04-10", "115": "2016-04-24", "133": "2016-05-12",
         "134": "2016-05-13"}
LATER = {"2015-04-01", "2015-04-07", "2015-04-10", "2016-04-24", "2016-05-12", "2016-05-13"}
WINDOW = 1.5   # seconds between starts, from W03
EDGE = 0.001   # seconds; closer than this to a boundary is unresolved
MIN_SPAN = 0.002
DRIFT = 0.006
FIELDS = ["date", "tag_a", "tag_b", "x_row_a", "x_row_b", "y_row_a", "y_row_b",
          "s_a_ms", "s_b_ms", "first_gap_ms", "d_diff_ms", "adjacent", "class", "abstained"]
W03_ROWS = {1990, 1991}


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Row numbers refer to the S01 release pinned in SOURCES.md")
    tags = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), start=2):
            n = int(row["nClicks"])
            tags[row["REC"][:6]].append({
                "row": number, "t": float(row["TsTo"]), "role": row["Whale"],
                "gaps": [float(row[f"ICI{k}"]) for k in range(1, n)]})
    return tags


def copies(a_rows, b_rows, tolerance, drop_ambiguous):
    """Estimate the offset before checking two displaced copies of that window."""
    close = [(a, b) for a in a_rows for b in b_rows
             if len(a["gaps"]) == len(b["gaps"]) >= 3
             and all(abs(p - q) < tolerance for p, q in zip(a["gaps"], b["gaps"]))]
    if not close:
        return None, [], 0, 0, ()
    offset, shared = Counter(round(b["t"] - a["t"]) for a, b in close).most_common(1)[0]
    if shared < 5:
        return offset, [], 0, shared, ()
    decoys = tuple(sum(abs(b["t"] - a["t"] - offset - shift) <= WINDOW for a, b in close)
                   for shift in (-30, 30))
    near = [(a, b) for a, b in close if abs(b["t"] - a["t"] - offset) <= WINDOW]
    per_a = Counter(a["row"] for a, _ in near)
    per_b = Counter(b["row"] for _, b in near)
    if drop_ambiguous:
        kept = [(a, b) for a, b in near if per_a[a["row"]] == per_b[b["row"]] == 1]
        dropped = len({a["row"] for a, _ in near}) + len({b["row"] for _, b in near}) - 2 * len(kept)
    else:  # sensitivity only: best gap agreement first, each row used once
        kept, used_a, used_b = [], set(), set()
        for a, b in sorted(near, key=lambda ab: sum(abs(p - q) for p, q in zip(ab[0]["gaps"], ab[1]["gaps"]))):
            if a["row"] not in used_a and b["row"] not in used_b:
                kept.append((a, b))
                used_a.add(a["row"])
                used_b.add(b["row"])
        dropped = 0
    calls = [{"row_a": a["row"], "row_b": b["row"], "t_a": a["t"], "t_b": b["t"],
              "gaps_a": a["gaps"], "gaps_b": b["gaps"], "d": b["t"] - a["t"] - offset}
             for a, b in kept]
    return offset, sorted(calls, key=lambda c: c["t_a"]), dropped, shared, decoys


def classify(p, q, s_a, s_b):
    """Return (class, x, y, s_a, s_b, first gap of x on the deciding tag)."""
    if s_a >= EDGE and s_b >= EDGE:
        x, y = p, q
    elif s_a <= -EDGE and s_b <= -EDGE:
        x, y, s_a, s_b = q, p, -s_a, -s_b
    elif abs(s_a) >= EDGE and abs(s_b) >= EDGE:
        # The tags disagree. Call x the one that tag A heard first.
        if s_a < 0:
            p, q, s_a, s_b = q, p, -s_a, -s_b
        return "disagreement", p, q, s_a, s_b, p["gaps_a"][0]
    else:
        return "unresolved", p, q, s_a, s_b, p["gaps_a"][0]
    s, gap = min((s_a, x["gaps_a"][0]), (s_b, x["gaps_b"][0]))
    if abs(s - gap) < EDGE or abs(s - 2 * gap) < EDGE:
        return "unresolved", x, y, s_a, s_b, gap
    label = "inside" if s < gap else "after" if s < 2 * gap else "later"
    return label, x, y, s_a, s_b, gap


def separated(span, a, b):
    return span >= MIN_SPAN + DRIFT * max(abs(a), abs(b))


def lag_reference(p, q):
    """Lengths of admissible signed-lag intervals for this pair, in seconds."""
    delta = q["d"] - p["d"]
    limit = (abs(delta) - MIN_SPAN) / DRIFT
    # A lag t on A gives t + delta on B. The shorter absolute lag switches here.
    cuts = {-delta / 2}
    for shift, key in ((0, "gaps_a"), (delta, "gaps_b")):
        bounds = {0, EDGE, WINDOW, limit}
        for call in (p, q):
            gap = call[key][0]
            for boundary in (gap, 2 * gap):
                bounds.update((boundary - EDGE, boundary + EDGE))
        cuts.update(sign * point - shift for point in bounds for sign in (-1, 1))
    length = Counter()
    for left, right in pairwise(sorted(cuts)):
        a = (left + right) / 2
        b = a + delta
        if min(abs(a), abs(b)) > WINDOW or not separated(abs(delta), a, b):
            continue
        label = classify(p, q, a, b)[0]
        if label != "unresolved":
            length[label] += right - left
    return length


def conditional(pairs):
    """Expected inside or reversed count, expected I given I+J, and two-sided tail."""
    expected = inside = 0.0
    observed = 0
    mass = [1.0]
    for pair in pairs:
        if pair["class"] == "unresolved":
            continue
        lengths = pair["lengths"]
        expected += (lengths["inside"] + lengths["disagreement"]) / lengths.total()
        if pair["class"] not in ("inside", "after"):
            continue
        prob = lengths["inside"] / (lengths["inside"] + lengths["after"])
        inside += prob
        observed += pair["class"] == "inside"
        mass = [u * (1 - prob) + v * prob for u, v in zip(mass + [0], [0] + mass)]
    tail = min(1.0, 2 * min(sum(mass[:observed + 1]), sum(mass[observed:])))
    return expected, inside, tail


def analyse(tags, tolerance=0.001, drop_ambiguous=True, *, dates=DATES):
    pairs, notes = [], []
    codes = sorted({tag[2:5] for tag in tags})
    for code in codes:
        for tag_a, tag_b in combinations(sorted(t for t in tags if t[2:5] == code), 2):
            offset, calls, dropped, shared, decoys = copies(
                tags[tag_a], tags[tag_b], tolerance, drop_ambiguous)
            if not calls:
                notes.append(f"  {tag_a}+{tag_b} excluded: {shared} at the peak offset")
                continue
            starts = {tag_a: sorted(r["t"] for r in tags[tag_a]), tag_b: sorted(r["t"] for r in tags[tag_b])}
            before = len(pairs)
            for p, q in combinations(calls, 2):
                a, b = q["t_a"] - p["t_a"], q["t_b"] - p["t_b"]
                if min(abs(a), abs(b)) > WINDOW:
                    continue
                abstained = ""
                span = abs(p["d"] - q["d"])
                if not separated(span, a, b):
                    abstained = "small lag contrast"
                if len(p["gaps_a"]) == len(q["gaps_a"]) and all(
                        abs(u - v) < 0.002 for u, v in zip(p["gaps_a"], q["gaps_a"])):
                    abstained = "same rhythm"
                label, x, y, s_a, s_b, gap = classify(p, q, a, b)
                between = any(
                    any(min(u, v) < t < max(u, v) for t in starts[tag])
                    for tag, u, v in ((tag_a, x["t_a"], y["t_a"]), (tag_b, x["t_b"], y["t_b"])))
                pairs.append({
                    "date": dates[code], "tag_a": tag_a, "tag_b": tag_b,
                    "x_row_a": x["row_a"], "x_row_b": x["row_b"], "y_row_a": y["row_a"], "y_row_b": y["row_b"],
                    "s_a_ms": f"{1000 * s_a:.1f}", "s_b_ms": f"{1000 * s_b:.1f}",
                    "first_gap_ms": f"{1000 * gap:.1f}", "d_diff_ms": f"{1000 * span:.1f}",
                    "adjacent": int(not between), "class": label, "abstained": abstained,
                    "lengths": None if abstained else lag_reference(p, q),
                    "short": max(abs(s_a), abs(s_b)) <= 0.120,
                    "short_reference": max(0, 0.240 - span) / (2 * WINDOW + span),
                    # chance of a disagreement or an inside start if no lag were preferred
                    "chance": (sum(x["gaps_a"][:1] + x["gaps_b"][:1] + y["gaps_a"][:1] + y["gaps_b"][:1]) / 2 + span)
                              / (2 * WINDOW + span)})
            removed = Counter(p["abstained"] for p in pairs[before:] if p["abstained"])
            clicks = sum(len(c["gaps_a"]) + 1 for c in calls)
            notes.append(f"  {tag_a}+{tag_b} {dates[code]}: offset {offset} s, {len(calls)} calls "
                         f"({clicks} clicks), {dropped} rows ambiguous, {len(pairs) - before} close pairs, "
                         f"abstained {dict(removed)}, matches at -30/+30 s: {decoys}")
    return pairs, notes


def two_sided(i, j):
    n, low = i + j, min(i, j)
    return min(1.0, 2 * sum(comb(n, k) for k in range(low + 1)) / 2 ** n) if n else 1.0


def tally(pairs):
    return Counter(p["class"] for p in pairs)


def line(label, pairs, *, screened=True):
    c = tally(pairs)
    scored = [p for p in pairs if p["class"] != "unresolved"]
    extra = ""
    if screened:
        expected, inside, tail = conditional(scored)
        extra = (f" | screened uniform lag: inside+reversed expected {expected:.4f}, "
                 f"I expected within I+J {inside:.4f}, p={tail:.4f}")
    return (f"  {label}: disagreement {c['disagreement']}, inside {c['inside']}, after {c['after']}, "
            f"later {c['later']}, unresolved {c['unresolved']} | "
            f"disagreement+inside {c['disagreement'] + c['inside']} vs {sum(p['chance'] for p in scored):.2f} "
            f"unfiltered | original I vs J p={two_sided(c['inside'], c['after']):.4f}{extra}")


def verdict(pairs):
    c = tally(pairs)
    if c["inside"] + c["after"] < 20:
        return "inconclusive, fewer than 20 pairs inside or just after the gap"
    big = []
    for date in {p["date"] for p in pairs}:
        group = [p for p in pairs if p["date"] == date]
        counts = tally(group)
        i, j = counts["inside"], counts["after"]
        if i + j >= 10:
            big.append((i, j, conditional(group)[1]))
    strong = (len(big) >= 2 and two_sided(c["inside"], c["after"]) < 0.01
              and conditional(pairs)[2] < 0.01)
    if strong and all(i > max(j, expected) for i, j, expected in big):
        return "shared timing supported"
    if strong and all(i < min(j, expected) for i, j, expected in big):
        return "reactive entry supported"
    return "inconclusive"


def check_reference():
    """A narrow source allowance alone can put every eligible lag inside."""
    p = {"d": 0, "gaps_a": [0.1, 0.12, 0.14], "gaps_b": [0.1, 0.12, 0.14]}
    q = {"d": 0.0022, "gaps_a": [0.1, 0.16, 0.18], "gaps_b": [0.1, 0.16, 0.18]}
    lengths = lag_reference(p, q)
    cases = [{"date": i // 10, "class": "inside", "lengths": lengths} for i in range(20)]
    if lengths["after"] or conditional(cases)[2] != 1 or verdict(cases) != "inconclusive":
        raise ValueError("The lag screen alone produced apparent support for shared timing")
    print("Synthetic check: 20 inside, 0 after, screened expectation 20 of 20, inconclusive")


def audit(tags, close):
    rows = {r["row"]: r for group in tags.values() for r in group}
    print(f"S01: {len(rows)} rows, {sum(len(r['gaps']) + 1 for r in rows.values())} click marks")
    roles = overlaps = 0
    for p in close:
        views = [(rows[p[f"x_row_{k}"]], rows[p[f"y_row_{k}"]]) for k in "ab"]
        roles += all(x["role"] != y["role"] for x, y in views)
        overlaps += all(x["t"] + sum(x["gaps"]) > y["t"] for x, y in views)
        if p["abstained"]:
            continue
        for x, y in views:
            margin = 1000 * (y["t"] - x["t"] - x["gaps"][0])
            print(f"  Rows {x['row']}/{y['row']}: Y start minus X click two {margin:.3f} ms")
        for a, b in zip(*views):
            drift = [1000 * (v - u) for u, v in zip(accumulate(a["gaps"], initial=0),
                                                    accumulate(b["gaps"], initial=0))]
            print(f"  Rows {a['row']}/{b['row']}: change in B minus A since click one (ms)",
                  *(f"{v:.4f}" for v in drift))
    print(f"Both views: {roles} pairs with different role labels, {overlaps} overlapping pairs")
    print(f"At most 120 ms on both tags: {sum(p['short'] for p in close)} vs "
          f"{sum(p['short_reference'] for p in close):.2f} with no preferred lag")


def report(close, notes):
    pairs = [p for p in close if not p["abstained"]]
    print("Calls recorded on two tags")
    print("\n".join(notes))
    print("Planned count after the source screen")
    for date in sorted({p["date"] for p in pairs}):
        print(line(date + (" (later)" if date in LATER else ""), [p for p in pairs if p["date"] == date]))
    print(line("development dates", [p for p in pairs if p["date"] not in LATER]))
    print(line("later dates", [p for p in pairs if p["date"] in LATER]))
    print(line("all dates", pairs))
    print(f"Decision rule: {verdict(pairs)}")
    print("Planned checks")
    print(line("adjacent pairs only", [p for p in pairs if p["adjacent"]]))
    print(line("without W03 rows 1990/1991", [p for p in pairs if {p["x_row_a"], p["y_row_a"]} != W03_ROWS]))
    for date in sorted({p["date"] for p in close}):
        rest = [p for p in pairs if p["date"] != date]
        print(line(f"leaving out {date}", rest) + f" | {verdict(rest)}")
    print("Disagreements between tags (x is first on tag A, y is first on tag B)")
    for p in pairs:
        if p["class"] == "disagreement":
            print(f"  {p['date']} {p['tag_a']} rows {p['x_row_a']},{p['y_row_a']} / {p['tag_b']} rows "
                  f"{p['x_row_b']},{p['y_row_b']}: y after x by {p['s_a_ms']} ms on A and {p['s_b_ms']} ms on B")
    print("Exploratory, added after the planned count: every close pair, sources not separated")
    kept = [p for p in close if p["abstained"] != "same rhythm"]
    for date in sorted({p["date"] for p in kept}):
        print(line(date, [p for p in kept if p["date"] == date], screened=False))
    print(line("all dates", kept, screened=False))
    print(line("arrival differences at least 2 ms apart",
               [p for p in kept if float(p["d_diff_ms"]) >= 2], screened=False))
    spread = [abs(float(p["s_a_ms"]) - float(p["s_b_ms"])) for p in close]
    print(f"  The two tags' lags differ by under 1 ms in {sum(v < 1 for v in spread)}/{len(close)} close pairs, "
          f"at most {max(spread):.1f} ms. Tags disagreeing on order: "
          f"{sum(p['class'] == 'disagreement' for p in close)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--write", action="store_true", help="regenerate the derived table")
    args = parser.parse_args()
    check_reference()
    tags = load(args.dialogues)
    found, lines = analyse(tags)
    report(found, lines)
    audit(tags, found)
    loose = [p for p in analyse(tags, tolerance=0.002, drop_ambiguous=False)[0] if not p["abstained"]]
    print(line("Planned check, copy rule loosened to 2 ms and ambiguous rows kept", loose) + f" | {verdict(loose)}")
    table = [{k: str(p[k]) for k in FIELDS} for p in found]
    if args.write:
        with TABLE.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    else:
        with TABLE.open(newline="", encoding="utf-8") as handle:
            if list(csv.DictReader(handle)) != table:
                raise SystemExit("The derived table no longer matches the source rows")
        print(f"The {len(table)} close pairs match {TABLE.name}.")
