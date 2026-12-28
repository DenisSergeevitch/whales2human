"""Offline T-2389 audit. Print comparison records, optionally save compact tables."""
import argparse
import csv
import gzip
import hashlib
import io
import itertools as it
import json
import math
import subprocess
from collections import Counter, defaultdict, deque
from functools import cache
from pathlib import Path

PIN = "8d2b836245a5619f098f2ba48526efda2dee8cf8"
BASE = "c8df707ac1229b0bf98614b11d9ed48c404cf089"
GROUPS = {
    "2022": ("aeon1", "sides-"), "2023": ("aeon1-nec", ""),
    "2024": ("aeon1-nec", "last-"), "georges2022": ("aeon2", "inner-"),
    "georges2023": ("aeon2-ecs", "sides-"), "georges2024": ("aeon2-ecs", "inner-"),
    "jordan2023": ("aeon4-job", "inner-"), "wilkinson2024": ("aeon5-wib", "inner-"),
    "basin2023": ("aeon3-geb", "inner-"), "jordan2022": ("aeon4", "again-"),
    "wilkinson2023": ("aeon5-wib", "again-"), "basin2021": ("aeon3", "again-"),
}
hashes, tracks, peaks, weeks, inventory = {}, {}, {}, {}, {}


def git(*args):
    return subprocess.check_output(["git", *args])


def rows(path):
    name = f"{PIN}:experiments/{path}"
    raw = git("show", name)
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != git("rev-parse", name).decode().strip():
        raise ValueError(path)
    hashes[path] = hashlib.sha256(raw).hexdigest()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def geometry(a, b):
    x, y = tracks[a], tracks[b]
    angle = abs((float(x["bearing"]) - float(y["bearing"]) + 180) % 360 - 180)
    if not all(r[k] for r in (x, y) for k in ("start", "end")):
        return angle, -1
    return angle, min(float(r["end"]) for r in (x, y)) - max(float(r["start"]) for r in (x, y))


def load(groups):
    edges, pairs, qualifying = set(), {}, set()
    for g in groups:
        station, prefix = GROUPS[g]
        heard, records = defaultdict(set), defaultdict(list)
        for r in rows(f"aeon/{prefix}tracks.csv.gz"):
            if r["station_day"][:-8] == station and r["tilt"] == "0":
                heard[r["recording"]].add(int(r["whale"]))
        for r in rows(f"who/{g}-peaks.csv"):
            key = g, r["recording"], r["whale"]
            assert key not in peaks
            p = [tuple(map(float, pair.split("/"))) for pair in r["peaks"].split()]
            p = [(s, v) for s, v in p if 4.3 < s < 9]
            peaks[key] = (p[0][0] if p and p[0][1] >= 12 and
                          (len(p) == 1 or p[0][1] >= 2 * p[1][1]) else None)
        for r in rows(f"aeon/{prefix}pace.csv"):
            if r["station_day"][:-8] != station:
                continue
            key = g, r["recording"], r["whale"]
            assert key not in tracks and heard[key[1]]
            tracks[key] = r
            weeks[key] = f"{g} {int(float(r['hour']) // 168)}"
            records[key[1]].append(key)
        company, alone = set(), set()
        for record, keys in records.items():
            if len(keys) == len(heard[record]) == 1:
                alone.update(keys)
            for a, b in it.combinations(sorted(keys), 2):
                sep, overlap = geometry(a, b)
                pairs[a, b] = round(sep, 6), overlap
                if sep >= 15 and overlap >= 60:
                    qualifying.add((a, b))
                    company.update((a, b))
        keys = set(it.chain.from_iterable(records.values()))
        inventory[g] = [len(keys), len(keys - peaks.keys()), len(company), len(alone),
                        sum(bool(peaks.get(k)) for k in company), sum(bool(peaks.get(k)) for k in alone)]
        for a, b in it.product(company, alone):
            if (peaks.get(a) and peaks.get(b) and a[1] != b[1]
                    and 0.2 < abs(float(tracks[a]["hour"]) - float(tracks[b]["hour"])) < 3
                    and abs(peaks[a] - peaks[b]) < .1):
                edges.add((a, b))
    cases = defaultdict(set)
    for a, b in edges:
        cases[b, a[1]].add(a)
    disputes = []
    for (b, _), options in cases.items():
        for x, y in it.combinations(sorted(options), 2):
            if (x, y) in qualifying:
                disputes.append(((x, b), (y, b)))
    return edges, sorted(disputes), pairs


def graph(edges):
    adj = defaultdict(dict)
    for a, b in sorted(edges):
        adj[a][b] = adj[b][a] = (a, b)
    return adj


def components(edges):
    adj = graph(edges)
    unseen = set(adj)
    while unseen:
        stack = [unseen.pop()]
        part = set()
        while stack:
            node = stack.pop()
            part.update(adj[node].values())
            for other in adj[node]:
                if other in unseen:
                    unseen.remove(other)
                    stack.append(other)
        yield part


def path(adj, a, b):
    queue, seen = deque([(a, [])]), {a}
    while queue:
        x, route = queue.popleft()
        if x == b:
            return route
        for y, edge in adj.get(x, {}).items():
            if y not in seen:
                seen.add(y)
                queue.append((y, route + [edge]))
    return []


def failures(edges, bans):
    adj = graph(edges)
    return {p: route for p in bans if (route := path(adj, *p))}


def minimal(part, bans):
    # Every repair must break at least one edge of this particular path.
    seen, answers = set(), set()

    def visit(dropped):
        if dropped in seen or any(d <= dropped for d in answers):
            return
        seen.add(dropped)
        bad = failures(part - dropped, bans)
        if bad:
            for edge in min(bad.values(), key=len):
                visit(dropped | {edge})
        else:
            answers.difference_update([d for d in answers if dropped < d])
            answers.add(dropped)

    visit(frozenset())
    return sorted(answers, key=lambda s: (len(s), sorted(s)))


def gap(edge):
    a, b = edge
    return round(abs(peaks[a] - peaks[b]) * 1000)


def nearest(cases):
    buckets = defaultdict(set)
    for a, b in it.chain(*cases):
        buckets[b, a[1]].add((a, b))
    result = set()
    for bucket in buckets.values():
        first, second, *_ = sorted(bucket, key=gap)
        if gap(first) < gap(second):
            result.add(first)
    return result


def factors(edges, cases, bans):
    # A raw connected component cannot share endpoints with any other.
    for part in sorted(components(edges), key=min):
        local = [pair for pair in cases if pair[0] in part]
        fixed = part - set(it.chain(*local))
        limits = list(failures(part, bans))
        if not local and not limits:
            continue
        choices = []

        def extend(i, kept):
            if failures(kept, limits):
                return
            if i == len(local):
                choices.append(kept)
                return
            extend(i + 1, kept)
            for edge in local[i]:
                extend(i + 1, kept | {edge})

        extend(0, fixed)
        yield part, local, choices


def support(edges):
    apps = {a for a, b in edges}
    return [len(edges), len({b for a, b in edges}), len(apps), len({a[:2] for a in apps}),
            len({(a[0], tracks[a]["station_day"][-8:]) for a in apps}),
            len({weeks[a] for a in apps}), len(list(components(edges)))]


def screen(pairs, deg):
    return {p: v for p, v in pairs.items() if v[0] > deg and v[1] > 60}


@cache
def draws(size):
    # NumPy PCG64(0), advance then XSL-RR, low half first. Lemire range reduction.
    state = 35399562948360463058890781895381311971
    mask = (1 << 64) - 1
    indices = []
    while len(indices) < 4000 * size:
        state = (47026247687942121848144207491837523525 * state +
                 87136372517582989555478159403783844777) % (1 << 128)
        word = (state >> 64) ^ (state & mask)
        rot = state >> 122
        value = ((word >> rot) | (word << (64 - rot))) & mask
        for half in (value & 0xffffffff, value >> 32):
            product = half * size
            if (product & 0xffffffff) >= (1 << 32) % size:
                indices.append(product >> 32)
    return [indices[i:i + size] for i in range(0, 4000 * size, size)]


@cache
def difference(edge):
    a, b = (tracks[k] for k in edge)
    pace = 100 * (math.log(float(a["pace"])) - math.log(float(b["pace"])))
    la, lb = (float(r["snr"]) + float(r["noise"]) for r in (a, b))
    assert math.isfinite(pace) and math.isfinite(la - lb)
    return pace, la - lb


def totals(edges):
    grouped = defaultdict(list)
    for edge in sorted(edges):
        grouped[edge[0]].append(difference(edge))
    result = defaultdict(lambda: [0, 0., 0.])
    for a, measures in grouped.items():
        row = result[weeks[a]]
        row[0] += 1
        for j in range(2):
            row[j + 1] += math.fsum(m[j] for m in measures) / len(measures)
    return result


def interval(values):
    values.sort()
    return [values[99] * .025 + values[100] * .975, values[3899] * .975 + values[3900] * .025]


def score(edges):
    counts = support(edges)
    sums = totals(edges)
    n, pace, level = zip(*(sums[w] for w in sorted(sums)))
    sample = draws(len(n))
    den = [sum(map(n.__getitem__, r)) for r in sample]
    out = counts[:]
    for column, bound in [(pace, 8), (level, 2)]:
        mean = math.fsum(column) / sum(n)
        lo, hi = interval([sum(map(column.__getitem__, r)) / d for r, d in zip(sample, den)])
        verdict = ("insufficient" if sum(n) < 100 or len(n) < 10 else
                   "change" if lo > 0 or hi < 0 else
                   "inside" if -bound < lo and hi < bound else "open")
        out.extend([round(x, 7) for x in (mean, lo, hi)] + [verdict])
    return out


def certify(base, options):
    # In these tables each variable component belongs to a different week.
    # Separate absence/presence before generating draws with different sizes.
    fixed = totals(base)
    blocks = []
    for week, choices in options:
        possible = defaultdict(list)
        for value in choices:
            row = tuple(a + b for a, b in zip(fixed[week], value))
            possible[bool(row[0])].append(row)
        del fixed[week]
        blocks.append([(week, rows) for rows in possible.values()])
    certs = []
    for block in it.product(*blocks):
        data = {k: [v] for k, v in fixed.items()}
        data.update({w: v for w, v in block if v[0][0]})
        keys = sorted(data)
        count = math.prod(len(v) for w, v in block)
        low_n = sum(min(x[0] for x in v) for v in data.values())
        assert low_n >= 100 and len(keys) >= 10
        signs = []
        for j, bound in [(1, 8), (2, 2)]:
            # Count draws guaranteed above -limit, below zero, above zero, below limit.
            for threshold, sign in [(-bound, 1), (0, -1), (0, 1), (bound, -1)]:
                margin = [min(sign * (x[j] - threshold * x[0]) for x in data[w]) for w in keys]
                signs.append(sum(sum(map(margin.__getitem__, r)) > 1e-8 for r in draws(len(keys))))
        # Both bracketing order statistics must satisfy the strict sign test.
        if any(n < required for n, required in zip(signs, [3901, 101, 101, 3901] * 2)):
            raise ValueError(("unresolved: subdivide before reporting", signs))
        certs.append([len(keys), count, low_n, *signs])
    return sorted(certs)


def digest(items):
    serialized = json.dumps(sorted(items), separators=(",", ":"))
    return hashlib.sha256(serialized.encode()).hexdigest()


def inventory_check(raw, cases, pairs):
    flagged = set(it.chain(*cases))
    fixed = raw - flagged
    near = fixed | nearest(cases)
    info = {"edges": digest(raw), "disputes": digest(cases), "nearest": digest(near),
            "pairs": len(pairs), "cases": len(cases), "flags": len(flagged),
            "support": [support(e) for e in [raw, near, fixed]]}
    for d in (10, 15, 20):
        bans = screen(pairs, d)
        info[str(d)] = [len(bans), digest(bans.items())]
        for e in (raw, near, fixed):
            hits = failures(e, bans)
            info[str(d)].extend([len(hits), digest(hits)])
    return info


def global_search(raw, cases, bans, ids):
    flagged = set(it.chain(*cases))
    constant = raw.copy()
    variable, evidence = [], []
    best = set()
    counts = Counter({(0,) * 4: 1})
    for part, local, choices in factors(raw, cases, bans):
        assert choices
        constant -= part
        week, = {weeks[a] for a, b in part}
        evidence.append([week, len(local), len(choices),
                         digest(sorted(ids[e] for e in s & flagged) for s in choices)])
        best.update(min(choices, key=lambda s: (-len(s), sum(map(gap, s & flagged)), sorted(s))))
        variable.append((week, [totals(s).get(week, (0, 0, 0)) for s in choices]))
        # Only links, controls, appearances and active components are additive.
        histogram = Counter((n, b, a, c) for n, b, a, _, _, _, c in map(support, choices))
        merged = Counter()
        for left, n in counts.items():
            for right, m in histogram.items():
                merged[tuple(x + y for x, y in zip(left, right))] += n * m
        counts = merged
    assert len(set(w for w, v in variable)) == len(variable)
    best |= constant
    n, b, a, _, _, _, c = support(constant)
    histograms = {}
    for i, (label, offset) in enumerate(zip(["links", "controls", "appearances", "components"], [n, b, a, c])):
        hist = Counter()
        for key, number in counts.items():
            hist[key[i] + offset] += number
        histograms[label] = dict(hist)
    cert = certify(constant, variable)
    assert sum(row[1] for row in cert) == sum(counts.values())
    assert not failures(best, bans)
    return {"blocks": evidence, "support": histograms, "certificates": cert,
            "best": sorted(ids[e] for e in best & flagged), "cost": sum(map(gap, best & flagged)),
            "score": score(best)}, best


def emit(out):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, help="existing folder for summary.json and repairs.csv")
    args = parser.parse_args()
    records = {"input " + file: h for file, h in out["inputs"].items()}
    records.update({"draws " + k: v for k, v in out["draws"].items()})
    records.update({"score " + k: v for k, v in out["scores"].items()})
    for sample in ("development", "test"):
        data = out[sample]
        records[sample + " identity"] = [data[k] for k in ("edges", "disputes", "nearest")]
        for key in ("support", "10", "15", "20"):
            records[sample + " " + key] = data[key]
    repairs = []
    for d in ("15", "20"):
        result = out[d]
        tag = d + " "
        for week, *block in result["blocks"]:
            records[tag + "block " + week] = block
        for name, hist in result["support"].items():
            records[tag + name] = sorted(hist.items())
        records[tag + "proof"] = result["certificates"]
        records[tag + "best"] = [result["best"], result["cost"]]
        records[tag + "score"] = result["score"]
        for cut, *values in result.pop("repairs"):
            records[tag + "repair " + cut] = values
            repairs.append([d, cut, *values])
    for title, value in sorted(records.items()):
        print(title, json.dumps(value))
    if args.save:
        columns = ["links", "controls", "appearances", "recordings", "dates", "weeks", "components",
                   "pace_pct", "pace_low", "pace_high", "pace_result", "dB", "dB_low", "dB_high", "dB_result"]
        out["score_columns"] = columns
        with (args.save / "repairs.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["degrees", "deleted_ids", *columns])
            writer.writerows(repairs)
        (args.save / "summary.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")


def main():
    dev = load(["2022"])
    raw, cases, pairs = load(sorted(set(GROUPS) - {"2022"}))
    manifest = git("show", BASE + ":experiments/faster-side.sha256").decode()
    expected = {p: h for h, p in (r.split() for r in manifest.splitlines())}
    assert hashes == expected and len(hashes) == 22
    flagged = set(it.chain(*cases))
    assert len(flagged) == len(cases) * 2 == 42
    assert len({(a[1], b) for a, b in flagged}) == len(cases)
    assert support(raw)[:6] == [407, 226, 274, 226, 106, 57]
    ids = {e: i for i, e in enumerate(sorted(raw), 1)}
    fixed = raw - flagged
    near = fixed | nearest(cases)
    out = {"inputs": hashes, "inventory": inventory, "development": inventory_check(*dev),
           "test": inventory_check(raw, cases, pairs), "flagged": sorted(ids[e] for e in flagged)}
    affected = Counter(weeks[a] for a, b in flagged)
    worst = min(affected, key=lambda w: (-affected[w], w))
    out["affected"] = dict(affected)
    out["nearest_disputed"] = sorted(ids[e] for e in near - fixed)
    out["nearest_cost"] = sum(map(gap, near - fixed))
    out["local_cases"] = [[ids[e], ids[f], *pairs[e[0], f[0]]] for e, f in cases]
    out["conflicts"] = [
        [ids[route[0]], ids[route[-1]], *pairs[p]]
        for p, route in sorted(failures(raw, screen(pairs, 15)).items())
    ]
    out["scores"] = {label: score(e) for label, e in [("raw", raw), ("nearest", near), ("drop", fixed)]}
    out["draws"] = {str(k): hashlib.sha256(bytes(it.chain(*draws(k)))).hexdigest() for k in (56, 57)}
    out["paths"] = [[list(p), pairs[p], [ids[e] for e in route]]
                    for p, route in sorted(failures(near, screen(pairs, 15)).items())]
    out["groups"] = {g: support({e for e in raw if e[0][0] == g}) for g in GROUPS if g != "2022"}
    solved = {}
    for d in (15, 10, 20):
        bans = screen(pairs, d)
        # Subsets cannot create connections outside the raw conflict list.
        key = tuple(sorted(failures(raw, bans)))
        if key in solved:
            out[str(d)] = {"same_as": solved[key]}
            continue
        solved[key] = d
        cuts = [minimal(part, hits) for part in components(near) if (hits := failures(part, bans))]
        repairs = [set().union(*choice) for choice in it.product(*cuts)]
        repairs.sort(key=lambda s: (len(s), sorted(s)))
        result, best = global_search(raw, cases, bans, ids)
        rows_out = []
        for cut in repairs:
            assert not failures(near - cut, bans)
            rows_out.append(["-".join(map(str, sorted(ids[e] for e in cut))), *score(near - cut)])
        result["repairs"] = rows_out
        out[str(d)] = result
        if d == 15:
            for label, es in (("raw", raw), ("best", best)):
                out["scores"][label + "_minus_" + worst] = score({e for e in es if weeks[e[0]] != worst})
    emit(out)


if __name__ == "__main__":
    main()
