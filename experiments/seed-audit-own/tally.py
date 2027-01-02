"""Read the runs of run.py and the deciding numbers of numbers.csv.

  python3 tally.py WORK            writes values.csv (every number of every run) and studies.csv (one line per study)
  python3 tally.py WORK --stage2   prints the entries that the plan sends to 24 more sets of seeds
"""
import csv
import json
import math
import operator
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
NOT_RUN = {  # study without a run at the published seeds: why
    "marking-error-4click": "over 600 s", "t2018-circularity": "over 600 s",
}
LEFT_OUT = {  # left out before any run: the step of the plan
    "coda-copies-recount": "3: no random call of its own", "test_manifest_rows.py": "3: no random call",
    "final-gap-latency": "4: compared by T-2702", "mediterranean-repeats-pooled": "5: rerun of other studies",
    "pacific-steps-later": "5: rerun of other studies", "s19a-faults-own-studies": "5: rerun of other studies", "null-bench": "5: measuring tool",
}


def window(row):
    limit, draws = float(row["limit"]), float(row["draws"])
    if row["type"] == "p":
        return 3 * math.sqrt(limit * (1 - limit) / draws)
    if row["type"] == "ci":
        return 2 * float(row["width"]) / math.sqrt(draws)
    if row["type"] == "count":  # draws is n, the number of groups or cells
        return 3 * math.sqrt(draws * (limit / draws) * (1 - limit / draws))
    return 3 * abs(limit) / math.sqrt(2 * draws)


def read(folder, k, where):
    if where.startswith("re:"):
        found = re.search(where[3:], (folder / f"{k}.txt").read_text())
        return found[1] if found else None
    value = json.loads((folder / f"{k}.json").read_text())
    for key in where.split("."):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def entries(work):
    """entry: (rows of numbers.csv, {K: (word, [values], [sides])}, {K: state of a run that gave nothing})."""
    rows = {}
    for row in csv.DictReader((HERE / "numbers.csv").open()):
        rows.setdefault(row["study"], []).append(row)
    out = {}
    for entry, mine in rows.items():
        folder = work / entry.replace(":", "-")
        runs, lost = {}, {}
        for meta in sorted(folder.glob("*.meta")):
            k, state = meta.stem, json.loads(meta.read_text())["state"]
            if state != "ok":
                lost[k] = state
                continue
            word = tuple(str(read(folder, k, r["where"])) for r in mine if r["kind"] == "word")
            values = [float(read(folder, k, r["where"])) for r in mine if r["kind"] == "number"]
            sides = [OPS[r["op"]](v, float(r["limit"])) for v, r in zip(values, [r for r in mine if r["kind"] == "number"])]
            runs[k] = (word, values, sides)
        out[entry] = (mine, runs, lost)
    return out


def seeds(runs):
    return sorted((k for k in runs if k.isdigit()), key=int)


def triggers(mine, runs):
    """Why the plan sends an entry to stage 2, or an empty list."""
    base, why = runs["0"], []
    stage1 = [runs[k] for k in ("1", "2") if k in runs]
    if any(r[0] != base[0] for r in stage1):
        why.append("word differs")
    if any(r[2] != base[2] for r in stage1):
        why.append("a number changes sides")
    for value, row in zip(base[1], [r for r in mine if r["kind"] == "number"]):
        if row["turns"] == "yes" and abs(value - float(row["limit"])) <= window(row):
            why.append(f"within the window: {row['name']}")
    return why


def judge(runs):
    """Class of one entry over the seed sets, and how many other sets give another word or another side."""
    base = runs["0"]
    others = [runs[k] for k in seeds(runs) if k != "0"]
    words = sum(r[0] != base[0] for r in others)
    sides = sum(r[2] != base[2] for r in others)
    if words:
        name = "word on the wrong side" if 2 * words > len(others) else "word hangs on the draw"
    else:
        name = "number on its limit" if sides else "holds"
    return name, len(others), words, sides


def table(work):
    values, studies = [], {}
    order = ["holds", "number on its limit", "word hangs on the draw", "word on the wrong side"]
    for entry, (mine, runs, lost) in entries(work).items():
        study = entry.split(":")[0]
        if "0" not in runs or study in NOT_RUN:
            continue
        numbers = [r for r in mine if r["kind"] == "number"]
        for k in seeds(runs) + (["more"] if "more" in runs else []):
            word, vals, sides = runs[k]
            values.append([entry, k, "word", " | ".join(word), "", "", "", ""])
            for row, v, side in zip(numbers, vals, sides):
                values.append([entry, k, row["name"], f"{v:.10g}", row["op"], row["limit"], "met" if side else "not met", row["turns"]])
        if not numbers:
            got = dict(study=study, status="no draw in the rule", result="", sets=0, words=0, sides=0, more="")
        else:
            name, n, words, sides = judge(runs)
            more = ""
            if "more" in runs:
                more = "same word and sides" if runs["more"][::2] == runs["0"][::2] else \
                    "another word" if runs["more"][0] != runs["0"][0] else "same word, a number on the other side"
            elif "more" in lost:
                more = "not run"
            got = dict(study=study, status="run", result=name, sets=n + 1, words=words, sides=sides, more=more)
        old = studies.get(study)
        if old and old["status"] == "run" and order.index(old["result"]) >= order.index(got["result"]):
            got = old | {"more": "; ".join(x for x in (old["more"], got["more"]) if x)}
        studies[study] = got
    empty = dict(result="", sets=0, words=0, sides=0, more="")
    for study, why in NOT_RUN.items():
        studies[study] = dict(study=study, status=f"not run: {why}", **empty)
    for study, why in LEFT_OUT.items():
        studies[study] = dict(study=study, status=f"left out, step {why}", **empty)
    return values, [studies[s] for s in sorted(studies)]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    work = Path(sys.argv[1]).resolve()
    if sys.argv[2:] == ["--stage2"]:
        for entry, (mine, runs, lost) in entries(work).items():
            if "0" in runs and any(r["kind"] == "number" for r in mine) and entry not in NOT_RUN and (why := triggers(mine, runs)):
                print(entry, "|", "; ".join(why), "|", "lost:" + str(lost) if lost else "")
        return
    values, studies = table(work)
    for name, head, rows in (("values.csv", "study seeds name value op limit rule turns".split(), values),
                             ("studies.csv", list(studies[0]), [list(s.values()) for s in studies])):
        with (HERE / name).open("w", newline="") as f:
            out = csv.writer(f, lineterminator="\n")
            out.writerow(head)
            out.writerows(rows)
    count = {}
    for s in studies:
        key = s["result"] or s["status"]
        count[key] = count.get(key, 0) + 1
    print(len(studies), "studies:", ", ".join(f"{n} {k}" for k, n in sorted(count.items())))


if __name__ == "__main__":
    main()
