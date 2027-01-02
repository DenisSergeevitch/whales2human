"""Exploratory sensitivity of two published scores to the matched post-buzz subset."""
import runpy
import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import overlap
import copies


def selected(source):
    """Elapsed gap in the extract, keyed by the matching S299R start."""
    left, right = overlap.inputs(source)
    overlap.match(left, right, 0)
    gaps = {}
    for prev, a in zip(left, left[1:]):
        if not (a["kind"] == "fragment" and a["after"] and a["match"] and prev["match"]):
            continue
        j = a["hits"][0]
        if right[j]["after"] and prev["hits"] == [j - 1]:
            gaps[a["tag"], a["start"]] = right[j]["start"] - right[j - 1]["end"]
    return gaps


def variants(source):
    gaps = selected(source)
    head, rows, at = copies.table(source)
    all_fragments = copies.chosen(rows, at)["gone"]
    chosen = {}
    for i, row in enumerate(rows):
        if row[at["label"]].strip('"') != "RC":
            continue
        key = row[at["ind"]].strip('"'), Decimal(row[at["sfromtot"]].strip('"'))
        if key in gaps:
            chosen[i] = gaps[key]
    assert chosen.keys() <= all_fragments
    close = {i for i, gap in chosen.items() if abs(gap) <= overlap.EDGE}
    print("intervals, within 5 ms, over 1 s, max gap (s), source rows:",
          len(gaps), sum(abs(g) <= overlap.EDGE for g in gaps.values()),
          sum(g > 1 for g in gaps.values()), round(max(gaps.values()), 3), len(chosen))
    group = set(chosen)
    five = {i for i in group if Decimal(rows[i][at["ClickN"]].strip('"')) == 5}
    for name, ids in [("original", set()), ("mark", group), ("skip", group),
                      ("skip-close", close), ("skip-rest", group - close),
                      ("skip-five", five), ("skip-others", all_fragments - group), ("skip-all", all_fragments)]:
        kind = "trains" if name == "mark" else "gone"
        yield name, len(ids), copies.copy(head, rows, at, {kind: ids}, kind)


def replay(source):
    studies = {4062: "s299r-buzz-fluke-rate-vs-rc-fluke-rate",
               4069: "s299r-post-buzz-rc-duration-vs-pre-buzz"}
    models = {n: runpy.run_path(str(HERE.parent / folder / "score.py")) for n, folder in studies.items()}
    with TemporaryDirectory() as work:
        path = Path(work) / "copy.csv"
        for name, nrows, data in variants(source):
            if name == "original":
                print("study variant rows-changed P1-days tags items mean p_day G1-p G2-p G3-p G4-p same-sign")
            path.write_bytes(data)
            for n, model in models.items():
                rows = model["load_s299r"](path)
                results = [model["evaluate_spec"](rows, spec, model["SEED"] + 100*i)
                           for i, spec in enumerate(("P1", "G1", "G2", "G3", "G4"))]
                p = results[0]
                print(n, name, nrows, p["days"], p["whales"], p["items"], round(p["mean_stat"], 8),
                      *(r["p_day"] for r in results),
                      all(r["mean_stat"] * p["mean_stat"] > 0 for r in results))


if __name__ == "__main__":
    replay(Path(sys.argv[1]))
