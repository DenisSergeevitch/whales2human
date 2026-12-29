"""Trace published listener events to deployment dates and W02. Offline, Python 3.11+."""
import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D
import io
import re
import runpy
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3d749ffcf755198fb6b6b0b00b461e9de643bb25"
PINS = {
    "experiments/inputs.sha256": "8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e",
    "tools/encounters.csv": "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21",
    "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "experiments/dive-events.csv": "12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429",
    "experiments/w02-whale-plan.md": "bf79b97c478a722971f50d7927744d17ea0c06acfee94b22d25a641980e3615c",
    "experiments/silent-companion/plan.md": "fc2925a4c7ea8ce9c242317721a3ec2a43b31d1d3b6834a2e40edfccdd99781a",
    "experiments/paired-effort/plan.md": "bbb54af666f59b686e02631dcfda084c7b5c0a063ca437a6f6dd16474c2a4671",
    "experiments/cause-logged-listener/plan.md": "be0316476071a67836d45bbf53b15f41073ecf8513a7d692d69e68f268762db8",
    "experiments/companion-coda-depth/plan.md": "513c3bdd164415389ab0b8ea4a11b57f5bb13985fdc4465487f169fa10915c28",
    "experiments/quiet-support/plan.md": "586e0a4a7cd1aa34f65daaea88d1aa7dc499848d84b873ccd0ef5348fe3d43c3",
    "experiments/silent-companion/output.txt": "3f26a5f3b7563b3dff63dc0e326c99dfb34489ba5a41f1961975584c89695352",
    "experiments/paired-effort/results/score.txt": "136374df0f751714f0f477312036cd40237dd0ec44c29d9a686ffeee01cbbb23",
    "experiments/cause-logged-listener/output-primary.txt": "82ca0a4d91684adcdc266fe166e9b438e471e9f1e59b28ba2355fa282d3672f6",
    "experiments/cause-logged-listener/output-strict.txt": "e6710ef2b7c02e2a97313bd2f48b2a7326d75889618ee9728b9bc6dd0aa51c60",
    "experiments/cause-logged-listener/score.py": "676a02cb7c05dbcae2ce6df73cde2c9e350bd22f5585d0679ad53b426870532e",
    "experiments/companion-coda-depth/output.txt": "50e8c094c9b0ee92f6c95a5b8781f8e2dc72bec5318bfa636f322ddbe8f14333",
    "experiments/companion-coda-depth/posthoc.txt": "6ff8a6b1d029b47dcfc43e330ace70d3cf84f137092aba0c86a1feca7ad987d6",
    "experiments/three-more-pairs/three_more_pairs.py": "b8a9fe8301179e2da6b65dd65d519b0b81868f3212e15183782f48040c55d47f",
    "theories/current/silent-companion.md": "8edb9177542d863bd6183096074179eec2b7c23f43ec55f3e14dba76f09c71e1",
    "theories/current/paired-effort.md": "f3484462df29f9bc8c0bfc072319c7a97c20c135e040cb4eb90b5cbda20a0fc2",
    "theories/current/voice-marker.md": "b9290c8c135ab91f03c9b2e65223b452964534779cac2987d429c828388946a5",
    "theories/current/before-answer.md": "0438707ccbbe134194be7b1ef58e0d56049d6cd9734df9285029a60395f023c8",
    "theories/failed/listener-tag-gap.md": "4e2a6c868f7fccaea84683be50fc3a42968020a55ceb2676982b847129819f61",
    "theories/current/quiet-support.md": "41dc743cd63a62bfe1f0e7132d871fb38d489c9cbeab44602780273bad5d7593",
    "experiments/one-response/roster.py": "994c823b7af7084653078f7de8aeb1c1a02709a7b7266e3c1098b49f954300f5",
    "experiments/companion-coda-depth/posthoc.py": "c238de95610a6e0eebfededbb1c366f20a98fed7101ad284bb4101d827efaee0",
    "experiments/companion-coda-depth/score.py": "f91f4ace3021e1a1672cb2332079480211e6adea4a21efa5d8f00751877b43c7",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(root=None):
    """Read a fixed set of public summaries. Do not use a moving checkout."""
    files = {}
    for name, digest in PINS.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                            "cat-file", "blob", f"{REV}:{name}"])
        else:
            data = (root / name).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {name} from {REV}")
        files[name] = data.decode("utf-8")
    return files


E = "experiments/"
T = "theories/current/"
DEPTH = E + "companion-coda-depth/"
LOG = E + "cause-logged-listener/"
NAMES = ["silent-companion", "paired-effort", "cause-logged-listener", "companion-coda-depth"]
ORIGINALS = ("S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv")
# T-2437 followed by T-2440 in chronological order within that study.
# Hypothesized line references, including header. Independently test with --originals.
LINKS = ((3507, 3602, 3413, 3508), (3561, 3655, 3467, 3561), (2067, 2352, 2100, 2386))


def unique(items, label):
    items = list(items)
    require(len(items) == 1, f"{label}: expected one, got {len(items)}")
    return items[0]


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def short(tag):
    return "sw" + tag.split("_")[-1]


def rosters(files):
    calendar = {r["encounter"]: r for r in rows(files["tools/encounters.csv"])}
    plans = [files[E + n + "/plan.md"].replace("−", "-") for n in NAMES]
    pat = r"\| ([\d-]+) \| (sw\d+_\d+\w) \| (sw\d+_\d+\w) \| (-[\d.]+) \|"
    sets = [sorted(re.findall(pat, plans[i])) for i in (0, 1, 3)]
    compact = re.findall(r"(sw\d+_\d+\w)/(\w) ([\d-]+) (?:offset )?(-[\d.]+)", plans[2])
    sets.append(sorted((d, a, a[:-1] + b, off) for a, b, d, off in compact))
    primary = sets[0]
    require(len(primary) == 4 and all(s == primary for s in sets), "different rosters")
    # Two plans describe the sign inconsistently. Check the implemented direction.
    logged = files[LOG + "score.py"]
    require("arr, eB = s + conv, e + conv" in logged and "(a, b, off)" in logged,
            "onset mapping")
    for script in ("score.py", "posthoc.py"):
        program = files[DEPTH + script]
        require('tC = c["e"]' in program and 'tL = tC + shift' in program and
                '(a, b, off), (b, a, -off)' in program, "depth mapping")
    offsets, dates, states = {}, {}, {}
    for day, a, b, off in primary:
        require(f'("{a}", "{b}", {off}, "{day}")' in logged, "logging offset")
        require(f"{day} {a}->{b}: estimated {off} " in files[DEPTH + "output.txt"], "clock")
        entry = calendar["dm" + a[5:8]]
        require(day == entry["date"] and all("S19A:" + x[5:] in entry["views"]
                                             for x in (a, b)), "registry")
        states[day] = entry["state"]
        x, y = short(a), short(b)
        offsets[x, y], offsets[y, x] = D(off), -D(off)
        dates[x] = dates[y] = day
    require(len(dates) == 8 and Counter(states.values()) == {"development": 3, "spent": 1},
            "primary deployments")
    evidence = files[E + "w02-whale-plan.md"]
    require("FORK wore sw078a, sw085a and sw090b" in evidence and
            "TBB (sw091a, sw097a), who also wore sw119b" in evidence, "wearer links")
    groups = [[dates[a], dates[b]] for a, b in (("sw119b", "sw091a"), ("sw078a", "sw090b"))]
    require(sorted(sum(groups, [])) == sorted(states), "date partition")

    other = files["theories/failed/listener-tag-gap.md"].split("## The other same-day pairs")[1]
    extra = {(a, a[:-1] + b) for a, b in re.findall(r"(sw\d+_\d+\w)/(\w)", other)}
    combined = extra | {(a, b) for day, a, b, off in primary}
    require(len(extra) == 6 and len(combined) == 10, "additional pairs")
    all_days = {calendar["dm" + a[5:8]]["date"] for a, b in combined}
    require(len(all_days) == 8, "additional dates")
    on = re.search(r"^ON = (.+)", files[E + "three-more-pairs/three_more_pairs.py"], re.M)[1]
    tags = sorted(re.findall(r'"(sw\d+_\d+\w)"', on))
    quiet = set(zip(tags[::2], tags[1::2]))
    require(len(quiet) == 3 and quiet <= extra and "Read ON" in files[E + "quiet-support/plan.md"]
            and "at most nine" in files[T + "quiet-support.md"], "quiet roster")
    return dict(study_dates=sum(map(len, sets)), primary=states, deployments=len(dates),
                known_wearer_groups=groups, with_supplement_pairs=len(combined),
                with_supplement_dates=sorted(all_days), quiet_pairs_already_in_supplement=len(quiet)), offsets, dates


def logging(files):
    counts = []
    for branch in ("primary", "strict"):
        text = files[LOG + f"output-{branch}.txt"]
        for key, n in [("A-own codas", 497), ("credited to both wearers", 102),
                       ("outside annotated span", 155), ("shallower than 5 m", 80), ("used", 160)]:
            require(re.search(key + r" +" + str(n) + r"$", text, re.M), key)
        pair = re.search(r"logged L=1: (\d+) +unlogged L=0: (\d+)", text)
        counts.append(list(map(int, pair.groups())))
    gap = re.search(r"^ +gap .*?SMD ([\d.-]+).*FAIL", text, re.M)[1]
    require(counts == [[160, 0], [118, 42]] and gap == "-0.426", "logging arms")
    return dict(primary=counts[0], strict=counts[1], strict_gap_smd=gap)


def cues(files, offsets, dates):
    silent = files[E + "silent-companion/output.txt"]
    totals = re.findall(r"'focal_rows': (\d+), 'disputed': (\d+)", silent)
    require([sum(map(int, x)) for x in zip(*totals)] == [497, 102] and
            "matched cues 1 departures 0" in silent and "control uses 2 departures 0" in silent,
            "silent counts")
    day, b, end, line = unique(re.findall(r"([\d-]+) (sw\w+) t=([\d.]+) row=(\d+)", silent),
                               "matched silent cue")
    a, start, finish = re.search(r"row 3507, tag .(sw\w+)., Focal 1.0, start ([\d.]+) s, "
                                  r"3 clicks, end ([\d.]+) s", files[T + "silent-companion.md"]).groups()
    b = short(b)
    require(int(line) == LINKS[0][0] and D(finish) + offsets[a, b] == D(end), "silent end")
    result = [(day, a, b, D(start), D(end))]
    effort = files[E + "paired-effort/results/score.txt"]
    pair_doc = files[T + "paired-effort.md"]
    require("cues 483 disputed 102" in effort and "restricted 0 " in effort and
            "removes 14 Focal" in pair_doc, "effort counts")
    marks = dict(re.findall(r"on (sw\w+). the listener table lists a Focal 0 coda at ([\d.]+)", pair_doc))
    for day, b, a, t, rank in re.findall(r"^start ([\d-]+) L (\w+) C (\w+) tC ([\d.]+) "
                                         r"rL \S+ rC (\S+)", effort, re.M):
        require(D(rank) > 0, "restricted")
        result.append((day, a, b, D(t), D(marks[b])))
    require(len(result) == 3 and all(dates[a] == dates[b] == d for d, a, b, t, u in result)
            and result[0][:3] == result[1][:3] and result[2][1] == "sw090a", "cue keys")
    return result


def gap_candidates(files):
    out = files[DEPTH + "output.txt"]
    vals = {key: sum(map(int, re.findall(key + r"=(\d+)", out)))
            for key in ("focal", "double", "controls", "scored")}
    require(vals == dict(focal=497, double=102, controls=12, scored=0), "depth funnel")
    gaps = [(short(a), short(b), D(t)) for a, b, t, n in
            re.findall(r"cue (\w+)->(\w+) tC=([\d.]+) .* n_match=(\d+)", files[DEPTH + "posthoc.txt"])
            if n == "0"]
    require(len(set(gaps)) == len(gaps) == 12, "unmatched cues")
    return gaps


def register(files, events):
    pairs = rows(files["tools/coda-pairs.csv"])
    trips = rows(files[E + "dive-events.csv"])
    require(len(trips) == 45, "W02 panel")
    named = re.search(r"lines (\d+/\d+, \d+/\d+ and \d+/\d+) have matching",
                      files[T + "before-answer.md"])[1]
    cited = {tuple(map(int, x.split("/"))) for x in re.findall(r"\d+/\d+", named)}
    require(len(cited) == 3 and LINKS[2][:2] not in cited, "opening attribution")
    require("W02 rows 2100 and 2152" in files[T + "voice-marker.md"], "voice warning")
    overlap = []
    for (day, a, b, t, u), (x, y, m, n) in zip(events, LINKS, strict=True):
        for table, i, j in [("S19A", x, y), ("dialogues", m, n)]:
            unique((r for r in pairs if (r["table"], r["tag"], r["line"], r["other_tag"],
                                         r["other_line"]) == (table, a, str(i), b, str(j))), table)
        for tag, line in ((a, m), (b, n)):
            matches = [r for r in trips if int(r["dialogue_row"]) == line]
            if matches:
                r = unique(matches, "trip")
                require((day, tag) == (r["date"], r["tag"]), "trip key")
                overlap.append(dict(s01=line, sound_hit=r["fast"] == r["away"],
                                    movement_hit=r["descending"] == r["away"]))
    require([o["s01"] for o in overlap] == [3467, 2100], "manifest intersection")
    return overlap


def originals(folder, manifest):
    checks = {path: digest for digest, path in re.findall(r"^([0-9a-f]{64})  (\S+)$", manifest, re.M)}
    data = []
    for name in ORIGINALS:
        raw = (folder / name).read_bytes()
        require(sha256(raw).hexdigest() == checks[name], "unexpected " + name)
        data.append(dict(enumerate(rows(raw.decode("utf-8-sig")), 2)))
    return data


def intervals(row):
    n = int(row["nClicks"])
    ici = tuple(D(row[f"ICI{i}"]) for i in range(1, n))
    require(n >= 2 and min(ici) > 0, "invalid rhythm")
    return ici


def dialogue_line(source, dialogues):
    # Compare annotation releases on one recorder, never the clocks of two tags.
    tag, t, ici = source["Tag"], D(source["TsTo"]), intervals(source)
    candidates = (k for k, r in dialogues.items() if r["REC"][:6] == tag and D(r["TsTo"]) == t
                  and int(r["nClicks"]) == len(ici) + 1 and intervals(r) == ici)
    return unique(candidates, "exact timing and rhythm")


def nearby(data, tag, t, own, tol, end=False):
    def close(row):
        if row["Tag"] != tag or D(row["Focal"]) != own:
            return False
        target = D(row["TsTo"])
        if end:
            duration = D(row["Duration"])
            target += duration if duration.is_finite() and duration > 0 else sum(intervals(row))
        return abs(target - t) <= tol
    return unique((k for k, r in data.items() if close(r)), "published reference")


def stage(row, peers, shift, limits):
    """Reconstruct T-3272 up to the point where movement records are required."""
    s = D(row["TsTo"])
    mapped = s + shift
    rhythm = intervals(row)
    for peer in peers:
        if D(peer["Focal"]) != 1 or abs(D(peer["TsTo"]) - mapped) > 2:
            continue
        other = intervals(peer)
        if len(rhythm) == len(other) and max(abs(x-y) for x, y in zip(rhythm, other)) <= D("0.002"):
            return "double"
    for tag, start in ((row["Tag"], s), (peers[0]["Tag"], mapped)):
        low, high = limits[tag]
        if start - 60 < low or start + 30 > high:
            return "outside"
    return "pre_depth"


def cascade(files, source, dialogues, offsets):
    by_tag = {a: [r for r in source.values() if r["Tag"] == a] for a, b in offsets}
    limits = {}
    for tag, records in by_tag.items():
        times = [D(r["TsTo"]) for r in records]
        limits[tag] = min(times), max(times)
    partner = dict(offsets.keys())
    trips = {int(r["dialogue_row"]): r["tag"] for r in rows(files[E + "dive-events.csv"])}
    groups, mapped, discrepancies = {}, {}, Counter()
    onsets = {}
    for j, r in dialogues.items():
        onsets.setdefault((r['REC'][:6], D(r['TsTo'])), []).append(j)
    for key, row in source.items():
        a = row["Tag"]
        if a not in partner or row["Focal"] != "1.0":
            continue
        b = partner[a]
        groups[key] = stage(row, by_tag[b], offsets[a, b], limits)
        choices = onsets.get((a, D(row["TsTo"])), [])
        require(choices, "missing onset")
        if len(choices) > 1:
            discrepancies["ambiguous_time"] += 1
        same = [j for j in choices if int(dialogues[j]["nClicks"]) == int(row["nClicks"])]
        exact = [j for j in same if intervals(row) == intervals(dialogues[j])]
        if not same:
            discrepancies["click_count"] += 1
        elif not exact:
            discrepancies["interval"] += 1
        else:
            mapped[key] = unique(exact, "all intervals")
    require(len(set(mapped.values())) == len(mapped) == 493 and
            discrepancies == {"click_count": 3, "interval": 1, "ambiguous_time": 2}, "exact crosswalk")
    require({j for j in mapped.values() if j in trips} ==
            {j for j, tag in trips.items() if tag in partner}, "trip coverage")
    counts = {}
    for name in ("double", "outside", "pre_depth"):
        keys = {k for k in groups if groups[k] == name}
        exact = {mapped[k] for k in keys if k in mapped}
        counts[name] = [len(keys), len(exact), len(exact.intersection(trips))]
    require(counts == {"double": [102, 102, 0], "outside": [155, 154, 6],
                       "pre_depth": [240, 237, 13]}, "stage totals")
    return counts, groups, mapped, trips


def count_exclusions(pool, number, heard):
    """Count subsets jointly by size, prior-mark sum and lost W02 rows."""
    ways = Counter({(0, 0, 0): 1})
    for past, shared in pool:
        require(past >= 0, "past count")
        added = Counter()
        for (size, total, lost), n in ways.items():
            if size < number and total + past <= heard:
                added[size + 1, total + past, lost + shared] += n
        ways.update(added)
    return {lost: n for (size, total, lost), n in ways.items() if (size, total) == (number, heard)}


def histogram():
    """Derived counts, indexed by the number of recent other-voice marks in T-3779."""
    outside_w02 = [0, 2, 4, 1, 5, 4, 5, 1, 3, 1, 5, 1, 1, 2, 2, 0, 3, 1, 1, 0, 1, 4, 1, 1, 0, 1, 0]
    return [(h, 0) for h, n in enumerate(outside_w02) for _ in range(n)] + [
        (h, 1) for h in (0, 5, 9, 26)]


def mask_counts():
    weights = histogram()
    require(len(weights) == 54, "histogram")
    masks = {12 - lost: n for lost, n in count_exclusions(weights, 10, 94).items()}
    require(sum(masks.values()) == 448833566 and set(masks) == set(range(8, 13)), "roster bounds")
    return masks


def membership(files, folder, exact, trips, stages, source):
    """Reuse the reviewed T-3779 roster constraints. Its internal checks use asserts."""
    name = E + "one-response/roster.py"
    code = files[name].encode("utf-8")
    require(__debug__ and sha256(code).hexdigest() == PINS[name], "need pinned roster and assertions")
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "roster.py"
        path.write_bytes(code)
        split = runpy.run_path(str(path))["split"]

    # T-3779 calls this once for each candidate with a nearby mark, before
    # removing directions with no eligible calls or applying the other totals.
    nearby_lines = set()

    def line(cue, *args):
        key = cue.key + 2  # zero-based data position to header-inclusive line
        nearby_lines.add(key)
        return key

    with redirect_stdout(io.StringIO()):
        fixed, variable, pool = split(folder / ORIGINALS[1], clock=line)
    candidates = {k for k, stage_name in stages.items() if stage_name == "pre_depth"}
    require(len(nearby_lines) == 180 and nearby_lines <= candidates, "nearby marks")
    without = candidates - nearby_lines
    lost = sorted(exact[k] for k in without if exact.get(k) in trips)
    require(len(without) == 60 and lost == [1416], "W02 without a nearby mark")
    march = {k for k in nearby_lines if source[k]["Tag"] in {"sw078a", "sw078c"}}
    require(len(march) == 6 and all(exact.get(k) not in trips for k in march),
            "19 March candidates with nearby marks")
    kept = {cue.clock: cue for group in fixed + variable for cue in group}
    uncertain = {cue.clock for cue in pool}
    require(len(kept) == 170 and len(uncertain) == 54 and uncertain <= kept.keys()
            and all(stages[k] == "pre_depth" for k in kept), "T-3779 candidates")
    shared = {k for k in kept if exact.get(k) in trips}
    require(len(shared) == 12 and len(uncertain & shared) == 4, "W02 candidates")
    require(all(k in kept and k not in uncertain for k, *_ in LINKS), "three fixed cues")
    require(all(kept[k].reply is None for k in uncertain), "variable response")
    weights = [(kept[k].stats[1], int(k in shared)) for k in sorted(uncertain)]
    require(Counter(weights) == Counter(histogram()), "reconstructed overlap histogram")
    replies = sorted(exact[k] for k in shared if kept[k].reply is not None)
    require(replies == [2398, 2552, 3517], "listener starts in the intersection")
    return dict(shared_with_later_listener_start=len(replies), later_listener_w02=replies,
                without_nearby_mark_w02=lost, march19_with_nearby_mark=len(march),
                fixed_w02=sorted(exact[k] for k in shared - uncertain),
                variable_w02=sorted(exact[k] for k in shared & uncertain),
                fixed_silent_and_effort_cues=len(LINKS))


def full_check(files, folder, events, offsets, gaps):
    dialogues, source = originals(folder, files[E + "inputs.sha256"])
    counts, stages, exact, trips = cascade(files, source, dialogues, offsets)
    starts, clicks = [], []
    for i, (day, a, b, t, mark) in enumerate(events):
        x = nearby(source, a, t, 1, D("0.0005") if i else D(0))
        require(stages[x] == "pre_depth", "cue eligibility before depth")
        starts.append(D(source[x]["TsTo"]))
        clicks.append(len(intervals(source[x])) + 1)
        if i == 0:
            # Silent cue time is a mapped END. Its second view comes from the pair ledger.
            require(abs(starts[-1] + D(source[x]["Duration"]) + offsets[a, b] - mark)
                    <= D("0.0005"), "mapped silent end")
            y = LINKS[i][1]
            require(source[y]["Tag"] == b and D(source[y]["Focal"]) == 0 and
                    abs(D(source[y]["TsTo"]) - starts[-1] - offsets[a, b]) < D("0.002"),
                    "silent second view")
        else:
            y = nearby(source, b, mark, 0, D("0.0005"))
        found = (x, y, dialogue_line(source[x], dialogues), dialogue_line(source[y], dialogues))
        require(found == LINKS[i], "archive crosswalk")
    require(clicks == [3, 5, 9], "cue click counts")
    outside = Counter()
    matched = set()
    for a, b, end in gaps:
        key = nearby(source, a, end, 1, D("0.05"), end=True)
        matched.add(key)
        mapped = D(source[key]["TsTo"]) + offsets[a, b]
        times = [D(r["TsTo"]) for r in source.values() if r["Tag"] == b]
        outside["before" if mapped < min(times) else "after" if mapped > max(times)
                else "within"] += 1
    require(len(matched) == 12 and outside == {"before": 1, "after": 11}, "listener span")
    gap_trips = sorted(exact[k] for k in matched if exact[k] in trips)
    require(gap_trips == [2061] and all(stages[k] == "outside" for k in matched), "depth overlap")
    return dict(logging_membership=membership(files, folder, exact, trips, stages, source),
                stages_total_exact_w02=counts, depth_candidate_w02=gap_trips,
                exact_views=2 * len(events), clicks=clicks,
                april_start_difference_seconds=str(starts[1] - starts[0]), listener_span=outside)


def run(files, folder=None):
    panel, offsets, dates = rosters(files)
    events = cues(files, offsets, dates)
    gaps = gap_candidates(files)
    out = dict(rosters_by_w02_count=mask_counts(), roster=panel, logging=logging(files), unmatched_depth=len(gaps),
               matched_silent=1, scored_effort=2, restricted_effort=0,
               references_s19a_s01=LINKS, referenced_W02_trips=register(files, events),
               archive_check="not run, line references only")
    if folder is not None:
        out["archive_check"] = full_check(files, folder, events, offsets, gaps)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    parser.add_argument("--originals", type=Path, help="Local S01 and S19A parent directory")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot), args.originals)
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
