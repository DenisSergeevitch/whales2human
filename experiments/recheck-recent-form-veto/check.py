
"""Check selected targets, forecasts and centered effects without importing the scorer."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import sqlite3

EXPECTED = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NAMES = ("1+1+3", "10i", "3D", "4R2", "5R1", "5R2", "5R3", "6i", "8R", "OTHER")
FIXED = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split()
DAY_BLOCKS = """2014-04-16
2014-04-24
2014-04-29
2015-03-02
2015-03-19
2015-03-26
2015-03-31 2015-04-01
2015-04-07 2015-04-10
2016-04-12
2016-04-24
2016-05-12 2016-05-13""".splitlines()


def number(value):
    try:
        converted = float(value)
    except ValueError:
        return None
    return converted if math.isfinite(converted) else None


def named(value):
    text = value.strip()
    return text if text.lower() not in ("", "nan", "none", "null") else None


def class_id(value):
    return NAMES.index(value) if value in NAMES[:-1] else len(NAMES)-1


def read(path):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != EXPECTED:
        raise SystemExit("Incorrect input digest")
    parsed = {}
    for locator, raw in enumerate(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))), 2):
        tag, start = raw["Tag"].strip(), number(raw["TsTo"])
        day = (date(int(raw["Date"].strip()[-4:]), 1, 1) +
               timedelta(int(tag[2:5])-1)).isoformat()
        n = number(raw["nClicks"])
        gap = [number(raw[f"ICI{i}"]) for i in range(1, int(n))] if (
            n and 3 <= n <= 41 and n == int(n)) else []
        acoustic = gap and all(g is not None and g > 0 for g in gap) and start is not None
        end = start + sum(gap) if acoustic else None
        side, role, identity = (number(raw[k]) for k in ("Focal", "Whale", "IDN"))
        if role is not None and role != int(role):
            role = None
        if identity is not None and identity != int(identity):
            identity = None
        parsed[locator] = (day, tag, raw["REC"].strip(), raw["Bout"].strip(), start, end,
                           side, int(role) if role is not None else None, identity,
                           named(raw["guy_coda_type"]), gap)
    return parsed


def duplicate_credit(rows):
    # Sort on the first gap, so only possible candidates enter the all-gap check.
    buckets = defaultdict(list)
    for rid, row in rows.items():
        if row[5] is not None and row[6] == 1:
            buckets[row[0], len(row[10])].append((row[10][0], rid))
    disputed = set()
    for records in buckets.values():
        records.sort()
        for i, (first, left) in enumerate(records):
            for next_first, right in records[i+1:]:
                if next_first - first > .002:
                    break
                lrow, rrow = rows[left], rows[right]
                if lrow[1] != rrow[1] and max(
                    abs(x-y) for x, y in zip(lrow[10], rrow[10])
                ) <= .002:
                    disputed.update((left, right))
    return disputed


def broad_parent(rows, disputed):
    db = sqlite3.connect(":memory:")
    db.execute("create table calls (id integer, day text, tag text, rec text, "
               "sta real, end real, side integer)")
    db.executemany("insert into calls values (?,?,?,?,?,?,?)", (
        (i, row[0], row[1], row[2], row[4], row[5], int(row[6]))
        for i, row in rows.items() if i not in disputed and row[5] is not None and row[6] in (0, 1)
    ))
    db.execute("create index idx on calls (tag, rec, side, end, id)")
    by_tag = defaultdict(list)
    query = """
        with own as (
            select *, lag(id) over w as previous, lag(end) over w as prev_end from calls
            window w as (partition by day, tag, rec, side order by end, id)
        )
        select day, tag, rec, previous,
            (select a.id from calls a where a.tag=b.tag and a.rec=b.rec and a.side=1-b.side
                and a.end < b.sta and a.end > b.prev_end order by a.end desc,a.id desc limit 1),
            id
        from own b where b.sta > b.prev_end and b.sta-b.prev_end <= 30
    """
    for day, tag, rec, p, h, x in db.execute(query):
        if h is not None:
            by_tag[day, tag].append(((day, tag, rec), p, h, x))
    selected = {}
    for key in sorted(by_tag, key=lambda k: (-len(by_tag[k]), k[1])):
        selected.setdefault(key[0], key)
    return [case for key in selected.values() for case in by_tag[key]]


def owner_groups(rows):
    days = [day for entry in DAY_BLOCKS for day in entry.split()]
    day_group = {day: i for i, group in enumerate(DAY_BLOCKS) for day in group.split()}
    ids = defaultdict(set)
    tags = defaultdict(set)
    for row in rows.values():
        if row[6:8] == (1, 1) and row[8] is not None and row[8] > 0:
            tags[row[1]].add(row[8])
            if row[8] != 9999:
                ids[row[8]].add(day_group[row[0]])
    partition = {i: i for i in range(len(DAY_BLOCKS))}
    for identity_groups in ids.values():
        merge = {partition[g] for g in identity_groups}
        partition = {g: min(merge) if current in merge else current
                     for g, current in partition.items()}
    return dict(zip(days, FIXED)), tags, day_group, partition


def strict_cases(rows, disputed, streams, tags):
    found = []
    for key, ids in streams.items():
        if not key[2] or not named(key[3]) or len(tags[key[1]]) != 1 or 9999 in tags[key[1]]:
            continue
        if any(rows[r][4] is None for r in ids) or len({rows[r][4] for r in ids}) != len(ids):
            continue
        ordered = sorted(ids, key=lambda r: rows[r][4])
        wearers = [i for i, r in enumerate(ordered) if rows[r][6:8] == (1, 1)]
        for b in wearers:
            if b == 0:
                continue
            x, h = ordered[b], ordered[b-1]
            left = bisect_left(wearers, b)-1
            if left < 0:
                continue
            a = wearers[left]
            p = ordered[a]
            previous, cue, target = rows[p], rows[h], rows[x]
            if cue[6] != 0 or cue[7] is None or cue[7] < 2 or cue[9] not in NAMES[:-1]:
                continue
            if any(r in disputed or rows[r][5] is None or rows[r][9] is None for r in (p, h, x)):
                continue
            if not 0 < cue[4]-previous[5] <= 30 or not 0 < target[4]-(cue[5]+.5) <= 6:
                continue
            if a > 0 and rows[ordered[a-1]][5] is None:
                continue
            if any(rows[r][5] is not None and rows[r][5] >= previous[4] for r in ordered[:a]):
                continue
            if any(rows[r][5] is None or rows[r][5] >= cue[4] for r in ordered[a+1:b-1]):
                continue
            if b+1 < len(ordered) and rows[ordered[b+1]][4] <= target[5]:
                continue
            found.append((key, p, h, x))
    return found


def features(rows, ids, h, x, strict, disputed):
    h_start = rows[h][4]
    end_sorted = sorted(((rows[i][5], i) for i in ids if i not in disputed and rows[i][5] is not None and rows[i][5] < h_start),
                        reverse=True)
    if strict:
        end_sorted = [(t, i) for t, i in end_sorted if rows[i][6:8] == (1, 1) or (
            rows[i][6] == 0 and rows[i][7] is not None and rows[i][7] >= 2)]
    side = rows[x][6]
    own = [i for _, i in end_sorted if rows[i][6] == side and rows[i][9]]
    other = [i for _, i in end_sorted if rows[i][6] == rows[h][6] and rows[i][9] and
             (not strict or rows[i][7] == rows[h][7])]
    starts = [rows[i][4] for i in ids]
    dt = h_start-min(starts)
    count = sum(rows[i][4] >= h_start-16 for _, i in end_sorted)
    c = (side, bisect_left((4, 8), count+0.5), bisect_left((15, 60), dt+1e-15))
    # The comparison at each breakpoint is inclusive.
    c = c[:2] + (sum(dt >= boundary for boundary in (15, 60)),)
    return c, (side, class_id(rows[own[0]][9]) if own else None), tuple(
        [class_id(rows[i][9]) for i in stream[:8] if h_start-rows[i][5] <= 60]
        for stream in (own, other)
    )


def probability(context, transition, history, pool):
    if not pool:
        return None
    sample = Counter(y for y, _, _ in pool)
    near = Counter(y for y, c, _ in pool if c == context)
    trans = Counter(y for y, _, t in pool if t == transition)
    near_n, trans_n = near.total()+12, trans.total()+12
    numerators = []
    for k in range(len(NAMES)):
        global_prior = (sample[k]+1)/(len(pool)+len(NAMES))
        local = (near[k]+12*global_prior)/near_n
        transition_prior = (trans[k]+12*global_prior)/trans_n
        value = .10*local + .20*transition_prior
        for fraction, sequence in zip((.45, .25), history):
            weights = [.8**i for i, _ in enumerate(sequence)]
            value += fraction*(local + sum(w for c, w in zip(sequence, weights) if c == k))/(1+sum(weights))
        numerators.append(value)
    return numerators


def recount(rows, disputed, cases, streams, day_group, components, strict):
    descriptions = []
    row_by_number = {}
    for key, p, h, x in cases:
        ids = streams[key]
        c, t, memory = features(rows, ids, h, x, strict, disputed)
        y = class_id(rows[x][9])
        group = day_group[key[0]]
        descriptions.append((key, p, h, x, c, t, memory, y, group, components[group]))
    for key, p, h, x, c, t, memory, y, group, owner in descriptions:
        training = [(other_y, other_c, other_t) for _, _, _, _, other_c, other_t, _, other_y, _, component
                    in descriptions if component != owner]
        p0 = probability(c, t, memory, training)
        a_side, a_role = rows[h][6:8]
        candidate = sorted((rows[i][5], i) for i in streams[key] if i not in disputed and
                           rows[i][5] is not None and rows[i][9] in NAMES[:-1] and
                           rows[i][6] == a_side and (not strict or rows[i][7] == a_role))
        current = candidate.index((rows[h][5], h))
        block = [class_id(rows[i][9]) for _, i in candidate[current//8*8:current//8*8+8]]
        row_by_number[x] = (p, h, y, p0, block, current % 8, group)
    return row_by_number


def summarize(case_rows):
    changes = defaultdict(list)
    count = matches = 0
    rotated_hits = 0.0
    for _, _, y, probs, labels, pos, group in case_rows.values():
        if probs is None or len(set(labels)) < 2:
            continue
        count += 1
        cue = labels[pos]
        matches += cue == y
        rotated_hits += labels.count(y)/len(labels)
        residual = (cue == y) - probs[cue]
        null = math.fsum((d == y)-probs[d] for d in labels)/len(labels)
        changes[group].append(residual-null)
    means = {g: math.fsum(v)/len(v) for g, v in changes.items()}
    return {"resolved": len(case_rows), "changeable": count, "groups": len(means),
            "observed_matches": matches, "mean_rotated_matches": rotated_hits,
            "D": math.fsum(means.values())/len(means) if means else None}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    rows = read(args.input)
    disputed = duplicate_credit(rows)
    parent = broad_parent(rows, disputed)
    fixed, tags, day_group, components = owner_groups(rows)
    broad_streams, strict_streams = defaultdict(list), defaultdict(list)
    for i, r in rows.items():
        if r[1] == fixed[r[0]]:
            strict_streams[r[:4]].append(i)
        if i not in disputed and r[5] is not None and r[6] in (0, 1):
            broad_streams[r[:3]].append(i)
    strict = strict_cases(rows, disputed, strict_streams, tags)
    broad = [(key, p, h, x) for key, p, h, x in parent if
             rows[h][9] in NAMES[:-1] and rows[p][9] and rows[x][9]]
    made = {
        "strict": recount(rows, disputed, strict, strict_streams, day_group, components, True),
        "broad": recount(rows, disputed, broad, broad_streams, day_group, components, False),
    }
    summary = {name: summarize(registry) for name, registry in made.items()}
    summary["parent"] = len(parent)
    summary["disputed"] = len(disputed)
    if args.cases:
        saved = json.loads(args.cases.read_text(encoding="utf-8"))
        assert len(parent) == saved["report"]["parent"]
        assert len(disputed) == saved["report"]["disputed"]
        for name, registry in made.items():
            reference = {record["target"]: record for record in saved["cases"][name]}
            assert set(registry) == set(reference), (name, set(registry)^set(reference))
            for target, (p, h, y, probs, labels, pos, group) in registry.items():
                known = reference[target]
                assert (p, h, y, labels, pos, group) == (
                    known["prior"], known["cue"], known["y"], known["labels"], known["pos"], known["group"])
                if probs is None:
                    assert known["p"] is None
                else:
                    assert max(abs(x-y) for x, y in zip(probs, known["p"])) < 1e-12, (name, target)
            for k, v in summary[name].items():
                if v is not None:
                    assert abs(v - saved["report"][name][k]) < 1e-10, (name, k, v)
        summary["independent_match"] = True
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
