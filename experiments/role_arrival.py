"""T-395 audit. Do calls with different role labels reach two tags with different arrival differences?

Follows theories/current/role-arrival.md as committed at 693e62a before any count.
Standard library only. Shared calls come from load() and copies() of two_tag_order.py.
Row numbers count the header as row one. Contrasts are in units of 0.1 ms.

    python3 -I experiments/role_arrival.py DIALOGUES.csv               # report and compare with the table
    python3 -I experiments/role_arrival.py DIALOGUES.csv --write       # regenerate the table
    python3 -I experiments/role_arrival.py DIALOGUES.csv --pairs FILE  # also list every qualifying pair
"""
import argparse
import csv
import importlib.util
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, combinations, groupby, product
from pathlib import Path
from statistics import median

_spec = importlib.util.spec_from_file_location("two_tag_order", Path(__file__).with_name("two_tag_order.py"))
assert _spec and _spec.loader
tto = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tto)  # -I keeps this folder off sys.path

TABLE = Path(__file__).with_name("role-arrival-recordings.csv")
WINDOW = 10.0       # seconds between starts on tag A
SECOND_PATH = 1.5   # seconds; same rhythm this close may be one call heard twice
SEPARATED = 20      # a pair is separated above 2.0 ms
SHUFFLES = 10_000
SEED = 20261221
KINDS = ("same", "mixed", "different")
FIELDS = ["date", "tag_a", "tag_b", "rec_a", "rec_b", "calls", "pairs", "different", "different_separated",
          "same", "same_separated", "mixed", "mixed_separated", "max_contrast_ms"]


def shared_calls(path, tolerance=0.001, drop_ambiguous=True):
    """Calls recorded on two tags, grouped by (date, tag A, tag B, REC on A, REC on B)."""
    tags = tto.load(path)
    roles = {r["row"]: r["role"] for rows in tags.values() for r in rows}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        recs = {number: row["REC"] for number, row in enumerate(csv.DictReader(stream), start=2)}
    recordings = defaultdict(list)
    for code in sorted({tag[2:5] for tag in tags}):
        for tag_a, tag_b in combinations(sorted(t for t in tags if t[2:5] == code), 2):
            offset, calls, *_ = tto.copies(tags[tag_a], tags[tag_b], tolerance, drop_ambiguous)
            for call in calls:  # already in order of start on A
                per_click = [b - a - offset for a, b in zip(accumulate(call["gaps_a"], initial=call["t_a"]),
                                                            accumulate(call["gaps_b"], initial=call["t_b"]))]
                key = tto.DATES[code], tag_a, tag_b, recs[call["row_a"]], recs[call["row_b"]]
                recordings[key].append(call | {"label": (roles[call["row_a"]], roles[call["row_b"]]),
                                               "d_median": median(per_click),
                                               "span": max(per_click) - min(per_click)})
    return recordings


def qualifying(calls, window=WINDOW, value="d", adjacent=False, band=(0.0, float("inf")), second_path=True,
               drift=0.0):
    """Pairs of one recording as (i, j, contrast, seconds apart on A). Labels play no part.

    A drift allowance in seconds per second apart is taken off the contrast."""
    found = []
    for i, j in combinations(range(len(calls)), 2):
        p, q = calls[i], calls[j]
        apart = q["t_a"] - p["t_a"]
        if apart > window or not band[0] <= apart < band[1] or (adjacent and j != i + 1):
            continue
        if (second_path and apart <= SECOND_PATH and len(p["gaps_a"]) == len(q["gaps_a"])
                and all(abs(u - v) < 0.002 for u, v in zip(p["gaps_a"], q["gaps_a"]))):
            continue
        found.append((i, j, round(abs(p[value] - q[value]) * 1e4) - round(drift * apart * 1e4), apart))
    return found


def kind(one, two):
    return KINDS[(one[0] != two[0]) + (one[1] != two[1])]


def tally(pairs, labels, threshold=SEPARATED, wearer=True):
    count = Counter()
    for i, j, contrast, _ in pairs:
        if not wearer and "1" in labels[i] + labels[j]:
            continue
        name = kind(labels[i], labels[j])
        count[name] += 1
        count[name + "_separated"] += contrast > threshold
    return count


def shares(count):
    """D, S and G, or None when a group is empty."""
    if not count["different"] or not count["same"]:
        return None
    d = count["different_separated"] / count["different"]
    s = count["same_separated"] / count["same"]
    return d, s, d - s


def analyse(recordings, threshold=SEPARATED, wearer=True, **rule):
    out = []
    for key in sorted(recordings):
        calls = recordings[key]
        pairs = qualifying(calls, **rule)
        labels = [c["label"] for c in calls]
        out.append({"key": key, "calls": calls, "labels": labels, "pairs": pairs,
                    "count": tally(pairs, labels, threshold, wearer),
                    "informative": any(p[2] > threshold for p in pairs)})
    return out


def pool(items):
    total = Counter()
    for item in items:
        total.update(item["count"])
    return total


def null(items, observed, threshold=SEPARATED, wearer=True, rotate=False):
    """p, null means of D and S, and the central 95% of G, moving labels inside each recording."""
    rng = random.Random(SEED)
    at_least, kept = 0, []
    for _ in range(SHUFFLES):
        total = Counter()
        for item in items:
            labels = item["labels"]
            if rotate:
                step = rng.randrange(len(labels))  # zero included: a recording may stay as observed
                moved = labels[step:] + labels[:step]
            else:
                moved = rng.sample(labels, len(labels))
            total.update(tally(item["pairs"], moved, threshold, wearer))
        drawn = shares(total)
        if drawn is None:  # an emptied group counts against the observed score
            at_least += 1
            continue
        kept.append(drawn)
        at_least += drawn[2] >= observed
    gs = sorted(g for _, _, g in kept)
    return ((1 + at_least) / (1 + SHUFFLES), sum(d for d, _, _ in kept) / len(kept),
            sum(s for _, s, _ in kept) / len(kept), gs[len(gs) // 40], gs[-1 - len(gs) // 40])


def rotations(items, threshold=SEPARATED, wearer=True):
    """Every joint cyclic shift of the labels, in exact fractions: (alignments with G at least the observed, all).

    The observed alignment is one of them. An alignment that empties a group counts as at least the observed."""
    keys = ("different_separated", "different", "same_separated", "same")
    per = []
    for item in items:
        labels = item["labels"]
        per.append([[tally(item["pairs"], labels[step:] + labels[:step], threshold, wearer)[k] for k in keys]
                    for step in range(len(labels))])
    # shortcut: walks the whole product of recording lengths, 135,240 here; sample as null() does if it outgrows memory
    gaps = []
    for combo in product(*per):
        apart, different, close, same = map(sum, zip(*combo))
        gaps.append(Fraction(apart, different) - Fraction(close, same) if different and same else None)
    if gaps[0] is None:
        raise ValueError("The observed alignment has no score")
    return sum(g is None or g >= gaps[0] for g in gaps), len(gaps)


def text(count):
    got = shares(count)
    score = "G undefined" if got is None else f"D {got[0]:.3f}, S {got[1]:.3f}, G {got[2]:+.3f}"
    return (f"different {count['different_separated']}/{count['different']}, "
            f"same {count['same_separated']}/{count['same']}, "
            f"mixed {count['mixed_separated']}/{count['mixed']} | {score}")


def scored(items, threshold=SEPARATED, wearer=True, rotate=False):
    """One line for the informative recordings of a rule, with its null."""
    informative = [item for item in items if item["informative"]]
    count = pool(informative)
    got = shares(count)
    if got is None:
        return text(count), count, None
    p, d0, s0, low, high = null(informative, got[2], threshold, wearer, rotate)
    return (f"{text(count)} | null D {d0:.3f}, S {s0:.3f}, G {low:+.3f} to {high:+.3f}, p={p:.4f}"), count, p


def by_date(items):
    dates = defaultdict(list)
    for item in items:
        dates[item["key"][0]].append(item)
    return dates


def verdict(items, p, noisy):
    informative = [item for item in items if item["informative"]]
    count, dates = pool(informative), by_date(informative)
    got = shares(count)
    checks = {"20 pairs of each kind": min(count["different"], count["same"]) >= 20,
              "at most 10% of calls with a click span over 1 ms": noisy <= 0.10}
    if got is None or not all(checks.values()):
        return "inconclusive", checks
    g = got[2]
    big = [shares(pool(group))[2] for group in dates.values()
           if min(pool(group)["different"], pool(group)["same"]) >= 10]
    left = [shares(pool([i for i in informative if i["key"][0] != date])) for date in dates]
    separated = sum(count[k + "_separated"] for k in KINDS) / sum(count[k] for k in KINDS)
    track = {"G at least 0.20": g >= 0.20, "p below 0.01": p < 0.01,
             "two dates with 10 pairs of each kind": len(big) >= 2,
             "G positive on each such date": all(v > 0 for v in big)}
    flat = {"G below 0.10": g < 0.10, "p above 0.05": p > 0.05,
            "10% of pairs separated": separated >= 0.10,
            "G below 0.10 leaving out each date": all(v is not None and v[2] < 0.10 for v in left),
            "informative recordings on two dates": len(dates) >= 2}
    checks |= {f"track: {k}": v for k, v in track.items()} | {f"flat: {k}": v for k, v in flat.items()}
    if all(track.values()):
        return "roles track arrival difference", checks
    if all(flat.values()):
        return "roles do not track arrival difference", checks
    return "inconclusive", checks


def check_method():
    """Two sources 5 ms apart: right labels give G = 1, one label for all gives no score."""
    calls = [{"t_a": 3.0 * k, "gaps_a": [0.1 + 0.05 * k] * 3, "d": 0.005 * (k % 2), "label": (str(k % 2),) * 2}
             for k in range(6)]
    right = analyse({("x",) * 5: calls})
    if shares(pool(right)) != (1.0, 0.0, 1.0) or shares(tally(right[0]["pairs"], [("1", "1")] * 6)) is not None:
        raise ValueError("The score does not recover two labelled sources")
    blocks = analyse({("x",) * 5: [dict(c, d=0.005 * (k > 2), label=(str(int(k > 2)),) * 2)
                                   for k, c in enumerate(calls)]})
    # alternating labels survive every shift; two blocks of three survive only a half turn
    if rotations(right) != (6, 6) or rotations(blocks) != (2, 6):
        raise ValueError("The exact rotation count is wrong")
    print(f"Synthetic check: two sources 5 ms apart give {text(pool(right))}")


def report(recordings):
    items = analyse(recordings)
    calls = [c for item in items for c in item["calls"]]
    noisy = sum(c["span"] > 0.001 for c in calls) / len(calls)
    print("Calls recorded on two tags")
    for (date, tag_a, tag_b), group in ((k, list(g)) for k, g in groupby(items, key=lambda i: i["key"][:3])):
        quiet = sum(not i["informative"] for i in group)
        print(f"  {date} {tag_a}+{tag_b}: {sum(len(i['calls']) for i in group)} calls in {len(group)} recordings, "
              f"{sum(len(i['pairs']) for i in group)} qualifying pairs, {quiet} recordings with no contrast")
    print(f"  All: {len(calls)} calls, {len(items)} recordings, {sum(len(i['pairs']) for i in items)} pairs, "
          f"{sum(not i['informative'] for i in items)} recordings with no contrast, "
          f"{sum(not i['pairs'] for i in items)} of them with no qualifying pair")
    twice = sum(len(i["pairs"]) for i in analyse(recordings, second_path=False)) - sum(len(i["pairs"]) for i in items)
    quiet = [i for i in items if not i["informative"] and i["count"]["different"]]
    print(f"  {twice} pairs set aside as a possible second path. {len(quiet)} recordings with no contrast hold "
          f"{sum(i['count']['different'] for i in quiet)} different-role pairs, at most "
          f"{max(p[2] for i in quiet for p in i['pairs']) / 10:.1f} ms apart")
    print(f"  Click-by-click span over 1 ms in {sum(c['span'] > 0.001 for c in calls)}/{len(calls)} calls "
          f"({noisy:.1%}), median span {1000 * median(c['span'] for c in calls):.3f} ms")
    print("By recording (* informative)")
    for item in items:
        date, _, _, rec_a, rec_b = item["key"]
        top = max((p[2] for p in item["pairs"]), default=0) / 10
        print(f"  {'*' if item['informative'] else ' '} {date} {rec_a} {rec_b}: {len(item['calls'])} calls, "
              f"{len(item['pairs'])} pairs, largest contrast {top:.1f} ms | {text(item['count'])}")
    print("Planned score on informative recordings")
    informative = [item for item in items if item["informative"]]
    for date, group in sorted(by_date(informative).items()):
        print(f"  {date}{' (later)' if date in tto.LATER else ''}: {len(group)} recordings | {text(pool(group))}")
    for name, later in (("development dates", False), ("later dates", True)):
        print(f"  {name}: {scored([i for i in items if (i['key'][0] in tto.LATER) == later])[0]}")
    line, count, p = scored(items)
    print(f"  all dates: {line}")
    separated = sum(count[k + "_separated"] for k in KINDS)
    print(f"  Separated among all qualifying pairs there: {separated}/{sum(count[k] for k in KINDS)}")
    decision, checks = verdict(items, p, noisy)
    print(f"Decision rule: {decision}")
    for name, passed in checks.items():
        print(f"  {'yes' if passed else 'no '} {name}")
    print("Same-role pairs separated by more than 2 ms (rows on A and B of the earlier, then the later call)")
    for item in informative:
        for i, j, contrast, apart in item["pairs"]:
            if contrast > SEPARATED and kind(item["labels"][i], item["labels"][j]) == "same":
                p, q = item["calls"][i], item["calls"][j]
                print(f"  {item['key'][0]} {item['key'][3]} {item['key'][4]}: rows {p['row_a']}/{p['row_b']} and "
                      f"{q['row_a']}/{q['row_b']}, roles {'/'.join(item['labels'][i])}, "
                      f"{contrast / 10:.1f} ms, {apart:.2f} s apart")
    near = Counter(kind(item["labels"][i], item["labels"][j])
                   for item in informative for i, j, contrast, _ in item["pairs"] if contrast <= 10)
    print(f"  For scale, pairs within 1.0 ms there: different {near['different']}, same {near['same']}, "
          f"mixed {near['mixed']}")
    return items


def planned_checks(path, recordings, items):
    print("Planned checks (informative recordings are redrawn for each rule)")
    for name, rule in (("1 ms", {"threshold": 10}), ("5 ms", {"threshold": 50}), ("window 1.5 s", {"window": 1.5}),
                       ("window 5 s", {"window": 5.0}), ("window 30 s", {"window": 30.0}),
                       ("under 2 s apart", {"band": (0.0, 2.0)}), ("2 to 5 s apart", {"band": (2.0, 5.0)}),
                       ("5 to 10 s apart", {"band": (5.0, float("inf"))}), ("adjacent calls", {"adjacent": True}),
                       ("median over clicks", {"value": "d_median"}),
                       ("neither call has role 1", {"wearer": False})):
        found = analyse(recordings, **rule)
        print(f"  {name}: {scored(found, rule.get('threshold', SEPARATED), rule.get('wearer', True))[0]}")
    loose = analyse(shared_calls(path, tolerance=0.002, drop_ambiguous=False))
    print(f"  copy rule 2 ms, ambiguous rows kept ({sum(len(i['calls']) for i in loose)} calls): {scored(loose)[0]}")
    print(f"  rotation instead of shuffle: {scored(items, rotate=True)[0]}")
    reach, every = rotations([item for item in items if item["informative"]])
    print(f"  every joint rotation counted exactly, added after the planned count: {reach} of {every} alignments "
          f"reach the observed gap, p={reach / every:.4f}")
    for date in sorted(by_date(items)):
        print(f"  leaving out {date}: {scored([i for i in items if i['key'][0] != date])[0]}")
    print(f"  all recordings, with or without contrast: {text(pool(items))}")
    print("Added after the planned count, not part of the rule: a 0.5 ms contrast")
    fine = analyse(recordings, threshold=5)
    print(f"  all dates, {sum(i['informative'] for i in fine)} informative recordings: {scored(fine, 5)[0]}")
    for date, group in sorted(by_date([i for i in fine if i["informative"]]).items()):
        print(f"  {date}: {len(group)} recordings | {text(pool(group))}")
    print(f"  leaving out 2015-04-01: {scored([i for i in fine if i['key'][0] != '2015-04-01'], 5)[0]}")
    print("Added after the planned count: the tag motion allowance of #81, 2 ms plus 6 ms per second apart")
    moving = analyse(recordings, drift=tto.DRIFT)
    print(f"  recordings with a pair beyond it: {sum(i['informative'] for i in moving)} | {text(pool(moving))}")
    for item in moving:
        for i, j, beyond, apart in item["pairs"]:
            if beyond > SEPARATED:
                p, q = item["calls"][i], item["calls"][j]
                print(f"  {item['key'][0]} rows {p['row_a']}/{p['row_b']} and {q['row_a']}/{q['row_b']}: "
                      f"{kind(item['labels'][i], item['labels'][j])}, {apart:.2f} s apart, "
                      f"{(beyond - SEPARATED) / 10:.1f} ms beyond the allowance")


def label_groups(items):
    """Arrival difference by label in the recordings with contrast."""
    print("Added after the maintainer's review, a post hoc description: arrival difference by label")
    for item in items:
        if not item["informative"]:
            continue
        calls = item["calls"]
        paired = {k for i, j, _, _ in item["pairs"] for k in (i, j)}
        starts, joined = [c["t_a"] for c in calls], [calls[k]["t_a"] for k in paired]
        print(f"  {item['key'][0]} {item['key'][3]}: {len(calls)} calls over {max(starts) - min(starts):.1f} s, "
              f"{len(paired)} of them in a qualifying pair over {max(joined) - min(joined):.1f} s")
        for label in sorted(set(item["labels"])):
            every = [c["d"] * 1e3 for c in calls if c["label"] == label]
            inside = [c["d"] * 1e3 for k, c in enumerate(calls) if c["label"] == label and k in paired]
            print(f"    role {label[0]} on A and {label[1]} on B: {len(every)} calls, median {median(every):+.1f} ms, "
                  f"range {max(every) - min(every):.1f} ms | in pairs {len(inside)}, "
                  f"range {max(inside, default=0) - min(inside, default=0):.1f} ms")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("--write", action="store_true", help="regenerate the derived table")
    parser.add_argument("--pairs", type=Path, help="write every qualifying pair to this file")
    args = parser.parse_args()
    check_method()
    shared = shared_calls(args.dialogues)
    scored_items = report(shared)
    planned_checks(args.dialogues, shared, scored_items)
    label_groups(scored_items)
    table = [dict(zip(FIELDS, map(str, (
        *item["key"], len(item["calls"]), len(item["pairs"]),
        *(item["count"][k + tail] for k in ("different", "same", "mixed") for tail in ("", "_separated")),
        f"{max((p[2] for p in item['pairs']), default=0) / 10:.1f}")))) for item in scored_items]
    if args.pairs:
        with args.pairs.open("w", encoding="utf-8") as handle:
            for item in scored_items:
                for i, j, contrast, _ in item["pairs"]:
                    p, q = item["calls"][i], item["calls"][j]
                    print(*item["key"][1:], p["row_a"], p["row_b"], q["row_a"], q["row_b"], contrast,
                          kind(item["labels"][i], item["labels"][j]), sep="\t", file=handle)
    if args.write:
        with TABLE.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    else:
        with TABLE.open(newline="", encoding="utf-8") as handle:
            if list(csv.DictReader(handle)) != table:
                raise SystemExit("The derived table no longer matches the source rows")
        print(f"The {len(table)} recordings match {TABLE.name}.")
