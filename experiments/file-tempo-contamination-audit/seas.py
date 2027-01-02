"""Added after the result was known: do the Balearic and the Hellenic recordings differ in file tempo?

  python3 -I seas.py data_MedSpermWhales_AnalysedCodas.csv [--json-out seas.json]

Rules in seas-plan.md. Calls and scores come from score.py, the list of double rows from T-3340.
Standard library only (Python 3.11+).
"""
import argparse
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mediterranean-repeats")]
import repeats  # noqa: E402
import score  # noqa: E402

DRAWS, FILE_DRAWS, SEED = 10_000, 2_000, 20261227
SEAS = ("BAL", "HEL")
MEASURES = ("equal_dates", "pooled")
# evaluate_subset also shuffles and resamples for the first plan. That part is not used here.
score.PERM_DRAWS = 1
score.bootstrap_date_ci = lambda daily: (None, None)


def values(units):
    """Equal-date and pooled agreement of units (date mean, summed score, comparisons)."""
    return sum(u[0] for u in units) / len(units), sum(u[1] for u in units) / sum(u[2] for u in units)


def gaps(a, b):
    return tuple(x - y for x, y in zip(values(a), values(b)))


def tail(draws, seen):
    return (1 + sum(abs(d) >= abs(seen) - 1e-12 for d in draws)) / (len(draws) + 1)


def ends(draws):
    s = sorted(draws)
    return [s[len(s) // 40], s[len(s) - len(s) // 40]]


def by_unit(calls):
    """{sea: {date: (date mean, summed score, comparisons)}}"""
    out = {sea: {} for sea in SEAS}
    for sea, day in sorted({(c["loc"], c["day"]) for c in calls}):
        r = score.evaluate_subset([c for c in calls if (c["loc"], c["day"]) == (sea, day)], guard=False)
        if r["dates"]:
            out[sea][day] = (r["equal_date_mean"], r["agree"] + r["tie"] / 2, r["type_pairs"])
    return out


def file_shuffle(calls):
    """Differences after shuffling the file medians inside each visit and type. One stand-in call per median."""
    cells = {}
    for c in calls:
        cells.setdefault((c["loc"], c["day"], c["grpvar"], c["codatype"], c["nclicks"]), {}).setdefault(c["file"], []).append(c["span"])
    rows = [(k, sorted(v), [score.median(v[f]) for f in sorted(v)]) for k, v in sorted(cells.items())]
    rng, out = random.Random(SEED), []
    for _ in range(FILE_DRAWS):
        fake = {sea: [] for sea in SEAS}
        for (sea, day, group, kind, n), files, medians in rows:
            rng.shuffle(medians)
            fake[sea] += [{"loc": sea, "day": day, "grpvar": group, "codatype": kind, "nclicks": n, "file": f, "span": m}
                          for f, m in zip(files, medians)]
        r = [score.evaluate_subset(fake[sea], guard=False) for sea in SEAS]
        out.append((r[0]["equal_date_mean"] - r[1]["equal_date_mean"], r[0]["pooled_mean"] - r[1]["pooled_mean"]))
    return out


def in_both(calls):
    """Dates with calls from both seas, whether or not they give a comparison."""
    return set.intersection(*({c["day"] for c in calls if c["loc"] == sea} for sea in SEAS))


def compare(calls):
    dates = by_unit(calls)
    bal, hel = (list(dates[sea].values()) for sea in SEAS)
    seen, both = gaps(bal, hel), bal + hel

    rng = random.Random(SEED)
    drawn = []
    for _ in range(DRAWS):
        b, h = rng.choices(bal, k=len(bal)), rng.choices(hel, k=len(hel))
        drawn.append((values(b), values(h)))
    rng = random.Random(SEED)
    dealt = []
    for _ in range(DRAWS):
        rng.shuffle(both)
        dealt.append(gaps(both[:len(bal)], both[len(bal):]))
    files = file_shuffle(calls)
    left_out = [gaps(bal[:i] + bal[i + 1:], hel) for i in range(len(bal))] + [gaps(bal, hel[:i] + hel[i + 1:]) for i in range(len(hel))]

    out = {"dates": {"BAL": len(bal), "HEL": len(hel), "in_both": len(in_both(calls))},
           "comparisons": {"BAL": sum(u[2] for u in bal), "HEL": sum(u[2] for u in hel)},
           "score_above_half": {s: sum(u[1] - u[2] / 2 for u in x) for s, x in zip(SEAS, (bal, hel))},
           "largest_date": {s: max(u[2] for u in x) for s, x in zip(SEAS, (bal, hel))}}
    for i, name in enumerate(MEASURES):
        low, high = ends([b[i] - h[i] for b, h in drawn])
        p = tail([d[i] for d in dealt], seen[i])
        out[name] = {"BAL": values(bal)[i], "HEL": values(hel)[i],
                     "BAL_range": ends([b[i] for b, _ in drawn]), "HEL_range": ends([h[i] for _, h in drawn]),
                     "difference": seen[i], "difference_range": [low, high], "p_seas_shuffled": p,
                     "one_date_left_out": [min(d[i] for d in left_out), max(d[i] for d in left_out)],
                     "p_files_shuffled": tail([d[i] for d in files], seen[i]),
                     "shown": p < 0.05 and (low > 0 or high < 0)}
    return out


def gate(calls):
    return [c for c in calls if c["codacontam"] == "clean" and c["codamax"] is not None and c["codamax"] >= score.CONF_THRESHOLD]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("table", type=Path)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    calls, _ = score.load_deduplicated_calls(args.table)          # stops at a wrong SHA-256
    with tempfile.TemporaryDirectory() as folder:
        single = Path(folder) / "single.csv"
        repeats.write(args.table, single, quiet=True)
        score.EXPECTED_SHA256 = hashlib.sha256(single.read_bytes()).hexdigest()
        once, _ = score.load_deduplicated_calls(single)

    clean = gate(calls)
    shared = in_both(clean)
    result = {"input_sha256": hashlib.sha256(args.table.read_bytes()).hexdigest(),
              "draws": DRAWS, "file_draws": FILE_DRAWS, "seed": SEED,
              "runs": {"main": compare(clean),
                       "without_date_in_both_seas": compare([c for c in clean if c["day"] not in shared]),
                       "second_copies_out": compare(gate(once)),
                       "no_filter": compare(calls)}}
    if args.json_out:
        args.json_out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    for name, r in result["runs"].items():
        print(name, "dates", r["dates"], "comparisons", r["comparisons"], "above half", r["score_above_half"], "largest date", r["largest_date"])
        for m in MEASURES:
            x = r[m]
            print(f"  {m:11} BAL {x['BAL']:.2%} ({x['BAL_range'][0]:.1%} to {x['BAL_range'][1]:.1%})  HEL {x['HEL']:.2%} "
                  f"({x['HEL_range'][0]:.1%} to {x['HEL_range'][1]:.1%})  difference {100 * x['difference']:+.2f} "
                  f"({100 * x['difference_range'][0]:+.1f} to {100 * x['difference_range'][1]:+.1f})  p seas {x['p_seas_shuffled']:.4f}  "
                  f"one date out {100 * x['one_date_left_out'][0]:+.1f} to {100 * x['one_date_left_out'][1]:+.1f}  "
                  f"p files {x['p_files_shuffled']:.4f}  {'shown' if x['shown'] else 'not shown'}")


if __name__ == "__main__":
    main()
