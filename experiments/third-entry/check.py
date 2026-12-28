"""Independent start-only rebuild. Run from the repository root with input directory D."""
from collections import Counter, defaultdict, namedtuple
import csv
from decimal import Decimal, getcontext
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import sys

getcontext().prec = 50
FORK = 5151
Row = namedtuple("Row", "t line block slot role")
Case = namedtuple("Case", "date owner block arm y")
ARMS = ("repeat", "first", "back")


def read(path, digest, normalized=False):
    data = path.read_bytes()
    assert sha256(data.replace(b"\r\n", b"\n") if normalized else data).hexdigest() == digest
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def trials(root):
    s01 = read(root/"S01"/"DominicaCodas.csv",
               "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    s19 = read(root/"S19A"/"dswp-2014-2016-retagged-maor-2025.csv",
               "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    wear = read(Path("experiments/behaviour-labels/deployments.csv"),
                "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    dates = {r["codaNUM2018"].strip(): r["Date"].strip().replace("/", "-") for r in s01}
    bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"])) for r in wear}
    votes, owners, tags = defaultdict(Counter), defaultdict(set), defaultdict(list)
    for line, r in enumerate(s19, 2):
        tag = r["Tag"]
        role = int(Decimal(r["Focal"])) if r["Focal"].strip() else None
        if role == 1:
            owners[tag].add(int(r["IDN"]))
        key = r["codaNUM2018"].strip().removesuffix(".0")
        if key in dates:
            votes[tag][dates[key]] += 1
        block = tag, r["REC"], r["Bout"]
        tags[tag].append(Row(Decimal(r["TsTo"]), line, block, r["Whale"], role))

    for tag, rr in tags.items():
        if len(owners[tag]) != 1 or owners[tag] & {0, 9999}:
            continue
        owner, = owners[tag]
        day = max(votes[tag], key=votes[tag].get)
        on, off = bounds["sw" + day[-2:] + "_" + tag[2:]]
        multiplicity = Counter(r.t for r in rr)
        for x in sorted(rr):
            t = x.t
            if x.role != 0 or multiplicity[t] != 1 or t-7 < on or t+4 >= off:
                continue
            local = [r for r in rr if r.block == x.block]
            past = [r for r in local if t-7 < r.t < t]
            slots = {r.slot for r in past if r.role == 0}
            if len(slots) != 1 or any(r.role is None for r in past):
                continue
            last = max(past)
            if last.role != 1 or sum(r.t == last.t for r in past) != 1:
                continue
            seen = any(r.role == 0 and r.slot == x.slot and r.t < t for r in local)
            arm = "repeat" if x.slot in slots else "back" if seen else "first"
            events = [(r.t, r.role == 1) for r in local if t < r.t <= t+4 and r.role != 0]
            # At equal times False (unassigned) sorts before True (wearer).
            y = None
            if events:
                if min(events)[1]:
                    y = 1
            elif any(t+4 < r.t <= t+34 for r in local):
                y = 0
            yield Case(day, owner, x.block, arm, y)


def contrast(cases, arms=("first",), fill=None):
    blocks = defaultdict(list)
    for date, owner, block, arm, y in cases:
        test = arm in arms
        if not test and arm != "repeat":
            continue
        if y is None and fill is not None:
            y = fill if test else 1-fill
        if y is not None:
            blocks[block].append((test, y))
    matched = Counter()
    weight, score, low, high = (F(0) for _ in range(4))
    for pairs in blocks.values():
        a, b = zip(*pairs)
        n, k = len(a), sum(a)
        if k == 0 or k == n:
            continue
        matched.update(blocks=1, test=k, repeat=n-k)
        weight += F(k*(n-k), n)
        # Sum over all test-control pairs, divided by block size.
        values = [F(sum(b[(i+s) % n] - b[(j+s) % n] for i in range(n) if a[i]
                        for j in range(n) if not a[j]), n) for s in range(n)]
        assert sum(values) == 0
        score += values[0]
        low += min(values)
        high += max(values)
    if not weight:
        return "0/0/0", "NA", "NA"
    counts = "/".join(str(matched[k]) for k in ("blocks", "test", "repeat"))
    rotation = f"{float(low/weight):+.8f} 0 {float(high/weight):+.8f}"
    return counts, f"{float(score/weight):+.8f}", rotation


def report(label, cases):
    raw = []
    for arm in ARMS:
        c = Counter(r.y for r in cases if r.arm == arm)
        raw.append(f"{c[1]}/{c[1]+c[0]}/{c[None]}")
    print(label, *raw)
    for arms in [("first",), ("back",), ("first", "back")]:
        bounds = [contrast(cases, arms, v)[1] for v in (0, 1)]
        print(" ", "+".join(arms), *contrast(cases, arms), *bounds)


if __name__ == "__main__":
    rows = list(trials(Path(sys.argv[1])))
    print("repeat first back: hits/known/unknown before matching")
    print("  arm blocks/test/repeat contrast rotation(min mean max) missing(low high)")
    report("all", rows)
    report("except FORK", [r for r in rows if r.owner != FORK])
    fork = [r for r in rows if r.owner == FORK]
    report("FORK", fork)
    for day in sorted({r.date for r in fork}):
        report("FORK " + day, [r for r in fork if r.date == day])
    print("matched by date: first hits/known, repeat hits/known, contrast, max first if complete")
    for day in sorted({r.date for r in rows if r.arm == "first"}):
        same_day = [r for r in rows if r.date == day]
        a, b = [{r.block for r in same_day if r.y is not None and r.arm == arm}
                for arm in ("first", "repeat")]
        c = Counter((r.arm, r.y) for r in same_day if r.block in a & b)
        vals = [f"{c[k, 1]}/{c[k, 1]+c[k, 0]}" for k in ("first", "repeat")]
        print(day, *vals, contrast(same_day)[1], contrast(same_day, fill=1)[0].split("/")[1])
    print("first minus repeat, leave one out: groups omitted, undefined, min, max")
    for attr in ("date", "owner", "block"):
        groups = {getattr(r, attr) for r in rows}
        vals = [contrast([r for r in rows if getattr(r, attr) != g])[1] for g in groups]
        known = [v for v in vals if v != "NA"]
        print(attr, len(groups), vals.count("NA"), min(known, key=float), max(known, key=float))
