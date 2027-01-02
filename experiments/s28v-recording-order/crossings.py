"""Added after the first run and after an audit, not in the plan.

How many neighbours in the sequences that T-1852 scored lie in two recordings?
T-1852 removes repeats before it scores, so the share among raw rows is not the share
in its sequences. This builds its Eastern Caribbean sequences as its program does
(experiments/coda_order_reversibility.py: load_s28v, collapse_sequence) and counts.
It scores nothing: no A-B-A return, no order measure, no shuffle.

Usage: python3 -I crossings.py <path to rsos211737_si_002.xlsx>   (standard library only)
"""
import sys, math, hashlib, collections, pathlib, importlib.util

# The seven days that T-1852 set aside with its screen (its table in section 2).
DROPPED = {("DOM", "2020-03-10"), ("STV", "2020-03-13"), ("GUA", "2020-01-18"), ("MNT", "2020-01-17"),
           ("STV", "2019-02-27"), ("MAR", "2020-02-26"), ("DOM", "2019-04-16")}
GIVEN = {"no_repeat": "51 sequences, 1,826 neighbours", "strict_no_pm1": "30 sequences, 704 symbols, 644 triples"}


def load_check():
    src = pathlib.Path(__file__).with_name("check.py").read_text().rsplit("\nmain()", 1)[0]
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("check", loader=None))
    exec(compile(src, "check.py", "exec"), mod.__dict__)
    return mod


def valid(r):
    try:
        n = int(float(r["NumClicks"]))
    except ValueError:
        return None
    if n < 3:
        return None
    for k in range(1, n):
        v = str(r.get(f"ICI{k}", "")).strip()
        if v in ("", "NA", "NaN", "nan"):
            return None
        g = float(v)
        if not math.isfinite(g) or g <= 0.0:
            return None
    return n


def main():
    path = sys.argv[1]
    mod = load_check()
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == mod.SHA, "SHA-256 differs"
    mod.WIDE = True
    rows = mod.read_sheet(path, "FULL")
    groups = collections.defaultdict(list); nvalid = 0
    for r in rows:
        if not (r["Year"].strip() and r["Month"].strip() and r["Day"].strip() and r["NumClicks"].strip()):
            continue
        y = int(float(r["Year"]))
        if not 2018 <= y <= 2020:
            continue
        n = valid(r)
        if n is None:
            continue
        nvalid += 1
        loc = r["LocName"].strip() or "no_place"
        date = f"{y:04d}-{int(float(r['Month'])):02d}-{int(float(r['Day'])):02d}"
        groups[(loc, date)].append((n, r["REC"]))
    cand = {k: v for k, v in groups.items() if len(v) >= 20}
    kept = {k: v for k, v in cand.items() if k not in DROPPED}
    print(f"valid calls of 2018 to 2020: {nvalid}; groups of 20 or more: {len(cand)}; after the seven set aside: {len(kept)} with {sum(len(v) for v in kept.values())} calls")
    print("T-1852 gives: 7,395 valid, 66 groups, 59 kept with 6,346 calls")
    raw_pairs = sum(len(v) - 1 for v in kept.values())
    raw_cross = sum(1 for v in kept.values() for a, b in zip(v, v[1:]) if a[1] != b[1])
    print(f"raw neighbours in the kept groups: {raw_pairs}; in two recordings: {raw_cross} ({100 * raw_cross / raw_pairs:.1f}%)")
    for mode in ("no_repeat", "strict_no_pm1"):
        seqs = []
        for k in sorted(kept):
            v = kept[k]; out = [v[0]]
            for x in v[1:]:
                if (mode == "no_repeat" and x[0] != out[-1][0]) or (mode == "strict_no_pm1" and abs(x[0] - out[-1][0]) > 1):
                    out.append(x)
            if len(out) >= 8:
                seqs.append((k, out))
        syms = sum(len(s) for _, s in seqs)
        pairs = cross = back = triples = tcross = tthree = 0; gaps = []
        for k, s in seqs:
            for a, b in zip(s, s[1:]):
                pairs += 1
                if a[1] != b[1]:
                    cross += 1
                    ta, tb = mod.name_time(a[1]), mod.name_time(b[1])
                    gaps.append((tb - ta).total_seconds() / 60)
                    if tb < ta:
                        back += 1
            for a, b, c in zip(s, s[1:], s[2:]):
                triples += 1
                if not (a[1] == b[1] == c[1]):
                    tcross += 1
                    if len({a[1], b[1], c[1]}) == 3:
                        tthree += 1
        gaps.sort()
        import statistics
        q = statistics.quantiles(gaps, n=4, method="inclusive")
        print(f"\n{mode}: {len(seqs)} sequences, {syms} symbols, {pairs} neighbours, {triples} triples   (T-1852 gives: {GIVEN[mode]})")
        print(f"  neighbours in two recordings: {cross} ({100 * cross / pairs:.1f}%); of them the second recording starts earlier: {back}")
        print(f"  minutes from one start to the next at these neighbours: median {q[1]:.1f}, quartiles {q[0]:.1f} to {q[2]:.1f}")
        print(f"  triples that touch two recordings or more: {tcross} ({100 * tcross / triples:.1f}%)")
        print(f"  of them in exactly two recordings: {tcross - tthree}; in three: {tthree}; triples inside one recording: {triples - tcross}")


main()
