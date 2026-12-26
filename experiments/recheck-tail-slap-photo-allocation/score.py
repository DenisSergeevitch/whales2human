"""Recount T-2890 and compare recorded photo coverage. Python 3, standard library."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from random import Random
from statistics import mean, median, quantiles
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
SPLASH = set("LOB|LOBTAIL|F - LOB|F- LOB|FCLOB|BREACH|JAW OPEN BREACH".split("|"))
QUIET = set("SF|RSF|LSF|NNSF|FCSF|ESCSF|SFSF|NNSFFCSF|D SF|D/SF|FCRSF|SF?|SIDE|HEAD|HEADS|HEAD??|D HEAD|CALF HEAD|FCHEAD|SPYHOP|ROLL|NNROLL|FCROLL".split("|"))
CUE = SPLASH | QUIET
DIVE = set("F|NNF|ESCF|FF|ESF|SLOWF|NN1F|NN2F|FFF|NNF FCF|NNFFCF".split("|"))
ADULT = {"A", "AA", "M", "MA"}
DORSAL = {"LD", "RD"}
UNKNOWN = {"", "0", "UNID", "9999"}
EPOCH = date(1899, 12, 30)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
KINDS = ("dive", "dorsal", "other", "missing")
MEASURES = ("dorsal", "dive", "actor", "any_photo", "first_dive",
            "first_dorsal", "first_other", "first_missing", "actor_seconds",
            "recipient_seconds", "other_seconds", "unknown_rows")


@dataclass(frozen=True)
class Row:
    second: int
    whale: str
    part: str
    age: str
    cluster: str
    locator: int


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S1645B workbook digest differs from the plan")
    with ZipFile(path) as book:
        strings = ["".join(node.text or "" for node in entry.iter(NS + "t"))
                   for entry in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        xml = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    columns = None
    days = defaultdict(list)
    for row in xml.iter(NS + "row"):
        cells = {}
        for cell in row:
            value = cell.findtext(NS + "v")
            if value is not None:
                col = cell.attrib["r"].rstrip("0123456789")
                cells[col] = strings[int(value)] if cell.get("t") == "s" else value
        if columns is None:
            columns = {label: col for col, label in cells.items()}
            continue
        second = round(float(cells[columns["DateTime"]]) * 86400)
        f = lambda label: cells.get(columns[label], "").strip()
        days[second // 86400].append(Row(second % 86400, f("IDN"), f("Part").upper(),
                                         f("Class").upper(), f("Cluster"), int(row.attrib["r"])))
    return {d: Day(rows) for d, rows in sorted(days.items())}


class Day:
    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda r: r.second)
        self.times = [r.second for r in self.rows]
        last = {}
        self.legacy_dives = []
        for row in self.rows:
            if row.age in ADULT and row.part in DIVE:
                name = "?" + row.cluster if row.whale in {"", "0", "UNID"} else row.whale
                if row.second - last.get(name, -100) > 20:
                    self.legacy_dives.append((row.second, name))
                last[name] = row.second

    def window(self, start, end, include_start=False, include_end=True):
        left = bisect_left if include_start else bisect_right
        right = bisect_right if include_end else bisect_left
        return self.rows[left(self.times, start):right(self.times, end)]

    def watched(self, t):
        i = bisect_left(self.times, t)
        return i > 0 and self.times[i - 1] >= t - 900

    def chains(self, codes):
        groups = []
        for row in self.rows:
            if row.part in codes:
                if not groups or row.second > groups[-1][-1].second + 900:
                    groups.append([])
                groups[-1].append(row)
        return groups

    def old_count(self, t, start, end, exclude):
        return len({name for time, name in self.legacy_dives
                    if t + start < time <= t + end and name not in exclude})


def away(t, splash):
    return not any(b[0].second <= t + 900 and b[-1].second >= t - 900 for b in splash)


def original(days):
    opportunities = []
    grids = {}
    for day, log in days.items():
        splash = log.chains(SPLASH)
        for kind, bouts in (("splash", splash), ("quiet", log.chains(QUIET))):
            opportunities.extend((day, kind, b) for b in bouts if log.watched(b[0].second)
                                 and (kind == "splash" or away(b[0].second, splash)))
        if any(log.watched(b[0].second) for b in splash):
            grids[day] = [t for t in range(log.times[0] + 60, log.times[-1], 60)
                          if log.watched(t) and away(t, splash)]
    return opportunities, grids


def actor_at(bout):
    first = [r for r in bout if r.second == bout[0].second]
    names = {r.whale for r in first}
    clusters = {r.cluster for r in first}
    if len(names) == 1 and not names & UNKNOWN and len(clusters) == 1:
        return first[0]
    return None


def legacy(days, opportunities, grids, horizon, initial_actor=False, named_only=False):
    strata = defaultdict(list)
    chance = []
    for day, kind, b in opportunities:
        log, t = days[day], b[0].second
        actor = actor_at(b)
        if (initial_actor or named_only) and actor is None:
            continue
        excluded = {actor.whale} if initial_actor else {r.whale for r in b}
        before = bool(log.old_count(t, -horizon - 1, -1, excluded))
        after = log.old_count(t, 0, horizon, excluded)
        strata[before].append((kind, after))
        if kind == "splash":
            minute_exclusion = excluded if initial_actor else set()
            controls = [log.old_count(m, 0, horizon, minute_exclusion) for m in grids[day]
                        if bool(log.old_count(m, -horizon - 1, -1, minute_exclusion)) == before]
            if len(controls) >= 20:
                chance.append((after, mean(controls)))
    seen = sum(n for pool in strata.values() for kind, n in pool if kind == "splash")
    pooled = sum(sum(kind == "splash" for kind, _ in pool) * mean(n for _, n in pool)
                 for pool in strata.values())
    quiet = sum(sum(kind == "splash" for kind, _ in pool)
                * mean(n for kind, n in pool if kind == "quiet")
                for pool in strata.values() if any(kind == "quiet" for kind, _ in pool))
    print(f"legacy {horizon}s initial_actor={initial_actor} named_only={named_only}: {seen} vs pooled {pooled:.3f}, "
          f"quiet-only {quiet:.3f}; chance n={len(chance)} "
          f"{sum(a for a, _ in chance)} vs {sum(b for _, b in chance):.3f}")


def cut(log, t, actor, broad=False, lag=0):
    pre = log.window(t + lag - 300, t + lag, True, False)
    ambiguous = {r.whale for r in log.window(t, t, True) if r.part in CUE}
    eligible = {}
    for row in pre:
        if row.whale in UNKNOWN or row.whale == actor.whale:
            continue
        if row.part in DORSAL and row.age in ADULT and row.whale not in ambiguous:
            if broad or (actor.cluster and row.cluster == actor.cluster):
                eligible[row.whale] = row.locator
        elif row.part in DIVE:
            eligible.pop(row.whale, None)
    for row in log.window(t + lag, t + lag, True):
        if row.part in DIVE:
            eligible.pop(row.whale, None)
    prior = any(r.part in DIVE and r.age in ADULT and r.whale != actor.whale for r in pre)
    return eligible, (actor.age in ADULT, len(eligible) > 1, prior), pre


def check_cutoff(days, events):
    """Deleting every post-anchor photograph cannot change the observed roster."""
    checked = 0
    for day, _, bout in events:
        actor = actor_at(bout)
        if actor is None:
            continue
        log, t = days[day], actor.second
        truncated = Day(log.rows[:bisect_right(log.times, t)])
        if cut(log, t, actor) != cut(truncated, t, actor):
            raise AssertionError("later photographs changed a fixed opportunity roster")
        checked += 1
    print(f"Fixed opportunities passing future-row deletion check: {checked}")


def documented(pre, actor):
    return any(r.whale == actor.whale and r.cluster == actor.cluster for r in pre)


def measure(log, t, actor, eligible, start, end, lag=0):
    rows = log.window(t + start + lag, t + end + lag)
    marks = defaultdict(list)
    named = set()
    for r in rows:
        if r.whale in eligible:
            k = "dive" if r.part in DIVE and r.age in ADULT else "dorsal" if r.part in DORSAL else "other"
            marks[r.whale].append((r.second, KINDS.index(k), r.locator))
        if r.whale not in UNKNOWN and r.part not in CUE:
            named.add((r.whale, r.second))
    first = Counter()
    dorsal, dives, ties = 0, 0, 0
    cases = {}
    for name, pre_locator in eligible.items():
        found = marks[name]
        if found:
            first_time, kind, _ = min(found)
            first[KINDS[kind]] += 1
            ties += len({k for ts, k, _ in found if ts == first_time}) > 1
        else:
            first["missing"] += 1
        dorsal += any(k == 1 for _, k, _ in found)
        dives += any(k == 0 for _, k, _ in found)
        cases[name] = [pre_locator, [row for _, _, row in found]]
    n = len(eligible)
    counts = (dorsal, dives, *(first[k] for k in KINDS))
    actor_seconds = sum(name == actor.whale for name, _ in named)
    recipient_seconds = sum(name in eligible for name, _ in named)
    metrics = (dorsal / n, dives / n, bool(actor_seconds), bool(rows),
               *(first[k] / n for k in KINDS), actor_seconds, recipient_seconds,
               len(named) - actor_seconds - recipient_seconds,
               sum(r.whale in UNKNOWN for r in rows))
    return metrics, counts, ties, cases


def cohort(days, opportunities, grids, broad=False, lag=0, start=0, end=300, chances=False):
    records, pairs, cases = [], [], []
    rejected = Counter()
    for day, kind, bout in opportunities:
        log, t = days[day], bout[0].second
        actor = actor_at(bout)
        if actor is None:
            rejected[kind, "ambiguous actor"] += 1
            continue
        if not broad and not actor.cluster:
            rejected[kind, "no cluster"] += 1
            continue
        roster, stratum, pre = cut(log, t, actor, broad, lag)
        if not roster:
            rejected[kind, "empty roster"] += 1
            continue
        metrics, counts, ties, hits = measure(log, t, actor, roster, start, end, lag)
        later_actors = {r.whale for r in bout if r.second > t} & roster.keys()
        record = (day, kind, stratum, metrics)
        records.append(record)
        item = dict(day=str(EPOCH + timedelta(days=day)), kind=kind, row=actor.locator,
                    t=t, stratum=stratum, subtype=actor.part, size=len(roster),
                    pre_seconds=len({(r.whale, r.second) for r in pre if r.whale not in UNKNOWN}),
                    counts=counts, ties=ties, later_actors=sorted(later_actors), cases=hits)
        cases.append(item)
        if not chances or kind != "splash":
            continue
        exclusion = {r.whale for r in bout}
        original_before = bool(log.old_count(t, -301, -1, exclusion))
        original_pool = [m for m in grids[day]
                         if bool(log.old_count(m, -301, -1, set())) == original_before]
        item["legacy_minutes"] = len(original_pool)
        if not documented(pre, actor):
            rejected[kind, "chance: actual actor not documented before cue"] += 1
            continue
        controls = []
        for minute in grids[day]:
            other, layer, history = cut(log, minute, actor, broad, lag)
            if other and layer == stratum and documented(history, actor):
                controls.append(measure(log, minute, actor, other, start, end, lag)[0])
        item["new_minutes"] = len(controls)
        if not controls:
            rejected[kind, "chance: no matching minute"] += 1
            continue
        pairs.append((day, metrics, tuple(mean(values) for values in zip(*controls))))
    return records, pairs, cases, rejected


def standardized(records, weights=None):
    pools = defaultdict(lambda: {"splash": [], "quiet": []})
    for day, kind, key, scores in records:
        weight = 1 if weights is None else weights[day]
        if weight:
            pools[key][kind].append((weight, scores))
    matched = [pool for pool in pools.values() if both(pool)]
    total = sum(weight for pool in matched for weight, _ in pool["splash"])
    if not total:
        return None
    means = [[], []]
    for i, kind in enumerate(("splash", "quiet")):
        for j in range(len(MEASURES)):
            value = 0
            for pool in matched:
                selected = pool[kind]
                avg = sum(w * row[j] for w, row in selected) / sum(w for w, _ in selected)
                value += avg * sum(w for w, _ in pool["splash"])
            means[i].append(value / total)
    return means


def both(pool):
    return pool["splash"] and pool["quiet"]


def paired(pairs, weights=None):
    count = sum(1 if weights is None else weights[d] for d, _, _ in pairs)
    if not count:
        return None
    return [[sum((1 if weights is None else weights[row[0]]) * row[i][j]
                 for row in pairs) / count for j in range(len(MEASURES))] for i in (1, 2)]


def summaries(result):
    a, b = result
    ratios = [a[j] / b[j] if b[j] else None for j in (0, 1)]
    ratio_gap = ratios[0] - ratios[1] if None not in ratios else None
    return a[0] - b[0], *ratios, ratio_gap


def inference(label, rows, estimate):
    result = estimate(rows)
    print(label, "unsupported" if result is None else "")
    if result is None:
        return
    for metric, a, b in zip(MEASURES, *result):
        print(f"  {metric:18s} {a:.4f} vs {b:.4f}")
    days = sorted({r[0] for r in rows})
    rng = Random(2890)
    samples = [[] for _ in range(4)]
    n_ok = 0
    for _ in range(4000):
        score = estimate(rows, Counter(rng.choices(days, k=len(days))))
        if score is None:
            continue
        n_ok += 1
        for bag, value in zip(samples, summaries(score)):
            if value is not None:
                bag.append(value)
    print(f"  bootstrap supported={n_ok}/4000, dates={len(days)}")
    for name, value, draws in zip(("dorsal delta", "dorsal ratio", "dive ratio", "ratio gap"),
                                  summaries(result), samples):
        bounds = quantiles(draws, n=40, method="inclusive")[::38] if len(draws) >= 2 else None
        print(f"  {name}: {value}, 95% {bounds}, defined={len(draws)}/4000")
    by_day = Counter(row[0] for row in rows)
    omitted = [estimate([r for r in rows if r[0] != day]) for day in by_day]
    diffs = [summaries(x)[0] for x in omitted if x is not None]
    print(f"  max date contributes {max(by_day.values())} records; omissions "
          f"{min(diffs, default=None)} to {max(diffs, default=None)} over {len(diffs)} dates")


def describe(label, records, cases, rejected):
    print(label)
    for kind in ("splash", "quiet"):
        groups = [r for r in records if r[1] == kind]
        items = [r for r in cases if r["kind"] == kind]
        labels = ("any_dorsal", "any_dive_fluke", *(f"first_{k}" for k in KINDS))
        totals = {key: sum(r["counts"][i] for r in items) for i, key in enumerate(labels)}
        print(f"  {kind} bouts={len(items)} dates={len({r[0] for r in groups})} "
              f"adults={sum(r['size'] for r in items)} "
              f"photo_counts={totals} "
              f"ties={sum(r['ties'] for r in items)} "
              f"pre whale-seconds median={median([r['pre_seconds'] for r in items]) if items else None} "
              f"later-actor overlaps={sum(len(r['later_actors']) for r in items)} "
              f"subtypes={dict(sorted(Counter(r['subtype'] for r in items).items()))}")
    print("  exclusions:", dict(sorted(rejected.items())))
    print("  strata (adult actor, >1 recipients, prior photographed dive):",
          dict(sorted(Counter((r[2], r[1]) for r in records).items())))
    shared_keys = {r[2] for r in records if r[1] == "splash"} & {
        r[2] for r in records if r[1] == "quiet"}
    for kind in ("splash", "quiet"):
        common = [r for r in cases if r["kind"] == kind and r["stratum"] in shared_keys]
        print(f"  common support {kind}: {len(common)} bouts, {sum(r['size'] for r in common)} adults")
    print("  shared reconstructed roster dates:",
          len({r[0] for r in records if r[1] == "splash"} & {r[0] for r in records if r[1] == "quiet"}))


def split_clock(day):
    iso = (EPOCH + timedelta(days=day)).isoformat()
    return ("2015-02" <= iso < "2015-04" or "2010-02-03" <= iso <= "2010-02-11"
            or iso == "2009-03-18")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private case locators")
    args = parser.parse_args()
    days = read(args.workbook)
    events, grids = original(days)
    ranges = [{d for d, k, _ in events if k == kind} for kind in ("splash", "quiet")]
    print("Original opportunities", Counter(k for _, k, _ in events),
          "days", [len(x) for x in ranges], "shared", len(ranges[0] & ranges[1]))
    if Counter(k for _, k, _ in events) != {"splash": 53, "quiet": 131}:
        raise AssertionError("published opportunity count differs")
    if [len(x) for x in ranges] != [40, 87]:
        raise AssertionError("published opportunity dates differ")
    for width in (300, 900):
        legacy(days, events, grids, width)
        legacy(days, events, grids, width, named_only=True)
        legacy(days, events, grids, width, initial_actor=True, named_only=True)
    check_cutoff(days, events)
    records, pairs, cases, rejected = cohort(days, events, grids, chances=True)
    describe("Primary roster", records, cases, rejected)
    original_support = [r["legacy_minutes"] for r in cases if "legacy_minutes" in r]
    new_support = [r.get("new_minutes", 0) for r in cases if "legacy_minutes" in r]
    print("Chance support on new roster: legacy >=20", sum(n >= 20 for n in original_support),
          "new eligible minutes", sorted(new_support))
    inference("Quiet standardized", records, standardized)
    inference("Same-day minutes", pairs, paired)
    checks = (
        ("all clusters", events, dict(broad=True)),
        ("lag -160 s", events, dict(lag=-160)),
        ("lag +160 s", events, dict(lag=160)),
        ("omit known split clocks", [r for r in events if not split_clock(r[0])], {}),
        ("later 5-15 minutes", events, dict(start=300, end=900)),
    )
    for label, selected, options in checks:
        alt, _, details, filtered = cohort(days, selected, grids, **options)
        describe(label, alt, details, filtered)
        estimate = standardized(alt)
        print("  quiet dorsal delta and ratios:", summaries(estimate) if estimate else "unsupported")
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
