"""T-4910. Does T-4410's S19A lower bound survive the T-4592 repairs?"""
from collections import Counter
from csv import DictReader
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "caller-permutations"), str(HERE.parents[1] / "tools")]
import bounds
import coda_pairs as cp
import components
import hull_gain
import quota
import sample
from paircheck import check

PINS = [
    sample.PINS[1],
    "58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071",
    "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4",
    "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f",
    "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
]
NANO = 10**9


def pinned(path, digest, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Digest mismatch for {path.name}")
    return raw.decode("utf-8-sig")


def links(text):
    return sorted((a["line"], b["line"], cp.click_twice(a, b) or 0)
                  for a, b, *_ in cp.pairs(cp.read(text)))


def panel(text, pairs, skip=(), cut=False):
    # Independent parsing with the same 12-place grid as sample.table.
    rows = {}
    with localcontext(prec=60, rounding=ROUND_HALF_EVEN) as ctx:
        def log(t):
            return int(ctx.ln(t).quantize(D("1e-12"))*10**12)
        for i, r in enumerate(DictReader(StringIO(text)), 2):
            if i in skip or D(r["Focal"] or 0) != 1:
                continue
            if cut and r["Tag"] == "sw106a" and D(r["TsTo"]) >= 30625:
                continue
            try:
                n, caller = D(r["nClicks"]), D(r["IDN"])
                if not (4 <= n <= 10 and caller > 0 and n % 1 == caller % 1 == 0):
                    continue
            except ArithmeticError:
                continue
            day, kind = sample.date(r["Date"]), r["guy_coda_type"].strip()
            if not day or kind.lower() in {"", "noise", "i", "na", "#n/a"} or kind.lower().endswith("-noise"):
                continue
            gaps = [D(r[f"ICI{j}"] or 0) for j in range(1, int(n))]
            if any(not v.is_finite() or v < D(".015") for v in gaps):
                continue
            rows[i] = sample.Row(day, kind, int(caller), log(mean(gaps[:-2])), log(gaps[-1]))
    drop = {bad or max(i, j) for i, j, bad in pairs if i in rows and j in rows}
    print("links, eligible rows, dropped, screened", len(pairs), len(rows), len(drop), len(rows)-len(drop))
    return [r for i, r in rows.items() if i not in drop]


def fits(rows):
    gains, slopes = check(rows, [r.name for r in rows])
    counts = Counter(rows[i].day for i in gains)
    per_day = {d: mean(v for i, v in gains.items() if rows[i].day == d) for d in counts}
    print("scored, dates, full slope, gain", len(gains), len(counts),
          f"{float(slopes[None]):+.9f}", f"{float(mean(per_day.values())):+.9f}", flush=True)
    return counts, per_day, slopes


def certify(rows, counts, per_day, slopes):
    sets = components.slopes(rows)
    assert sets.keys() == slopes.keys()
    assert all(a <= slopes[d] <= b for d, (a, b) in sets.items())
    print("full slope enclosure", *bounds.outward(sets.pop(None)))
    common = min(v[0] for v in sets.values()), max(v[1] for v in sets.values())
    print("training envelope", *bounds.outward(common))
    print("rank date low high scored gain fold_lower envelope_lower")
    tight, wide = [], []
    for rank, d in enumerate(sorted(sets), 1):
        n = counts[d]
        print(rank, d, *bounds.outward(sets[d]), n, end=" ")
        if not n:
            print("- - -")
            continue
        for dest, interval in [(tight, sets[d]), (wide, common)]:
            _, days, targets, z = hull_gain.lower(rows, {d: interval})
            assert days == 1 and targets == n and z <= per_day[d]
            assert quota.lower(rows, d, interval, n) == z
            dest.append(z)
        assert wide[-1] <= tight[-1]
        print(*(z*NANO//1 for z in (per_day[d], tight[-1], wide[-1])))
    strata, days, scored, total = hull_gain.lower(rows, sets)
    assert (days, scored, total) == (len(counts), sum(counts.values()), mean(tight))
    print("names per stratum, frequency", *strata)
    print("overall lower, envelope lower", total*NANO//1, mean(wide)*NANO//1)
    print("means of displayed bounds", *(mean(F(z*NANO//1) for z in col) for col in (tight, wide)), flush=True)
    return total, mean(wide)


def run(paths):
    original, clicks, split, alternate, flagged = (
        pinned(path, pin, i == 4) for i, (path, pin) in enumerate(zip(paths, PINS, strict=True)))
    pinned(cp.LIST, sample.PINS[2])
    pinned(Path(cp.__file__), "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b", True)
    published = sorted((r["line"], r["other_line"], r["click_twice"]) for r in cp.listed("S19A"))
    assert links(original) == published
    skip = {int(r["line"]) for r in DictReader(StringIO(flagged))}
    assert len(skip) == 76 and 3608 not in skip
    skip.add(3608)
    print("Slope intervals in millionths outward. Fold gains and bounds in billionths down.")
    print("All dates with a scored target get equal weight before rounding.")
    print("original")
    ref = panel(original, published)
    assert ref == sample.table(paths[0], 1, cp.LIST)
    counts, daily, slopes = fits(ref)
    assert (len(ref), len(slopes)-1, len(counts), sum(counts.values())) == (1294, 13, 10, 455)
    result = certify(ref, counts, daily, slopes)
    assert tuple(x*NANO//1 for x in result) == (435088, -7910187)
    split_pairs = links(split)
    alternate_pairs = links(alternate)
    print("split and S01 clock have identical link lists", split_pairs == alternate_pairs)
    for label, data, pairs, exclude, cut in [
            ("clicks", clicks, links(clicks), (), False),
            ("split", split, split_pairs, (), False),
            ("S01 clock", alternate, alternate_pairs, (), False),
            ("original minus flagged lines", original, published, skip, False),
            ("split with sw106a cut", split, split_pairs, (), True)]:
        print("\n"+label)
        rows = panel(data, pairs, exclude, cut)
        print("removed, added analysis tuples", (Counter(ref)-Counter(rows)).total(),
              (Counter(rows)-Counter(ref)).total())
        if label == "split":
            before = rows
        if label == "S01 clock":
            print("identical to split in all five analysis fields", rows == before)
        certify(rows, *fits(rows))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    if len(sys.argv) != 6:
        sys.exit("repair.py ORIGINAL CLICKS SPLIT S01SPLIT rows.csv")
    run(list(map(Path, sys.argv[1:])))
