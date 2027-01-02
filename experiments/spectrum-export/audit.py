"""Retrospective code transfer. Predict the next indexed letter, never the eventual coda label."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np


def rows(path, pin, key):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != pin:
            raise ValueError(path.name)
    data = {}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            k = int(row[key])
            if k in data:
                raise ValueError("duplicate key")
            data[k] = row
    return data


def inventory(label, table):
    strings = [r["autovpkcodastr"] for r in table.values()]
    bad = sum(bool(set(s)-set("ai")) for s in strings)
    lengths = Counter(map(len, strings))
    print(label, "rows empty unknown", len(strings), lengths[0], bad)
    print("length:count", " ".join(f"{k}:{n}" for k, n in sorted(lengths.items())))
    print("with letters at 1 through 6", *(sum(len(s) >= j for s in strings) for j in range(1, 7)))
    if bad:
        raise ValueError("alphabet mismatch")


def data(folder):
    pins = {Path(name).name:pin for pin, name in
            (line.split() for line in Path("experiments/vowel.sha256").read_text().splitlines())}
    train = rows(folder/"codasp.csv", pins["codasp.csv"], "codanum")
    meta = rows(folder/"codamd.csv", pins["codamd.csv"], "codanum")
    tags = rows(folder/"time.csv", pins["dswp-2014-2016-retagged-maor-2025.csv"], "codaNUM2018")
    test = rows(folder/"galapagos.csv", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
                "codanum")
    inventory("Dominica", train)
    inventory("Galapagos", test)
    train_set, test_set = [], []
    count = Counter()
    for k, r in sorted(train.items()):
        if k not in tags or k not in meta:
            count["missing"] += 1
            continue
        a, b = tags[k], meta[k]
        if r["focal"] != b["focal"] or r["focal"] not in ("True", "False") or \
                float(a["Focal"]) != float(r["focal"] == "True"):
            count["flag"] += 1
            continue
        date = a["Date"][-4:]+"-"+a["Tag"][2:5]
        assert date[:4] in ("2014", "2015", "2016")
        train_set.append((date, k, r["autovpkcodastr"], gaps(a)))
    print("missing join, role mismatch, kept", count["missing"], count["flag"], len(train_set))
    for k, r in sorted(test.items()):
        test_set.append((r["date"], k, r["autovpkcodastr"], gaps(r)))
    return train_set, test_set


def gaps(row):
    def num(v):
        try:
            return float(v)
        except ValueError:
            return np.nan
    return tuple(num(row[f"ICI{j}"]) for j in range(1, 6))


def valid(g):
    return np.isfinite(g) and g >= .015


def features(j, text, g):
    prefix = text[:j-1]
    tempo = sum(g[:j-2])/(j-2)
    cell = 5*(j-3)+sum(tempo >= edge for edge in (.12, .18, .25, .35))
    code = int(prefix.replace("a", "0").replace("i", "1"), 2)
    return cell, code


def panel(label, sets):
    positions = []
    print(label, "j rows prefix_missing prior_gap_bad eligible target_missing next_gap_bad scored dates")
    for j in (3, 4, 5):
        count = Counter()
        dates = set()
        for idx, (day, k, text, g) in enumerate(sets):
            if len(text) < j-1:
                count["short"] += 1
                continue
            if not all(map(valid, g[:j-2])):
                count["pace"] += 1
                continue
            count["eligible"] += 1
            cell, code = features(j, text, g)
            assert (cell, code) == features(j, text[:j-1], g[:j-2])
            if len(text) < j:
                count["unknown"] += 1
                continue
            if not valid(g[j-2]):
                count["gap"] += 1
                continue
            dates.add(day)
            count["n"] += 1
            positions.append((day, k, j, idx, cell, code, int(text[j-1]=="i"),
                              len(text)>j and valid(g[j-1])))
        print(j, len(sets), *(count[q] for q in ["short", "pace", "eligible", "unknown", "gap", "n"]),
              len(dates))
    fields = "day key j idx cell prefix y future".split()
    return {field:np.array(col) for field, col in zip(fields, zip(*positions))}


def fit(train, test, order=None):
    # The pace cell already includes position, so integer encodings of
    # different prefix lengths cannot collide within a cell.
    cell = train["cell"]
    prefix, y = train["prefix"], train["y"]
    if order is not None:
        idx, j = train["idx"], train["j"]
        y = order[idx, j-1]
        prefix = np.zeros_like(y)
        for a in range(4):
            prefix = np.where(a < j-1, prefix*2+order[idx, a], prefix)
    freq = lambda v: np.bincount(v, minlength=15)
    base = (np.bincount(cell, weights=y, minlength=15)+1)/(freq(cell)+2)
    probabilities = [base[test["cell"]]]
    for n in (16, 2):
        key = n*cell + prefix % n
        num = np.bincount(key, weights=y, minlength=15*n)
        den = np.bincount(key, minlength=15*n)
        table = (num+10*np.repeat(base, n))/(den+10)
        probabilities.append(table[n*test["cell"] + test["prefix"] % n])
    p = np.stack(probabilities, axis=1)
    return np.where(test["y"][:, None], -np.log(p), -np.log1p(-p))


def summarize(test, loss, mask, show=False):
    daily = []
    for day in np.unique(test["day"][mask]):
        where = mask & (test["day"] == day)
        rows = loss[where]
        codes, counts = np.unique(test["key"][where], return_counts=True)
        avg = np.mean([rows[test["key"][where] == k].mean(axis=0) for k in codes], axis=0)
        daily.append(avg)
        if show:
            print(day, len(codes), len(rows), *(f"{s:.6f}" for s in avg), f"{avg[0]-avg[1]:+.6f}")
    return np.stack(daily)


def support(panel):
    return all(sum(panel["j"]==j) >= 100 and len(np.unique(panel["day"][panel["j"]==j])) >= 5
               for j in (3, 4, 5))


def main(folder):
    calls, second = data(folder)
    train, test = panel("Dominica", calls), panel("Galapagos", second)
    if not support(train) or not support(test):
        print("insufficient support")
        return
    loss = fit(train, test)
    all_rows = np.ones(len(loss), dtype=bool)
    print("date codas positions pace prefix last gain")
    days = summarize(test, loss, all_rows, True)
    diff = days[:, 0]-days[:, 1]
    gain = diff.mean()
    omit = (diff.sum()-diff)/(len(days)-1)
    print("equal date", *(f"{x:.6f}" for x in days.mean(axis=0)), f"gain {gain:.6f}")
    print("positive dates, leave one min max", sum(diff>0), f"{omit.min():.6f}", f"{omit.max():.6f}")
    for j in (3, 4, 5, "later"):
        mask = test["future"] if j == "later" else test["j"] == j
        avg = summarize(test, loss, mask).mean(axis=0)
        delta = avg[0]-avg[1]
        print(j, sum(mask), *(f"{x:.6f}" for x in avg), f"gain {delta:.6f}")
    # Direct row weights give the same date/coda/target mean without grouping each draw.
    per_key = Counter(test["key"])
    per_day = Counter(k[0] for k in set(zip(test["day"], test["key"])))
    weight = np.array([1/(len(per_day)*per_day[d]*per_key[k]) for d, k in zip(test["day"], test["key"])])
    assert np.allclose(weight @ loss, days.mean(axis=0), rtol=0, atol=1e-12)
    rng = np.random.default_rng(12600)
    strings = [np.array([int(c=="i") for c in call[2]]) for call in calls]
    matrix = np.zeros((len(calls), 5), int)
    draws = []
    for rep in range(499):
        for i, word in enumerate(strings):
            if len(word):
                z = rng.permutation(word)[:5]
                matrix[i, :len(z)] = z
        scores = fit(train, test, matrix)
        draws.append(weight @ (scores[:, 0]-scores[:, 1]))
    upper = (1+sum(x >= gain-1e-12 for x in draws))/500
    print("shuffled gain low median high upper_fraction",
          *(f"{x:.6f}" for x in np.percentile(draws, [2.5, 50, 97.5])), f"{upper:.6f}")
    passed = gain >= .01 and omit.min() > 0 and delta > 0 and upper <= .05
    print("ordered prefix index test", bool(passed))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    main(Path(sys.argv[1]))
