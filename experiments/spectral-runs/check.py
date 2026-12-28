"""Bidirectional run-length test on archived a/i strings. See plan.md."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import file_digest
from math import log
from pathlib import Path
from random import Random
from statistics import fmean, median
import sys
from typing import NamedTuple

PACECUTS = tuple(map(D, (".12", ".18", ".25", ".35")))
MIN_GAP = D(".015")
METRICS = ("full", "end", "change", "changed")
REPEAT, SWITCH, END = range(3)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(path, key, digest):
    with path.open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == digest, path)
    out = {}
    with path.open(newline="", encoding="utf-8-sig") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            number = int(row[key])
            require(number not in out, "duplicate key")
            out[number] = line, row
    return out


def collections(folder):
    pins = {Path(n).name: p for p, n in
            (s.split() for s in Path("experiments/vowel.sha256").read_text().splitlines())}
    codes = read(folder/"codasp.csv", "codanum", pins["codasp.csv"])
    meta = read(folder/"codamd.csv", "codanum", pins["codamd.csv"])
    tags = read(folder/"time.csv", "codaNUM2018", pins["dswp-2014-2016-retagged-maor-2025.csv"])
    gal = read(folder/"galapagos.csv", "codanum",
               "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    with Path("tools/coda-pairs.csv").open(encoding="utf-8", newline="") as f:
        drop = {int(r["click_twice"] or max(int(r["line"]), int(r["other_line"])))
                for r in csv.DictReader(f) if r["table"] == "S19A"}
    for region, rows in (("Dominica", codes), ("Galapagos", gal)):
        kept, seen, lost = [], set(), Counter()
        for key, (_, row) in sorted(rows.items()):
            text = row["autovpkcodastr"]
            require(set(text) <= {"a", "i"}, "unknown code")
            if not text:
                lost["empty"] += 1
                continue
            if region == "Dominica":
                if key not in tags or key not in meta:
                    lost["join"] += 1
                    continue
                line, times = tags[key]
                flag = row["focal"]
                if (flag not in ("True", "False") or flag != meta[key][1]["focal"]
                        or float(times["Focal"]) != int(flag == "True")):
                    lost["role"] += 1
                    continue
                if line in drop:
                    lost["duplicate"] += 1
                    continue
                day = times["Date"][-4:]+"-"+times["Tag"][2:5]
                require(day[:4] in ("2014", "2015", "2016"), "date")
                n = int(D(times["nClicks"]))
            else:
                day, times, n = row["date"], row, None
                require(day.startswith("2023"), "date")
            gaps = tuple(D(s) if s else None for s in
                         (times[f"ICI{j}"].strip() for j in range(1, 41 if n is not None else 26)))
            if n is None:
                group = day, text, gaps
                if group in seen:
                    lost["duplicate"] += 1
                    continue
                seen.add(group)
            kept.append((day, key, text, gaps, n))
        print(region, "rows empty join role duplicate kept", len(rows),
              *(lost[k] for k in ("empty", "join", "role", "duplicate")), len(kept))
        mismatches = {k for _, k, text, _, n in kept if n is not None and n != len(text)}
        yield region, positions(kept), mismatches


class Record(NamedTuple):
    day: str
    key: int
    cell: tuple
    run: int
    outcome: int


def valid(g):
    return g is not None and g.is_finite() and g >= MIN_GAP


def features(text, gaps, k):
    prefix = text[:k]
    last = prefix[-1]
    pace = sum(sum(gaps[:k-1]) >= edge*(k-1) for edge in PACECUTS)
    run = min(3, k-len(prefix.rstrip(last)))
    return (k, last, pace), run


def positions(calls):
    records = []
    print("k short bad-history eligible unknown repeat switch end")
    for k in range(2, 6):
        seen = Counter()
        for day, key, text, gaps, n in calls:
            if len(text) < k:
                seen["short"] += 1
                continue
            if not all(map(valid, gaps[:k-1])):
                seen["bad"] += 1
                continue
            seen["eligible"] += 1
            x, run = features(text, gaps, k)
            require((x, run) == features(text[:k], gaps[:k-1], k), "suffix dependence")
            if len(text) > k and valid(gaps[k-1]) and (n is None or n > k):
                y = SWITCH if text[k-1] != text[k] else REPEAT
            elif len(text) == k and (n is None or n == k) and all(
                    g is None or g == 0 for g in gaps[k-1:]):
                y = END
            else:
                seen["unknown"] += 1
                continue
            seen[y] += 1
            records.append(Record(day, key, x, run, y))
        print(k, *(seen[z] for z in ("short", "bad", "eligible", "unknown", REPEAT, SWITCH, END)))
    print("positions codas dates", len(records), len({v.key for v in records}),
          len({v.day for v in records}))
    return records


def fit(train, runs=None):
    base, split = defaultdict(lambda: [0]*3), defaultdict(lambda: [0]*3)
    for j, row in enumerate(train):
        r = row.run if runs is None else runs[j]
        base[row.cell][row.outcome] += 1
        split[row.cell, r][row.outcome] += 1

    def probability(cell, run):
        a, b, c = base[cell]
        e = (c+1)/(a+b+c+2)
        s = (b+1)/(a+b+2)
        i, j, k = split[cell, run]
        return ((e, s), ((k+10*e)/(i+j+k+10), (j+10*s)/(i+j+10)), (e, .25))
    return probability


def block_order(train):
    blocks = defaultdict(list)
    for j, (day, key, (k, last, pace), r, y) in enumerate(train):
        blocks[k, day, last, pace].append(j)
    return [sorted(blocks[b], key=lambda j: train[j].key) for b in sorted(blocks)]


def shuffle(rng, train, blocks):
    out = [0]*len(train)
    current = {v.key: v.run for v in train if v.cell[0] == 2}
    for group in blocks:
        values = [current.pop(train[j].key) for j in group]
        rng.shuffle(values)
        for j, r in zip(group, values):
            v = train[j]
            out[j] = r
            if v.outcome != END:
                current[v.key] = 1 if v.outcome == SWITCH else min(3, r+1)
    return out


def score_sets(test):
    # Compress the nested averaging weights for the repeated control fits.
    panels = []
    for metric in METRICS:
        groups = defaultdict(lambda: defaultdict(list))
        for v in test:
            if metric == "change" and v.outcome == END or metric == "changed" and v.outcome != SWITCH:
                continue
            groups[v.day][v.key].append((v.cell, v.run, v.outcome))
        daily = {}
        for day, calls in sorted(groups.items()):
            w = Counter()
            for terms in calls.values():
                for term in terms:
                    w[term] += 1/(len(calls)*len(terms))
            daily[day] = w
        panels.append(daily)
    return panels


def loss(metric, y, probabilities):
    e, s = probabilities
    end = -log(e if y == END else 1-e)
    letter = -log(s if y == SWITCH else 1-s)
    if metric == "full":
        return end if y == END else end+letter
    return end if metric == "end" else letter


def daily_scores(model, metric, daily, column):
    return {day: sum(w*loss(metric, y, model(cell, r)[column])
                     for (cell, r, y), w in terms.items()) for day, terms in daily.items()}


def transfer(train, test, seed):
    observed = fit(train)
    panels = score_sets(test)
    blocks = block_order(train)
    rng = Random(seed)
    print("gain by date", *METRICS)
    gains, checks = [], []
    for metric, daily in zip(METRICS, panels):
        base, run, fixed = [daily_scores(observed, metric, daily, j) for j in range(3)]
        gains.append({d: base[d]-run[d] for d in daily})
        checks.append([fmean(z.values()) for z in (base, run, fixed)])
    for day in sorted(gains[0]):
        print(day, *(f"{g[day]:+.7f}" if day in g else "-" for g in gains))

    # The baseline is unchanged in every draw. Average date weights before replay.
    weights = []
    for daily in panels:
        w = Counter()
        for terms in daily.values():
            w.update(terms)
        weights.append({key: mass/len(daily) for key, mass in w.items()})
    null = defaultdict(list)
    for _ in range(499):
        randomized = fit(train, shuffle(rng, train, blocks))
        for name, w, (base, _, _) in zip(METRICS, weights, checks):
            score = daily_scores(randomized, name, {None: w}, 1)[None]
            null[name].append(base-score)
    print("metric dates base run fixed gain omission_min omission_max null_median upper_fraction")
    passed = True
    for metric, by_day, losses in zip(METRICS, gains, checks):
        g = fmean(by_day.values())
        low, high = (fmean(v for d, v in by_day.items() if d != omit)
                     for omit in (max(by_day, key=by_day.get), min(by_day, key=by_day.get)))
        upper = (1+sum(v >= g-1e-12 for v in null[metric]))/500
        print(metric, len(by_day), *(f"{x:.7f}" for x in (*losses, g, low, high,
                                                        median(null[metric]), upper)))
        passed &= len(by_day) >= 5
        if metric in ("full", "change"):
            passed &= g > 0 and low > 0 and upper <= .05
        if metric == "changed":
            passed &= g > 0
    print("beats fixed full and conditional", *(checks[j][1] < checks[j][2] for j in (0, 2)))
    return passed


def main(folder):
    (d, first, bad), (g, second, _) = collections(folder)
    decisions = []
    for source, target, train, test, seed in [(d, g, first, second, 17501),
                                                (g, d, second, first, 17502)]:
        print("\nTrain", source, "test", target)
        decisions.append(transfer(train, test, seed))
    print("Run claim passes", all(decisions))
    # Post-score comparison with the Dominica length check in the prefix audit.
    filtered = [v for v in first if v.key not in bad]
    print("\nPost-score S19A length agreement, omitted codas and scored positions",
          len(bad), len(first)-len(filtered))
    for source, train, test in [(d, filtered, second), (g, second, filtered)]:
        model = fit(train)
        for name, panel in zip(METRICS, score_sets(test)):
            b, r = [fmean(daily_scores(model, name, panel, j).values()) for j in (0, 1)]
            print(source, "training", name, "gain", f"{b-r:+.7f}")


def review(folder):
    """Exploratory persistence benchmark learned on the other ocean."""
    (d, first, _), (g, second, _) = collections(folder)
    for source, target, train, test in [(d, g, first, second), (g, d, second, first)]:
        counts = Counter(v.outcome for v in train)
        prob = counts[REPEAT] / (counts[REPEAT] + counts[SWITCH])
        model = fit(train)

        def add_comparison(cell, run):
            base, split, _ = model(cell, run)
            return base, split, (base[0], 1-prob)

        print(source, "to", target, "repeat rate", f"{prob:.7f}")
        print("metric run_loss learned_loss wins dates omission_min/max_run_minus_learned")
        for name, daily in zip(METRICS, score_sets(test)):
            if name not in ("full", "change"):
                continue
            run, learned = [daily_scores(add_comparison, name, daily, j) for j in (1, 2)]
            gaps = [run[k]-learned[k] for k in daily]
            leave = [fmean(gaps[:i]+gaps[i+1:]) for i in range(len(gaps))]
            print(name, f"{fmean(run.values()):.7f}", f"{fmean(learned.values()):.7f}",
                  sum(g < 0 for g in gaps), len(gaps), f"{min(leave):+.7f}", f"{max(leave):+.7f}")


if __name__ == "__main__":
    if sys.argv[2:] == ["--review"]:
        review(Path(sys.argv[1]))
    elif len(sys.argv) == 2:
        main(Path(sys.argv[1]))
    else:
        raise SystemExit("python -I -B experiments/spectral-runs/check.py INPUT_DIR [--review]")
