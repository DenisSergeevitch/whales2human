"""Audit H11 and H13 directly from decimal timestamps and source wearer IDs."""

from collections import Counter, defaultdict
from decimal import Decimal as D
from functools import cache
from itertools import islice
import json
from math import log, log2
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent)] + [str(Path(__file__).resolve().parents[1] / d) for d in ("anticipated-ending", "second-gap-surprise")]
import check_structure as other
import check_surprise as audit


def same(a, b):
    if abs(float(a) - float(b)) <= 1e-8:
        return
    raise AssertionError((a, b))


def describe(t):
    d = other.gaps(t)
    return tuple(
        1 if y / x >= D("1.25") else -1 if y / x <= D(".8") else 0 for x, y in zip(d, d[1:])
    )


class Data:
    def __init__(self, path):
        records, self.whales = audit.source(path)
        disputed = other.disputed(records)
        self.time, self.role, self.rec, self.tag, self.kind = {}, {}, {}, {}, {}
        self.previous, self.activity, self.link = {}, {}, {}
        self.clean = set()
        self.valid = set()
        self.cases = {"H11": {}, "H13": {}}
        for rec, lines in records.items():
            tag = rec[2:6]
            if tag not in other.TAGS:
                continue
            for i, r, t, complete in lines:
                self.time[i], self.role[i], self.tag[i], self.rec[i] = t, r, tag, rec
                self.kind[i] = describe(t)
                if i in disputed or not complete:
                    continue
                if other.clean(tag, t) and other.ok(t):
                    self.valid.add(i)
                if audit.valid(i, t, lines) and t[2] + D(".5") < other.CUTOFF.get(
                    tag, D("Infinity")
                ):
                    self.clean.add(i)
            self.match(lines)

    def match(self, lines):
        # Work by onset buckets. Tied and damaged starts still block older histories.
        seen = {}
        all_at, wear_at = defaultdict(list), defaultdict(list)
        for i, r, t, _ in lines:
            all_at[t[0]].append(i)
            if r == 1:
                wear_at[t[0]].append(i)
        for t in sorted(wear_at):
            if len(all_at[t]) > 1:
                continue
            (b,) = wear_at[t]
            past = max((v for v in wear_at if t - 30 <= v < t), default=None)
            if past is None or len(wear_at[past]) != 1:
                continue
            (u,) = wear_at[past]
            self.previous[b] = u
            roles = [r for _, r, m, _ in lines if t - 10 <= m[0] < t]
            self.activity[b] = [roles.count(1), len(roles) - roles.count(1)]
            if {b, u} <= self.valid and self.time[u][-1] < t:
                k = self.kind[b]
                self.link[b] = (self.kind[u], k)
                if k in seen:
                    self.cases["H11"][b] = seen[k]
                seen[k] = b
            last = max(v for v in all_at if v < t)
            if last < t - 10 or len(all_at[last]) > 1:
                continue
            (a,) = all_at[last]
            if self.role[a] == 1 or not {u, a, b} <= self.clean:
                continue
            if any(self.time[v][2] > t - D(".6") for v in [u, a]):
                continue
            if not any(t < v <= self.time[b][2] for v in all_at):
                self.cases["H13"][b] = a

    def pool(self, tags, i):
        return frozenset(
            t for t in tags if self.whales[t] != self.whales[self.tag[i]] and t != self.tag[i]
        )

    @cache
    def probs(self, tags):
        pairs = [v for i, v in self.link.items() if self.tag[i] in tags]
        return (
            Counter(pairs),
            Counter(u for u, b in pairs),
            Counter(b for u, b in pairs),
            len(pairs),
        )

    def bits(self, i, tags):
        pairs, prior, now, n = self.probs(tags)
        u, b = self.link[i]
        p = (2 * now[b] + 1) / (2 * n + len(now) + 1)
        return -log2(p), log2(prior[u] + 4) - log2(pairs[u, b] + 4 * p)

    @cache
    def extra(self, i):
        t = self.time[i]
        return sum(x - t[2] <= D(".5") for x in t) - 3

    @cache
    def bank(self, tags, wear):
        return [i for i in self.clean if self.tag[i] in tags and (self.role[i] == 1) == wear]

    @cache
    def gaps(self, i):
        return tuple(float(x) for x in audit.intervals(self.time[i]))

    @cache
    def ranking(self, i):
        x, y = self.gaps(i)

        def distance(j):
            a, b = self.gaps(j)
            return round(log(x / a) ** 2 + log(y / b) ** 2, 12), j

        return sorted(self.bank(tuple(audit.DEV), self.role[i] == 1), key=distance)

    @cache
    def expect(self, i, tags):
        match = islice((v for v in self.ranking(i) if self.tag[v] in tags), 32)
        return mean(self.extra(j) for j in match)

    @cache
    def average(self, tags, wear):
        return mean(map(self.extra, self.bank(tags, wear)))

    def row(self, name, b, tags):
        tags = self.pool(tags, b)
        a = self.cases[name][b]
        u = self.previous[b]
        info = dict(B=b, U=u)
        start = self.time[b][0]
        if name == "H11":

            def vals(i):
                t = self.time[i]
                p = self.previous[i]
                v = self.time[p]
                return [
                    log((v[-1] - v[0]) / (len(v) - 1)),
                    log(len(v) - 1),
                    log(t[0] - v[0]),
                    int(self.kind[i] == self.kind[p]),
                    self.activity[i][1],
                    self.bits(i, tags)[1],
                ]

            left, right = vals(a), vals(b)
            x = [later - earlier for earlier, later in zip(left, right)]
            y = log(self.time[b][-1] - start) - log(self.time[a][-1] - self.time[a][0])
            info.update(
                earlier=a,
                earlier_U=self.previous[a],
                subset=int(left[3] + right[3] == 0),
                role=1,
                naive=0,
            )
        else:
            pa, pb = self.expect(a, tags), self.expect(b, tags)
            x = [log(d) for i in (u, a, b) for d in self.gaps(i)]
            x.extend(
                [
                    self.extra(u),
                    log(start - self.time[a][0]),
                    log(start - self.time[u][0]),
                    *self.activity[b],
                    pa,
                    pb,
                    self.extra(a) - pa,
                ]
            )
            y = self.extra(b)
            info.update(
                A=a,
                role=self.role[a],
                naive=pb,
                mean_B=self.average(tags, True),
                mean_A=self.average(tags, False),
                expected_A=pa,
                count_A=self.extra(a),
                subset=int(start - self.time[a][2] >= D(".8")),
            )
        return dict(x=x, y=y, cue=x[-1], tag=self.tag[b], rec=self.rec[b], **info)


def verify_table(rows, stored, left, right):
    assert len(rows) == stored["n"]
    if not rows:
        return
    a, b = [], []
    for block in other.blocks(rows, lambda r: r["tag"]):
        day = stored["dates"][block[0]["tag"]]
        assert day["n"] == len(block)
        a.append(mean(map(left, block)))
        b.append(mean(map(right, block)))
        same(day["base"], a[-1])
        same(day["full"], b[-1])
    same(stored["base"], mean(a))
    same(stored["full"], mean(b))
    same(stored["gain"], 100 * (mean(a) - mean(b)) / mean(a))
    assert stored["wins"] == sum(x > y for x, y in zip(a, b))
    assert len(stored["dates"]) == len(a)
    if len(a) > 1:
        diffs = [x - y for x, y in zip(a, b)]
        drops = [mean(diffs[:j] + diffs[j + 1 :]) for j in range(len(diffs))]
        same(stored["delete"][0], min(drops))
        same(stored["delete"][1], max(drops))


def check(data, name, report, folder, refit):
    paired = name == "H11"
    suffix = "-refit" if refit else ""
    saved = other.load(folder / (name + suffix + ".csv"))
    expected = data.cases[name]
    counts = Counter(data.tag[i] for i in expected)
    omit = min(audit.DEV, key=lambda t: (-counts[t], t))
    assert omit == report["omit"]
    dev = frozenset(audit.DEV) - ({omit} if refit else set())
    ids = [i for i in expected if data.tag[i] in dev or data.tag[i] in other.LATER]
    assert len(saved) == len(ids) and set(int(r["B"]) for r in saved) == set(ids)

    @cache
    def models(tags):
        train = [data.row(name, i, tags) for i in expected if data.tag[i] in tags]
        if paired:
            train.extend([dict(x=[-v for v in r["x"]], y=-r["y"]) for r in train])
        n = len(train[0]["x"])

        def link(v):
            return v if paired else max(v, 0.0)

        base, _ = audit.fit(train, range(n - 1), transform=link, tolerance=1e-14)
        full, slope = audit.fit(train, range(n), transform=link, tolerance=1e-14)
        return base, full, slope

    rows = []
    for line in saved:
        b = int(line["B"])
        r = data.row(name, b, dev)
        base, full, _ = models(data.pool(dev, b))
        r.update(base=base(r), full=full(r))
        for k, v in r.items():
            if k in ("rec", "tag"):
                assert line[k] == v
            elif k != "x":
                same(v, line[k])
        rows.append(r)
    same(report["refit_slope" if refit else "slope"], models(dev)[2])
    if not paired:
        lookup = {int(r["B"]): r["shift"] for r in saved}
        for block in other.blocks(rows, lambda r: (r["rec"], r["role"])):
            if len({r["cue"] for r in block}) == 1:
                assert all(lookup[r["B"]] == "" for r in block)
                continue
            for j, r in enumerate(block):
                predict = models(data.pool(dev, r["B"]))[1]
                err = []
                for shift in range(1, len(block)):
                    z = block[(j + shift) % len(block)]["cue"]
                    err.append((predict(dict(x=r["x"][:-1] + [z])) - r["y"]) ** 2)
                r["shift"] = mean(err)
                same(r["shift"], lookup[r["B"]])
    for label, tags in [("development", dev), ("later", other.LATER)]:
        part = report[label]
        sample = [r for r in rows if r["tag"] in tags]

        def loss(k, y="y"):
            return lambda r: (r[k] - r[y]) ** 2

        verify_table(sample, part["refit" if refit else "primary"], loss("base"), loss("full"))
        if refit:
            continue
        assert part["segments"] == len({r["rec"] for r in sample})
        verify_table(sample, part["simple"], loss("naive"), loss("full"))
        verify_table([r for r in sample if r["subset"]], part["subset"], loss("base"), loss("full"))
        if paired:
            assert part["informative"] == sum(abs(r["cue"]) > 1e-12 for r in sample)
            assert part["distinct"] == len({r[k] for r in sample for k in ("earlier", "B")})
            bits = [
                dict(tag=data.tag[i], cost=data.bits(i, data.pool(dev, i)))
                for i in data.link
                if data.tag[i] in tags
            ]
            verify_table(bits, part["logloss"], lambda r: r["cost"][0], lambda r: r["cost"][1])
        else:
            verify_table(
                [r for r in sample if "shift" in r],
                part["shift"],
                lambda r: r["shift"],
                loss("full"),
            )
            verify_table(
                sample, part["A"], loss("mean_A", "count_A"), loss("expected_A", "count_A")
            )
            verify_table(sample, part["B"], loss("mean_B"), loss("naive"))
    print(name + suffix, len(rows), "cases, predictions and date losses verified", flush=True)


def main(source, folder):
    if not __debug__:
        raise ValueError("Enable assertions for the audit")
    data = Data(source)
    summary = json.loads((folder / "summary.json").read_text())
    for tag in other.TAGS:
        selected = summary["selection"][tag]
        for k, indices in [
            ("H11 event", data.link),
            ("prefix_B", [i for i in data.clean if data.role[i] == 1]),
            ("prefix_A", [i for i in data.clean if data.role[i] != 1]),
            *data.cases.items(),
        ]:
            assert selected.get(k, 0) == sum(data.tag[i] == tag for i in indices)
    for name in data.cases:
        for refit in (False, True):
            check(data, name, summary[name], folder, refit)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))
