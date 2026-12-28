"""Frozen S03 and S19A sequence views. No source rows written."""
import csv
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path


S03 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
OMIT = {"20230410", "20230502"}
TAGS = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133a 134a".split()


def rows(path, digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Check input version")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def collapse(seq, limit):
    kept = []
    for x in seq:
        if not kept or abs(x-kept[-1]) > limit:
            kept.append(x)
    return tuple(kept)


def panel(grouped, limit, min_raw=20, min_symbols=8):
    chosen = {}
    for day, seq in grouped.items():
        abbreviated = collapse(seq, limit)
        if len(seq) >= min_raw and len(abbreviated) >= min_symbols:
            chosen[day] = abbreviated
    return chosen


def hygiene(day):
    bad = {i for i, (_, g) in enumerate(day) if min(g) < D(".015")}
    for (i, (_, a)), (j, (_, b)) in combinations(enumerate(day), 2):
        if len(a) == len(b) and all(abs(u-v) <= D(".002") for u, v in zip(a, b)):
            bad.update((i, j))
    return [len(g)+1 for i, (_, g) in enumerate(day) if i not in bad]


def galapagos(path, raw=False):
    data = rows(path, S03)
    days = defaultdict(list)
    for row in data:
        g = [D(row.get(f"ICI{k}") or "0") for k in range(1, 26)]
        n = sum(x.is_finite() and x > 0 for x in g)
        if n >= 2 and all(x.is_finite() and x > 0 for x in g[:n]):
            days[row["date"]].append((int(row["codanum"]), g[:n]))
    for events in days.values():
        events.sort(key=lambda t: t[0])  # stable under a tie
    sequences = {day: [len(g)+1 for _, g in events] for day, events in sorted(days.items())}
    selected = {d: vals for d, vals in sequences.items() if d not in OMIT}
    if raw:
        return selected
    cleaned = {d: hygiene(days[d]) for d in selected}
    print("S03 raw, valid, selected, cleaned before length screen",
          len(data), *(sum(map(len, p.values())) for p in (sequences, selected, cleaned)))
    main = panel(selected, 1)
    m = sum(map(len, main.values()))
    k = sum(a == b for seq in main.values() for a, b in zip(seq, seq[2:]))
    if (len(main), m, m-2*len(main), k) != (14, 218, 190, 57):
        raise ValueError("Reconcile T-1852", len(main), m, k)
    return main, panel(sequences, 1), panel(cleaned, 1)


def dominica(path, raw=False):
    data = rows(path, S19A)
    grouped = {f"sw{s}": [] for s in TAGS}
    selected = 0
    for row in data:
        if row["Tag"] not in grouped:
            continue
        selected += 1
        t, n = D(row["TsTo"]), int(row["nClicks"])
        g = [D(row.get(f"ICI{k}") or "0") for k in range(1, n)]
        if n >= 3 and t.is_finite() and all(x.is_finite() and x > 0 for x in g):
            assert row["Focal"] in ("0", "0.0", "1", "1.0")
            grouped[row["Tag"]].append((t, row["REC"], row["Focal"] in ("1", "1.0"), n))
    pooled, focal, chains = {}, {}, {}
    for tag, events in grouped.items():
        events.sort(key=lambda r: r[0])
        pooled[tag] = [x[3] for x in events]
        focal[tag] = []
        last, j = None, 0
        for t, rec, keep, n in events:
            if keep:
                focal[tag].append(n)
                if last is None or rec != last[1] or t-last[0] > 10:
                    j += 1
                    chains[tag, j] = []
                chains[tag, j].append(n)
                last = t, rec
    if raw:
        return {d: [(n, int(f)) for _, _, f, n in events] for d, events in grouped.items()}
    print("S19A raw, on chosen tags, valid, focal", len(data), selected,
          sum(map(len, pooled.values())), sum(map(len, focal.values())))
    subset = {d: v for d, v in focal.items() if d != "sw078a"}
    return panel(pooled, 1), panel(subset, 0), panel(focal, 0), panel(chains, 0, 3, 3)
