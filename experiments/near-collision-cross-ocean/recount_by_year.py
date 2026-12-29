"""Added after scoring: the Dominica numbers of T-3183 by year, one row per coda. Rules: recount-by-year.md.
Added after the recount, after a review: PLUS_UNIT_IDN split into named whales and rows without a name (IDN 0).
Added after a review by crimeacs in #3843: the named whales without one whale or one date, 9,999 shuffles.

  python3 -I recount_by_year.py DominicaCodas.csv > recount-by-year.json"""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools")]
import coda_pairs
import score

LIST_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
PUBLISHED = ROOT / "experiments" / "id-bandnull-coincide-summary.csv"  # T-3187
SPECS = (  # name, columns added to the panel, which rows
    ("BASE", (), lambda r: True),
    ("PLUS_UNIT", ("unit",), lambda r: True),
    ("PLUS_UNIT_IDN", ("unit", "idn"), lambda r: r["idn"]),
    ("PLUS_UNIT_IDN_NAMED", ("unit", "idn"), lambda r: r["idn"] not in ("", "0")),
    ("PLUS_UNIT_IDN_UNNAMED", ("unit", "idn"), lambda r: r["idn"] == "0"),
)
KEEP = ("admitted_rows", "retained_rows", "qualifying_dates", "near_pairs", "eligible_pairs", "exact_null_mean",
        "excess_pp", "p_one_sided", "min_lodo_excess_pp", "max_lodo_excess_pp", "min_lodo_date")

assert hashlib.sha256(coda_pairs.LIST.read_bytes()).hexdigest() == LIST_SHA
slash = score.load_s01(Path(sys.argv[1]))[0]
every = score.load_s01(Path(sys.argv[1]), allow_hyphen=True)[0]
with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
    slash_lines = {n for n, r in enumerate(csv.DictReader(f), 2) if "/" in r["Date"]}
second = coda_pairs.second("DominicaCodas")
inside = {coda_pairs.behind(r) for r in coda_pairs.listed("DominicaCodas") if {r["line"], r["other_line"]} <= slash_lines}


def without(rows, lines):
    return [r for r in rows if r["idx"] + 2 not in lines]  # the header is line 1


early = [r for r in every if r["date"] < "2013"]
assert len(without(early, second)) == len(early)
samples = {
    "slash_one_row": without(slash, second),
    "slash_one_row_inside": without(slash, inside),
    "years_2005_2012": early,
    "years_2014_2016_one_row": without([r for r in every if r["date"] > "2013"], second),
    "all_one_row": without(every, second),
}
out = {}
for name, rows in samples.items():
    out[name] = {}
    for spec, extra, take in SPECS:
        some = [r for r in rows if take(r) and ("unit" not in extra or r["unit"].lower() not in score.BAD_LABELS)]
        key = lambda r: tuple(r[k] for k in ("clan", "codatype", "nclicks", "dur_bin", *extra))
        got = score.evaluate_spec(spec, some, key, score.DEFAULT_REPS, score.DEFAULT_SEED)[0]
        out[name][spec] = {k: got[k] for k in KEEP}
    whole, *parts = (out[name][s] for s in ("PLUS_UNIT_IDN", "PLUS_UNIT_IDN_NAMED", "PLUS_UNIT_IDN_UNNAMED"))
    assert all(whole[k] == sum(p[k] for p in parts) for k in ("near_pairs", "eligible_pairs")), name

one_less = {}
for name in ("all_one_row", "years_2005_2012"):
    named = [r for r in samples[name] if r["idn"] not in ("", "0") and r["unit"].lower() not in score.BAD_LABELS]
    key = lambda r: tuple(r[k] for k in ("clan", "codatype", "nclicks", "dur_bin", "unit", "idn"))

    def cell(rows):
        got = score.evaluate_spec("NAMED", rows, key, 9999, score.DEFAULT_SEED, False)[0]
        return {k: got[k] for k in ("near_pairs", "eligible_pairs", "exact_null_mean", "p_one_sided")}

    whales = sorted({k[-1] for k, *_ in score.build_panels(named, key)} - {"5562"})  # the others have no pair to compare
    others = {w: cell([r for r in named if r["idn"] != w])["p_one_sided"] for w in whales}
    one_less[name] = {"nothing": cell(named), "whale 5562": cell([r for r in named if r["idn"] != "5562"])}
    one_less[name] |= {d: cell([r for r in named if r["date"] != d]) for d in ("2010-02-11", "2010-03-04")}
    one_less[name]["any other whale"] = {"whales": len(others), "min_p": min(others.values()), "max_p": max(others.values())}

with PUBLISHED.open(encoding="utf-8") as f:
    theirs = {(r["scope"], r["panel"]): r for r in csv.DictReader(f) if r["stage"] == "one_row"}
for name, spec, key in (("slash_one_row", "BASE", ("slash", "base")), ("all_one_row", "BASE", ("all", "base")),
                        ("all_one_row", "PLUS_UNIT", ("all", "unit")), ("all_one_row", "PLUS_UNIT_IDN", ("all", "unit_idn"))):
    ours, pub = out[name][spec], theirs[key]
    assert (ours["near_pairs"], ours["eligible_pairs"]) == (int(pub["hits"]), int(pub["pairs"])), (name, spec)
    assert abs(ours["exact_null_mean"] * ours["eligible_pairs"] - float(pub["expected"])) < 1e-4, (name, spec)
print(json.dumps(out | {"named_without": one_less}, indent=1))
print("equal to T-3187 in four of four cells", file=sys.stderr)
