"""T-114. Can the selected flanking calls constrain the masked end? Standard library only."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import combinations_with_replacement, pairwise, product
import json
from pathlib import Path
from statistics import mean

PIN = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"
PAD = 25


@dataclass(frozen=True)
class Call:
    row: int
    ns: int
    us: int
    length_ns: int
    length_us: int
    good: bool
    label: int


@dataclass(frozen=True)
class View:
    # Microsecond equivalents of starts and durations before feature clipping.
    left: int
    m: int
    n: int
    right: int
    earlier: int
    later: int
    duration_m: int
    duration_n: int


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Use the original Haifa annotation CSV")

    def ns(x):
        return round(Decimal(x) * 10**9)

    def us(x):
        return round(float(x) * 10**6)

    files = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, d in enumerate(csv.DictReader(f), 2):
            start = d["TfS"]
            values = [d[f"ICI{j}"] or "0" for j in range(1, 40)]
            gaps = list(map(us, values))
            while gaps and gaps[-1] == 0:
                gaps.pop()
            length = sum(map(ns, values))
            assert min(map(ns, values)) >= 0 and abs(ns(start) - 1000 * us(start)) <= 501
            assert abs(length - 1000 * sum(gaps)) <= 19501
            files[d["Recording"]].append(
                Call(
                    row,
                    ns(start),
                    us(start),
                    length,
                    sum(gaps),
                    bool(gaps) and min(gaps) > 0,
                    int(d["SegmentWhale"]),
                )
            )
    assert len(files) == 17 and sum(map(len, files.values())) == 5731
    return files


def number(seq, hidden=None):
    # Same start and row tie-break as the birth-label correction. Endpoints count.
    live = []
    labels = {}
    for c in seq:
        live = [(e, k) for e, k in live if e >= c.ns]
        k = 1 + max((k for e, k in live), default=0)
        labels[c.row] = k
        live.append((c.ns + (1000 if c.row == hidden else c.length_ns), k))
    return labels


def select(seq, i, labels):
    match = labels[seq[i].row]
    left = next((j for j in range(i - 1, -1, -1) if labels[seq[j].row] == match), None)
    right = next((j for j in range(i + 1, len(seq)) if labels[seq[j].row] == match), None)
    if left is None or right is None:
        return "edge"
    if max(seq[i].us - seq[left].us, seq[right].us - seq[i].us) > 30_000_000:
        return "long"
    if i == left + 1 or right == i + 1:
        return "no_other"
    w = seq[left : right + 1]
    if not all(c.good for c in w):
        return "quality"
    if any(b.us - a.us <= 2000 for a, b in pairwise(w)):
        return "tie"
    return left, right


def windows(files, dummy, counts=None):
    reasons = Counter()
    masks = []
    truth = {}
    changes = set()
    for name, source in sorted(files.items()):
        timeline = sorted(source, key=lambda c: (c.ns, c.row))
        seq = sorted(source, key=lambda c: (c.us, f"S05:{c.row}"))
        original = {c.row: c.label for c in seq}
        assert number(timeline) == original
        positions = {c.row: i for i, c in enumerate(timeline)}
        kept = []
        for i, c in enumerate(seq):
            labels = number(timeline, c.row) if dummy else original
            if labels != original:
                changes.add(c.row)
            choice = select(seq, i, labels)
            if isinstance(choice, str):
                reasons[choice] += 1
                continue
            left, right = choice
            kept.append((right, left, i))
        last = -1
        for right, left, i in sorted(kept):
            previous, m, b, n, r = (seq[j] for j in (left, i - 1, i, i + 1, right))
            # Adjacency in the WHOLE ordered table, never a renumbered quality subset.
            pos = positions[b.row]
            assert 0 < pos < len(seq) - 1 and timeline[pos - 1] == m and timeline[pos + 1] == n
            assert previous.us < m.us < b.us < n.us < r.us and n.ns < r.ns
            view = View(
                b.us - previous.us,
                b.us - m.us,
                n.us - b.us,
                r.us - b.us,
                previous.length_us,
                r.length_us,
                m.length_us,
                n.length_us,
            )
            masks.append((name, b.row, left > last, view))
            if counts is not None:
                counts[b.row] = right - i - 1
            if left > last:
                last = right
            truth[b.row] = (b.length_ns, n.ns - b.ns)
            reasons["keep"] += 1
    return sorted(masks, key=lambda z: (z[0], z[1])), truth, changes, reasons


def decide(x, durations):
    earlier, later = durations
    lower = earlier >= x.m + x.n + PAD
    upper = later >= x.right - x.n + PAD
    if lower and upper:
        return "conflict"
    return "open" if lower else "ended" if upper else "abstain"


def forecasts(masks, offset=0):
    out = []
    groups = defaultdict(list)
    for item in masks:
        groups[item[0]].append(item)
    for name, items in groups.items():
        for i, (_, row, disjoint, x) in enumerate(items):
            donor = items[(i + offset) % len(items)][3]
            call = decide(x, (donor.duration_m, donor.duration_n))
            base = min(x.earlier if x.left <= x.right else x.later, x.right + PAD)
            alt = base
            if call == "open":
                alt = max(base, x.n - PAD)
            elif call == "ended":
                alt = min(base, x.n + PAD)
            out.append((name, row, disjoint, call, base, alt))
    return out


def evaluate(predictions, truth):
    counts = Counter()
    errors = []
    for file, row, disjoint, call, base, alt in predictions:
        duration, boundary = truth[row]
        actual = duration >= boundary
        counts["through"] += int(actual)
        counts[call] += 1
        counts["changed"] += int(base != alt)
        if call in ("open", "ended") and actual != (call == "open"):
            counts["wrong"] += 1
        errors.append((abs(duration - base * 1000) / 1e6, abs(duration - alt * 1000) / 1e6))
    assert len(errors) > 0
    return dict(
        n=len(errors),
        counts=counts,
        baseline=mean(v[0] for v in errors),
        bounded=mean(v[1] for v in errors),
        saving=mean(v - w for v, w in errors),
        worse=sum(w > v for v, w in errors),
    )


def tiny():
    # No real data. Four possible times, ties in input order. R can be later than N+1.
    cases = Counter()
    for t in combinations_with_replacement(range(4), 5):
        for length in product(range(4), repeat=5):
            e = [u + v for u, v in zip(t, length)]
            k = []
            for i, u in enumerate(t):
                k.append(1 + max((k[j] for j in range(i) if e[j] >= u), default=0))
            for i in (1, 2):
                if k[i + 1] == k[i] or k[i] not in k[i + 2 :]:
                    continue
                r = k.index(k[i], i + 2)
                if r == i + 2 and e[i + 1] < t[r]:
                    assert e[i] >= t[i + 1]
                    cases["count_one"] += 1
                if e[i - 1] >= t[i + 1]:
                    assert e[i] >= t[i + 1]
                    cases["open"] += 1
                if e[i + 1] >= t[r]:
                    assert e[i] < t[i + 1]
                    cases["ended"] += 1
    assert min(cases["open"], cases["ended"]) > 0
    # Same starts, flanking durations, intervening counts, and chosen
    # neighbors. Without numeric labels both target endings are possible.
    for end, want in [(31, [1, 2, 1, 2, 1, 1, 2]), (42, [1, 2, 1, 2, 3, 1, 2])]:
        ends = [12, 13, 35, end, 45, 62, 63]
        seq = [
            Call(
                i, 10 * i * 10**6, 10 * i * 1000, (e - 10 * i) * 10**6, (e - 10 * i) * 1000, True, 0
            )
            for i, e in enumerate(ends)
        ]
        labels = number(seq)
        assert list(labels.values()) == want and select(seq, 3, labels) == (1, 6)
        assert (
            decide(View(20000, 10000, 10000, 30000, 3000, 3000, 15000, 5000), (15000, 5000))
            == "abstain"
        )
    return cases


def extra(masks, counts, truth):
    # Post-score check suggested by @vezmenov. Only one extra input:
    # how many starts lie between the target and the next same-number row?
    predictions = []
    wrong = total = overlap = 0
    files = set()
    for name, key, disjoint, x in masks:
        call = decide(x, (x.duration_m, x.duration_n))
        short = x.n + x.duration_n + PAD <= x.right
        if short and counts[key] == 1:
            overlap += int(call != "abstain")
            files.add(name)
            assert call != "ended"
            call = "open"
        if short:
            total += 1
            wrong += int(truth[key][0] < truth[key][1])
        base = min(x.earlier if x.left <= x.right else x.later, x.right + PAD)
        z = (
            max(base, x.n - PAD)
            if call == "open"
            else min(base, x.n + PAD)
            if call == "ended"
            else base
        )
        predictions.append((name, key, disjoint, call, base, z))
    return dict(
        count_rule=evaluate(predictions, truth),
        overlap=overlap,
        files=len(files),
        without_count=total,
        errors_without_count=wrong,
        disjoint=evaluate([r for r in predictions if r[2]], truth),
    )


def run(path):
    files = read(path)
    # Target order within file, not lexical row id.
    order = {c.row: c.us for seq in files.values() for c in seq}
    selected = set()
    result = {}
    for dummy in (False, True):
        counts = {}
        masks, truth, changes, reasons = windows(files, dummy, counts)
        masks.sort(key=lambda x: (x[0], order[x[1]], f"S05:{x[1]}"))
        preds = forecasts(masks)
        seal = sha256(json.dumps(preds, separators=(",", ":")).encode()).hexdigest()
        names = sorted(set(r[0] for r in preds))
        actual = evaluate(preds, truth)
        by_file = [evaluate([r for r in preds if r[0] == n], truth) for n in names]
        omit = [evaluate([r for r in preds if r[0] != n], truth)["saving"] for n in names]
        info = dict(
            flow=reasons,
            seal=seal,
            primary=actual,
            disjoint=evaluate([r for r in preds if r[2]], truth),
            shift=evaluate(forecasts(masks, 1), truth),
            backward=evaluate(forecasts(masks, -1), truth),
            files=len(names),
            by_file=by_file,
            omit_range=[min(omit), max(omit)],
            certified_files=sum(bool(q["counts"]["open"] + q["counts"]["ended"]) for q in by_file),
        )
        if not dummy:
            assert len(masks) == 1419 and info["disjoint"]["n"] == 394
            c = actual["counts"]
            info["useful"] = (
                c["open"] + c["ended"] >= 15
                and info["certified_files"] >= 3
                and c["conflict"] == c["wrong"] == actual["worse"] == 0
            )
            result["post_score"] = extra(masks, counts, truth)
            selected = set(truth)
            result["original"] = info
        else:
            info.update(
                labels_changed=sum(i in changes for i in selected),
                lost=len(selected - truth.keys()),
                new=len(truth.keys() - selected),
                both=len(selected & truth.keys()),
            )
            result["dummy_first"] = info
    return result


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("source", nargs="?", type=Path)
    a = ap.parse_args()
    if not __debug__:
        raise RuntimeError("Use normal Python without optimization")
    example = tiny()
    print(
        json.dumps(
            dict(fixture=example, results=run(a.source) if a.source else {}),
            indent=2,
            sort_keys=True,
        )
    )
