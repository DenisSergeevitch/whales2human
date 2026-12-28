"""Reconstruct T-297 local reciprocal brackets from the pinned S19A table."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D, InvalidOperation, ROUND_FLOOR
import hashlib
import json
from pathlib import Path
from statistics import median

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("sw091a", "sw091b")
DATE_KEYS = {"2015-04-01", "2015/04/01", "01-04-2015", "01/04/2015", "01-apr-15"}
GUARD = D(".002")
SCALE = D(".75")


def number(raw):
    try:
        value = D(raw)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    rec: str
    focal: D
    start: D
    gaps: tuple
    ipi: D

    @property
    def end(self):
        return self.start + sum(self.gaps)


@dataclass(frozen=True)
class Link:
    a: Mark
    b: Mark

    @property
    def lines(self):
        return self.a.line, self.b.line

    @property
    def rec(self):
        return self.a.rec, self.b.rec

    @property
    def lag(self):
        return (self.b.start - self.a.start) * 1000

    @property
    def direction(self):
        return {(D(1), D(0)): 1, (D(0), D(1)): -1}.get((self.a.focal, self.b.focal))


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A checksum mismatch")
    streams = defaultdict(list)
    counts, incomplete = Counter(), {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            tag = row["Tag"]
            if tag not in TAGS or row["Date"].strip().lower() not in DATE_KEYS:
                continue
            counts[tag] += 1
            start = number(row["TsTo"])
            n = int(row["nClicks"])
            if start is None or not 4 <= n <= 41:
                incomplete[line] = "start or click count"
                continue
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, n))
            if any(gap is None or gap <= 0 for gap in gaps):
                incomplete[line] = "missing or nonpositive gap"
                continue
            pulses = [number(row[f"IPI{i}"]) for i in range(1, min(n, 40) + 1)]
            good = [p for p in pulses if p is not None and 0 < p < 65535]
            streams[tag].append(Mark(line, tag, row["REC"], number(row["Focal"]), start,
                                     gaps, median(good) if len(good) >= 3 else None))
    return streams, counts, incomplete


def matches(streams):
    candidates = [
        Link(a, b) for a in streams[TAGS[0]] for b in streams[TAGS[1]]
        if len(a.gaps) == len(b.gaps) and all(
            abs(x - y) <= GUARD for x, y in zip(a.gaps, b.gaps)
        )
    ]
    bins = Counter(int((link.lag / 1000 + D(".5")).to_integral_value(rounding=ROUND_FLOOR))
                   for link in candidates)
    top = bins.most_common(2)
    if not top or top[0][1] < 5 or (len(top) > 1 and top[0][1] == top[1][1]):
        return candidates, top, [], []
    within = [link for link in candidates if abs(link.lag - top[0][0] * 1000) <= 1500]
    counts = Counter(line for link in within for line in link.lines)
    links = [link for link in within if all(counts[line] == 1 for line in link.lines)]
    return candidates, top, within, sorted(links, key=lambda link: (link.a.start, link.lines))


def block_links(links):
    blocks = []
    for link in links:
        if not blocks:
            blocks.append([link])
            continue
        prior = blocks[-1][-1]
        if (link.rec != prior.rec or link.a.start - prior.a.start > 120
                or link.b.start - prior.b.start > 120):
            blocks.append([])
        blocks[-1].append(link)
    return blocks


def attribution(streams, candidates, links):
    in_candidate = {line for link in candidates for line in link.lines}
    signature_values = [
        [mark.ipi for mark in streams[tag] if mark.focal == 1 and mark.ipi is not None
         and mark.line not in in_candidate] for tag in TAGS
    ]
    support = dict(zip(TAGS, map(len, signature_values)))
    signatures = [median(vals) if vals else None for vals in signature_values]
    references_ok = min(support.values()) >= 10 and abs(signatures[0] - signatures[1]) >= D(".10")
    overlapping = set()
    for marks in streams.values():
        by_rec = defaultdict(list)
        for mark in marks:
            by_rec[mark.rec].append(mark)
        for group in by_rec.values():
            ordered = sorted(group, key=lambda mark: mark.start)
            for i, a in enumerate(ordered):
                for b in ordered[i + 1:]:
                    if b.start > a.end:
                        break
                    overlapping.update((a.line, b.line))
    ties = Counter((mark.tag, mark.start) for link in links for mark in (link.a, link.b))
    eligible, supported, reasons = set(), set(), {}
    for link in links:
        if any(line in overlapping for line in link.lines):
            reasons[link.lines] = "overlap"
            continue
        if any(ties[mark.tag, mark.start] > 1 for mark in (link.a, link.b)):
            reasons[link.lines] = "tie"
            continue
        if link.direction is None:
            reasons[link.lines] = "no exclusive credit"
            continue
        eligible.add(link.lines)
        if not references_ok:
            reasons[link.lines] = "signature gate"
            continue
        own, other = signatures if link.direction == 1 else reversed(signatures)
        center = (own + other) / 2
        if all(p is not None and abs(p - center) <= center / 4
               and abs(p - own) < abs(p - other) for p in (link.a.ipi, link.b.ipi)):
            supported.add(link.lines)
        else:
            reasons[link.lines] = "IPI abstention"
    return support, signatures, eligible, supported, reasons


def triples(block, allowed):
    selected, excluded = [], []
    i = 0
    while i + 2 < len(block):
        first, center, last = ts = block[i:i+3]
        locator = [link.lines for link in ts]
        if any(link.lines not in allowed for link in ts):
            reason = "unusable link"
        elif not first.direction == last.direction == -center.direction:
            reason = "no reciprocal bracket"
        elif any(getattr(last, tag).start - getattr(first, tag).start > 15 for tag in ("a", "b")):
            reason = "span"
        elif any(getattr(y, tag).start - getattr(x, tag).end <= GUARD
                 for x, y in zip(ts, ts[1:]) for tag in ("a", "b")):
            reason = "order or guard"
        else:
            selected.append(ts)
            i += 3
            continue
        excluded.append((locator, reason))
        i += 1
    return selected, excluded


def contrast(ts):
    a, middle, b = ts
    left = middle.a.start - a.a.start
    right = b.a.start - middle.a.start
    w = right / (left + right)
    gap = w * left + (1 - w) * right
    residual = middle.lag - (w * a.lag + (1 - w) * b.lag)
    return (middle.direction * SCALE * residual,
            middle.direction * SCALE * (middle.lag - a.lag), gap, residual)


def constant_source(links, error, rate, pad):
    lower, upper = links[0].lag - error, links[0].lag + error
    for previous, current in zip(links, links[1:]):
        extra = rate * (current.a.start - previous.a.start + pad)
        lower = max(lower - extra, current.lag - error)
        upper = min(upper + extra, current.lag + error)
        if lower > upper:
            return False
    return True


def sign(value, half_width=0):
    return "opening" if value > half_width else "closing" if value < -half_width else "unresolved"


def compare(early, later):
    first, first_naive, g0, res0 = contrast(early)
    second, second_naive, g1, res1 = contrast(later)
    change = second - first
    detail = dict(triples=[[link.lines for link in triple] for triple in (early, later)],
                  direction=early[1].direction, change=change, nominal_sign=sign(change),
                  comparator=second_naive - first_naive, comparator_sign=sign(second_naive - first_naive),
                  above_3m=abs(change) > 3, scenarios={})
    for name, error, rate, pad in (
        ("primary", D(1), D(".05"), GUARD),
        ("affine", D(1), D(0), GUARD),
        ("double", D(2), D(".10"), 2 * GUARD),
    ):
        width = SCALE * (4 * error + rate * (g0 + g1 + 2 * pad))
        detail["scenarios"][name] = dict(
            interval=(change - width, change + width),
            sign=sign(change, width),
            constant_source_feasible=constant_source(early + later, error, rate, pad),
            minimum_lag_residual=[max(D(0), abs(res) - 2 * error) for res in (res0, res1)],
            minimum_local_lag_rate=[max(D(0), abs(res) - 2 * error) / (gap + pad)
                                    for res, gap in ((res0, g0), (res1, g1))],
            static_geometry_intervals={
                str(r): (change - width - 4 * r, change + width + 4 * r) for r in (1, 5)
            },
            motion_geometry_intervals={
                str(r): (change - width - 4 * r - 3 * (g0 + g1),
                         change + width + 4 * r + 3 * (g0 + g1))
                for r in (1, 5)
            },
        )
    return detail


def scan(blocks, allowed):
    output = []
    for block in blocks:
        accepted, rejected = triples(block, allowed)
        comparisons, abstained = [], []
        fully_disjoint = 0
        for direction in (1, -1):
            ordered = [triple for triple in accepted if triple[1].direction == direction]
            last_end = None
            for early, later in zip(ordered, ordered[1:]):
                if any(getattr(later[0], tag).start - getattr(early[-1], tag).end <= GUARD
                       or getattr(later[1], tag).start - getattr(early[-1], tag).end > 30
                       for tag in ("a", "b")):
                    abstained.append(([early[1].lines, later[1].lines], "order or horizon"))
                    continue
                comparisons.append(compare(early, later))
                if last_end is None or early[0].a.start > last_end:
                    fully_disjoint += 1
                    last_end = later[-1].a.start
        output.append(dict(
            rec=block[0].rec, links=[link.lines for link in block],
            brackets=[[link.lines for link in triplet] for triplet in accepted],
            rejected=rejected, abstained=abstained, comparisons=comparisons,
            fully_disjoint=fully_disjoint,
        ))
    return output


def report(path):
    streams, marks, incomplete = load(path)
    candidates, top, within, links = matches(streams)
    sizes, signatures, nominal, supported, reasons = attribution(streams, candidates, links)
    blocks = block_links(links)
    nominal_result, supported_result = scan(blocks, nominal), scan(blocks, supported)
    deletion = {}
    for line in sorted(supported):
        screened = scan(blocks, supported - {line})
        deletion[str(line)] = [row["triples"] for b in screened for row in b["comparisons"]
                               if row["scenarios"]["primary"]["sign"] != "unresolved"]
    return dict(
        marks=marks, incomplete=incomplete, candidates=len(candidates), top_bins=top,
        within=len(within), links=len(links), signature_sizes=sizes, signatures=signatures,
        nominal_links=len(nominal), supported_links=len(supported), reasons=Counter(reasons.values()),
        link_exclusions={str(key): reason for key, reason in reasons.items()},
        nominal=nominal_result, supported=supported_result, deletion=deletion,
    )


def self_test():
    def triple(reverse, start, values):
        result = []
        for i, (direction, q) in enumerate(zip((reverse, -reverse, reverse), values)):
            x = D(start + i)
            lag = D(".07") * x + D("7") + direction * q / D("1.5")
            result.append(Link(Mark(i, "a", "x", D(direction == 1), x, (), None),
                               Mark(i + 50, "b", "x", D(direction == -1),
                                    x + lag / 1000, (), None)))
        return result
    for direction in (1, -1):
        for q in (D(0), D(3), D(-3)):
            assert abs(contrast(triple(direction, 10, [q] * 3))[0] - q) < D("1e-20")
    early = triple(1, 0, [D(0)] * 3)
    for q, expected in ((D(4), "opening"), (D(-4), "closing")):
        later = triple(1, 10, [q] * 3)
        assert compare(early, later)["nominal_sign"] == expected
    assert not triples(early, {early[0].lines, early[2].lines})[0]
    print("self-test passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--retag", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.retag:
        print(json.dumps(report(args.retag), default=str, indent=2))
    elif not args.self_test:
        parser.error("provide --retag or --self-test")


if __name__ == "__main__":
    main()
