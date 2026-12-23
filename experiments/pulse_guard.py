"""T-632. Test a pulse-disagreement warning on later recording dates."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np


def numeric(s):
    try:
        value = Decimal(s)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def records(path):
    if sha256(path.read_bytes()).hexdigest() != "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e":
        raise ValueError("Unexpected workbook version")
    groups = defaultdict(list)
    sheets = defaultdict(set)
    counts = Counter()
    with ZipFile(path) as book:
        strings = ["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for sheet in range(1, 8):
            with book.open(f"xl/worksheets/sheet{sheet}.xml") as source:
                for _, row in ET.iterparse(source):
                    if not row.tag.endswith("}row") or row.get("r") == "1":
                        continue
                    cells = {}
                    for cell in row:
                        val = cell.findtext("{*}v", "")
                        cells[cell.get("r")[0]] = strings[int(val)] if val and cell.get("t") == "s" else val
                    row.clear()
                    counts["rows"] += 1
                    name = cells.get("D", "").strip()
                    day, toa, p, c, a = [numeric(cells.get(k, "")) for k in "CEFGH"]
                    if not name or day is None or toa is None:
                        counts["unkeyed"] += 1
                        continue
                    valid = c and a and min(c, a) > 0
                    sheets[int(day), name].add(sheet)
                    groups[sheet, int(day), name].append((toa, p, abs(c-a) if valid else None))
    for key, items in sorted(groups.items()):
        if len(sheets[key[1:]]) != 1:
            counts["shared recording rows"] += len(items)
            continue
        items.sort(key=lambda item: item[0])
        times = Counter(r[0] for r in items)
        for j, ((s, p, old), (t, q, now), (u, r, _)) in enumerate(zip(items, items[1:], items[2:])):
            if any(times[v] > 1 for v in (s, t, u)):
                counts["ambiguous time"] += 1
            elif t-s > 2 or u-t > 2:
                counts["gap"] += 1
            elif not (p and q and r and min(p, q, r) > 0 and now is not None):
                counts["unmeasured"] += 1
            else:
                counts["retained"] += 1
                yield (key[1], key, j, abs(r-q) > Decimal(".10"), q, abs(q-p),
                       abs(q-p) > Decimal(".10"), np.log(float(t-s)), now, old)
    print(dict(counts), "groups", len(groups))


def weights(days):
    _, ix, counts = np.unique(days, return_inverse=True, return_counts=True)
    return 1.0 / (len(counts) * counts[ix])


def calendar(day):
    return date(1899, 12, 30) + timedelta(days=int(day))


def main(folder):
    days, groups, j, y, *cols = zip(*records(folder / "S120/IPI_dataset.xlsx"))
    d, y = np.array(days), np.array(y, float)
    x = np.asarray(cols, float).T
    dates = np.unique(d)
    cut = dates[2*len(dates)//3]
    tr, te = d < cut, d >= cut
    print("dates, split, first test", len(dates), tr.sum(), te.sum(), calendar(cut))
    print("outcomes, mixed dates", int(y[te].sum()), sum(len(set(y[d == t])) == 2 for t in dates if t >= cut))

    def score(mask, features):
        train, test = mask & tr, mask & te
        w, v = weights(d[train]), weights(d[test])
        z = x[:, features]
        z = z - w @ z[train]
        sd = (w @ (z[train]**2))**.5
        z = z[:, sd > 0] / sd[sd > 0]
        prior = w @ y[train]
        a = z[train]
        b = np.linalg.solve(a.T @ (w[:, None] * a) + .01 * np.eye(a.shape[1]),
                            a.T @ (w * (y[train]-prior)))
        raw = prior + z[test] @ b
        loss = (y[test] - raw.clip(0, 1))**2
        print("score", features, len(loss), v @ loss, "pooled", loss.mean(), "slope", b[-1])
        return raw, loss, b[-1] / sd[-1]

    w, v = weights(d[tr]), weights(d[te])
    for simple in [w @ y[tr], x[te, 2]]:
        print("simple", v @ (y[te]-simple)**2)
    base = [0, 1, 2, 3]
    _, before, _ = score(True, base)
    raw, after, beta = score(True, base+[4])
    gain = before-after
    test_dates = np.unique(d[te])
    for day in test_dates:
        use = d[te] == day
        print(calendar(day), use.sum(), int(y[te][use].sum()), before[use].mean(), after[use].mean(),
              "omit", weights(d[te][~use]) @ gain[~use])
    for i in (gain.argmin(), gain.argmax()):
        print("test row (1-based), outcome, losses", i+1, y[te][i], before[i], after[i])
    keep = np.array(j)[te] % 3 == 0
    h = weights(d[te][keep])
    print("disjoint", keep.sum(), h @ before[keep], h @ after[keep])
    for more in ([], [4], [5]):
        score(np.isfinite(x[:, 5]), base+more)

    # Precompute the weighted loss for each circular shift. Chunk the rows
    # to limit memory. Group order follows the sorted workbook keys.
    lengths = list(Counter(g for g, ok in zip(groups, te) if ok).values())
    shifts = np.random.default_rng(120).integers(lengths, size=(1999, len(lengths)))
    start, perm = 0, np.zeros(1999)
    for m, offsets in zip(lengths, shifts.T):
        ix = slice(start, start+m)
        cue = x[te, 4][ix]
        err = np.empty(m)
        for k in range(0, m, 128):
            block = np.arange(k, min(m, k+128))
            rotated = cue[(np.arange(m) - block[:, None]) % m]
            pred = raw[ix] + beta*(rotated-cue)
            err[block] = ((y[te][ix] - pred.clip(0, 1))**2) @ v[ix]
        perm += err[offsets]
        start += m
    print("test recordings, rotation /2000", len(lengths), 1 + (perm <= v @ after + 1e-12).sum())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
