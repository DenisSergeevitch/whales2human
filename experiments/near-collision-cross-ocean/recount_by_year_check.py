"""Recounts every cell of recount-by-year.json with the reader and the counting of check.py. Imports neither score.py nor tools/coda_pairs.py.

  python3 -I recount_by_year_check.py DominicaCodas.csv"""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check

raw = (HERE.parents[1] / "tools" / "coda-pairs.csv").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
rows = check.read_s01(Path(sys.argv[1]), allow_hyphen=True)[0]
with open(sys.argv[1], encoding="utf-8-sig", newline="") as f:
    form = {i: "/" in r["Date"] for i, r in enumerate(csv.DictReader(f), 2)}
drop, inside = set(), set()
for r in csv.DictReader(raw.decode().splitlines()):
    if r["table"] == "DominicaCodas":
        a, b = int(r["line"]), int(r["other_line"])
        out = int(r["click_twice"] or max(a, b))
        drop.add(out)
        if form[a] and form[b]:
            inside.add(out)
print("rows left out", len(drop), "with a / date", sum(form[i] for i in drop), "inside the / dates", len(inside))
want = json.loads((HERE / "recount-by-year.json").read_text())
one_less = want.pop("named_without")
takes = {
    "slash_one_row": lambda n, y: form[n] and n not in drop,
    "slash_one_row_inside": lambda n, y: form[n] and n not in inside,
    "years_2005_2012": lambda n, y: 2005 <= y <= 2012,
    "years_2014_2016_one_row": lambda n, y: 2014 <= y <= 2016 and n not in drop,
    "all_one_row": lambda n, y: n not in drop,
}
parts = {"BASE": 4, "PLUS_UNIT": 5, "PLUS_UNIT_IDN": 6, "PLUS_UNIT_IDN_NAMED": 6, "PLUS_UNIT_IDN_UNNAMED": 6}  # length of the panel key
assert takes.keys() == want.keys() and all(w.keys() == parts.keys() for w in want.values())
for name, take in takes.items():
    some = [r for r in rows if take(r["row_i"] + 2, int(r["date"][:4]))]
    for spec, width in parts.items():
        fit = [r for r in some if (width < 5 or r["unit"].lower() not in check.DISALLOWED) and (width < 6 or r["idn"])
               and not (spec.endswith("_NAMED") and r["idn"] == "0") and not (spec.endswith("_UNNAMED") and r["idn"] != "0")]
        got = check.indep_score(fit, lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"], r["idn"])[:width], 999, 20261225, True)[0]
        for k, v in want[name][spec].items():
            assert got[k] == v if isinstance(v, (str, int)) else abs(got[k] - v) < 1e-5, (name, spec, k)
        print(f"{name:24} {spec:21} {got['near_pairs']:4} / {got['eligible_pairs']:6}  expected {got['exact_null_mean'] * got['eligible_pairs']:6.2f}"
              f"  excess {got['excess_pp']:+.3f}  p {got['p_one_sided']:.3f}  without one date {got['min_lodo_excess_pp']:+.3f} to {got['max_lodo_excess_pp']:+.3f}")
for name, cells in one_less.items():
    named = [r for r in rows if takes[name](r["row_i"] + 2, int(r["date"][:4])) and r["idn"] not in ("", "0") and r["unit"].lower() not in check.DISALLOWED]
    key = lambda r: (r["clan"], r["codatype"], r["nclicks"], r["dur_bin"], r["unit"], r["idn"])
    others = sorted({r["idn"] for r in check.indep_score(named, key, 1, 0, False)[1]} - {"5562"})
    ps = []
    for leave in ["", "5562", "2010-02-11", "2010-03-04", *others]:
        got = check.indep_score([r for r in named if leave not in (r["idn"], r["date"])], key, 9999, 20261225, False)[0]
        if leave in others:
            ps.append(got["p_one_sided"])
            continue
        for k, v in cells[{"": "nothing", "5562": "whale 5562"}.get(leave, leave)].items():
            assert abs(got[k] - v) < 1e-5, (name, leave, k)
        print(f"{name:24} named, without {leave or 'nothing':10} {got['near_pairs']:3} / {got['eligible_pairs']:5}"
              f"  expected {got['exact_null_mean'] * got['eligible_pairs']:5.2f}  p {got['p_one_sided']:.4f}")
    w = cells["any other whale"]
    assert len(ps) == w["whales"] and abs(min(ps) - w["min_p"]) < 1e-6 and abs(max(ps) - w["max_p"]) < 1e-6, name
    print(f"{name:24} named, without any one of the {len(ps)} other whales  p {min(ps):.4f} to {max(ps):.4f}")
print("CHECK PASS")
