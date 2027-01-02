"""Post hoc T-1956 checks for tag overlap, transitions and Bout boundaries."""

import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import fmean


HERE = Path(__file__).resolve().parent
FROZEN = run_path(str(HERE / "analyze.py"))
PATH_DRAWS = 1999


def returns(labels):
    return sum(a == c != b for a, b, c in zip(labels, labels[1:], labels[2:]))


def sample_path(start, finish, outgoing, count, rng):
    # Wilson's loop-erased walks choose the last-exit tree rooted at finish.
    # Indices distinguish parallel edges. Each labelled tree is equally likely:
    # the product of reciprocal outdegrees over non-root vertices is constant.
    tree = {finish}
    last_exit = {}
    for vertex in outgoing:
        tail = vertex
        while tail not in tree:
            last_exit[tail] = rng.randrange(len(outgoing[tail]))
            tail = outgoing[tail][last_exit[tail]]
        tail = vertex
        while tail not in tree:
            tree.add(tail)
            tail = outgoing[tail][last_exit[tail]]

    ordered = {}
    for vertex, edges in outgoing.items():
        remaining = list(edges)
        last = None if vertex == finish else remaining.pop(last_exit[vertex])
        rng.shuffle(remaining)
        if last is not None:
            remaining.append(last)
        ordered[vertex] = iter(remaining)
    path = [start]
    for _ in range(count):
        path.append(next(ordered[path[-1]]))
    return path


def path_comparison(runs, selected):
    for labeler, position in (("A", 2), ("B", 3)):
        rng = Random(1956)
        empirical = Counter()
        simulated = {scope: [0] * PATH_DRAWS for scope in ("full", "one_tag")}
        for key, run in runs:
            tag, day = key[:2]
            labels = [row[position] for row in run]
            if len(labels) < 3:
                continue
            observed = returns(labels)
            transitions = Counter(pairwise(labels))
            outgoing = defaultdict(list)
            for head, tail in pairwise(labels):
                outgoing[head].append(tail)
            scopes = ["full"]
            if tag == selected[day]:
                scopes.append("one_tag")
            values = set()
            for draw in range(PATH_DRAWS):
                path = sample_path(labels[0], labels[-1], outgoing, len(labels) - 1, rng)
                if path[-1] != labels[-1] or Counter(pairwise(path)) != transitions:
                    raise ValueError("Sampled path changed transitions or the endpoint")
                count = returns(path)
                values.add(count)
                for scope in scopes:
                    simulated[scope][draw] += count
            for scope in scopes:
                empirical[scope, "windows"] += len(labels) - 2
                empirical[scope, "returns"] += observed
                empirical[scope, "runs"] += 1
                empirical[scope, "variable"] += len(values) > 1
        for scope, samples in simulated.items():
            observed = empirical[scope, "returns"]
            print("PATH", labeler, scope, "windows", empirical[scope, "windows"], "returns", observed,
                  "null", f"{fmean(samples):.6f}", "central95", FROZEN["quant"](samples, .025),
                  FROZEN["quant"](samples, .975), "p_upper", (1 + sum(n >= observed for n in samples)) / (1 + PATH_DRAWS),
                  "varying_runs", empirical[scope, "variable"], "scored_runs", empirical[scope, "runs"])


def largest_tag(runs):
    n_rows = defaultdict(Counter)
    for key, run in runs:
        tag, day = key[:2]
        n_rows[day][tag] += len(run)
    return {day: min(counts, key=lambda tag: (-counts[tag], tag)) for day, counts in n_rows.items()}


def one_tag_comparison(runs, selected):
    retained = [(key, run) for key, run in runs if selected[key[1]] == key[0]]
    for day, tag in sorted(selected.items()):
        sub = [(key, run) for key, run in retained if key[1] == day]
        observed, _, _ = FROZEN["summarize"](sub)
        n, k = observed[2, "unanimous"]
        print("SELECTED_TAG", day, tag, "rows", sum(map(lambda item: len(item[1]), sub)), "unanimous", n, "returns", k)
    samples = joint_shuffle(retained, [(2, "unanimous")])[2, "unanimous"]
    obs, _, _ = FROZEN["summarize"](retained)
    n, k = obs[2, "unanimous"]
    print("ONE_TAG_JOINT_SHUFFLE", "windows", n, "returns", k, "rate", f"{k/n:.8f}",
          "null_mean", f"{fmean(samples):.8f}", "central95", f"{FROZEN['quant'](samples, .025):.8f}",
          f"{FROZEN['quant'](samples, .975):.8f}")


def joint_shuffle(runs, strata):
    rng = Random(FROZEN["SEED"])
    samples = {key: [] for key in strata}
    for _ in range(FROZEN["N"]):
        table, _ = FROZEN["permute"](runs, rng)
        for key, rates in samples.items():
            n, k = table[key]
            rates.append(k / n if n else 0)
    return samples


def bout_comparisons(runs, selected):
    retained = [(key, run) for key, run in runs if selected[key[1]] == key[0]]
    strata = [(2, "unanimous"), (2, "discordant"), (3, "discordant")]
    for scope, streams in (("full", runs), ("one_tag", retained)):
        obs, _, _ = FROZEN["summarize"](streams)
        print("BOUT_COVERAGE", scope, "rows", sum(len(run) for _, run in streams),
              "runs", len(streams), "windows", sum(max(0, len(run) - 2) for _, run in streams))
        for (position, stratum), samples in joint_shuffle(streams, strata).items():
            n, k = obs[position, stratum]
            rate = k / n
            p = (1 + sum(x >= rate for x in samples)) / (1 + len(samples))
            print("BOUT_JOINT_SHUFFLE", scope, "A" if position == 2 else "B", stratum,
                  "windows", n, "returns", k, "rate", f"{rate:.8f}",
                  "null_mean", f"{fmean(samples):.8f}",
                  "central95", f"{FROZEN['quant'](samples, .025):.8f}",
                  f"{FROZEN['quant'](samples, .975):.8f}", "p_upper", f"{p:.5f}")
    path_comparison(runs, selected)


def cross_tag_matches(path):
    offsets = {
        "29-04-2014": ("sw119a", "sw119b", Decimal("1870.2")),
        "31-03-2015": ("sw090a", "sw090b", Decimal("1449.8")),
        "01-04-2015": ("sw091a", "sw091b", Decimal("2000.2")),
        "12-05-2016": ("sw133a", "sw133b", Decimal("109.2")),
        "19-03-2015": ("sw078a", "sw078c", Decimal("2466.8")),
    }
    views = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            day = row["Date"].replace("\u05de\u05e8\u05e5", "03").replace("\u05de\u05d0\u05d9", "05")
            tag = row["Tag"]
            if day not in offsets or tag not in offsets[day][:2]:
                continue
            n = int(row["nClicks"])
            if 2 <= n <= 41:
                gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, n))
                views[day, tag].append((Decimal(row["TsTo"]), gaps))
    for day, (left, right, offset) in offsets.items():
        matches = [(i, j) for i, (t, x) in enumerate(views[day, left])
                   for j, (u, y) in enumerate(views[day, right])
                   if abs(t - u - offset) <= Decimal("0.3") and len(x) == len(y)
                   and all(abs(a - b) <= Decimal("0.002") for a, b in zip(x, y))]
        if len({i for i, _ in matches}) != len(matches) or len({j for _, j in matches}) != len(matches):
            raise ValueError("Ambiguous matches under the time and interval screen")
        print("CROSS_TAG_CANDIDATE_PAIRS", day, left, right, len(matches))


def print_recordings(runs):
    recordings = defaultdict(list)
    for key, run in runs:
        recordings[key[:3]].append((key, run))
    print("RECORDING date tag REC rows runs unanimous ABA_A discordant ABA_A ABA_B")
    for (tag, day, rec), streams in sorted(recordings.items(), key=lambda item: (item[0][1], item[0][0], item[0][2])):
        pool, _, _ = FROZEN["summarize"](streams)
        n, k = pool[2, "unanimous"]
        nd, ka = pool[2, "discordant"]
        _, kb = pool[3, "discordant"]
        print("RECORDING", day, tag, rec, sum(len(run) for _, run in streams), len(streams), n, k, nd, ka, kb)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a_csv", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--recordings", action="store_true", help="Print per-recording counts only")
    modes.add_argument("--bouts", action="store_true", help="Run both controls within Bout")
    args = parser.parse_args()
    runs, _, _ = FROZEN["read"](args.s19a_csv)
    if args.recordings:
        print_recordings(runs)
        return
    selected = largest_tag(runs)
    if args.bouts:
        bout_runs, _, _ = FROZEN["read"](args.s19a_csv, by_bout=True)
        bout_comparisons(bout_runs, selected)
        return
    cross_tag_matches(args.s19a_csv)
    path_comparison(runs, selected)
    one_tag_comparison(runs, selected)


if __name__ == "__main__":
    main()
