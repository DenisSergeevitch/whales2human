"""T02 #1725. Transfer one hidden mark, without matching on the answer."""
import gzip
import hashlib
import sys
from decimal import Decimal

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S, MS = 10**9, 10**6
# Nominal shifts to the second device, in 0.1 ms. See plan.md.
PAIRS = [
    ("sw19_248", "ab", 65870014), ("sw19_241", "ab", 42301100),
    ("sw21_215", "ab", 135700500), ("sw14_119", "ab", 18701700),
    ("sw15_061", "bc", 38338400), ("sw15_090", "ab", 14497200),
    ("sw18_140", "ab", 20934600),
]


def read(path):
    stream = gzip.open if path.endswith(".gz") else open
    with stream(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != DIGEST:
            raise ValueError("S429C checksum mismatch")
    data = {f'"{name}{letter}"'.encode(): {} for name, pair, _ in PAIRS for letter in pair}
    duplicates = 0
    with stream(path, "rb") as f:
        next(f)
        for line in f:
            row, sec, tag, _ = line.split()
            if tag in data:
                time = round(Decimal(sec.decode()) * S)
                duplicates += time in data[tag]
                data[tag].setdefault(time, int(row.strip(b'"')))
    print("Duplicate times removed", duplicates)
    return {tag.decode().strip('"'): np.array(sorted(rows.items()), dtype=np.int64).T
            for tag, rows in data.items()}


def windows(b, step):
    """Eligible endpoints. Do not query b[i+1] to select a mask at i."""
    gaps = sliding_window_view(np.diff(b), 5)
    period = np.sort(gaps, axis=1)[:, 2]
    low, high = gaps.min(axis=1), gaps.max(axis=1)
    good = ((low >= S // 4) & (high <= 3 * S // 2)
            & (5 * low >= 4 * period) & (5 * high <= 6 * period))
    i = np.flatnonzero(good) + 5
    past_end = i + step >= len(b)
    i = i[~past_end]
    p = period[i - 5]
    span = b[i + step] - b[i]
    keep = (5 * span >= 9 * p) & (5 * span <= 11 * p)
    flow = [len(b), 5, (~good).sum(), past_end.sum(), (~keep).sum(), keep.sum()]
    assert sum(flow[1:]) == len(b)
    return i[keep], p[keep], flow


def match(a, b, i):
    """Enumerate all candidate histories in batches. Store twice the lag in ns."""
    starts = np.maximum(5, a.searchsorted(b[i] - 3 * S))
    sizes = np.maximum(0, a.searchsorted(b[i] + 3 * S, "right") - starts)
    count = np.zeros(len(i), dtype=int)
    lag2 = np.zeros(len(i), dtype=np.int64)
    partner = np.zeros(len(i), dtype=int)
    for begin in range(0, len(i), 4096):
        group = slice(begin, begin + 4096)
        k = np.repeat(np.arange(begin, min(begin + 4096, len(i))), sizes[group])
        # Each candidate end j is paired with exactly one query index k.
        j = starts[k] + np.arange(len(k)) - np.repeat(
            np.cumsum(sizes[group]) - sizes[group], sizes[group])
        d = np.stack([a[j - h] - b[i[k] - h] for h in range(6)])
        d.sort(axis=0)
        mid = d[2] + d[3]
        ok = (mid - 2 * d[0] <= 6 * MS) & (2 * d[5] - mid <= 6 * MS)
        np.add.at(count, k[ok], 1)
        lag2[k[ok]] = mid[ok]  # overwritten values for ambiguous links are never used
        partner[k[ok]] = j[ok]
    return count, lag2, partner


def score(a, b, ids, step, name, audit=None):
    """Per-direction flow and one row per unique link. Positions are doubled ns."""
    i, p, flow = windows(b, step)
    n, lag2, partner = match(a, b, i)
    single = n == 1
    wrong = [(match(a + shift * S, b, i)[0] == 1).sum() for shift in (-120, 120)]
    print("flow", name, step, *flow, (n == 0).sum(), (n > 1).sum(), single.sum(), *wrong)
    idx, p, lag2 = i[single], p[single], lag2[single]
    t, r = b[idx], b[idx + step]
    m2 = t + r
    # Inclusive bounds on doubled A timestamps, without rounding away endpoints.
    lo = (10 * a).searchsorted(5 * (m2 + lag2) - 2 * p)
    hi = (10 * a).searchsorted(5 * (m2 + lag2) + 2 * p, "right")
    copied = hi - lo == 1
    prediction = m2.copy()
    prediction[copied] = 2 * a[lo[copied]] - lag2[copied]
    far = 2 * r + lag2
    edge = ((2 * a).searchsorted(far + 10 * MS, "right")
            > (2 * a).searchsorted(far - 10 * MS))
    sparse = np.zeros(len(idx), dtype=bool)
    last = -1
    for k, anchor in enumerate(idx):
        if anchor - 5 > last:
            sparse[k] = True
            last = anchor + step
    info = [len(i), len(idx), *wrong, (hi == lo).sum(), (hi - lo > 1).sum(),
            copied.sum(), edge.sum(), (edge & copied).sum()]
    if audit is not None:
        # Compare indices for the same B anchor under each clock, in private.
        status = (np.abs(prediction - 2 * b[idx + 1]) <= 10 * MS if step == 2
                  else [None] * len(idx))
        audit.update(zip(idx, zip(partner[single], np.where(copied, lo, -1), status)))
    if step == 1:
        for label, select in (("offer", copied), ("no_offer", ~copied)):
            if select.any():
                print("natural_example", name, label, "left_row", ids[idx[select][0]])
        return np.array(info), None
    truth = 2 * b[idx + 1]
    measured = [prediction, m2, 2 * m2 - prediction]
    errors = np.abs(np.stack(measured) - truth)
    hit, mid, reverse = errors <= 10 * MS
    for label, mask in (("win", hit & ~mid), ("loss", mid & ~hit),
                        ("bad_copy", copied & ~hit)):
        if mask.any():
            q = np.flatnonzero(mask)[0]
            print("example", name, label, "hidden_row", ids[idx[q] + 1],
                  "errors_ms", *(f"{v:.6f}" for v in errors[:, q] / (2 * MS)),
                  "right_match", int(edge[q]))
    rows = np.stack([copied, hit, mid, reverse, edge, sparse], axis=1)
    return np.array(info), rows


def summary(label, rows):
    copy, hit, mid, reverse, edge, _ = rows.T
    print(label, len(hit), copy.sum(), (copy & hit).sum(), hit.sum(), mid.sum(),
          reverse.sum(), (hit & ~mid).sum(), (~hit & mid).sum(),
          *(v.sum() for flag in (edge, ~edge) for v in (flag & copy, flag & copy & ~hit)))
    if len(hit) >= 50 and copy.sum() >= 10:
        return np.array([hit[copy].mean(), hit.mean() - mid.mean(), hit.mean() - reverse.mean()])


def field_check(path):
    """Post-score sensitivity. Only the center of the candidate search changes."""
    data = read(path)
    print("changes B step lost gained other_partner other_offer changed_hit_on_common")
    for name, pair, nominal in PAIRS[:2]:
        field = {"sw19_248": 6586, "sw19_241": 4230}[name] * S
        left, right = [data[name + letter] for letter in pair]
        for step in (2, 1):
            totals = []
            for direction, letter in enumerate(pair):
                original, alternate = {}, {}
                for offset, log in ((nominal * 100000, original), (field, alternate)):
                    # Translate the partner list only. The target stays on its own clock.
                    a, b = (right, left) if direction == 0 else (left, right)
                    name_b = name + letter + ("_field" if log is alternate else "_nominal")
                    corrected = a[0] + (offset if direction == 0 else -offset)
                    info, rows = score(corrected, b[0], b[1], step, name_b, log)
                totals.append((info, rows))
                common = original.keys() & alternate.keys()
                changes = [sum(original[k][j] != alternate[k][j] for k in common)
                           for j in range(3)]
                print("changes", name + letter, step, len(original) - len(common),
                      len(alternate) - len(common), *changes)
            print("field_links", name, step, *sum(item[0] for item in totals))
            if step == 2:
                summary("field_scores " + name, np.concatenate([item[1] for item in totals]))


def main(path):
    data = read(path)
    print("flow B step unique_marks short irregular no_end outside eligible",
          "unlinked ambiguous linked minus120 plus120")
    print("links pair step eligible linked minus120 plus120 zero multiple copy right right_copy")
    print("scores pair linked copies accurate hits midpoint mirror wins losses",
          "right_copy right_error other_copy other_error")
    supported = {}
    clocks = True
    for name, pair, shift in PAIRS:
        first, second = [data.pop(name + tag) for tag in pair]
        second[0] += shift * 100000
        for step in (2, 1):
            parts = [score(a[0], b[0], b[1], step, name + letter)
                     for a, b, letter in ((second, first, pair[0]), (first, second, pair[1]))]
            info = sum(item[0] for item in parts)
            print("links", name, step, *info)
            if step == 1:
                continue
            rows = np.concatenate([item[1] for item in parts])
            for letter, (_, part) in zip(pair, parts):
                summary("direction " + name + letter, part)
            rates = summary("scores " + name, rows)
            summary("thin " + name, rows[rows[:, -1]])
            if info[0]:
                print("all_mask_gain", name, (rows[:, 1].sum() - rows[:, 2].sum()) / info[0])
            if rates is not None:
                supported[name] = rates
                clocks &= 20 * max(info[2:4]) < info[1]
    control = supported.pop("sw19_248", None)
    if control is None or len(supported) < 2 or not {"sw19_241", "sw21_215"} & supported.keys() or not clocks:
        print("INCONCLUSIVE", "clock check", bool(clocks))
        return
    print("rates group accuracy gain_vs_midpoint gain_vs_mirror")
    tests = {"control": control, "other": np.mean(list(supported.values()), axis=0)}
    for omit in supported:
        tests["without_" + omit] = np.mean([v for d, v in supported.items() if d != omit], axis=0)
    for label, rates in tests.items():
        print("rates", label, *(f"{r:.8f}" for r in rates))
    print("PASS" if np.all(np.array(list(tests.values())) + 1e-14 >= [.90, .10, .10]) else "RETIRE")


if __name__ == "__main__":
    if sys.argv[2:] == ["--field"]:
        field_check(sys.argv[1])
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit("usage: score.py clall.txt[.gz] [--field]")
