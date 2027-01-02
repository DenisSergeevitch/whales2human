"""Rebuild the ordered within-tag blocks. No comparison across clocks."""
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = "106 114 119 061 078 085 090 091 097 100 103 115 133 134".split()
TAGS = ["sw" + d + ("b" if d in {"061", "115"} else "a") for d in DATES]
VIEWS = "106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b 091a 091b 097a 100a 100b 103a 115b 133a 134a".split()


def read(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong S19A CSV, see README")
    by_tag = defaultdict(list)
    names = defaultdict(Counter)
    with open(path, newline="", encoding="utf-8-sig") as src:
        for r in csv.DictReader(src):
            tag = r["Tag"]
            name = r["Name"].strip()
            if name and r["Focal"] == "1.0" and tag[2:] in VIEWS:
                names[tag][name] += 1
            if tag in TAGS:
                by_tag[tag].append((Decimal(r["TsTo"]), r["REC"], r["Focal"]))
    # Counter preserves first appearance on ties.
    linked = {d: {d} for d in DATES}
    for a, ca in names.items():
        for b, cb in names.items():
            if ca.most_common(1)[0][0] == cb.most_common(1)[0][0]:
                linked[a[2:5]].add(b[2:5])
    for v in DATES:
        for d in DATES:
            if v in linked[d]:
                linked[d].update(linked[v])
    return by_tag, sorted({tuple(sorted(v)) for v in linked.values()})


def blocks(rows, gap=10, swaps=False):
    ties = Counter(t for t, _, _ in rows)
    dropped = Counter()
    out, word, mask = [], "", ""
    for t, rec, f in sorted(rows):
        bad = ties[t] != 1 or f not in ("0.0", "1.0")
        if word and (bad or last_rec != rec or t - last > gap):
            out.append((word, mask))
            word, mask = "", ""
        if bad:
            dropped["tie" if ties[t] != 1 else "role"] += 1
            continue
        if word:
            mask += "1" if swaps and t - last <= Decimal("0.020") else "0"
        word += f[0]
        last_rec, last = rec, t
    if word:
        out.append((word, mask))
    return out, dropped


def switches(w):
    return sum(x != y for x, y in zip(w, w[1:]))


def census(parts):
    words = [w for w, mask in parts]
    n = sum(map(len, words))
    a = sum(w.count("1") for w in words)
    e = n - len(parts)
    s = sum(map(switches, words))
    local = sum(2 * w.count("1") * w.count("0") / len(w) for w in words)
    global_mean = 2*a*(n-a)*e/(n*(n-1)) if n > 1 else 0
    return n, len(parts), e, s, local, global_mean


if __name__ == "__main__":
    import sys
    rows, groups = read(sys.argv[1])
    print(groups)
    for t in (2, 10, 30):
        parts = []
        for tag in TAGS:
            p, drop = blocks(rows[tag], t, True)
            if t == 10:
                print(tag, len(rows[tag]), len(p), drop, max([len(w) for w,m in p] or [0]))
            parts.extend(p)
        print(t, census(parts), max(len(w) for w,m in parts), sum(m.count("1") for w,m in parts))
