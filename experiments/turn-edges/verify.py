"""T-4402. Reconstruct the panels and the signs without using the main filters."""

import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from fractions import Fraction as Q
from io import StringIO
from itertools import groupby, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import turns

getcontext().prec = 100


def verified(path, digest, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest() == digest
    return list(csv.DictReader(StringIO(data.decode("utf-8-sig"))))


def direct(mark, first):
    before = after = 0
    shared = Counter()
    by_center = [0, 0]
    for i in range(1, len(mark)-1):
        earlier = int(mark[i] == mark[i-1])
        later = int(mark[i] == mark[i+1])
        before += earlier
        after += later
        by_center[(first+i) % 2] += later-earlier
        shared[i-1] -= 1
        shared[i] += 1
    lost = sum(v == 0 for v in shared.values())
    if len(mark) >= 3:
        assert after-before == int(mark[-1] == mark[-2])-int(mark[0] == mark[1])
    effect = None
    if len(mark) >= 5:
        alternate = [int(mark[i] == mark[i+1]) for i in range(1, len(mark)-2)]
        odd = alternate[1::2]
        even = alternate[::2]
        a = Q(sum(odd), len(odd))-Q(sum(even), len(even))
        effect = a if first == 0 else -a
    return before, after, by_center, lost, effect


def artificial():
    checked = 0
    for length in range(3, 10):
        for marks in product((4, 5), repeat=length):
            for start in range(2):
                out = direct(marks, start)
                rev = direct(marks[::-1], (start+length-1) % 2)
                assert out[0:2] == rev[1::-1]
                assert out[3] == length-3
                if length >= 5:
                    assert out[-1] == -rev[-1]
                checked += 1
    example = (4, 5, 5, 6, 4)
    a, b = [direct(word, 0) for word in (example, example[::-1])]
    assert a[:2] == b[:2] == (1, 1)
    assert a[-1] == -1 and b[-1] == 1
    print("Synthetic runs", checked, "pooled totals", a[:2], "interior", a[-1], b[-1])


def groups(path):
    rows = verified(path, turns.DIGEST)
    register = verified(HERE.parents[1]/"tools"/"coda-pairs.csv", turns.REGISTRY, True)
    ids = list(range(len(rows)))
    values = []
    tags = defaultdict(list)
    dates = defaultdict(list)
    counts, ends, flags, starts, local, place = [], [], [], [], [], []
    for i, x in enumerate(rows):
        day = x["Date"].replace("/", "-").replace("מאי", "5").replace("מרץ", "3").strip()
        day = datetime.strptime(day, "%d-%m-%Y").date()
        tag = x["Tag"].strip()
        values.append((day, tag))
        tags[tag].append(i)
        dates[day].append(i)
        starts.append(D(x["TsTo"]))
        flags.append(D(x["Focal"].strip() or -1))
        local.append(x["Whale"].strip())
        place.append(tuple(x[k].strip() for k in ("REC", "Bout")))
        n = D(x["nClicks"] or 0)
        counts.append(int(n))
        dt = D(x["Duration"] or 0)
        good = dt > 0 and n == int(n) and 3 <= int(n) <= 41
        delta = [D(x["ICI"+str(j)] or 0) for j in range(1, int(n))] if good else []
        ends.append(starts[i]+max(sum(delta), dt) if delta and min(delta) >= D("0.015") else None)
    all_links, blocked = set(), set()
    for r in register:
        if r["table"] != "S19A":
            continue
        a, b = int(r["line"])-2, int(r["other_line"])-2
        all_links.update([a, b])
        if int(r["part"]) != 0 or flags[a] == flags[b] == 1:
            blocked.update([a, b])

    discarded = []
    for members in tags.values():
        half = {i for i in members if starts[i] >= 30625}
        field = {i for i in members if flags[i] == 1}
        if (len(field), len(field & half), sum(flags[i] == 0 for i in half)) == (50, 25, 34):
            discarded.append(field & half)
    late, = discarded
    affected, = {values[i][0] for i in late}
    selected = {}
    total = Counter(values)
    for d, group in dates.items():
        first = sorted({values[i] for i in group}, key=lambda v: (-total[v], v))[0]
        selected[d] = sorted((i for i in group if values[i] == first), key=lambda i: (starts[i], i))
    assert len(set(ids)) == 3933 and len(dates) == 14

    for version in turns.VARIANTS:
        stop = (blocked if version != "no_link" else all_links).copy()
        if version != "restore":
            stop.update(late)
        runs = []
        for d in sorted(dates):
            if d.isoformat() in ("2015-03-19", "2015-04-01"):
                continue
            if (version == "no_late_date" and d == affected or
                    version == "no_missed" and d.isoformat() == "2015-03-02"):
                continue
            order = selected[d]
            freq = Counter(starts[i] for i in order)
            eligible = {i for i in order if i not in stop and freq[starts[i]] == 1
                        and flags[i] in (0, 1) and ends[i] is not None and all(place[i])}
            labels = {}
            limit = {"two_seconds": D(2), "no_cap": D("Infinity")}.get(version, D(5))
            for ix, i in enumerate(order):
                if i not in eligible:
                    continue
                labels[i] = i
                if ix == 0:
                    continue
                a = order[ix-1]
                if (a in eligible and place[i] == place[a] and flags[i]+flags[a] == 1
                        and D("0.001") < starts[i]-ends[a] <= limit):
                    labels[i] = labels[a]
            for _, block in groupby(labels, key=labels.get):
                run = list(block)
                if version == "one_per_role":
                    good = all(local[i] for i in run)
                    distinct = [len({local[i] for i in run if flags[i] == f}) for f in (0, 1)]
                    if not good or max(distinct) > 1:
                        continue
                runs.append(run)
        yield version, runs, counts, flags


def verify(path):
    sample = turns.Sample(path)
    for version, direct_rows, counts, flags in groups(path):
        actual, _ = sample.chains(version)
        assert direct_rows == [[x.line-2 for x in chain] for chain in actual]
        valid = []
        for raw, chain in zip(direct_rows, actual, strict=True):
            marks = [counts[i] for i in raw]
            assert marks == [x.n for x in chain]
            a, b, by, gone, diff = direct(marks, int(flags[raw[0]]))
            record = turns.totals([chain])
            assert (a, b, gone) == (record["before"], record["after"], record["lost"])
            assert by == [record[0], record[1]]
            if diff is not None:
                assert diff == turns.interior(chain)
                valid.append(diff)
        print(version, "chains", len(actual), "interior", len(valid),
              "nonzero", sum(x != 0 for x in valid))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    artificial()
    verify(Path(sys.argv[1]))
