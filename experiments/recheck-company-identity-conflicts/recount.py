"""Independent offline recount. Print one comparison record per line."""
import csv
import gzip
import hashlib
import itertools
import json
import math
import statistics
import subprocess
from collections import Counter, defaultdict
from functools import lru_cache

PIN = "8d2b836245a5619f098f2ba48526efda2dee8cf8"
tables = {
    "sides-": {"aeon1": "2022", "aeon2-ecs": "georges2023"},
    "": {"aeon1-nec": "2023"},
    "last-": {"aeon1-nec": "2024"},
    "again-": {"aeon4": "jordan2022", "aeon5-wib": "wilkinson2023", "aeon3": "basin2021"},
    "inner-": {"aeon2": "georges2022", "aeon2-ecs": "georges2024", "aeon4-job": "jordan2023",
               "aeon5-wib": "wilkinson2024", "aeon3-geb": "basin2023"},
}
records, spacing, week, day, checks = {}, {}, {}, {}, {}


def signature(items):
    return hashlib.sha256(json.dumps(sorted(items), separators=(",", ":")).encode()).hexdigest()


def read(file):
    obj = subprocess.check_output(["git", "rev-parse", PIN + ":experiments/" + file])
    raw = subprocess.check_output(["git", "cat-file", "blob", obj.decode().strip()])
    assert subprocess.check_output(["git", "hash-object", "--stdin"], input=raw) == obj
    checks["input " + file] = hashlib.sha256(raw).hexdigest()
    if file.endswith("gz"):
        raw = gzip.decompress(raw)
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def rebuild():
    for prefix, mapping in tables.items():
        directions = defaultdict(set)
        for row in read("aeon/" + prefix + "tracks.csv.gz"):
            station = row["station_day"][:-8]
            if station in mapping and row["tilt"] == "0":
                directions[mapping[station], row["recording"]].add(int(row["whale"]))
        for row in read("aeon/" + prefix + "pace.csv"):
            g = mapping.get(row["station_day"][:-8])
            if g:
                k = g, row["recording"], row["whale"]
                assert k not in records and directions[k[:2]]
                records[k] = (row, len(directions[k[:2]]))
                day[k] = g, row["station_day"][-8:]
                week[k] = g + " " + str(math.floor(float(row["hour"]) / 168))
        for g in mapping.values():
            for row in read("who/" + g + "-peaks.csv"):
                k = g, row["recording"], row["whale"]
                assert k not in spacing
                spacing[k] = None
                candidates = []
                for token in row["peaks"].split():
                    t, strength = map(float, token.split("/"))
                    if 4.3 < t < 9:
                        candidates.append((t, strength))
                if candidates:
                    first, amplitude = candidates[0]
                    if amplitude >= max(12, 2 * candidates[1][1] if len(candidates) > 1 else 0):
                        spacing[k] = first


def classify(development):
    joint, solitary, eligible = set(), set(), []
    geometry = {}
    nodes = sorted(k for k in records if (k[0] == "2022") == development)
    for rec, keys in itertools.groupby(nodes, lambda k: k[:2]):
        group = list(keys)
        if len(group) == 1 and records[group[0]][1] == 1:
            solitary.add(group[0])
        for i, x in enumerate(group):
            for y in group[i + 1:]:
                a, b = records[x][0], records[y][0]
                angle = abs(math.remainder(float(a["bearing"]) - float(b["bearing"]), 360))
                if all(r["start"] and r["end"] for r in [a, b]):
                    length = min(float(a["end"]), float(b["end"])) - max(float(a["start"]), float(b["start"]))
                else:
                    length = -1
                geometry[x, y] = round(angle, 6), length
                if angle >= 15 and length >= 60:
                    joint.update((x, y))
                    eligible.append((x, y))
    controls = defaultdict(set)
    for loner in solitary:
        if not spacing.get(loner):
            continue
        for target in joint:
            if loner[0] != target[0] or loner[1] == target[1] or not spacing.get(target):
                continue
            delta = abs(float(records[loner][0]["hour"]) - float(records[target][0]["hour"]))
            if .2 < delta < 3 and abs(spacing[target] - spacing[loner]) < .1:
                controls[target].add(loner)
    raw = {(k, v) for k in controls for v in controls[k]}
    disputes = [((x, c), (y, c)) for x, y in eligible for c in controls[x] & controls[y]]
    buckets = defaultdict(set)
    for edge in itertools.chain.from_iterable(disputes):
        buckets[edge[0][:2], edge[1]].add(edge)
    clean = raw.difference(*buckets.values())
    near = clean.copy()
    for options in buckets.values():
        winners = [e for e in options if cost(e) == min(map(cost, options))]
        if len(winners) == 1:
            near.update(winners)
    return raw, disputes, clean, near, geometry


def cost(e):
    return abs(round(spacing[e[0]] * 1000) - round(spacing[e[1]] * 1000))


def roots(edges):
    parent = {}

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for x, y in edges:
        parent.setdefault(x, x)
        parent.setdefault(y, y)
        parent[find(x)] = find(y)
    return {node: find(node) for node in parent}


def hits(labels, forbidden):
    return [(x, y) for x, y in forbidden if labels.get(x, x) == labels.get(y, y)]


def sizes(edges):
    xs, ys = zip(*edges)
    return [len(edges), len(set(ys)), len(set(xs)), len({x[:2] for x in xs}),
            len(set(map(day.get, xs))), len(set(map(week.get, xs))), len(set(roots(edges).values()))]


def partitions(edges, pair):
    # Every minimal cut for a single pair separates two connected sides.
    x, y = pair
    rest = sorted(set(itertools.chain(*edges)) - {x, y})
    for mask in range(1 << len(rest)):
        left = {x} | {v for i, v in enumerate(rest) if mask >> i & 1}
        crossing = frozenset((a, b) for a, b in edges if (a in left) != (b in left))
        ids = roots(edges - crossing)
        first, second = ids.get(x, x), ids.get(y, y)
        if all(ids.get(z, z) == (first if z in left else second) for z in rest):
            yield crossing


def repairs(near, forbidden):
    labels = roots(near)
    alternatives = []
    for pair in hits(labels, forbidden):
        subgraph = {e for e in near if labels[e[0]] == labels[pair[0]]}
        alternatives.append(list(partitions(subgraph, pair)))
    # Any minimal multicut contains a single-pair cut for each pair.
    candidates = {frozenset().union(*choice) for choice in itertools.product(*alternatives)}
    minimal = []
    for candidate in sorted(candidates, key=len):
        if not any(old <= candidate for old in minimal):
            minimal.append(candidate)
    return minimal


@lru_cache(None)
def resamples(n):
    # Seed-zero PCG64 stream. Rotate via a duplicated 64-bit word.
    s = 0x1aa1b5345996452d09585eb7a69561e3
    result = bytearray()
    while len(result) < 4000 * n:
        s = (s * 0x2360ed051fc65da44385df649fccf645 + 0x418ddadb3af71a82588133bc447873a9) & (2**128 - 1)
        mixed = (s ^ (s >> 64)) % 2**64
        rand = ((mixed * (2**64 + 1)) >> (s >> 122)) % 2**64
        for word in [rand % 2**32, rand // 2**32]:
            index, lower = divmod(n * word, 2**32)
            if lower >= 2**32 % n:
                result.append(index)
    result = result[:4000 * n]
    checks["draws " + str(n)] = hashlib.sha256(result).hexdigest()
    return [list(Counter(result[i:i+n]).items()) for i in range(0, len(result), n)]


@lru_cache(None)
def measure(x, y):
    a, b = records[x][0], records[y][0]
    p = 100 * math.log(float(a["pace"]) / float(b["pace"]))
    l = math.fsum([float(a["snr"]), float(a["noise"]), -float(b["snr"]), -float(b["noise"])])
    assert math.isfinite(p) and math.isfinite(l)
    return p, l


def subtotal(edges):
    frequency = Counter(x for x, y in edges)
    p = math.fsum(measure(x, y)[0] / frequency[x] for x, y in edges)
    l = math.fsum(measure(x, y)[1] / frequency[x] for x, y in edges)
    return len(frequency), p, l


def weekly(edges):
    data = defaultdict(set)
    for e in edges:
        data[week[e[0]]].add(e)
    return data


@lru_cache(32)
def weighted(rows):
    return [sum(rows[i] * times for i, times in sample) for sample in resamples(len(rows))]


def evaluate(edges):
    result = sizes(edges)
    data = weekly(edges)
    ns, ps, ls = zip(*(subtotal(data[k]) for k in sorted(data)))
    denominators = weighted(ns)
    for values, limit in ((ps, 8), (ls, 2)):
        replicates = [a / b for a, b in zip(weighted(values), denominators)]
        quantiles = statistics.quantiles(replicates, n=40, method="inclusive")
        lower, upper = quantiles[0], quantiles[-1]
        label = "inside" if max(abs(lower), abs(upper)) < limit else "open"
        if not lower <= 0 <= upper:
            label = "change"
        if sum(ns) < 100 or len(ns) < 10:
            label = "insufficient"
        result.extend([round(math.fsum(values) / sum(ns), 7),
                       round(lower, 7), round(upper, 7), label])
    return result


def verify_bounds(options):
    # Work on whole-week configurations. The empty week changes the draw stream.
    mandatory = {w for w in options if all(r[0] for r in options[w])}
    optional = set(options) - mandatory
    answer = []
    for present in itertools.product((False, True), repeat=len(optional)):
        selected = mandatory | {w for w, use in zip(sorted(optional), present) if use}
        config = [[r for r in options[w] if r[0]] for w in sorted(selected)]
        count = math.prod(map(len, config)) * math.prod(
            sum(not r[0] for r in options[w]) for w in options.keys() - selected)
        least = sum(min(r[0] for r in block) for block in config)
        assert least >= 100 and len(config) >= 10
        proof = []
        for pos, bound in ((1, 8.), (2, 2.)):
            # Worst lower and upper deviations in each week, then sampled sums.
            for threshold in (-bound, 0, bound):
                deviations = [[r[pos] - r[0] * threshold for r in block] for block in config]
                if threshold >= 0:
                    upper = weighted(tuple(map(max, deviations)))
                    proof.append(sum(x < -1e-8 for x in upper))
                if threshold <= 0:
                    lower = weighted(tuple(map(min, deviations)))
                    proof.append(sum(x > 1e-8 for x in lower))
        assert all(x > y for x, y in zip(proof, (3900, 100, 100, 3900) * 2))
        answer.append([len(config), count, least, *proof])
    return sorted(answer)


def enumerate_weeks(raw, clean, disputes, bans, index, tag):
    # Unlike a component search, try every ternary vector within each week.
    # Check independence directly before multiplying counts.
    groups = weekly(raw)
    assert sum(len(set(itertools.chain(*s))) for s in groups.values()) == len(roots(raw))
    hist = {k: Counter({0: 1}) for k in ("links", "controls", "appearances", "components")}
    optimum, options = set(), {}
    for w, original in sorted(groups.items()):
        pairs = [pair for pair in disputes if pair[0] in original]
        forbidden = hits(roots(original), bans)
        fixed = original & clean
        local = defaultdict(Counter)
        possible = []
        options[w] = []
        winner = None
        for assignment in itertools.product(*[(None, x, y) for x, y in pairs]):
            extra = {e for e in assignment if e}
            solution = fixed | extra
            labels = roots(solution)
            if hits(labels, forbidden):
                continue
            ids = sorted(index[e] for e in extra)
            possible.append(ids)
            rank = -len(ids), sum(map(cost, extra)), ids
            if winner is None or rank < winner[0]:
                winner = rank, solution
            options[w].append(subtotal(solution))
            local["links"][len(solution)] += 1
            local["controls"][len({b for a, b in solution})] += 1
            local["appearances"][len({a for a, b in solution})] += 1
            local["components"][len(set(labels.values()))] += 1
        assert winner is not None
        optimum.update(winner[1])
        if pairs:
            checks[tag + "block " + w] = [len(pairs), len(possible), signature(possible)]
        for k in hist:
            updated = Counter()
            for i, n in hist[k].items():
                for j, m in local[k].items():
                    updated[i + j] += n * m
            hist[k] = updated
    for k in hist:
        checks[tag + k] = sorted(hist[k].items())
    checks[tag + "proof"] = verify_bounds(options)
    checks[tag + "best"] = [sorted(index[e] for e in optimum - clean), sum(map(cost, optimum - clean))]
    checks[tag + "score"] = evaluate(optimum)
    return optimum


def main():
    rebuild()
    for dev in (True, False):
        raw, disputes, clean, near, geometry = classify(dev)
        name = "development " if dev else "test "
        checks[name + "identity"] = [signature(raw), signature(disputes), signature(near)]
        checks[name + "support"] = [sizes(s) for s in (raw, near, clean)]
        primary = None
        for angle in (15, 10, 20):
            bans = {p: v for p, v in geometry.items() if v[0] > angle and v[1] > 60}
            row = [len(bans), signature(bans.items())]
            for matches in (raw, near, clean):
                invalid = hits(roots(matches), bans)
                row.extend([len(invalid), signature(invalid)])
            checks[name + str(angle)] = row
            if dev:
                continue
            prohibited = hits(roots(raw), bans)
            if angle == 10:
                assert set(primary) == set(prohibited)
                continue
            if angle == 15:
                primary = prohibited
            tag = str(angle) + " "
            index = {edge: n for n, edge in enumerate(sorted(raw), 1)}
            for removal in repairs(near, prohibited):
                assert not hits(roots(near - removal), bans)
                code = "-".join(str(k) for k in sorted(index[e] for e in removal))
                checks[tag + "repair " + code] = evaluate(near - removal)
            best = enumerate_weeks(raw, clean, disputes, bans, index, tag)
            if angle == 15:
                counts = Counter(week[x] for x, y in raw - clean)
                worst = min(k for k in counts if counts[k] == max(counts.values()))
                for key, group in (("raw", raw), ("nearest", near), ("drop", clean)):
                    checks["score " + key] = evaluate(group)
                for key, group in (("raw", raw), ("best", best)):
                    checks["score " + key + "_minus_" + worst] = evaluate(
                        {e for e in group if week[e[0]] != worst})
    for title, value in sorted(checks.items()):
        print(title, json.dumps(value))


if __name__ == "__main__":
    main()
