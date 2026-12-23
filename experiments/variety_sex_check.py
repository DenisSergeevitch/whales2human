"""Independent T-605 recount. Read --details output on stdin, S82R and WAVs from disk."""
import argparse
import csv
import sys
import wave
from array import array
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, islice, permutations, product
from math import ceil, comb, floor, prod
from pathlib import Path
from statistics import mean, median

import openpyxl


def read(d, full, families):
    # S01 supplies just the original categories. All timings here come from S82R and S07.
    with (d / "S01/DominicaCodas.csv").open(encoding="utf-8-sig") as f:
        names = {int(r["codaNUM2018"]): r["CodaType"] for r in islice(csv.DictReader(f), 4930)
                 if "NOISE" not in r["CodaType"]}
    w = openpyxl.load_workbook(d / "Results.xlsx", read_only=True, data_only=True)
    records = w["allcodas"].values
    header = next(records)
    day, who, gaps, rec, alt = {}, {}, {}, {}, {}
    units = ("F", "U", "A", "J") if families else ("F", "U")
    for row in islice(records, 4930):
        r = dict(zip(header, row))
        if r["Unit"] not in units or (not full and r["Date"].year > 2005):
            continue
        i = r["codaNUM2018"]
        day[i] = r["Date"].date().isoformat()
        who[i] = str(r["IDN"])
        gaps[i] = [F(str(r[f"ICI{j}"]))*1000 for j in range(1, r["nClicks"])]
        rec[i] = r["REC"]
        token = r["ELKI2name"].upper().split()[-1]
        if token not in {"699", "NOISE"}:
            alt[i] = token
    w.close()
    return names, day, who, gaps, rec, alt


def different(ids, names):
    seq = [names[i] for i in ids if i in names]
    if len(seq) < 10:
        return None
    return mean(F(a != b) for a, b in combinations(seq, 2))


def clip_data(d, full, list_only, families):
    mapping = defaultdict(dict)
    selected = {1, 4, 10, 11} | ({2, 3, 9} if full else set())
    if families:
        selected = {5, 6, 7, 8}
    with (d / "borrow-links.csv").open() as f:
        for r in csv.DictReader(f):
            if r["clip"] and int(r["key"]) in selected:
                mapping[int(r["group"])][int(r["uid"])] = int(r["clip"])
    clips = sorted(v for m in mapping.values() for v in m.values())
    if list_only:
        for i in clips:
            print(i)
        sys.exit()
    if families:
        hashes = [sha256((d / "S07" / f"{i}.wav").read_bytes()).digest() for i in clips]
        assert sha256(b"".join(hashes)).hexdigest() == (
            "c909e11768cf760e4f69d7484e437f0dbccbd3c977fb1d771e2c76561561a06a")
        return mapping
    for early, pin in [(True, "219fb6a7eea06c4029fca74b5bc09ce6c479397be2d380ff4b8b5fc897df9591"),
                       (False, "763999c81ba18cb89ccf01decba80b31d911eeae2240cfe26d6a279dd44e34f7")]:
        if early or full:
            digests = [sha256((d / "S07" / f"{i}.wav").read_bytes()).digest()
                       for i in clips if (i <= 292) == early]
            assert sha256(b"".join(digests)).hexdigest() == pin
    return mapping


def clock(d, mapping):
    # Join the clips on exact PCM samples. Ignore the supplied relative_ns.
    raw, formats = {}, set()
    for i, number in mapping.items():
        with wave.open(str(d / "S07" / f"{number}.wav")) as wav:
            assert wav.getsampwidth() == 2
            formats.add((wav.getframerate(), wav.getnchannels()))
            raw[i] = wav.readframes(wav.getnframes())
    [(rate, channels)] = formats
    size = channels*2
    edges = []
    for i, j in permutations(raw, 2):
        part = raw[j][:size*(rate//100)]
        offset = raw[i].find(part)
        if offset >= 0:
            assert offset % size == 0 and raw[i].count(part) == 1
            n = min(len(raw[i])-offset, len(raw[j]))
            assert raw[i][offset:offset+n] == raw[j][:n]
            edges.append((i, j, offset//size))
    start = {min(raw): 0}
    for _ in raw:
        for i, j, n in edges:
            if i in start:
                start[j] = start[i]+n
            elif j in start:
                start[i] = start[j]-n
    assert start.keys() == raw.keys() and all(start[j]-start[i] == n for i, j, n in edges)
    return {i: F(t*1000, rate) for i, t in start.items()}, raw, rate, channels


def support(raw, rate, channels, first_gap):
    x = array("h", raw)
    if sys.byteorder == "big":
        x.byteswap()
    x = x[::channels]

    def peak(ms):
        lo, hi = ceil((ms-2)*rate/1000), floor((ms+2)*rate/1000)
        return max(abs(x[i]-x[i-1]) for i in range(lo, hi+1))

    result = []
    for ms in (F(500), 500+first_gap):
        control = sorted(peak(ms+15*j) for j in range(-10, 11) if j)
        result.append(peak(ms) > max(3*median(control), control[-2]))
    return result


def audit_clocks(d, groups, out, gaps):
    # Choose a single offset per recording on fragments with no forecasts.
    def strong(height, j):
        background = sorted(height[j+15*k] for k in range(-10, 11) if k)
        return height[j] > max(background[-2], 3*median(background))

    with (d / "borrow-links.csv").open() as f:
        recording = {int(r["group"]): r["key"] for r in csv.DictReader(f) if r["clip"]}
    used = {row[1] for row in out.values()}
    offsets = range(-300, 301)
    for rec in sorted({recording[g] for g in used}):
        training, test = [], {}
        spans = Counter()
        for g, mapping in groups.items():
            if recording[g] != rec:
                continue
            for i, clip in mapping.items():
                with wave.open(str(d / "S07" / f"{clip}.wav")) as f:
                    rate = f.getframerate()
                    spans[abs(1000*f.getnframes()/rate-1000-sum(gaps[i])) <= 1000/rate+.1] += 1
                    x = array("h", f.readframes(f.getnframes()))
                    if sys.byteorder == "big":
                        x.byteswap()
                    x = x[::f.getnchannels()]
                dx = [0] + [abs(u-v) for u, v in zip(x[1:], x)]
                flags = []
                for center in (F(500), 500+gaps[i][0]):
                    height = {j: max(dx[ceil((center+j-2)*rate/1000):floor((center+j+2)*rate/1000)+1])
                              for j in range(-450, 451)}
                    flags.append({j for j in offsets if strong(height, j)})
                if g in used:
                    test[i] = flags
                else:
                    training.extend(flags)
        tally = Counter(j for hits in training for j in hits)
        shift = max(offsets, key=lambda j: (tally[j], -abs(j), -j))
        votes = Counter()
        n = 0
        for (a, b), row in out.items():
            if recording[row[1]] == rec:
                flags = test[a] + test[b]
                assert [0 in hits for hits in flags] == row[-1]
                votes.update(set.intersection(*flags))
                n += 1
        print("clock", rec, "duration checks", dict(spans), "training marks", len(training),
              "shift_ms", shift, "hits at zero/picked", tally[0], tally[shift],
              "test turns", n, "four peaks zero/picked/best", votes[0], votes[shift],
              max(votes.values(), default=0))


def family_gaps(ok, who, rec, labels):
    result = {}
    for source, names in labels.items():
        for child, parent in [(5703, 5722), (5727, 5560), (6035, 5151), (5719, 5720), (5978, 5987)]:
            a, b = ({i for i in ok & names.keys() if who[i] == str(x)} for x in (child, parent))
            whole = shared = None
            if min(len(a), len(b)) >= 10:
                whole = different(a, names) - different(b, names)
            by_rec = []
            for recording in {rec[i] for i in a} & {rec[i] for i in b}:
                left, right = ([names[i] for i in side if rec[i] == recording] for side in (a, b))
                if min(len(left), len(right)) >= 2:
                    x, y = (mean(F(u != v) for u, v in permutations(side, 2)) for side in (left, right))
                    by_rec.append(x-y)
            if by_rec:
                shared = mean(by_rec)
            result[source, str(child), str(parent)] = whole, len(by_rec), shared
    return result


def april_check(d):
    """Start with dialogue wearer rows and look up typed catalogue calls."""
    def rows(file):
        with (d / file).open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def close(a, b, tolerance):
        return a["nClicks"] == b["nClicks"] and all(
            abs(F(a[f"ICI{j}"])-F(b[f"ICI{j}"])) <= F(tolerance, 1000) for j in range(1, int(a["nClicks"])))

    catalog = [r for r in rows("S01/DominicaCodas.csv") if r["Date"] == "16-04-2014" and r["IDN"] != "0"]
    # No unresolved same-length (>=4) cross-wearer copies on this date.
    assert not any(close(a, b, 2) for a, b in combinations(catalog, 2)
                   if a["IDN"] != b["IDN"] and int(a["nClicks"]) >= 4)
    dialog = rows("S01/sperm-whale-dialogues.csv")
    times = rows("retag.csv")
    results, strict = {}, {}
    for tag, i, stop, n in [("sw106a", "5720", 30625, 12), ("sw106b", "5719", 32145, 15)]:
        found = []
        for r in dialog:
            if r["Whale"] != "1" or not r["REC"].startswith(tag) or F(r["TsTo"])+F(r["Duration"]) >= stop:
                continue
            linked = [s for s in times if s["REC"] == r["REC"] and s["Whale"] == "1"
                      and s["IDN"] == i and abs(F(s["TsTo"])-F(r["TsTo"])) <= F(1, 1000)]
            matched = [a for a in catalog if a["IDN"] == i and "NOISE" not in a["CodaType"]
                       and any(s["codaNUM2018"] == a["codaNUM2018"] and close(s, a, 1) for s in linked)
                       and close(r, a, 1)]
            if matched:
                a, = matched
                found.append((F(r["TsTo"]), a["CodaType"]))
        seq = [v for _, v in sorted(found)]
        freq = list(Counter(seq).values())
        # Independently enumerate profiles that fail the cutoff.
        below = sum(prod(comb(x, y) for x, y in zip(freq, v))
                    for v in product(*(range(min(n, x)+1) for x in freq))
                    if sum(v) == n and 2*sum(x*(x-1) for x in v) >= n*(n-1))
        windows = [mean(F(a != b) for a, b in combinations(seq[k:k+n], 2)) for k in range(len(seq)-n+1)]
        total = comb(len(seq), n)
        results[i] = (n, total-below, total, sum(w > F(1, 2) for w in windows), len(windows),
                      min(windows), max(windows))
        strict[i] = len(seq), mean(F(a != b) for a, b in combinations(seq, 2))
        print("April", i, *strict[i])
    return results, strict


def compare_recipients(out, rec, earlier, gap, male):
    """Post hoc comparisons holding date, recording, recipient and A's pace class fixed."""
    young = male | {"6058"}
    errors = {}
    for (a, b), (day, _, caller, who, _, _, nums, _) in out.items():
        h = earlier[day, who]
        weights = [0, F(1, 4), (1-nums[0])/2, F(caller not in male, 2)]
        errors[a, b] = [abs(gap[b][0]-h-w*(gap[a][0]-h)) for w in weights]

    def compare(keys, label):
        if not keys:
            return
        counts = Counter(out[k][0] for k in keys)
        values = [sum(errors[k][j]/counts[out[k][0]] for k in keys)/len(counts) for j in range(4)]
        print("gap MAE ms", label, len(keys), *map(float, values))

    def both(keys, label):
        cells = defaultdict(lambda: defaultdict(list))
        for a, b in sorted(keys):
            day, _, caller, who, _, _, nums, _ = out[a, b]
            cells[day, rec[b], who, nums[1]][caller].append((a, b))
        included = []
        for (day, _, who, quick), parts in sorted(cells.items()):
            if not (parts.keys() & male and parts.keys() - male):
                continue
            rates = {}
            for caller, pairs in parts.items():
                included.extend(pairs)
                hits = sum(out[k][-2][2] == quick for k in pairs)
                rates[caller] = F(hits, len(pairs))
                print("cell", label, day, who, quick, caller, "D", float(out[pairs[0]][-2][0]),
                      "matches", hits, len(pairs), "median B ms", float(median(gap[b][0] for a, b in pairs)), pairs)
            for f, m in product(sorted(parts.keys()-male), sorted(parts.keys() & male)):
                print("match difference", label, day, who, quick, f, m, rates[f]-rates[m])
        print("with both sexes", label, len(included))
        return included

    print("gap MAE columns: prior median, fixed, variety, female")
    matched = both(out, "all")
    peaks = [k for k in out if all(out[k][-1])]
    juveniles = both([k for k in out if out[k][2] in young], "young")
    both(peaks, "peaks")
    both([k for k in peaks if not out[k][5]], "peaks-clear")
    both([k for k in peaks if out[k][2] in young], "peaks-young")
    for panel, keys in [("all", out), ("matched", matched), ("young", juveniles), ("peaks", peaks)]:
        compare(keys, panel)
        for day in sorted({out[k][0] for k in keys}):
            if panel == "all":
                compare([k for k in keys if out[k][0] == day], day)
            compare([k for k in keys if out[k][0] != day], panel+" without "+day)


def solve(d, full, groups, audit, families):
    names, day, who, gap, rec, alt = read(d, full, families)
    male = {"6035", "5727", "5703"}
    unit_u = {"5151", "5562", "6035", "6058"}
    ok = {i for i in day if who[i] in unit_u | {"5130", "5560", "5561", "5563", "5722", "5703", "5727"}}
    extra = {i for i in day if who[i] in {"5719", "5720", "5978", "5979", "5981", "5987"}}
    for pool in (ok, extra):
        pool -= {i for i, j in permutations(pool, 2) if day[i] == day[j] and who[i] != who[j]
                 and len(gap[i]) == len(gap[j]) >= 3 and all(abs(a-b) <= 2 for a, b in zip(gap[i], gap[j]))}
    ok |= extra
    contrasts = family_gaps(ok, who, rec, {"kind": names, "other": alt}) if families else {}
    controls = {who[i] for i in extra}
    values = {x: different([i for i in ok if who[i] == x], names) for x in {who[i] for i in ok}}
    rank = [int(m > f) + F(m == f, 2) for x, m in values.items() for y, f in values.items()
            if x in male and y not in male | controls and (x in unit_u) == (y in unit_u)
            and None not in (m, f)]
    print("within-unit rank", sum(rank), "/", len(rank))

    def probability(keys):
        return F(1+sum(gap[k][0] <= 180 for k in keys), 2+len(keys))

    out, recent, earlier = {}, {}, {}
    for g, mapping in groups.items():
        if len({who[k] for k in mapping if k in ok}) < 2:
            continue
        origin, raw, rate, channels = clock(d, mapping)
        marks = {i: list(accumulate(gap[i], initial=origin[i])) for i in mapping}
        for b in ok.intersection(mapping):
            prev = [i for i in mapping if origin[i] < origin[b]]
            if not prev:
                continue
            a = max(prev, key=origin.get)
            if a not in ok or who[a] == who[b] or origin[b]-origin[a] > 2000:
                continue
            if origin[b]-marks[a][1] < 100:
                continue
            if any(abs(t-s) <= 2 for k in (a, b) for t in marks[k][:2 if k == a else 1]
                   for j in mapping if j != k for s in marks[j] if s <= origin[b]):
                continue
            aa, bb = ([k for k in ok if who[k] == who[v] and day[k] < day[b]] for v in (a, b))
            v = different(aa, names)
            if not bb or v is None:
                continue
            x, y = int(gap[a][0] <= 180), int(gap[b][0] <= 180)
            h = probability(bb)
            earlier[day[b], who[b]] = median(gap[k][0] for k in bb)
            prior = [i for i in prev if i in ok and who[i] == who[b] and marks[i][1] < origin[b]
                     and list(origin.values()).count(origin[i]) == 1]
            if prior:
                last = max(prior, key=origin.get)
                r = (h+int(gap[last][0] <= 180))/2
                recent[b] = last, r, (3*r+x)/4, ((1+v)*r+(1-v)*x)/2
            pred = [h, (3*h+x)/4, ((1+v)*h+(1-v)*x)/2, ((2-v)*h+v*x)/2,
                    h if who[a] in male else (h+x)/2, h if who[a] in male | {"6058", "5719", "5978"} else (h+x)/2,
                    (3*h+probability(aa))/4]
            flags = [flag for i in (a, b) for flag in support(raw[i], rate, channels, gap[i][0])]
            clash = any(abs(t-marks[b][1]) <= 2 for j in mapping if j != b for t in marks[j])
            losses = [(p-y)**2 for p in pred]
            out[a, b] = (day[b], g, who[a], who[b], origin[b]-marks[a][1], int(clash),
                         [v, x, y, *pred, *losses], flags)
    if audit:
        audit_clocks(d, groups, out, gap)
        if not families:
            compare_recipients(out, rec, earlier, gap, male)
    return values, out, contrasts, recent, april_check(d) if families else ({}, {})


def oracle(out):
    """Enumerate every partition of the observed D levels into adjacent runs."""
    count = Counter(t[0] for t in out.values())
    levels = defaultdict(list)
    for day, *_, nums, _ in out.values():
        d, x, y, h = nums[:4]
        levels[d].append((F(1, count[day]*len(count)), x-h, y-h))
    best = 1
    for mask in range(2**(len(levels)-1)):
        blocks = [[]]
        for j, d in enumerate(sorted(levels)):
            if j and mask & (1 << (j-1)):
                blocks.append([])
            blocks[-1].extend(levels[d])
        last, loss = 1, 0
        for block in blocks:
            w = sum(a*b*c for a, b, c in block)/sum(a*b*b for a, b, c in block)
            w = max(0, min(w, F(1, 2)))
            if w > last:
                break
            loss += sum(a*(w*b-c)**2 for a, b, c in block)
            last = w
        else:
            best = min(best, loss)
    return best


def verify(values, out, contrasts, recent, april):
    left, pairs = set(values), set(out)
    matched, strict = april
    bound = None
    for line in sys.stdin:
        fields = line.split()
        if line.startswith("best monotone "):
            bound = float(fields[2])
        if line.startswith("recent "):
            nums = recent.pop(int(fields[1]))
            assert all(abs(x-float(y)) < 1e-12 for x, y in zip(nums, fields[2:], strict=True))
        if line.startswith("matched "):
            nums = matched.pop(fields[1])
            assert all(abs(x-float(y)) < 1e-12 for x, y in zip(nums, fields[2:5]+fields[6:], strict=True))
        if line.startswith("strict 16 "):
            size, score = strict.pop(fields[2])
            assert int(fields[3]) == size and abs(score-float(fields[4])) < 1e-12
        if line.startswith("gap "):
            total, n, same = contrasts.pop(tuple(fields[1:4]))
            assert n == int(fields[6])
            for x, y in [(total, fields[4]), (same, fields[7])]:
                assert y == "None" if x is None else abs(x-float(y)) < 1e-12
        if line.startswith("whale "):
            i = fields[1]
            left.remove(i)
            assert fields[7] == "None" if values[i] is None else abs(float(fields[7])-values[i]) < 1e-12
        if line.startswith("case "):
            key = int(fields[3]), int(fields[4])
            pairs.remove(key)
            day, g, a, b, lead, clash, nums, peaks = out[key]
            assert (day, g, a, b) == (fields[1], int(fields[2]), fields[5], fields[6])
            assert abs(float(fields[7])-lead) < 1.1e-6 and int(fields[8]) == clash
            assert all(abs(float(x)-y) < 1e-12 for x, y in zip(fields[9:], nums, strict=True)), key
            print("peaks", *key, "".join(str(int(t)) for t in peaks))
    assert not left and not pairs and not contrasts, (left, pairs, contrasts)
    assert not recent and not matched and not strict, (recent, matched, strict)
    if out:
        assert abs(bound-oracle(out)) < 1e-12
    print("verified", len(values), "animals and", len(out), "turns")
    for k in (0, 3, 4):
        days = defaultdict(list)
        for date, *_, nums, flags in out.values():
            if all(flags[:k]):
                days[date].append(nums[-7:])
        if days:
            scores = [mean(mean(row[i] for row in rows) for rows in days.values()) for i in range(7)]
            print("require", k, "peaks", {d: len(r) for d, r in days.items()}, *map(float, scores))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Re-run without -O for verification.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--all", action="store_true")
    p.add_argument("--list", action="store_true")
    p.add_argument("--audit", action="store_true", help="scan crop offsets and compare matched turns in F/U")
    p.add_argument("--families", action="store_true", help="separate A and J controls")
    args = p.parse_args()
    if args.families and not args.all:
        p.error("--families requires --all")
    groups = clip_data(args.folder, args.all, args.list, args.families)
    verify(*solve(args.folder, args.all, groups, args.audit, args.families))
