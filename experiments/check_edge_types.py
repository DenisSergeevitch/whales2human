"""Independent S01 replay of edge-types-plan.md using the standard library."""
import argparse
import csv
from collections import Counter, defaultdict, namedtuple
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from math import fsum, log
from pathlib import Path
from statistics import mean, median

DIGEST = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
FIVE = {"1+1+3", "2+3", "5R1", "5R2", "5R3"}
FOUR = {"1+31", "1+32", "4D", "4R1", "4R2"}
Row = namedtuple("Row", "line day label raw logs")


def sample(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S01 release")
    earlier, later = [], []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
            n = int(r["nClicks"])
            label = r["CodaType"]
            if not 2005 <= day.year <= 2012 or label not in {4: FOUR, 5: FIVE}.get(n, ()):
                continue
            # Microseconds give exact squared-distance ordering including half-unit medians.
            gaps = [Decimal(r[f"ICI{j}"]) for j in range(1, n)]
            if min(gaps) <= 0:
                continue
            raw = tuple(int(g * 10**6) for g in gaps)
            assert all(g * 10**6 == us for g, us in zip(gaps, raw))
            obs = Row(line, day, label, raw, tuple(map(log, gaps)))
            (earlier if day.year < 2010 else later).append(obs)
    return earlier, later


def fit(rows, attr="logs"):
    classes = defaultdict(list)
    for r in rows:
        classes[r.label].append(getattr(r, attr))
    assert set(classes) == FIVE | FOUR
    return {k: tuple(map(median, zip(*v))) for k, v in classes.items()}


def candidates(model, view, mode):
    # Return every admissible view of each intact template.
    for label, gaps in model.items():
        if view == "clean":
            if label in FIVE:
                yield label, gaps
        elif label in FOUR:
            if mode in ("mixed", "raw"):
                yield label, gaps
        else:
            if mode != "side" or view == "first":
                yield label, gaps[1:]
            if mode != "side" or view == "last":
                yield label, gaps[:-1]


def choose(x, bank, raw=False):
    # Work with sums of squared distances. All candidates have the same dimension.
    best = {}
    for label, template in bank:
        cost = fsum((a-b)**2 for a, b in zip(x, template, strict=True))
        if label not in best or cost < best[label]:
            best[label] = cost
    (d1, label), (d2, _) = sorted((s, k) for k, s in best.items())[:2]
    ok = raw or (16*d1 <= len(x) and 100*d1 <= 49*d2 and d2 > 0)
    return label, int(ok)


def replay(early, late, output):
    logs, raw = fit(early), fit(early, "raw")
    stats = defaultdict(Counter)
    pairs = defaultdict(Counter)
    with output.open("w", encoding="utf-8", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["line", "view", "mode", "pred", "keep"])
        for r in late:
            views = ["clean", "first", "last"] if r.label in FIVE else ["four"]
            for view in views:
                for mode in (["mixed", "raw"] if view == "four" else ["mixed", "restricted", "side", "raw"]):
                    linear = mode == "raw"
                    x = r.raw if linear else r.logs
                    if view == "first":
                        x = x[1:]
                    elif view == "last":
                        x = x[:-1]
                    bank = candidates(raw if linear else logs, view, mode)
                    pred, keep = choose(x, bank, linear)
                    w.writerow([r.line, view, mode, pred, keep])
                    err = int(pred != r.label)
                    stats[mode, view].update(n=1, errors=err, kept=keep, retained_errors=err*keep)
                    if err:
                        pairs[mode, view][r.label, pred] += 1
    sizes = Counter(r.label for r in late)
    print("Decisions", sum(s["n"] for s in stats.values()))
    for key, s in stats.items():
        print(*key, dict(s))
        if key[0] in ("mixed", "restricted"):
            ranked = sorted(pairs[key].items(), key=lambda p: (-p[1]/sizes[p[0][0]], p[0]))
            print("  top rates", [(a, b, n, sizes[a]) for (a, b), n in ranked[:3]])


def paired(early, late):
    bank = list(candidates(fit(early), "first", "mixed"))
    effects = defaultdict(list)
    for r in late:
        if r.label in FIVE:
            a, b = (choose(x, bank)[0] != r.label for x in (r.logs[1:], r.logs[:-1]))
            effects[r.day].append(int(a)-int(b))
    return {d: mean(xs) for d, xs in effects.items()}, sum(map(abs, sum(effects.values(), [])))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--omit", action="store_true", help="Refit without each training date")
    ap.add_argument("--verify-dates", type=Path, help="Check deletions.csv after independent fitting")
    args = ap.parse_args()
    early, late = sample(args.input)
    replay(early, late, args.out)
    delta, discordant = paired(early, late)
    print("Held dates, discordant rows, first minus last", len(delta), discordant, mean(delta.values()))
    test = {d: mean(v for k, v in delta.items() if d != k) for d in delta}
    print("Held omissions", min(test.values()), max(test.values()))
    if args.omit or args.verify_dates:
        train = {}
        for d in sorted({r.day for r in early}):
            fit_delta, _ = paired([r for r in early if r.day != d], late)
            train[d] = mean(fit_delta.values())
        print("Training omissions", len(train), min(train.values()), max(train.values()))
        if args.verify_dates:
            independent = {(phase, str(day)): v for phase, rows in (("train", train), ("test", test))
                           for day, v in rows.items()}
            with args.verify_dates.open(newline="", encoding="utf-8") as f:
                other = {(r["phase"], r["removed"]): float(r["difference"]) for r in csv.DictReader(f)}
            if set(other) != set(independent) or any(abs(other[k]-v) > 1e-12 for k, v in independent.items()):
                raise ValueError("Omission mismatch")
            print("Agreed on all", len(independent), "date deletions to 1e-12")


if __name__ == "__main__":
    main()
