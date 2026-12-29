#!/usr/bin/env python3
"""Runs added after scoring for experiments/pacific-character-displacement. None is in plan.md.

Uses the loader, the cells and the pairs of score.py. Writes added.json.
For all data, and for the data without GAL, each shuffle gives three scores:
  plain       same place minus other places, as in the plan
  year_first  year gap matched, the planned tie rule (first pair in the sorted list)
  year_mean   year gap matched, mean of all pairs that tie for the nearest year gap
Two shuffles of place labels inside a clan: single repertoires (as in the plan, same seed
and same order of draws) and whole groups of repertoires of one clan, place and year.
Two p values: from_zero is the planned one, |draw| >= |observed|. from_centre measures both
from the mean of the draws.
"""
import argparse
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))  # python -I does not add it
import score as S  # noqa: E402

SCORES = ("plain", "year_first", "year_mean")
METRICS = ("tempo", "rhythm")


def by_gap(pairs):
    """Pairs of one stratum with the index of their year gap, and the distinct gaps."""
    gaps = sorted({p[4] for p in pairs})
    at = {g: i for i, g in enumerate(gaps)}
    return [(p[0], p[1], p[2], p[3], at[p[4]]) for p in pairs], gaps


def score_stratum(pairs, gaps, loc, uses=None):
    """The three scores of one stratum, as (tempo, rhythm), or None."""
    same = defaultdict(lambda: [0, 0.0, 0.0])
    other = defaultdict(lambda: [0, 0.0, 0.0, None])
    for i, (g1, g2, dt, dr, y) in enumerate(pairs):
        a = (same if loc[g1] == loc[g2] else other)[y]
        a[0] += 1
        a[1] += dt
        a[2] += dr
        if len(a) == 4 and a[3] is None:
            a[3] = i  # first pair in sorted order with this gap
    if not same or not other:
        return None

    def mean(groups):
        n = sum(a[0] for a in groups)
        return [sum(a[k] for a in groups) / n for k in (1, 2)]

    m_same, m_other = mean(same.values()), mean(other.values())
    out = {"plain": [m_same[k] - m_other[k] for k in (0, 1)]}
    n = 0
    first, tied_mean = [0.0, 0.0], [0.0, 0.0]
    for y, (cnt, st, sr) in same.items():
        near = min(abs(gaps[y] - gaps[v]) for v in other)
        if near > S.YEAR_MATCH_TOL:
            continue
        tied = [other[v] for v in other if abs(gaps[y] - gaps[v]) == near]
        i = min(a[3] for a in tied)
        m = mean(tied)
        n += cnt
        for k, s in enumerate((st, sr)):
            first[k] += s - cnt * pairs[i][2 + k]
            tied_mean[k] += s - cnt * m[k]
        if uses is not None:
            uses["matched"] += cnt
            uses["tied"] += cnt if sum(a[0] for a in tied) > 1 else 0
            uses["pairs"][pairs[i][0], pairs[i][1], id(pairs)] += cnt
    if n:
        out["year_first"] = [x / n for x in first]
        out["year_mean"] = [x / n for x in tied_mean]
    return out


def score_all(strata, loc, uses=None):
    """Equal mean over strata of each score, and the spread (SD) of the clan pair means."""
    got = {k: score_stratum(*strata[k], loc, uses) for k in sorted(strata)}
    got = {k: v for k, v in got.items() if v}
    res = {}
    for s in SCORES:
        vals = [v[s] for v in got.values() if s in v]
        res[s] = [sum(v[k] for v in vals) / len(vals) for k in (0, 1)]
    by_pair = defaultdict(list)
    for k, v in got.items():
        by_pair[k[:2]].append(v["plain"])
    res["spread"] = [
        statistics.pstdev([sum(v[k] for v in vs) / len(vs) for vs in by_pair.values()]) for k in (0, 1)
    ]
    return res


def shuffles(info, active, whole_groups):
    """Place labels dealt again inside each clan, to repertoires or to whole groups."""
    units = defaultdict(lambda: defaultdict(list))
    for g in sorted(active):
        i = info[g]
        units[i["clan"]][(i["loc"], i["year"]) if whole_groups else g].append(g)
    rng = random.Random(S.SEED)
    for _ in range(S.PERM_B):
        loc = {}
        for clan in sorted(units):
            members = list(units[clan].values())
            places = [info[m[0]]["loc"] for m in members]
            rng.shuffle(places)
            for m, p in zip(members, places):
                loc.update((g, p) for g in m)
        yield loc


def p_values(obs, null):
    mu, sd, n = statistics.fmean(null), statistics.stdev(null), len(null)
    return {
        "null_mean": mu,
        "null_sd": sd,
        "z": (obs - mu) / sd,
        "p_from_zero": (1 + sum(abs(x) >= abs(obs) - 1e-15 for x in null)) / (n + 1),
        "p_from_centre": (1 + sum(abs(x - mu) >= abs(obs - mu) - 1e-15 for x in null)) / (n + 1),
    }


def in_window(r):
    return "1992-06" <= r["date"][:7] <= "1993-04"


def coarse_timing(rows):
    """Share of the gaps between clicks that stand on steps of 12.5 ms, in the window and outside."""
    out = {"rule": "Eligible codas of score.py (named clans, 4 to 8 clicks, no duplicates), all their gaps, "
                   "rounded to 0.1 ms. On a step: 0 or 15 ms left after division by 25 ms, "
                   "which is a multiple of 12.5 ms rounded up to 5 ms."}
    for name, part in (("1992_06_to_1993_04", [r for r in rows if in_window(r)]),
                       ("other_rows", [r for r in rows if not in_window(r)])):
        gaps = []
        for r in part:  # score.py keeps tempo and shares, which give the gaps back
            rel = r["rel_vec"]
            total = math.exp(r["tempo"] - statistics.fmean(map(math.log, rel)))
            gaps += [round(x * total * 10000) for x in rel]
        on = sum(g % 250 in (0, 150) for g in gaps)
        out[name] = {"codas": len(part), "gaps": len(gaps), "on_steps": on, "share": on / len(gaps)}
    return out


def run(rows):
    info = S.build_grpvar_info(rows)
    cells = S.build_cells(rows, "nclicks", S.MIN_CELL_CODAS)
    raw = S.build_strata_pairs(cells, info)
    strata = {k: by_gap(v) for k, v in raw.items()}
    active = {c["grpvar"] for c in cells.values()}
    loc = {g: i["loc"] for g, i in info.items()}
    uses = {"matched": 0, "tied": 0, "pairs": Counter()}
    obs = score_all(strata, loc, uses)
    places, over_10 = Counter(), 0
    for ps in raw.values():
        same = [p for p in ps if loc[p[0]] == loc[p[1]]]
        if same and len(same) < len(ps):
            places.update(loc[p[0]] for p in same)
            over_10 += sum(p[4] > 10 for p in same)
    out = {
        "repertoires": len(active),
        "clan_place_year_groups": len({(info[g]["clan"], info[g]["loc"], info[g]["year"]) for g in active}),
        "same_place_pairs": dict(places.most_common()),
        "same_place_pairs_over_10_years_apart": over_10,
        "planned_tie_rule": {
            "matched": uses["matched"],
            "decided_by_tie_rule": uses["tied"],
            "distinct_pairs_used": len(uses["pairs"]),
            "most_uses_of_one_pair": max(uses["pairs"].values()),
        },
        "observed": {s: dict(zip(METRICS, v)) for s, v in obs.items()},
    }
    for name, whole in (("shuffle_repertoires", False), ("shuffle_groups", True)):
        null = [score_all(strata, l) for l in shuffles(info, active, whole)]
        out[name] = {
            s: {m: p_values(obs[s][k], [x[s][k] for x in null]) for k, m in enumerate(METRICS)} for s in obs
        }
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--s02", required=True)
    ap.add_argument("--out", default=str(HERE / "added.json"))
    args = ap.parse_args()
    if S.sha256_file(Path(args.s02)) != S.S02_SHA256:
        sys.exit("ERROR: this is not the pinned S02 file")
    rows, _ = S.load_s02(Path(args.s02))
    out = {"note": "All runs here were added after scoring. None is in plan.md.", "draws": S.PERM_B, "seed": S.SEED}
    cells = S.build_cells(rows, "nclicks", S.MIN_CELL_CODAS)
    out["eligible_codas"] = len(rows)
    out["codas_scored"] = sum((r["grpvar"], r["nclicks"]) in cells for r in rows)
    out["coarse_timing"] = coarse_timing(rows)
    data = (
        ("all", lambda r: True),
        ("without_GAL", lambda r: r["loc"] != "GAL"),
        ("without_1992_06_to_1993_04", lambda r: not in_window(r)),
    )
    for name, keep in data:
        out[name] = run([r for r in rows if keep(r)])

    # The planned runs must come back from this faster code.
    old = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    for new, plan in (
        (out["all"], {"plain": old["primary"], "year_first": old["controls"]["year_matched"]}),
        (out["without_GAL"], {"plain": old["controls"]["gal_excluded"]}),
    ):
        for s, o in plan.items():
            for m in METRICS:
                a, b = new["shuffle_repertoires"][s][m], o["permutation"][m]
                assert abs(new["observed"][s][m] - o["delta_" + m]) < 1e-12, (s, m)
                assert a["p_from_zero"] == b["p_two_sided"] and abs(a["null_mean"] - b["null_mean"]) < 1e-12, (s, m)
    print("The planned scores, p values and null means of results.json come back.")
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("Coarse timing:", {k: v for k, v in out["coarse_timing"].items() if k != "rule"})
    for name, _ in data:
        for sh in ("shuffle_repertoires", "shuffle_groups"):
            for s, ms in out[name][sh].items():
                for m, v in ms.items():
                    print(f"{name:27} {sh:20} {s:10} {m:6} {out[name]['observed'][s][m]:+.4f} "
                          f"null {v['null_mean']:+.4f} z {v['z']:+.2f} p {v['p_from_zero']:.3f} "
                          f"from centre {v['p_from_centre']:.3f}")


if __name__ == "__main__":
    main()
