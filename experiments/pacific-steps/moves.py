"""Which numbers on our pages change without the coarse rows, and which once their gaps are no longer on steps? Run it in the root of a checkout, after again.py.

  python3 -I experiments/pacific-steps/moves.py MOVES.csv STUDIES.csv WORK [WORK ...]

For every command it pairs the numbers of two outputs, line by line. A number on a page that names the program moves if
it equals an output in the digits given there (also times 100 or 1000, or with the other sign), and no equal output keeps those digits.
A count, a number without a point, has to equal a count.
MOVES.csv has one row for each such number, with its value on `without` and on `loose`, empty where it stays. "several" means that outputs
with different new values fit it. Then the output closest to the number is given, and of equally close ones the lowest new value.
STUDIES.csv has one row for each study. "Only counts move" also stands for digits that no page gives. Read a row before you trust it:
a short number can fit an output by chance. Made from moves.py of T-3340 (#3340), which has one changed table.
"""
import bisect
import csv
import difflib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "tools")]
import rerun  # noqa: E402

NUMBER = re.compile(r"(?<![\w.])[-+−]?\d*\.?\d+(?:[eE][-+]?\d+)?")
LINKED = {"typeexpiry_med": "typeexpiry", "w04_transfer": "fourth-click-new-encounters", "hidden_time_transfer": "hidden-time", "order_arrow_transfer": "order-arrow",
          "w01_count_hazard_coverage": "w01-count-clock"}                                               # programs whose page has another name


def value(t):
    return float(t.replace("−", "-"))


def homes(program, pages):
    """The pages of a program: those that link its folder or lie in it. If there is none, the one of its name, else those that name it. No plans."""
    p = program.removeprefix("experiments/")
    folder, stem = p.split("/")[0] if "/" in p else None, re.sub(r"[-_](check|stress|diagnostics|replay)$", "", p.split("/")[-1][:-3])
    name, kept = LINKED.get(stem, folder or stem.replace("_", "-")), {k: t for k, t in pages.items() if "plan" not in Path(k).name.lower()}
    own = [k for k, t in kept.items() if folder and (f"experiments/{folder}/" in t or k.startswith(f"experiments/{folder}/"))]
    return sorted(own or [k for k in kept if Path(k).stem == name] or [k for k, t in kept.items() if p in t])


def couples(a, b):
    """(old, new) for the numbers that stand in the same place of two outputs"""
    a, b, out = rerun.texts(a), rerun.texts(b), []
    for name in sorted(set(a) & set(b)):
        x, y = rerun.lines(a[name]), rerun.lines(b[name])
        if len(x) != len(y) and max(len(x), len(y)) > 4000:
            continue
        same = [("replace", 0, len(x), 0, len(y))] if len(x) == len(y) else difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes()
        for tag, i, j, k, m in same:
            if tag in ("replace", "equal") and j - i == m - k:
                for p, q in zip(x[i:j], y[k:m]):
                    u, v = NUMBER.findall(p), NUMBER.findall(q)
                    if len(u) == len(v):
                        out += [(value(s), value(t)) for s, t in zip(u, v)]
    return sorted(out)


def moved(token, pairs, old):
    """None: no output fits. (): it stays. Else the new values that fit: the closest output first, of equals the lowest."""
    digits = len(token.partition(".")[2])
    x, half, new = value(token), .5000001 * 10 ** -digits, []
    whole = "." not in token                                         # a count: it fits only the same count
    for scale in (1,) if whole else (1, 100, 1000):
        for sign in (1,) if whole else (1, -1):
            low, high = sorted(((sign * x - half) / scale, (sign * x + half) / scale))
            for k in range(bisect.bisect_left(old, low), bisect.bisect_right(old, high)):
                n = sign * pairs[k][1] * scale
                if whole and (pairs[k][0] % 1 or n % 1):
                    continue
                if abs(n - x) <= half:
                    return ()
                new.append((abs(sign * pairs[k][0] * scale - x), round(n, digits + 1)))
    return [n for _, n in sorted(new)] or None


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(sys.argv[1:] != ["--help"])
    pages = {str(p): p.read_text(errors="replace") for d in ("theories", "discoveries", "experiments", "tools") for p in Path(d).rglob("*.md")
             if str(p) != "experiments/README.md" and "pacific-steps" not in str(p)}
    copies = ("without", "loose")
    pairs, commands, notes, changed = {c: defaultdict(list) for c in copies}, defaultdict(set), {c: defaultdict(set) for c in copies}, {c: defaultdict(bool) for c in copies}
    for work in map(Path, sys.argv[3:]):
        for copy in copies:
            for r in rerun.results(work, copy):
                if r["result"] in ("same", "differs", "not read"):
                    p = r["program"].removeprefix("experiments/")
                    study = p.split("/")[0] if "/" in p else re.sub(r"_(check|stress|diagnostics)$", "", p[:-3])
                    b = json.loads((work / "runs" / r["file"]).read_text())["passes"]
                    a, b = b["plain"][r["step"]], b.get(copy, b["plain"])[r["step"]]
                    if r["result"] == "differs" and a["code"] == 0 != b["code"]:                       # stopped by its own check, no result
                        continue
                    pairs[copy][study] += couples(a, b)
                    if r["result"] == "not read":                      # its numbers cannot move
                        continue
                    commands[study].add((r["program"], r["arguments"]))
                    changed[copy][study] |= r["result"] == "differs"
                    notes[copy][study] |= set(re.sub(".*; ", "", r["note"]).split()) & {"word", "p", "sign"}
    rows, studies = [], []
    for study in sorted(commands):
        own = sorted({h for program, _ in commands[study] for h in homes(program, pages)})
        found, stay = {}, 0
        two = {c: sorted(pairs[c][study]) for c in copies}
        old = {c: [a for a, _ in two[c]] for c in copies}
        for page in own if any(changed[c][study] for c in copies) else []:
            for n, line in enumerate(pages[page].splitlines(), 1):
                for m in NUMBER.finditer(re.sub(r"\]\([^)]*\)|#\d+|T-\d+|\d{4}-\d\d-\d\d", lambda k: " " * len(k[0]), line)):
                    t = m[0]
                    if "e" in t.lower() or len(re.sub(r"^0+", "", re.sub(r"\D", "", t))) < 2 or "." not in t and len(re.sub(r"\D", "", t)) < 3:
                        continue
                    new = {c: moved(t, two[c], old[c]) for c in copies}
                    if any(new.values()):
                        digits = len(t.partition(".")[2])
                        found[page, n, m.start()] = dict(study=study, page=page, line=n, number=t, **{c: new[c][0] if new[c] else "" for c in copies},
                                                         several="yes" if any(len({round(x, digits) for x in new[c] or ()}) > 1 for c in copies) else "")
                    stay += () in new.values() and not any(new.values())
        decimals = [f for f in found.values() if "." in f["number"]]
        rows += found.values()
        kind = "a number moves" if decimals else "only counts move" if any(changed[c][study] for c in copies) else "nothing changes"
        studies.append(dict(study=study, pages=" ".join(own), commands=len(commands[study]), outcome=kind, **{c: " ".join(sorted(notes[c][study])) for c in copies},
                            numbers_move=len(decimals), counts_move=len(found) - len(decimals), stay=stay))
    for name, table in ((sys.argv[1], rows), (sys.argv[2], studies)):
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, table[0], lineterminator="\n")
            w.writeheader()
            w.writerows(table)
    kinds = [s["outcome"] for s in studies]
    print(len(studies), "studies:", ", ".join(f"{kinds.count(k)} {k}" for k in ("a number moves", "only counts move", "nothing changes")))
    for c in copies:
        size = [abs(r[c] - x) / abs(x) if (x := value(r["number"])) else 1 for r in rows if "." in r["number"] and r[c] != ""]
        print(f"{c}: {len(size)} numbers with a point move, {sum(x <= .05 for x in size)} of them by a twentieth or less, {sum(x > .1 for x in size)} by more than a tenth")
    print(sum(s["stay"] for s in studies), "stay")


if __name__ == "__main__":
    main()
