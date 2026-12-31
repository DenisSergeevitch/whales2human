"""Score the frozen surface-witness comparison. Python standard library only."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import hashlib
from io import BytesIO
from itertools import groupby
import json
import math
from pathlib import Path
import random
import re
from statistics import mean
import xml.etree.ElementTree as ET
from zipfile import ZipFile

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
EPOCH = date(1899, 12, 30)
DORSAL = {"LD", "RD"}
DIVE = {"F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF"}
COLS = ("DateTime", "Organization", "Encounter", "Cluster", "IDN", "Class",
        "Part", "Adults", "Calves", "Males")
ARMS = ((0, 0), (0, 1), (1, 0), (1, 1))
SIGNS = (1, -1, -1, 1)
DRAW_COUNT = 4000
DATE_FAULTS = {date(2016, 4, 10), date(2009, 3, 18)}
for day in range(3, 12):
    DATE_FAULTS.add(date(2010, 2, day))


@dataclass(frozen=True)
class Photo:
    day: date
    org: str
    encounter: int
    cluster: str
    t: int
    who: int
    kind: str
    part: str
    counts: tuple

    @property
    def key(self):
        return self.day, self.org, self.encounter

    @property
    def adult(self):
        return self.who > 0 and self.kind in {"A", "AA"}

    @property
    def dorsal(self):
        return self.adult and self.part in DORSAL

    @property
    def dive(self):
        return self.adult and not DIVE.isdisjoint(self.part.split())

    @property
    def picture(self):
        return self.part not in {"", "NOPIC", "BLANK"}


@dataclass(frozen=True)
class Anchor:
    photo: Photo
    episode: int
    b: int
    calf: int
    fluke: int
    recency: int
    activity: int

    @property
    def arm(self):
        return self.calf, self.fluke

    def stratum(self, strict=False):
        p = self.photo
        return p.org, (p.day.year - 2005) // 4, p.t >= 43200, (
            self.recency > (240 if strict else 120)), self.activity >= 5


def whole(value):
    if re.fullmatch(r"[0-9]+(?:\.0+)?", value):
        return int(value.split(".")[0])
    return None


def read_workbook(path):
    payload = Path(path).read_bytes()
    if hashlib.sha256(payload).hexdigest() != SHA:
        raise ValueError("Photo workbook SHA-256 differs from the frozen input")
    with ZipFile(BytesIO(payload)) as book:
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        settings = workbook.find(f"{NS}workbookPr")
        if settings is not None and settings.get("date1904") in {"1", "true"}:
            raise ValueError("Expected Excel 1900 date system")
        strings = ["".join(item.itertext()) for item in
                   ET.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
        entries = []
        for row in sheet.iter(f"{NS}row"):
            content = {}
            for cell in row:
                value = cell.findtext(f"{NS}v", "")
                if cell.get("t") == "s":
                    value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(cell.find(f"{NS}is").itertext())
                column = re.match("[A-Z]+", cell.attrib["r"]).group()
                content[column] = value.strip()
            entries.append(content)
    headers = {value: key for key, value in entries[0].items()}
    return [{key: entry.get(headers[key], "") for key in COLS} for entry in entries[1:]]


def normalize(rows):
    records = []
    excluded = Counter()
    for row in rows:
        try:
            value = float(row["DateTime"])
            if not math.isfinite(value):
                raise ValueError
            day_index, second = divmod(round(value * 86400), 86400)
            day = EPOCH + timedelta(days=day_index)
        except (ValueError, OverflowError):
            excluded["invalid time"] += 1
            continue
        if day in DATE_FAULTS or (day.year == 2015 and day.month in {2, 3}):
            excluded["clock exclusions"] += 1
            continue
        org = row["Organization"].upper()
        encounter = whole(row["Encounter"])
        if not 2005 <= day.year <= 2016 or org not in {"DAL", "AU"} or not encounter:
            excluded["year, organization or encounter"] += 1
            continue
        cluster = row["Cluster"]
        cluster_number = whole(cluster)
        if (day == date(2010, 3, 5) and cluster_number is not None
                and 201026028 <= cluster_number <= 201026036):
            cluster = f"{cluster_number}/{int(second >= 37320)}"
        who = whole(row["IDN"]) or 0
        if who == 9999:
            who = 0
        records.append(Photo(day, org, encounter, cluster, second, who,
                             row["Class"].upper(), " ".join(row["Part"].upper().split()),
                             tuple(whole(row[field]) for field in ("Adults", "Calves", "Males"))))
    # Multiple census triples attached to one mark are kept as census evidence.
    unique = set(records)
    excluded["duplicate normalized records"] = len(records) - len(unique)
    return list(unique), excluded


def partition(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return groups


def identify(records, strict=False):
    encounters = partition(records, lambda p: p.key)
    anchors, exclusions = [], []
    for photos in encounters.values():
        picture_seconds = {p.t for p in photos if p.picture}
        clusters = partition((p for p in photos if p.cluster), lambda p: p.cluster)
        for cluster in clusters.values():
            episode, prefix, issued, last = 0, [], set(), None
            for t, current in groupby(sorted(cluster, key=lambda p: p.t), key=lambda p: p.t):
                if last is None or t - last > 900:
                    episode, prefix, issued = t, [], set()
                last = t
                current = list(current)
                dorsal = {p.who for p in current if p.dorsal}
                dives = {p.who for p in current if p.dive}
                for flag, eligible_names in ((0, dorsal - dives), (1, dives - dorsal)):
                    for a in sorted(eligible_names):
                        p = next(p for p in current if p.who == a and
                                 (p.dive if flag else p.dorsal))
                        earlier = [r for r in prefix if t - r.t <= 360]
                        b_names = {r.who for r in earlier if r.dorsal and r.who != a}
                        tallies = {r.counts for r in earlier if None not in r.counts}
                        reason = None
                        if flag in issued:
                            reason = "earlier anchor in class"
                        elif len(b_names) != 1:
                            reason = "no named B in prefix" if not b_names else "multiple named B in prefix"
                        elif len(tallies) != 1:
                            reason = "missing or conflicting census"
                        else:
                            b = next(iter(b_names))
                            adults, calves, males = next(iter(tallies))
                            recency = min(t - r.t for r in earlier if r.dorsal and r.who == b)
                            if adults != 2 or males != 0 or (
                                    calves == 0 and any(r.kind.startswith("C") for r in earlier)):
                                reason = "ineligible census"
                            elif any(r.dive and r.who in {a, b} and t - r.t <= 480 for r in prefix):
                                reason = "prior fluke by A or B"
                            elif strict and recency <= 160:
                                reason = "B recency at most 160 seconds"
                        if reason:
                            exclusions.append((p.day, p.org, p.encounter, p.cluster,
                                               episode, t, a, flag, reason))
                            continue
                        activity = sum(t - 360 <= second < t for second in picture_seconds)
                        anchors.append(Anchor(p, episode, b, int(calves > 0), flag, recency, activity))
                        issued.add(flag)
                for a in dorsal & dives:
                    p = current[0]
                    exclusions.append((p.day, p.org, p.encounter, p.cluster,
                                       episode, t, a, "", "conflicting same-second marks"))
                prefix.extend(current)
    anchors.sort(key=lambda x: (x.photo.key, x.photo.cluster, x.episode, x.photo.t,
                                x.fluke, x.photo.who, x.b))
    return anchors, exclusions, encounters


def observe(anchor, photos, windows=((180, 480), (-840, -540))):
    start = anchor.photo.t
    post, pre = windows

    def in_window(p, window):
        return window[0] <= p.t - start <= window[1]

    b_photos = [p for p in photos if p.who == anchor.b]
    return dict(post=any(p.dorsal and in_window(p, post) for p in b_photos),
                pre=any(p.dorsal and in_window(p, pre) for p in b_photos),
                dive=any(p.dive and in_window(p, post) for p in b_photos),
                dive_any=any(p.dive and in_window(p, (0, 480)) for p in b_photos),
                effort=any(p.picture and in_window(p, post) for p in photos),
                control_uptake=not anchor.fluke and any(
                    p.who == anchor.photo.who and p.dive and in_window(p, (1, 480))
                    for p in photos))


def supported(anchors, strict=False):
    grouped = partition(anchors, lambda a: a.stratum(strict))
    return {s: group for s, group in grouped.items() if {a.arm for a in group} == set(ARMS)}


def table(groups, observed):
    cells = {}
    for key, anchors in groups.items():
        cells[key] = {}
        for arm in ARMS:
            dates = partition((a for a in anchors if a.arm == arm), lambda a: a.photo.day)
            cells[key][arm] = {day: tuple(mean(observed[a][field] for a in aa)
                                          for field in ("post", "pre", "effort"))
                               for day, aa in dates.items()}
    return cells


def evaluate(cells, weights=None):
    if not cells:
        return None
    arms = {arm: [] for arm in ARMS}
    for strata in cells.values():
        for arm in ARMS:
            rows = strata[arm]
            if weights is None:
                values = list(rows.values())
            else:
                values = [row for day, row in rows.items() for _ in range(weights[day])]
            if not values:
                return None
            arms[arm].append(tuple(map(mean, zip(*values))))
    rates = [tuple(map(mean, zip(*arms[arm]))) for arm in ARMS]
    post, pre, effort = (sum(x * y for x, y in zip(SIGNS, column)) for column in zip(*rates))
    return dict(rates=rates, post=post, pre=pre, adjusted=post - pre, effort=effort)


def latent_bounds(result):
    if result is None:
        return None
    y = [row[0] for row in result["rates"]]
    return y[0] - 1 - 1 + y[3], 1 - y[1] - y[2] + 1


def interval(cells, dates, blocks):
    rng = random.Random(2511)
    runs = []
    for day in sorted(dates):
        if not runs or (day - runs[-1][-1]).days != 1 or not blocks:
            runs.append([])
        runs[-1].append(day)
    metrics = ("post", "pre", "adjusted", "effort")
    samples = {name: [] for name in metrics}
    for _ in range(DRAW_COUNT):
        selection = Counter(day for _ in runs for day in runs[rng.randrange(len(runs))])
        result = evaluate(cells, selection)
        if result is not None:
            for name in metrics:
                samples[name].append(result[name])
    defined = len(samples["post"])
    if defined < math.ceil(.9 * DRAW_COUNT):
        return {"defined": defined, "draws": DRAW_COUNT, "bounds": None}
    lo = math.ceil(defined * .025) - 1
    hi = math.ceil(defined * .975) - 1
    bounds = {}
    for name, values in samples.items():
        values.sort()
        bounds[name] = [values[lo], values[hi]]
    return {"defined": defined, "draws": DRAW_COUNT, "bounds": bounds}


def dates_by_arm(anchors):
    return [len({a.photo.day for a in anchors if a.arm == arm}) for arm in ARMS]


def synthetic():
    records = [
        Photo(date(2005, 7, 1), "DAL", 1, "10", t, who, "A", part, (2, 1, 0))
        for t, who, part in [(1000, 1, "LD"), (1050, 2, "RD"), (1100, 1, "NNF"),
                             (1310, 2, "F"), (1500, 2, "RD")]
    ]
    anchors, _, encounters = identify(records)
    assert len(anchors) == 2
    selected = next(a for a in anchors if a.fluke)
    assert selected.b == 2
    outcome = observe(selected, next(iter(encounters.values())))
    assert outcome["post"] and outcome["dive"]
    only_early = identify(records[:3])[0]
    assert only_early == anchors
    assert not observe(selected, records[:-1])["post"]
    day = records[0].day
    for rates, expected in [((0, 0, 0, 1), 1), ((0, 0, 1, 1), 0)]:
        cell = {arm: {day: (rate, 0, 1)} for arm, rate in zip(ARMS, rates)}
        result = evaluate({("test",): cell})
        assert result["post"] == expected and latent_bounds(result)[0] <= expected


def summarize(records, exclusions_by_row):
    issued, exclusions, encounters = identify(records)
    observations = {a: observe(a, encounters[a.photo.key]) for a in issued}
    groups = supported(issued)
    anchors = [a for group in groups.values() for a in group]
    cells = table(groups, observations)
    result = evaluate(cells)
    dates = {a.photo.day for a in anchors}
    stats = dict(row_exclusions=dict(exclusions_by_row), normalized_rows=len(records),
                 candidate_exclusions=dict(Counter(x[-1] for x in exclusions)),
                 issued=len(issued), issued_encounters=len({a.photo.key for a in issued}),
                 issued_dates=len({a.photo.day for a in issued}),
                 issued_by_arm=[sum(a.arm == arm for a in issued) for arm in ARMS],
                 issued_strata=len({a.stratum() for a in issued}), supported=len(anchors),
                 supported_strata=len(groups), dates=len(dates),
                 encounters=len({a.photo.key for a in anchors}),
                 episodes=len({(a.photo.key, a.photo.cluster, a.episode) for a in anchors}),
                 a_ids=len({a.photo.who for a in anchors}),
                 b_ids=len({a.b for a in anchors}),
                 named_pairs=len({tuple(sorted((a.photo.who, a.b))) for a in anchors}),
                 periods=len({a.stratum()[1] for a in anchors}),
                 dates_by_arm=dates_by_arm(anchors), result=result,
                 latent_bounds=latent_bounds(result))
    detail = {}
    for arm in ARMS:
        aa = [a for a in anchors if a.arm == arm]
        detail[str(arm)] = dict(anchors=len(aa), dates=len({a.photo.day for a in aa}),
                                post=sum(observations[a]["post"] for a in aa),
                                pre=sum(observations[a]["pre"] for a in aa),
                                effort=sum(observations[a]["effort"] for a in aa),
                                dive_any=sum(observations[a]["dive_any"] for a in aa),
                                uptake=sum(observations[a]["control_uptake"] for a in aa),
                                post_evidence=[sum((observations[a]["post"],
                                                    observations[a]["dive"]) == mark for a in aa)
                                               for mark in [(1, 0), (0, 1), (1, 1), (0, 0)]])
    stats["cells"] = detail
    stats["issued_misses"] = sum(not o["post"] for o in observations.values())
    stats["supported_misses"] = sum(not observations[a]["post"] for a in anchors)
    both_dates, both_b = set(), set()
    for group in groups.values():
        for x, collection in ((lambda a: a.photo.day, both_dates), (lambda a: a.b, both_b)):
            subgroups = partition(group, lambda a: (a.calf, x(a)))
            for subgroup in subgroups.values():
                if {a.fluke for a in subgroup} == {0, 1}:
                    collection.update(subgroup)
    stats["same_date_cues"] = len(both_dates)
    stats["same_b_cues"] = len(both_b)
    stats["same_b_result"] = evaluate(table(supported(both_b), observations))
    stats["bootstrap"] = {key: interval(cells, dates, block)
                          for key, block in (("date", False), ("consecutive", True))}
    adequate = len(dates) >= 12 and stats["periods"] >= 2 and min(stats["dates_by_arm"]) >= 5
    stats["adequate_support"] = adequate
    intervals = [stats["bootstrap"][k]["bounds"] for k in ("date", "consecutive")]
    verdict = "LIMITED SUPPORT" if not adequate else "UNRESOLVED"
    if adequate and all(x is not None for x in intervals):
        if (result["post"] >= .1 and min(x["post"][0] for x in intervals) > 0
                and intervals[1]["adjusted"][0] > 0):
            verdict = "DOCUMENTATION DIRECTION"
        elif max(x["post"][1] for x in intervals) < .1:
            verdict = "DOCUMENTATION BENCHMARK MISSED"
    stats["verdict"] = verdict

    def subset(kept):
        selected = supported(kept)
        return dict(strata=len(selected), anchors=sum(map(len, selected.values())),
                    result=evaluate(table(selected, observations)))

    stats["omissions"] = {}
    if anchors:
        largest = min(Counter(a.photo.day for a in anchors).items(),
                      key=lambda item: (-item[1], item[0]))[0]
        stats["omissions"][str(largest)] = subset([a for a in issued if a.photo.day != largest])
    for period in sorted({a.stratum()[1] for a in anchors}):
        stats["omissions"][f"period {period + 1}"] = subset(
            [a for a in issued if a.stratum()[1] != period])
    stats["clock_shifts"] = {}
    for shift in (-160, 160):
        obs = {a: observe(a, encounters[a.photo.key],
                          ((180 + shift, 480 + shift), (-840 + shift, -540 + shift)))
               for a in anchors}
        stats["clock_shifts"][str(shift)] = evaluate(table(groups, obs))
    strict, _, _ = identify(records, strict=True)
    strict_groups = supported(strict, strict=True)
    strict_observed = {a: observe(a, encounters[a.photo.key]) for a in strict}
    stats["strict_prefix"] = dict(issued=len(strict), strata=len(strict_groups),
                                  supported=sum(map(len, strict_groups.values())),
                                  result=evaluate(table(strict_groups, strict_observed)))
    return stats, issued, observations, groups, exclusions


def save_cases(folder, stats, issued, observed, groups, exclusions):
    folder.mkdir(exist_ok=True)
    (folder / "surface-witness-full.json").write_text(json.dumps(stats, indent=2) + "\n",
                                                    encoding="utf-8")
    weights = {}
    for group in groups.values():
        for arm in ARMS:
            dates = partition((a for a in group if a.arm == arm), lambda a: a.photo.day)
            for aa in dates.values():
                for a in aa:
                    weights[a] = 1 / (len(groups) * len(dates) * len(aa))
    with (folder / "surface-witness-cases.csv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file)
        out.writerow(["day", "org", "encounter", "cluster", "episode", "t", "a", "b", "calf",
                      "fluke", "b_recency", "prior_activity", "post", "pre", "effort", "dive",
                      "dive_any", "control_uptake", "cell_weight"])
        for a in issued:
            p = a.photo
            out.writerow([p.day, p.org, p.encounter, p.cluster, a.episode, p.t, p.who, a.b,
                          a.calf, a.fluke, a.recency, a.activity,
                          *(int(observed[a][field]) for field in
                            ("post", "pre", "effort", "dive", "dive_any", "control_uptake")),
                          weights.get(a, 0)])
    with (folder / "surface-witness-exclusions.csv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file)
        out.writerow(["day", "org", "encounter", "cluster", "episode", "t", "a", "fluke", "reason"])
        out.writerows(sorted(exclusions, key=lambda x: tuple(map(str, x))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook")
    parser.add_argument("--private-output", type=Path)
    options = parser.parse_args()
    synthetic()
    records, row_exclusions = normalize(read_workbook(options.workbook))
    stats, *details = summarize(records, row_exclusions)
    if options.private_output is not None:
        save_cases(options.private_output, stats, *details)
    print(f"{stats['verdict']}: {stats['issued']} issued, {stats['supported']} supported "
          f"on {stats['dates']} dates in {stats['supported_strata']} strata")
    if stats["result"] is not None:
        point = stats["result"]
        low, high = stats["latent_bounds"]
        print(f"Documentation interaction {point['post'] * 100:+.2f} pp; "
              f"prior-adjusted {point['adjusted'] * 100:+.2f} pp")
        print(f"Behavioral bounds [{low * 100:+.2f}, {high * 100:+.2f}] pp")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
