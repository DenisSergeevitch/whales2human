"""Count marked hunt comparisons, with no later outcome features."""
import hashlib
import itertools
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from statistics import median

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**16
LOOK = S // 5
INF = 10**30
GROUPS = {
    "2002-09-11": (("sw02_254", "abc", (40164, 37731, 38055), -INF, INF),),
    "2014-04-29": (("sw14_119", "ab", (0, 1870.17), -INF, INF),),
    "2015-03-02": (("sw15_061", "bc", (0, 3833.84), -INF, INF),),
    "2015-03-19": (
        ("sw15_078", "abc", (0, 1224.22, 2466.84), -INF, 18782.84),
        ("sw15_078", "cd", (2466.84, 3053.39), 18842.84, INF),
    ),
    "2015-04-01": (("sw15_091", "ab", (0, 2011.47), -INF, INF),),
    "2018-05-20": (("sw18_140", "ab", (0, 2093.46), -INF, INF),),
    "2021-08-03": (("sw21_215", "ab", (0, 13570.05), -INF, INF),),
}


def ticks(value):
    scaled = Decimal(str(value)) * S
    integer = int(scaled)
    if integer != scaled:
        raise ValueError("unexpected time precision")
    return integer


def read(path):
    with open(path, "rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != SHA:
            raise ValueError("unexpected source hash")
    tags = {
        (prefix + suffix).encode(): {}
        for groups in GROUPS.values()
        for prefix, suffixes, _, _, _ in groups
        for suffix in suffixes
    }
    with open(path, "rb") as handle:
        next(handle)
        for line in handle:
            _, time, quoted_tag, depth = line.split()
            tag = quoted_tag[1:-1]
            if tag in tags:
                tags[tag].setdefault(ticks(time.decode()), None if depth == b"NA" else Decimal(depth.decode()))
    return {tag.decode(): sorted(rows.items()) for tag, rows in tags.items()}


class Series:
    def __init__(self, raw):
        self.raw = raw
        self.times = []
        self.depths = []
        self.starts = []
        latest = None
        for index, (time, depth) in enumerate(raw):
            if index and time - raw[index - 1][0] <= LOOK:
                continue
            if index + 1 < len(raw) and raw[index + 1][0] - time <= LOOK:
                continue
            if self.times and time - self.times[-1] >= 480*S:
                latest = time
            self.times.append(time)
            self.depths.append(depth)
            self.starts.append(latest)

    def depths_between(self, low, high):
        start = bisect_left(self.times, low)
        end = bisect_right(self.times, high)
        return [z for z in self.depths[start:end] if z is not None]

    def eligibility(self, start, issue):
        cutoff = issue - LOOK
        i = bisect_right(self.times, cutoff) - 1
        if i < 0 or self.starts[i] != start:
            return "B earlier start"
        recent = self.depths_between(cutoff-20*S, cutoff)
        earlier = self.depths_between(cutoff-80*S, cutoff-60*S)
        if min(len(recent), len(earlier)) < 3:
            return "B mark counts"
        if median(recent) < 200 or median(recent) < median(earlier) - 30:
            return "B depth"
        return "B eligible"

    def landmarks(self, offset, lower, upper, gulf):
        counts = Counter()
        roster = []
        for start in dict.fromkeys(self.starts):
            if start is None:
                continue
            for age in range(300, 3601, 60):
                issue = start + age*S
                when = issue + offset
                if start + offset < lower or when > upper or (gulf and when < 55200*S):
                    counts["B clock"] += 1
                    continue
                decision = self.eligibility(start, issue)
                counts[decision] += 1
                if decision == "B eligible":
                    roster.append((start, age, when))
        return roster, counts

    def label(self, offset, start_b, issue, lower, upper, gulf):
        cutoff = issue - offset - LOOK
        index = bisect_right(self.times, cutoff) - 1
        if index < 0 or self.starts[index] is None:
            return "A initial", None
        start = self.starts[index]
        lag = start + offset - start_b
        if not 180*S <= abs(lag) < 900*S:
            return "A start lag", None
        last = self.times[index]
        if start + offset < lower or issue > upper or (gulf and last + offset < 55200*S):
            return "A clock", None
        depth = self.depths[index]
        if last - start < 600*S or depth is None or depth < 100:
            return "A past depth or age", None
        if index + 1 - bisect_left(self.times, max(last-20*S, start)) < 3:
            return "A past mark counts", None
        age = cutoff - last
        if 480*S <= age < 540*S:
            state = "gap"
        elif index + 1 - bisect_left(self.times, max(cutoff-20*S, start)) >= 3:
            state = "active"
        else:
            return "A unclassified", None
        return state, (start, last, 1 if lag > 0 else -1)


def copy_flags(streams, offsets, lower, upper):
    """Each flag carries the earliest common time its evidence is available."""
    times = {
        tag: [t+offsets[tag] for t in stream.times if lower <= t+offsets[tag] <= upper]
        for tag, stream in streams.items()
    }
    flags = {tag: {} for tag in streams}
    for x, y in itertools.combinations(sorted(streams), 2):
        tx, ty = times[x], times[y]
        j = 0
        for i in range(len(tx)-4):
            while j < len(ty) and ty[j] <= tx[i] - 5*S//2:
                j += 1
            k = j
            while k+4 < len(ty) and ty[k] < tx[i] + 5*S//2:
                if all(abs((tx[i+q+1]-tx[i+q])-(ty[k+q+1]-ty[k+q])) < S//500 for q in range(4)):
                    resolved = max(tx[i+4], ty[k+4]) + LOOK
                    for tag, seq in ((x, tx[i:i+5]), (y, ty[k:k+5])):
                        for time in seq:
                            flags[tag][time] = min(resolved, flags[tag].get(time, INF*S))
                k += 1
    return {tag: (sorted(values), values) for tag, values in flags.items()}


def beside(flags, time, issue):
    points, resolved = flags
    first = bisect_right(points, time-60*S)
    last = bisect_left(points, time+60*S)
    return any(resolved[point] <= issue for point in points[first:last])


def count_matching(graph):
    if not graph:
        return 0
    nodes = sorted(graph)
    index = {node: k for k, node in enumerate(nodes)}
    adjacent = [sum(1 << index[other] for other in graph[node]) for node in nodes]

    @cache
    def best(available):
        if available == 0:
            return 0
        bit = available & -available
        after = available ^ bit
        neighbours = adjacent[bit.bit_length()-1] & after
        answer = best(after)
        while neighbours:
            mate = neighbours & -neighbours
            answer = max(answer, 1 + best(after ^ mate))
            neighbours ^= mate
        return answer

    return best((1 << len(nodes))-1)


def contrasts(labels, exact):
    strata = defaultdict(lambda: defaultdict(set))
    for tag, companion, start, age, sign, state in labels:
        key = (tag, companion, age, sign) if exact else (tag, companion)
        strata[key][state].add((tag, start))
    graphs = defaultdict(lambda: defaultdict(set))
    for arms in strata.values():
        for gap, active in itertools.product(arms["gap"], arms["active"]):
            if gap != active:
                graphs[gap[0]][gap].add(active)
                graphs[gap[0]][active].add(gap)
    return sum(count_matching(graph) for graph in graphs.values())


def report(labels):
    return {
        "gap": sum(label[-1] == "gap" for label in labels),
        "active": sum(label[-1] == "active" for label in labels),
        "bouts": len({label[0:3:2] for label in labels}),
        "broad": contrasts(labels, False),
        "exact": contrasts(labels, True),
    }


def prefix(series, bound):
    length = bisect_right(series.raw, (bound, Decimal("Infinity")))
    return Series(series.raw[:length])


def run(raw):
    streams = {tag: Series(rows) for tag, rows in raw.items()}
    result = {}
    for date, groups in GROUPS.items():
        counts = Counter()
        labels = {variant: [] for variant in ("nominal", "screened", "earlier", "later")}
        gulf = date == "2002-09-11"
        movement = (60 if gulf else 3)*S
        tests = 0
        roster_bouts = set()
        for key, suffixes, offsets, lower, upper in groups:
            offsets = {key+suffix: ticks(offset) for suffix, offset in zip(suffixes, offsets)}
            lower, upper = ticks(lower), ticks(upper)
            local = {tag: streams[tag] for tag in offsets}
            flags = None if gulf else copy_flags(local, offsets, lower, upper)
            for b, b_offset in offsets.items():
                b_series = streams[b]
                roster, exclusions = b_series.landmarks(b_offset, lower, upper, gulf)
                counts.update(exclusions)
                roster_bouts.update((b, start) for start, _, _ in roster)
                for a, a_offset in offsets.items():
                    if a == b:
                        continue
                    a_series = streams[a]
                    for ix, (start, age, issue) in enumerate(roster):
                        start_b = start + b_offset
                        inputs = (a_offset, start_b, issue, lower, upper, gulf)
                        state, detail = a_series.label(*inputs)
                        counts[state] += 1
                        if ix in (0, len(roster)//2, len(roster)-1):
                            if prefix(b_series, issue-b_offset).eligibility(start, issue-b_offset) != "B eligible":
                                raise RuntimeError("B admission changed after truncation")
                            if prefix(a_series, issue-a_offset).label(*inputs) != (state, detail):
                                raise RuntimeError("A label changed after truncation")
                            tests += 1
                        if detail is not None:
                            start_a, last_a, sign = detail
                            case = (b, a, start, age, sign, state)
                            labels["nominal"].append(case)
                            masked = flags is not None and any(
                                beside(flags[tag], time, issue) for tag, time in (
                                    (a, start_a+a_offset), (a, last_a+a_offset), (b, start_b), (b, issue)
                                )
                            )
                            if masked:
                                counts["potential copy"] += 1
                            else:
                                labels["screened"].append(case)
                        for variant, shift in (("earlier", -movement), ("later", movement)):
                            other, shifted = a_series.label(a_offset+shift, *inputs[1:])
                            if shifted is not None:
                                labels[variant].append((b, a, start, age, shifted[-1], other))
        result[date] = {
            "screens": dict(sorted(counts.items())),
            "roster_bouts": len(roster_bouts),
            "prefix_checks": tests,
            **{kind: report(records) for kind, records in labels.items()},
        }
    result["date_deleted"] = {
        drop: {
            field: sum(row["nominal"][field] for date, row in result.items() if date != drop)
            for field in ("broad", "exact")
        }
        for drop in result
    }
    return result


def check_cutoff():
    raw = [(0, None), (500*S, Decimal(300)), (500*S+LOOK, Decimal(300)), (501*S, Decimal(300))]
    for horizon in (500*S+LOOK-1, 500*S+LOOK, 501*S+LOOK):
        full = Series(raw)
        cut = prefix(full, horizon)
        if [time for time in full.times if time <= horizon-LOOK] != [time for time in cut.times if time <= horizon-LOOK]:
            raise RuntimeError("cutoff equality guard failed")


if __name__ == "__main__":
    check_cutoff()
    print(json.dumps(run(read(sys.argv[1])), indent=2, sort_keys=True))
