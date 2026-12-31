#!/usr/bin/env python3
"""Was this pair of coda measures compared, and what is there?

  python3 tools/coda-shape/lookup.py S02 "gap 2" duration              every number of clicks
  python3 tools/coda-shape/lookup.py S02 "gap 3 / gap 2" duration 5    codas of 5 clicks
  python3 tools/coda-shape/lookup.py S01 "last gap / first gap"        one measure: is it off 0?
  python3 tools/coda-shape/lookup.py 4844                              the cell of a pull request
  python3 tools/coda-shape/lookup.py measures                          the names

Names of the pull requests work too: ICI2, ICI_last, "ICI3/ICI2", "ln(ICI6/ICI1)", CV, nclicks. Tables: S01 S02 S03 S19A S782M. Reads cells.csv and census.csv of
experiments/coda-shape-table, whose README.md says what the words mean. Standard library only."""
import csv, pathlib, re, sys

HOME = pathlib.Path(__file__).resolve().parents[2] / "experiments/coda-shape-table"
ALIAS = {"cv": "unevenness", "interval cv": "unevenness", "interior cv": "unevenness of inner gaps", "nclicks": "clicks", "click count": "clicks", "number of clicks": "clicks", "dur": "duration", "total duration": "duration", "mean ici": "mean gap", "opening interval": "first gap",
         "closing interval": "last gap", "edge/interior": "edge gaps / inner gaps", "edges/inside": "edge gaps / inner gaps", "last/first": "last gap / first gap", "max/min": "longest gap / shortest gap", "ici1": "gap 1", "mean_pk1": "first peak", "mean_pk2": "second peak", "ipi": "mean ipi", "ici_last": "last gap", "ici_first": "first gap", "ici last": "last gap", "ici_last / ici1": "last gap / first gap", "gap 1 / sum": "part of first gap", "ici1 / sum(icis)": "part of first gap", "ici_last / sum(icis)": "part of last gap"}
TABLES = ("S01", "S02", "S03", "S19A", "S782M")


def rows(name):
    with open(HOME / name, encoding="utf-8", newline="") as f: return list(csv.DictReader(f))


def name(text):
    """One spelling: ln(ICI3/ICI2) -> gap 3 / gap 2"""
    t = re.sub(r"\s+", " ", text.strip().lower()); t = re.sub(r"^ln ?\((.*)\)$", r"\1", t); t = ALIAS.get(t, t); t = re.sub(r"\bici_?(\d+)", r"gap \1", t); t = re.sub(r"\bgap(\d)", r"gap \1", t); return ALIAS.get(re.sub(r" ?/ ?", " / ", t), re.sub(r" ?/ ?", " / ", t))


def same(want, cell, clicks):
    """0 not the same, 1 the same, -1 the ratio the other way round. clicks: '7 clicks', '1+1+3', ..."""
    a, b = name(want), cell.lower()
    if a == b: return 1
    n = int(clicks[:-7]) if clicks.endswith(" clicks") and clicks[0].isdigit() and "+" not in clicks else 5 if clicks in ("1+1+3", "5R1") else 0
    full = lambda t: re.sub(r"last gap", f"gap {n - 1}", re.sub(r"first gap", "gap 1", t)) if n and not t.startswith("share") else {"gap 1": "first gap", "gap 2": "second gap"}.get(t, t)
    a, b = full(a), full(b)
    if a == b: return 1
    return -1 if " / " in a and " / ".join(reversed(a.split(" / "))) == b else 0


def find(cells, table, one, two="", clicks=""):
    """[(cell, sign)]"""
    out = []
    for c in cells:
        if c["table"] != table or (clicks and c["codas"] not in (clicks, clicks + " clicks")): continue
        if bool(two) != bool(c["measure_b"]): continue
        for x, y in ((one, two), (two, one)) if two else ((one, ""),):
            s, t = same(x, c["measure_a"], c["codas"]), same(y, c["measure_b"], c["codas"]) if two else 1
            if s and t: out.append((c, s * t)); break
    return out


def show(c, sign, pulls):
    level = c["kind"] == "level"; unit = "mean of ln" if level and c["measure_a"] != "longest gap" else "rank correlation"
    print(f"\n{c['table']}, {c['codas']}: {c['measure_a']}" + (f" with {c['measure_b']}" if c["measure_b"] else "") + f". {c['dates']} dates, {unit}" + (". You asked for the ratio the other way round: change the sign" if sign < 0 else ""))
    beyond = f"beyond {'a ' if c['first_model'] == 'common pace' else ''}{c['first_model']}"; none = "this is one type" if c["codas"] in ("1+1+3", "5R1") else "no types in this table" if c["table"] == "S03" else "not scored, fewer than 8 dates"
    few = c["cannot"].split(); late = lambda k: ", too few dates to pass" if k in few else ""
    line = lambda title, k, more="": print(f"  {title:27s} " + (f"{float(c[k]):+.2f}  ({float(c[k + '_low']):+.2f} to {float(c[k + '_high']):+.2f})  {c[k + '_word']}{late(k)}" if c[k] else none) + more)
    line("as it is", "as_it_is")
    if c["made_up"] != "0": line(beyond, "beyond", f". Made-up codas {float(c['made_up']):+.2f}, the same real ones {float(c['same_codas']):+.2f}" if c["beyond"] else "")
    line("the same inside one type", "in_type", f", {c['in_type_dates']} dates" if c["in_type"] else "")
    if c["beyond_tied"]: line("beyond pace and neighbours", "beyond_tied", f". Made-up codas {float(c['made_up_tied']):+.2f}")
    if c["in_type_tied"]: line("the same inside one type", "in_type_tied")
    if c["passes"] in ("yes", "no"): print("  passes both readings:", c["passes"] + (f" with a common pace, {c['passes_with_ties']} with neighbours tied as well" if c["passes_with_ties"] else ""))
    g = c["groups_beyond"] or c["groups_as_it_is"]; d = c["groups_differ_beyond"] or c["groups_differ"]
    if ";" in g: print(f"  clans, units or basins (dates): {g}. Difference: {'there' if d == 'yes' else d}")
    if few: print("  too few dates to pass: it could not be \"there\" even if all dates pointed the same way, with all other tests as they came out")
    if c["family"] == "no": print("  the same calls as S01, no second confirmation")
    for p in pulls: print(f"  #{p['pr']} ({p['state']} at {p['read_at'][11:]}): {float(p['published']):+.2f}, \"{p['verdict']}\"" + (f". {p['why']}" if p["why"] else ""))
    if not pulls: print("  no pull request asked this")


def main(args):
    if not args or args[0] in ("-h", "--help"): print(__doc__); return 0
    cells, census = rows("cells.csv"), rows("census.csv"); key = lambda c: " | ".join(x for x in (c["table"], c["codas"], c["measure_a"], c["measure_b"]) if x)
    if args[0] == "measures":
        for t in TABLES: print(t + ":", "; ".join(dict.fromkeys(m for c in cells if c["table"] == t for m in (c["measure_a"], c["measure_b"]) if m)))
        return 0
    if re.fullmatch(r"#?\d{4,5}", args[0]):
        mine = [p for p in census if p["pr"] == args[0].lstrip("#")]; by = {key(c): c for c in cells}
        if not mine: print("Not a coda study of this census."); return 1
        print(f"#{mine[0]['pr']} {mine[0]['title']}")
        for p in mine:
            if p["cell"] in by: show(by[p["cell"]], 1, [q for q in census if q["cell"] == p["cell"]])
        for t in dict.fromkeys(p["why"] if p["why"].startswith("not in") else p["cell"] + " has fewer than 8 dates with 6 codas" if p["cell"] else f"it scores inside date and type ({p['measure_a']}{' with ' + p['measure_b'] if p['measure_b'] else ''})" for p in mine if p["cell"] not in by): print("  no cell:", t)
        return 0
    if len(args) < 2 or args[0].upper() not in TABLES: print("Table S01, S02, S03, S19A or S782M, then one or two measures. See --help"); return 2
    clicks = args[3] if len(args) > 3 else ""; hit = find(cells, args[0].upper(), args[1], args[2] if len(args) > 2 else "", clicks)
    if not hit: print("No such cell. Either the pair was not planned, or fewer than 8 dates have 6 codas. Names: lookup.py measures"); return 1
    for c, s in hit: show(c, s, [p for p in census if p["cell"] == key(c)])
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
