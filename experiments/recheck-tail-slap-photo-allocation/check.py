"""Independent roster, recapture and comparison check using openpyxl."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path

from openpyxl import load_workbook

ADULT = {"A", "AA", "M", "MA"}
DORSAL = {"LD", "RD"}
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF", "NNF FCF", "NNFFCF"}
LOUD = {"LOB", "LOBTAIL", "F - LOB", "F- LOB", "FCLOB", "BREACH", "JAW OPEN BREACH"}
QUIET = {"SF", "RSF", "LSF", "NNSF", "FCSF", "ESCSF", "SFSF", "NNSFFCSF", "D SF", "D/SF",
         "FCRSF", "SF?", "SIDE", "HEAD", "HEADS", "HEAD??", "D HEAD", "CALF HEAD", "FCHEAD", "SPYHOP",
         "ROLL", "NNROLL", "FCROLL"}
UNKNOWN = {"", "0", "UNID", "9999"}
KINDS = ("dive", "dorsal", "other", "missing")
DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"


def input_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected S1645B workbook")
    result = defaultdict(list)
    with path.open("rb") as source:
        book = load_workbook(source, read_only=True, data_only=True)
        rows = book.worksheets[0].values
        header = next(rows)
        fields = [header.index(key) for key in ("DateTime", "IDN", "Part", "Class", "Cluster")]
        for n, row in enumerate(rows, 2):
            t, name, code, age, cluster = [row[i] for i in fields]
            if not isinstance(t, datetime):
                t = datetime(1899, 12, 30) + timedelta(days=t)
            sec = round((t - datetime.combine(t.date(), datetime.min.time())).total_seconds())
            if sec == 86400:
                t = t + timedelta(days=1)
                sec = 0
            string = lambda v: str(v).strip() if v is not None else ""
            result[t.date().isoformat()].append((sec, string(name), string(code).upper(),
                                                string(age).upper(), string(cluster), n))
        book.close()
    return {day: sorted(rows, key=lambda r: r[0]) for day, rows in result.items()}


def acts(day, codes):
    photos = [row for row in day if row[2] in codes]
    boundaries = [0] + [i for i, (a, b) in enumerate(zip(photos, photos[1:]), 1)
                        if b[0] - a[0] > 900]
    return [photos[a:b] for a, b in zip(boundaries, boundaries[1:] + [len(photos)]) if a < b]


def eligibility(day, loud, t):
    return (any(t - 900 <= r[0] < t for r in day)
            and all(t < b[0][0] - 900 or t > b[-1][0] + 900 for b in loud))


def context(day, t, actor):
    _, name, _, age, cluster, _ = actor
    before = [r for r in day if t - 300 <= r[0] < t]
    prior = any(r[1] != name and r[2] in DIVE and r[3] in ADULT for r in before)
    seen_actor = any(r[1] == name and r[4] == cluster for r in before)
    possible = [r for r in before if r[1] not in UNKNOWN and r[1] != name
                and r[2] in DORSAL and r[3] in ADULT and r[4] == cluster]
    # Iterate backward and use row order to resolve photographs of one whale at one second.
    roster = {}
    for candidate in reversed(possible):
        seen, whale, _, _, _, locator = candidate
        if whale in roster:
            continue
        invalid = any(r[1] == whale and ((r[2] in DIVE and
                      ((seen, locator) < (r[0], r[5]) and r[0] < t or r[0] == t))
                      or (r[0] == t and r[2] in LOUD | QUIET)) for r in day)
        if not invalid:
            roster[whale] = locator
    return roster, (age in ADULT, len(roster) > 1, prior), seen_actor


def hits(day, t, roster):
    first = Counter()
    dorsal, dive, ties = 0, 0, 0
    cases = {}
    for name, locator in roster.items():
        rows = [r for r in day if t < r[0] <= t + 300 and r[1] == name]
        codes = [0 if r[2] in DIVE and r[3] in ADULT else 1 if r[2] in DORSAL else 2
                 for r in rows]
        if rows:
            at_first = {code for row, code in zip(rows, codes) if row[0] == rows[0][0]}
            ties += len(at_first) > 1
            first[KINDS[min(at_first)]] += 1
        else:
            first["missing"] += 1
        dorsal += 1 in codes
        dive += 0 in codes
        cases[name] = [locator, [r[5] for r in rows]]
    return (dorsal, dive, *(first[k] for k in KINDS)), ties, cases


def mean(items):
    items = list(items)
    return sum(items) / len(items)


def verify(path, case_path):
    source = input_rows(path)
    opportunities = defaultdict(set)
    by_arm = defaultdict(list)
    supported_minutes = []
    matched_minutes = []
    cases = {}
    for day, rows in sorted(source.items()):
        loud = acts(rows, LOUD)
        for kind, groups, excluded in (("splash", loud, []), ("quiet", acts(rows, QUIET), loud)):
            for bout in groups:
                t = bout[0][0]
                if not eligibility(rows, excluded, t):
                    continue
                opportunities[kind].add((day, t))
                simultaneous = [r for r in bout if r[0] == t]
                names = {r[1] for r in simultaneous}
                cluster = {r[4] for r in simultaneous}
                if len(names) != 1 or names & UNKNOWN or len(cluster) != 1 or not any(cluster):
                    continue
                actor = simultaneous[0]
                roster, layer, documented = context(rows, t, actor)
                if not roster:
                    continue
                counts, ties, locators = hits(rows, t, roster)
                by_arm[kind].append((day, layer, len(roster), counts))
                cases[actor[5]] = (counts, ties, locators)
                if kind != "splash" or not documented:
                    continue
                comparison = []
                for minute in range(rows[0][0] + 60, rows[-1][0], 60):
                    if not eligibility(rows, loud, minute):
                        continue
                    others, matched, present = context(rows, minute, actor)
                    if present and others and matched == layer:
                        totals, _, _ = hits(rows, minute, others)
                        comparison.append(tuple(x / len(others) for x in totals[:2]))
                supported_minutes.append(len(comparison))
                if comparison:
                    matched_minutes.append((tuple(x / len(roster) for x in counts[:2]),
                                            tuple(mean(x) for x in zip(*comparison))))
    for kind in ("splash", "quiet"):
        keys = opportunities[kind]
        records = by_arm[kind]
        labels = ("any_dorsal", "any_dive_fluke", *(f"first_{k}" for k in KINDS))
        totals = {key: sum(r[3][i] for r in records) for i, key in enumerate(labels)}
        print(kind, "original", len(keys), len({d for d, _ in keys}), "roster",
              len(records), len({r[0] for r in records}), sum(r[2] for r in records),
              "photo_counts", totals)
    expected = {"splash": (53, 40), "quiet": (131, 87)}
    for kind, (bouts, dates) in expected.items():
        keys = opportunities[kind]
        if (len(keys), len({d for d, _ in keys})) != (bouts, dates):
            raise AssertionError((kind, "published cohort mismatch"))
    print("shared original dates", len({d for d, _ in opportunities["splash"]}
                                       & {d for d, _ in opportunities["quiet"]}))
    quiet_by_layer = defaultdict(list)
    for _, layer, size, counts in by_arm["quiet"]:
        quiet_by_layer[layer].append(tuple(n / size for n in counts))
    estimates = []
    for _, layer, size, counts in by_arm["splash"]:
        if quiet_by_layer[layer]:
            estimates.append((tuple(n / size for n in counts),
                              tuple(mean(c) for c in zip(*quiet_by_layer[layer]))))
    for label, values in (("quiet", estimates), ("chance", matched_minutes)):
        point = [tuple(mean(axis) for axis in zip(*[r[i] for r in values]))
                 for i in (0, 1)] if values else None
        print(label, "supported splash bouts", len(values), "rates", point)
    print("minute counts including zero if documented", sorted(supported_minutes))
    if case_path:
        primary = json.loads(case_path.read_text(encoding="utf-8"))
        partner = {r["row"]: (tuple(r["counts"]), r["ties"], r["cases"]) for r in primary}
        if partner != cases:
            differing = sorted(key for key in (partner.keys() | cases.keys())
                               if partner.get(key) != cases.get(key))
            raise AssertionError(f"primary and independent locator records differ: {differing}")
        print(f"Independent locator check agrees on {len(cases)} eligible bouts and every recipient row")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path)
    options = parser.parse_args()
    verify(options.workbook, options.cases)
