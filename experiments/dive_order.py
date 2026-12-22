"""Do internal depth changes distinguish the hours of five sw03_165b dives?"""
import argparse
import hashlib
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from io import BytesIO
from itertools import permutations
from pathlib import Path
from statistics import median

from PIL import Image
from pypdf import PdfReader

MILLER = "3a0621d8abd590db467b40229a243eba8f4c9ee70bb5c5c414ccc4322e15b016"
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PIXEL = Fraction(200, 117)
HOURS = tuple(range(16, 21))
MINUTES = range(2, 28)
STARTS = range(2, 23)
LAGS = (-2, -1, 0, 1, 2)
FIGURES = ((0, 80), (-1, 80), (1, 80), (0, 60), (0, 100))


def check(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"unexpected file {path.name}")


def clicks(path):
    check(path, CLICKS)
    raw = defaultdict(list)
    count = bad = 0
    with path.open("rb") as f:
        next(f)
        for line in f:
            if b'"sw03_165b"' not in line:
                continue
            _, sec, tag, z = line.decode().split()
            if tag != '"sw03_165b"':
                continue
            count += 1
            if "NA" in (sec, z):
                bad += 1
                continue
            t, d = Decimal(sec), Decimal(z)
            if not (t.is_finite() and t >= 0 and d.is_finite()):
                bad += 1
                continue
            raw[t].append(d)
    totals = [sum(2 <= (818+int(t//60))-60*h <= 27 for t in raw) for h in HOURS]
    print("in windows", totals, "outside", len(raw)-sum(totals))
    print("rows", count, "invalid", bad, "times", len(raw), "repeats", count-bad-len(raw),
          "conflicts", sum(min(v) != max(v) for v in raw.values()))
    bins = defaultdict(list)
    for t, values in raw.items():
        bins[818+int(t//60)].append(median(values))  # 13:38 local
    return {minute: Fraction(median(v)) for minute, v in bins.items()}


def trace(path):
    check(path, MILLER)
    raw = PdfReader(path).pages[5]["/Resources"]["/XObject"]["/Im0"].get_data()
    image = Image.open(BytesIO(raw)).convert("RGB")
    if image.size != (894, 643):
        raise ValueError("unexpected figure dimensions")
    return image


def figure(image, shift, threshold):
    # Time mapping and red selection follow @vezmenov (#180).
    rgb = image.load()
    columns = defaultdict(list)
    for x in range(image.width):
        minute = 16*60 + (x-126-shift)*240//588
        if minute//60 not in HOURS or minute % 60 not in MINUTES:
            continue
        red = []
        for y in range(100, 441):
            r, g, b = rgb[x, y]
            if r > 140 and r-max(g, b) > threshold:
                red.append(y)
        if red:
            columns[minute].append(Fraction(median(red)))
    return {m: 400+(median(col)-Fraction(499, 2))*PIXEL for m, col in columns.items()}


def values(source, lag=0):
    return {h: {m: source.get(h*60+m-lag) for m in MINUTES} for h in HOURS}


def common_pairs(views):
    ok = set(MINUTES)
    for name, data in views.items():
        missing = {h: [m for m, v in block.items() if v is None]
                   for h, block in data.items()}
        print("missing", name, missing)
        for gap in missing.values():
            ok.difference_update(gap)
    return [m for m in STARTS if {m, m+5} <= ok]


def costs(plot, table, starts, levels=False):
    support = sorted(set(starts) | {m+5 for m in starts}) if levels else starts

    def value(block, m):
        return block[m] if levels else block[m+5]-block[m]

    matrix = {}
    hold = 0
    for h in HOURS:
        target = [value(plot[h], m) for m in support]
        hold += sum(map(abs, target))/len(support)
        for k in HOURS:
            errors = [abs(z-value(table[k], m)) for z, m in zip(target, support)]
            matrix[h, k] = sum(errors)/len(errors)
    return matrix, hold/len(HOURS)


def score(matrix, assignment, hours=HOURS):
    return sum(matrix[h, k] for h, k in zip(hours, assignment))/len(hours)


def fmt(x):
    return f"{float(x):.5f}"


def summary(name, matrix, hours=HOURS):
    original = score(matrix, hours, hours)
    rivals = [(score(matrix, p, hours), p) for p in permutations(hours) if p != hours]
    best, rival = min(rivals)
    better = sum(v < original for v, _ in rivals)
    tied = sum(v == original for v, _ in rivals)
    print(name, "order", fmt(original), "best other", fmt(best), rival,
          "gap", fmt(best-original), "better", better, "tied", tied)
    return best-original


def influence(plot, table, matrix, starts):
    for h in HOURS:
        summary(f"drop hour {h}", matrix, tuple(k for k in HOURS if k != h))
    for both, stop in ((False, 23), (True, 28)):
        for m in range(2, stop, 5):
            block = range(m, min(m+5, stop))
            keep = [s for s in starts if s not in block and not (both and s+5 in block)]
            label = "endpoints" if both else "starts"
            if keep:
                summary(f"drop {label} from {m}, n={len(keep)}", costs(plot, table, keep)[0])


def timing(plots, tables, starts):
    """Select one of the prespecified clock shifts on four other dives."""
    for (x, red), plot in plots.items():
        errors = {lag: costs(plot, t, starts)[0] for lag, t in tables.items()}
        comparisons = []
        for h in HOURS:
            def criterion(lag):
                train = sum(errors[lag][k, k] for k in HOURS if k != h)/4
                return train, abs(lag), lag

            chosen = min(LAGS, key=criterion)
            best = errors[chosen][h, h]
            nominal = errors[0][h, h]
            hold = sum(abs(plot[h][m+5]-plot[h][m]) for m in starts)/len(starts)
            print("left out", x, red, h, "minutes", chosen, "training", fmt(criterion(chosen)[0]),
                  "test", fmt(best), fmt(nominal), fmt(hold))
            comparisons.append((best, nominal, hold))
        wins = sum(a < min(b, c) for a, b, c in comparisons)
        means = [sum(v)/5 for v in zip(*comparisons)]
        ok = min(means[1:])-means[0] >= PIXEL and wins >= 4
        print("timing", x, red, *(fmt(v) for v in means), "wins", wins,
              "pass" if ok else "fail")


def run(path, pdf):
    rows, image = clicks(path), trace(pdf)
    tables = {lag: values(rows, lag) for lag in LAGS}
    plots = {key: values(figure(image, *key)) for key in FIGURES}
    starts = common_pairs({**tables, **plots})
    print("common", len(starts), "of", len(STARTS), starts)
    if len(starts) < 10:
        print("inconclusive")
        return
    plot, table = plots[0, 80], tables[0]
    matrix, hold = costs(plot, table, starts)
    print("plot hour by table hour", HOURS)
    for h in HOURS:
        print(h, *(fmt(matrix[h, k]) for k in HOURS))
    gap = summary("primary", matrix)
    print("no change", fmt(hold), "gain", fmt(hold-score(matrix, HOURS)))
    reverse = costs(table, plot, starts)[1]
    print("zero predicting table", fmt(reverse), "gain", fmt(reverse-score(matrix, HOURS)))
    worst = max((abs((plot[h][m+5]-plot[h][m])-(table[h][m+5]-table[h][m])), h, m)
                for h in HOURS for m in starts)
    print("worst change", fmt(worst[0]), "hour", worst[1], "minute", worst[2])
    passed = min(gap, hold-score(matrix, HOURS)) >= PIXEL
    print("cyclic", *(fmt(score(matrix, HOURS[j:]+HOURS[:j])) for j in range(5)))
    for lag in (-2, -1, 1, 2):
        alt, _ = costs(plot, tables[lag], starts)
        spread = summary(f"origin {lag:+d} min", alt)
        if abs(lag) == 1:
            passed &= spread > 0
    for x, red in FIGURES[1:]:
        alt, _ = costs(plots[x, red], table, starts)
        spread = summary(f"x {x:+d} red {red}", alt)
        if x:
            passed &= spread > 0
    summary("depth levels", costs(plot, table, starts, True)[0])
    influence(plot, table, matrix, starts)
    print("decision", "pass" if passed else "fail")
    timing(plots, tables, starts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clall", type=Path)
    parser.add_argument("miller", type=Path)
    args = parser.parse_args()
    run(args.clall, args.miller)
