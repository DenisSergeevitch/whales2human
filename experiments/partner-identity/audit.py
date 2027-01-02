"""Count support for partner comparisons. No response outcome is computed."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, permutations
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKIPS = {"sw078c": D(16346), "sw091a": D(6432)}
FIFTY = D(".050")
TWO = D(".002")


def inputs(source):
    text = (HERE / "plan.md").read_text(encoding="utf-8")
    files = {}
    for entry in text.split("```text\n")[1].split("```")[0].splitlines():
        digest, name = entry.split()
        path = source if name == "S19A.csv" else ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release: {name}")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if name == "S19A.csv":
                # Discard the released history fields and unused pulse measurements.
                keep = ["Tag", "TsTo", "Focal", "IDN", "Name", "nClicks"]
                keep.extend(f"ICI{k}" for k in range(1, 41))
                files[name] = [{key: row[key] for key in keep} for row in reader]
            else:
                files[Path(name).name] = list(reader)
    assert len(files) == 6
    return files


def components(edges):
    graph = defaultdict(set)
    for x, y in edges:
        graph[x].add(y)
        graph[y].add(x)
    while graph:
        q = [next(iter(graph))]
        group = set()
        while q:
            x = q.pop()
            if x in graph:
                group.add(x)
                q.extend(graph.pop(x))
        yield sorted(group)


class Cue(NamedTuple):
    receiver: str
    day: str
    sender: str
    group: int
    line: int


def triples(cues):
    by_day = defaultdict(lambda: defaultdict(set))
    for b, day, a, g, _ in cues:
        by_day[b, day][a].add(g)
    out = defaultdict(list)
    for (b, day), tags in sorted(by_day.items()):
        for p, q in combinations(sorted(tags), 2):
            if len(tags[p] | tags[q]) >= 2:
                out[b, p, q].append(day)
    return dict(out)


def extra(pairs):
    """Rank gain from adding sender indicators to the day indicators for one B."""
    edges = [(("d", d), ("s", a)) for d, a in pairs]
    return len({a for d, a in pairs}) - len(list(components(edges)))


def design(label, cues, verbose=True):
    t = triples(cues)
    if verbose:
        print(label, "directions", len(cues), "B", len({c.receiver for c in cues}),
              "days", len({c.day for c in cues}), "groups", len({c.group for c in cues}))
        print("  within-day triples", t, "repeated", sum(len(v) >= 2 for v in t.values()))
    by_b = defaultdict(Counter)
    for c in cues:
        by_b[c.receiver][c.day, c.sender] += 1
    naive = adjusted = 0
    for b, pairs in sorted(by_b.items()):
        n = len({a for d, a in pairs}) - 1
        e = extra(pairs)
        naive += n
        adjusted += e
        if verbose:
            print(" ", b, " ".join(f"{d}:{a}={v}" for (d, a), v in sorted(pairs.items())),
                  "df before/after", n, e)
    if verbose:
        print("  summed df before/after", naive, adjusted)
    return naive, adjusted


def matching(edges):
    """Augment paths on the two sender lists. One receiver and day pair at a time."""
    choices = defaultdict(set)
    for i, j in edges:
        choices[i].add(j)
    paired = {}

    def add(i, used):
        for j in sorted(choices[i]):
            if j in used:
                continue
            used.add(j)
            if j not in paired or add(paired[j], used):
                paired[j] = i
                return True
        return False

    return sum(add(i, set()) for i in sorted(choices))


def compare(cues, gaps, age):
    strata = defaultdict(lambda: [[], [], []])
    for u, v in combinations(sorted(cues), 2):
        if u.receiver != v.receiver or u.sender == v.sender or u.group == v.group:
            continue
        p, q = sorted((u, v), key=lambda c: c.sender)
        levels = strata[p.receiver, p.sender, p.day, q.sender, q.day]
        pair = p.group, q.group
        levels[0].append(pair)
        if max(abs(x-y) for x, y in zip(gaps(p.line), gaps(q.line))) > FIFTY:
            continue
        levels[1].append(pair)
        x, y = age(p.line), age(q.line)
        if x is not None and y is not None and abs(x-y) <= 2:
            levels[2].append(pair)
    print("  B P date Q date | raw matching | rhythm matching | history matching")
    if not strata:
        print("  none")
    for key, levels in sorted(strata.items()):
        print(" ", *key, "|", " | ".join(f"{len(z)} {matching(z)}" for z in levels))
    return strata


def audit(source):
    files = inputs(source)
    rows = dict(enumerate(files["S19A.csv"], 2))
    tags = {i: r["Tag"] for i, r in rows.items()}
    when = {i: D(r["TsTo"]) for i, r in rows.items()}
    focal = {i: r["Focal"] for i, r in rows.items()}
    assert set(focal.values()) == {"1.0", "0.0", ""}
    times = {"sw"+v.split(":")[1]: r["date"] for r in files["encounters.csv"]
             for v in r["views"].split() if v.startswith("S19A:")}
    assert set(times) == set(tags.values()) and len(rows) == 3933
    wear = {}
    histories = defaultdict(list)
    for i, flag in focal.items():
        if flag == "1.0":
            histories[tags[i]].append(i)
    for tag in times:
        h = histories[tag]
        ids = {(int(rows[i]["IDN"]), rows[i]["Name"]) for i in h}
        if len(ids) == 1:
            k, name = ids.pop()
            if k > 0 and k != 9999 and name:
                wear[tag] = name
        histories[tag] = sorted(h, key=lambda i: (-when[i], i))
    names = {(rows[i]["IDN"], wear[tags[i]]) for i in rows
             if tags[i] in wear and focal[i] == "1.0"}
    assert len(names) == len(set(wear.values())) == len({k for k, _ in names})
    days = sorted(set(times.values()))
    print("rows, tags, dates", len(rows), len(times), len(days),
          "named tags and wearers", len(wear), len(set(wear.values())))
    print("unknown", sorted(set(times)-set(wear)))
    print("repeat wearers", sorted((b, n) for b, n in Counter(wear.values()).items() if n > 1))
    roster = [Cue(wear[b], times[b], wear[a], j, 0)
              for j, (a, b) in enumerate(permutations(sorted(wear), 2))
              if times[a] == times[b] and wear[a] != wear[b]]
    design("co-deployment ceiling", roster)

    bad = {int(r["line"]) for r in files["rows.csv"]}
    shared = {int(r[k]) for r in files["shared-clicks.csv"] if r["table"] == "S19A"
              for k in ("line", "other_line")}
    window = {"sw"+r["tag"].split("_")[1]: (D(r["on_whale_s"]), D(r["off_whale_s"]))
              for r in files["deployments.csv"]}
    end = {}
    faults = {}
    for i, r in rows.items():
        if i in bad or i in shared:
            faults[i] = "odd_row" if i in bad else "shared_click"
            continue
        n = int(float(r["nClicks"]))
        seq = [D(r[f"ICI{k}"]) for k in range(1, n)] if 3 <= n <= 41 else []
        if not seq or any(not x.is_finite() or x < D(".015") for x in seq):
            faults[i] = "gap"
            continue
        tag = tags[i]
        end[i] = when[i] + sum(seq)
        on, off = window[tag]
        if not on <= when[i] <= end[i] < off:
            faults[i] = "attachment"
        elif tag in SKIPS and when[i] < SKIPS[tag] <= end[i]:
            faults[i] = "skip"

    def gaps(i):
        return D(rows[i]["ICI1"]), D(rows[i]["ICI2"])

    def previous(i):
        return next((k for k in histories[tags[i]] if when[k] < when[i]), None)

    def age(i):
        tag = tags[i]
        j = previous(i)
        if j is None or j in faults or end[j] >= when[i]-TWO:
            return None
        if tag in SKIPS and when[j] < SKIPS[tag] <= when[i]:
            return None
        elapsed = when[i]-when[j]
        return elapsed if 1 <= elapsed <= 30 else None

    edges, partial = [], set()
    for r in files["coda-pairs.csv"]:
        if r["table"] == "S19A":
            i, j = int(r["line"]), int(r["other_line"])
            assert tags[i] == r["tag"] and tags[j] == r["other_tag"]
            edges.append((i, j))
            if r["part"] == "1":
                partial.update((i, j))
    groups = list(components(edges))
    print("edges, linked rows, groups", len(edges), sum(map(len,groups)), len(groups))
    reasons, losses = Counter(), Counter()
    possible, raw, screened = [], [], []
    def cue(a, b, gid):
        return Cue(wear[tags[b]], times[tags[b]], wear[tags[a]], gid, b)

    for group in groups:
        assert len({times[tags[i]] for i in group}) == 1
        if partial.intersection(group) or len({tags[i] for i in group}) < len(group):
            reasons["ambiguous"] += 1
            continue
        if any(tags[i] not in wear or not focal[i] for i in group):
            reasons["unknown"] += 1
            continue
        possible.extend(cue(i, j, group[0]) for i, j in permutations(group, 2))
        sources = [i for i in group if focal[i] == "1.0"]
        if len(sources) != 1:
            reasons["conflict" if sources else "no_credit"] += 1
            continue
        reasons["retained"] += 1
        a = sources[0]
        for b in group:
            if b == a:
                continue
            c = cue(a, b, group[0])
            raw.append(c)
            fault = next((faults[i] for i in group if i in faults), None)
            if fault:
                losses[fault] += 1
            elif any(abs(x-y) > TWO for j in group for x, y in zip(gaps(j),gaps(b))):
                losses["prefix"] += 1
            else:
                screened.append(c)
    assert len(raw) == sum(losses.values()) + len(screened)
    print("groups", dict(reasons))
    print("arbitrary credits, possible triples", triples(possible))
    design("permissive", raw)
    print("directional losses, first bad row by line", dict(losses))
    design("screened", screened)
    print("screened contrasts")
    strata = compare(screened, gaps, age)
    print("post hoc: inspect only matched cues and their prior starts")
    disputed = {i for group in groups if sum(focal[k] == "1.0" for k in group) > 1
                for i in group}
    lookup = {(c.receiver, c.group): c.line for c in screened}
    def equal_length(pair):
        return rows[pair[0]]["nClicks"] == rows[pair[1]]["nClicks"]

    for (b, p, _, q, _), levels in sorted(strata.items()):
        matched = [(lookup[b, i],lookup[b, j]) for i, j in levels[2]]
        if not matched:
            continue
        for label, side in zip((p,q), zip(*matched)):
            starts = {previous(i) for i in side}
            assert None not in starts
            print(b, label, "receiver row:uses", dict(sorted(Counter(side).items())),
                  "prior starts", len(starts), "disputed", len(starts & disputed))
        clean = [(i, j) for i, j in matched if not {previous(i),previous(j)} & disputed]
        print("edges / undisputed prior / equal counts / both", len(matched), len(clean),
              sum(map(equal_length, matched)), sum(map(equal_length, clean)))
    print("delete day: permissive and screened df (before,after), screened cross-date pairs")
    for d in sorted({c.day for c in raw}):
        rest = [c for c in screened if c.day != d]
        count = sum(u.receiver == v.receiver and u.sender != v.sender and u.day != v.day
                    for u, v in combinations(rest,2))
        print(d, design("", [c for c in raw if c.day != d], False), design("", rest, False), count)


if __name__ == "__main__":
    assert extra([(1, "X"), (2, "Y")]) == 0
    assert extra([(1, "X"), (1, "Y"), (2, "X")]) == 1
    assert matching([(1, 5), (1, 6), (2, 5)]) == 2
    audit(Path(sys.argv[1]))
