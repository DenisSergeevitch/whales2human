"""Forecast B4 from B's opening and the order of two annotated starts."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from pathlib import Path
from random import Random
from statistics import fmean

MS = 10000  # 0.1 microsecond ticks, not a measurement accuracy
DEV = "106a 114b 119b 061b 078a 085a 090a".split()


def read(path, tags, *, collapse_zeros=False, retagged=False):
    name = ("S01/sperm-whale-dialogues.csv" if tags == DEV and not retagged else
            "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = Path(__file__).parents[1] / "inputs.sha256"
    if not any(x.split() == [digest, name] for x in manifest.read_text().splitlines()):
        raise ValueError(f"Unexpected version for {name}")
    records = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as data:
        for row, r in enumerate(csv.DictReader(data), 2):
            if r["REC"][2:6] not in tags:
                continue
            n = int(r["nClicks"])
            if retagged and n > 41:
                print("incomplete alternate marks", row, n)
                n = 41
            keys = ["TsTo"] + [f"ICI{i}" for i in range(1, n)]
            ticks = [round(float(r[k]) * MS * 1000) for k in keys]
            if collapse_zeros and 0 in ticks[1:]:
                print("zero gap in alternate view", row)
                ticks = [ticks[0]] + [g for g in ticks[1:] if g != 0]
            if any(g <= 0 for g in ticks[1:]) or int(r["Whale"]) <= 0:
                raise ValueError(row)
            records[r["REC"]][row] = int(r["Whale"]), tuple(accumulate(ticks))
    print(name, "file rows", row - 1)
    return records


@dataclass(frozen=True)
class Trial:
    rec: str
    role: int
    a: int
    b: int
    start: int
    sign: int  # +1 if B leads, predicting a longer gap
    first: int
    last: int
    status: str
    actual: int | None

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def base(self):
        return (self.first + self.last) / 2

    def gain(self, step=5):
        residual = (self.actual - self.base) / MS
        return abs(residual) - abs(residual - self.sign * step)


def contested(rows, owner, t, end):
    return any(i != owner and abs(x-t) <= 2*MS and x <= end
               for i, (_, times) in rows.items() for x in times)


def decide(rows, b, early):
    role, times = rows[b]
    if len(times) < 3:
        return "short"
    t, u, v = times[:3]
    lo, hi = sorted((u-t, v-u))
    if lo < 30*MS or hi > 300*MS or hi*5 > lo*6:
        return "irregular"
    others = [i for i, (_, xs) in rows.items()
              if i != b and xs[0] <= v and abs(xs[0]-t) <= 250*MS]
    if len(others) != 1:
        return "multiple" if others else "alone"
    a = others[0]
    other, xs = rows[a]
    s = xs[0]
    if role == other:
        return "same"
    if abs(s-t) < 10*MS or v-s < 50*MS or (early and s > u):
        return "timing"
    if contested(rows, a, s, v) or any(contested(rows, b, x, v) for x in (t, u, v)):
        return "prefix"
    return a, (1 if s > t else -1), u-t, v-u


def trials(records, shift=0, early=False, audit=False):
    issued, counts = [], Counter()
    for rec, raw in records.items():
        rows = {i: (r, tuple(t + (shift*MS if r != 1 else 0) for t in ts))
                for i, (r, ts) in raw.items()}
        for b, (role, times) in rows.items():
            choice = decide(rows, b, early)
            if audit and len(times) >= 3:
                end = times[2]
                prefix = {i: (r, tuple(x for x in ts if x <= end))
                          for i, (r, ts) in rows.items() if ts[0] <= end}
                assert decide(prefix, b, early) == choice
            if isinstance(choice, str):
                counts[choice] += 1
                continue
            a, sign, first, last = choice
            actual = times[3]-times[2] if len(times) > 3 else None
            if actual is None:
                status = "missing"
            elif actual > 500*MS:
                status = "late"
            elif contested(rows, b, times[3], times[3]+2*MS):
                status = "contested"
            else:
                status = "ok"
            issued.append(Trial(rec, role, a, b, times[0], sign, first, last, status, actual))
    if audit:
        print("abstentions", counts, "issued", Counter((x.sign, x.status) for x in issued))
    return issued


def groups(items, key):
    out = defaultdict(list)
    for x in items:
        out[key(x)].append(x)
    return out


def summary(items):
    days = groups(items, lambda x: x.tag)

    def average(f):
        return fmean(fmean(f(x) for x in d) for d in days.values())

    errors = [average(lambda x: abs(x.actual - predict(x))/MS) for predict in (
        lambda x: x.base, lambda x: x.base + x.sign*5*MS, lambda x: x.last,
        lambda x: x.base - 5*MS, lambda x: x.base + 5*MS)]
    return errors + [average(Trial.gain)]


def display(label, items):
    values = summary(items) if items else []
    print(label, len(items), "B leads", sum(x.sign == 1 for x in items),
          *(f"{v:.6f}" for v in values))


def rotate(items):
    blocks = groups(items, lambda x: (x.rec, x.role))
    count = Counter(x.tag for x in items)
    mixed, choices = 0, []
    for key in sorted(blocks):
        block = sorted(blocks[key], key=lambda x: (x.start, x.b))
        n = len(block)
        mixed += n if len({x.sign for x in block}) > 1 else 0
        # Absolute loss gain in doubled ticks, for either sign of the step.
        diff = [2*x.actual - x.first - x.last for x in block]
        choices.append((block[0].tag, [
            sum(abs(d) - abs(d - block[(i+j) % n].sign*10*MS)
                for i, d in enumerate(diff)) for j in range(n)]))

    def value(rng):
        sums = Counter()
        for tag, gains in choices:
            sums[tag] += rng.choice(gains) if rng else gains[0]
        return fmean(sums[t]/count[t] for t in sorted(count))/(2*MS)

    actual = value(None)
    assert abs(actual-summary(items)[-1]) < 1e-10
    rng = Random(42)
    null = [value(rng) for _ in range(9999)]
    print("blocks", len(blocks), "mixed rows", mixed, "null mean", fmean(null),
          "tail", (1+sum(v >= actual for v in null))/10000)


def paired(items):
    """Post hoc checks on the same two rows, whichever was the target."""
    pairs = groups(items, lambda x: tuple(sorted((x.a, x.b))))
    recs = {x.rec for x in items}
    print("scored RECs, unordered pairs", len(recs), len(pairs))
    print("wins by sign", Counter((x.sign, x.gain() > 0) for x in items))
    print("pooled gain", fmean(map(Trial.gain, items)))
    days = groups(pairs.values(), lambda pair: pair[0].tag)
    print("pair-weighted gain", fmean(
        fmean(fmean(map(Trial.gain, pair)) for pair in day) for day in days.values()))
    for sign in (-1, 1):
        display(f"prefer {sign}", [next((x for x in p if x.sign == sign), p[0])
                                    for p in pairs.values()])
    joint, closer = Counter(), Counter()
    for key, pair in pairs.items():
        if len(pair) != 2:
            continue
        lead, lag = sorted(pair, key=lambda x: x.start)
        joint[tuple("short" if x.actual < x.base else "long" if x.actual > x.base
                    else "equal" for x in (lead, lag))] += 1
        before = (lag.start + lag.first + lag.last -
                  lead.start - lead.first - lead.last)
        after = before + lag.actual - lead.actual
        closer[lead.tag, abs(after) < abs(before)] += 1
        if key in ((1784, 1785), (1917, 1918)):
            print("W03", key, "B3, B4 separation", abs(before)/MS, abs(after)/MS)
    print("earlier, later", joint, "closer", closer)


def panel(path, tags, details):
    records = read(path, tags)
    issued = trials(records, audit=True)
    scored = [x for x in issued if x.status == "ok"]
    print("tag REC rows clicks issued | n B-leads M order last minus plus gain (ms)")
    days = groups(scored, lambda x: x.tag)
    for t in tags:
        views = [r for rec, r in records.items() if rec[2:6] == t]
        calls = [ts for r in views for _, ts in r.values()]
        display((t, len(views), len(calls), sum(map(len, calls)),
                 sum(x.tag == t for x in issued)), days.get(t, []))
    display("all", scored)
    for sign in (-1, 1):
        display(f"sign {sign}", [x for x in scored if x.sign == sign])
    if details:
        print("REC A B sign first last status actual order-error gain (ms)")
        for x in issued:
            print(x.rec, x.a, x.b, x.sign, x.first/MS, x.last/MS, x.status,
                  *((x.actual/MS, abs(x.actual-x.base-x.sign*5*MS)/MS, x.gain())
                    if x.actual is not None else ()))
    if not scored:
        return
    paired(scored)
    steps = {0, 30} | {x.sign*(x.actual-x.base)/MS for x in scored}
    best = max((fmean(fmean(x.gain(k) for x in d) for d in days.values()), -k)
               for k in steps if 0 <= k <= 30)
    print("best gain, step", best[0], -best[1])
    if tags != DEV:
        return
    rotate(scored)
    gains = [fmean(map(Trial.gain, d)) for d in days.values()]
    flips = [fmean(s*g for s, g in zip(signs, gains))
             for signs in product((-1, 1), repeat=len(gains))]
    print("two-sided sign flips", sum(abs(z) >= abs(fmean(gains)) for z in flips), len(flips))
    for t in days:
        display("omit "+t, [x for x in scored if x.tag != t])
    print("already moving", Counter((x.sign, (x.last-x.first)*x.sign > 0) for x in scored))
    display("include contested", [x for x in issued if x.status in ("ok", "contested")])
    display("by B2", [x for x in trials(records, early=True) if x.status == "ok"])
    for shift in (-2, 2):
        changed = trials(records, shift=shift)
        for label, before, after in [
                ("issued", issued, changed),
                ("scored", scored, [x for x in changed if x.status == "ok"])]:
            old, new = [{(x.a, x.b, x.sign) for x in xs} for xs in (before, after)]
            print(shift, label, "lost", sorted(old-new), "added", sorted(new-old))
        display(f"shift {shift}", [x for x in changed if x.status == "ok"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    panel(args.s01, DEV, args.details)
    panel(args.s19a, ["103a"], args.details)
