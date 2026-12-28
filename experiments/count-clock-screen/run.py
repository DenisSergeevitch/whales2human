"""Upper limits on historical opportunities. No order inferred from a row."""
import argparse
import csv
import hashlib
from decimal import Decimal
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path

import openpyxl

PINS = {
    "Results.xlsx": "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}


def read(root):
    for name, digest in PINS.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    other = defaultdict(list)
    with (root / "DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            other[row["codaNUM2018"]].append(row)

    book = openpyxl.load_workbook(root / "Results.xlsx", data_only=True, read_only=True)
    sheet = book["allcodas"].values
    fields = next(sheet)
    counts, seen = Counter(), set()
    records = []
    for values in sheet:
        r = dict(zip(fields, values))
        k = r["codaNUM2018"]
        if k is None or not 1 <= int(k) <= 4930:
            counts["outside"] += 1
            continue
        assert int(k) == float(k) and k not in seen
        seen.add(k)
        day = r["Date"]
        if isinstance(day, datetime):
            assert day.time() == datetime.min.time()
            day = day.date()
        else:
            assert day == int(day)
            day = date(1899, 12, 30) + timedelta(days=day)
        assert 2005 <= day.year <= 2012
        for col in ["TsTo", "Tag on + TsTo"]:
            counts[col] += r[col] not in (None, "")
        rec, n = r["REC"], r["nClicks"]
        if not rec or not n or int(n) != n or n <= 0:
            counts["invalid"] += 1
            continue
        code = str(r["IDN"])
        who = int(code) if code.isdecimal() and int(code) != 9999 else 0
        counts["named" if who else "unknown"] += 1
        links = other[str(k)]
        agree = False
        if who and len(links) == 1:
            x = links[0]
            d = datetime.strptime(x["Date"].replace("-", "/"), "%d/%m/%Y").date()
            agree = (x["IDN"].isdecimal() and int(x["IDN"]) == who and
                     day == d and int(x["nClicks"]) == n)
        counts["linked"] += int(agree)
        records.append((day, rec, who, n, agree, k))
    book.close()
    assert len(seen) == 4930
    print("historical", len(seen), dict(counts))
    return records


def support(sender, recipient, mode):
    """Counts are multisets. Under relabelling both arguments share the same pool."""
    for p, copies in recipient.items():
        if copies < 2 or recipient.total() < 3:
            continue
        cues = set(sender)
        if mode != "equal":
            cues.discard(p)
        for q, r in combinations(cues, 2):
            if mode == "prefix":
                return True
            for t in recipient:
                if t == p:
                    continue
                if mode == "free" and t in (q, r) and recipient[t] < 2:
                    continue  # need one for the sender and one for the recipient
                if mode == "copy":
                    if t in (q, r):
                        return True
                elif (abs(t-q) < abs(p-q)) != (abs(t-r) < abs(p-r)):
                    return True
    return False


def disjoint(days):
    choices = [{frozenset(pair) for pair in pairs} for pairs in days.values() if pairs]

    @lru_cache(None)
    def best(i, used):
        if i == len(choices):
            return 0
        result = best(i+1, used)
        for pair in choices[i]:
            if not pair & used:
                result = max(result, 1 + best(i+1, used | pair))
        return result

    return best(0, frozenset())


def audit(rows, mode, details):
    groups = defaultdict(lambda: defaultdict(Counter))
    for day, rec, who, n, agree, _ in rows:
        if mode == "free":
            who = 1
        if who and (mode != "linked" or agree):
            groups[day, None if mode == "day" else rec][who][n] += 1
    days = defaultdict(set)
    records = Counter()
    pairs = 0
    for (day, rec), data in groups.items():
        labels = [(1, 1)] if mode == "free" else permutations(data, 2)
        found = [(a, b) for a, b in labels if support(data[a], data[b], mode)]
        if found:
            records[day] += 1
            days[day].update(found)
            pairs += len(found)
            if details and mode != "free":
                for a, b in found:
                    print("pair", mode, day, rec, a, b, sep="\t")
    print(mode, records.total(), pairs if mode != "free" else "-", len(days),
          disjoint(days) if mode != "free" else "-")
    if mode == "primary" or mode.startswith("check_"):
        for day in sorted(days):
            print("date", day, records[day], len(days[day]))
        dates = set(d for d, *_ in rows)
        drop = [len(days.keys() - {d}) for d in dates]
        print("drop", min(drop), max(drop))


def overlap(root, rows, details):
    folder = Path(__file__).resolve().parents[1]

    def verified(file, digest):
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(file)
        with file.open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    roster = verified(root / "codas.csv",
                      "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    ids = {Decimal(x["IDN"]) for x in roster if x["Focal"] == "1.0" and x["IDN"]}
    wearers = {int(x) for x in ids if x > 0 and x != 9999 and x == int(x)}
    print("wearer codes", len(wearers))
    audit([row for row in rows if row[2] not in wearers], "check_roster", details)

    mapping = verified(folder / "s07-join-audit/clip-rows.csv",
                       "32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55")
    links = verified(folder / "borrow-links.csv",
                     "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
    groups = {(int(x["uid"]), int(x["clip"])): x["group"] for x in links
              if x["clip"] and x["group"]}
    with (root / "DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        codes = {i: int(x["codaNUM2018"]) for i, x in enumerate(csv.DictReader(f), 2)}
    clips = {codes[int(x["line"])]: int(x["clip"]) for x in mapping}
    assert len(clips) == len(mapping) == 1403
    mapped = [row for row in rows if row[-1] in clips]
    retained = [row for row in mapped if not (363 <= clips[row[-1]] <= 776
                                              or 817 <= clips[row[-1]] <= 1201)]
    within = []
    for d, rec, who, n, agree, k in retained:
        group = groups.get((k, clips[k]))
        if group:
            within.append((d, (rec, group), who, n, agree, k))
    for name, sample in [("mapped", mapped), ("retained", retained), ("fragment", within)]:
        print(name, "calls", len(sample), "named", sum(bool(r[2]) for r in sample))
        audit(sample, "check_" + name, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true", help="private locators and date inventory")
    parser.add_argument("--overlap", action="store_true", help="also check S19A and S07")
    args = parser.parse_args()
    rows = read(args.root)
    print("dates recordings calls clicks", len(set(r[0] for r in rows)),
          len(set(r[:2] for r in rows)), len(rows), sum(r[3] for r in rows))
    print("named dates recordings calls clicks", len(set(r[0] for r in rows if r[2])),
          len(set(r[:2] for r in rows if r[2])), sum(bool(r[2]) for r in rows),
          sum(r[3] for r in rows if r[2]))
    if args.details:
        for d, n in sorted(Counter(r[0] for r in rows).items()):
            print("inventory", d, n)
    print("rule recording-groups directed-pairs dates disjoint-dates")
    for mode in ["primary", "prefix", "copy", "equal", "day", "free", "linked"]:
        audit(rows, mode, args.details)
    if args.overlap:
        overlap(args.root, rows, args.details)
