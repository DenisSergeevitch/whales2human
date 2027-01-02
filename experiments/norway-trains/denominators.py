"""Counts the days, whales and trains behind every changed word: on the published table, on the copies of copies.py and on their controls.

  python3 experiments/norway-trains/denominators.py Supplement_data.csv [T-2980 ...] [--controls 20] [--apart] [--write OUT.csv]

It runs the scoring program of each study on every table and looks at each check when it ends. Three of the programs report days, whales and
trains themselves. In T-2980, T-2981, T-2982 and T-4786 the whales are counted from the rows that the check used, and in T-3121 from its matched
pairs. T-360 has two days with the two whales of a pair each, so there the number is that of the switches that found a match.
The effect is the average over days that the study tests, and p the one of the days. For T-3121 the effect is the gain of its forecast, and for
T-360 the lead in percentage points. Both are judged without a p.
A copy passes the programs' test of the published file's SHA-256. Nothing else in them changes. The programs run in this process, without a fence.
With --apart it counts only the controls of trains, gone and all in which no train of the copy is drawn (copies.py --apart).
All studies with 20 controls of each copy take about 18 minutes. Needs numpy."""
import argparse, collections, contextlib, csv, hashlib, importlib.util, io, re, runpy, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
SPEC = importlib.util.spec_from_file_location("copies", HERE.with_name("copies.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)
STUDIES = {  # the folder or file of the program, the copies with another word, the checks that decide it, what it counts
    "T-2963": ("s299r-rc-source-level-vs-pace", "trains gone all", "P1 G1", "trains"),
    "T-2980": ("s299r-rc-odba-vs-click-level", "whales trains gone all", "P1 G1", "trains"),
    "T-2982": ("s299r-rc-dur-vs-nonbuzz-pause", "whales", "P1 G1", "trains"),
    "T-2981": ("s299r-post-buzz-pause-vs-buzz-dur", "whales all", "P1 G1", "buzzes"),
    "T-4786": ("s299r-focal-rc-pitch-first-vs-depth-first", "whales trains gone all", "P1 G3", "trains"),
    "T-4069": ("s299r-post-buzz-rc-duration-vs-pre-buzz", "gone", "P1", "buzzes"),
    "T-4076": ("s299r-rc-click-count-vs-depth", "trains gone all", "P1 G1", "trains"),
    "T-3121": ("recheck-s299r-flanking-effort", "gone", "primary", "pairs"),
    "T-360": ("joint_search.py", "gone", "1 July,5 July", "switches")}
SHA256 = hashlib.sha256


class Digest:
    """hashlib.sha256, in which every copy has the digest of the published table."""
    copies = set()

    def __init__(self, data=b""):
        self.real = SHA256(data)

    def update(self, data):
        self.real.update(data)

    def hexdigest(self):
        return C.SHA if self.real.hexdigest() in self.copies else self.real.hexdigest()


def count(program, table):
    """{check: (days, whales, cases, effect, p)} of one run."""
    found, used, plain = {}, [], lambda x, *names: next((x[n] for n in names if n in x), None)

    def watch(frame, event, result):
        name, here = frame.f_code.co_name, frame.f_locals
        if event != "return" or result is None or frame.f_code.co_filename != str(program):
            return
        if name == "extract_xy":                                   # T-4786: a row that the running check uses
            used.append((here["r"]["date"], here["r"]["ind"]))
        elif name in ("run_spec", "eval_cohort"):                  # called for P1, G1, G2 … in this order
            whales = plain(result, "n_tags") or len({r[0] for day in here["c_detail"] for r in here["clusters"][day]})
            found["P1 G1 G2 G3 G4".split()[len(found)]] = result["n_clusters"], whales, plain(result, "n_trains", "n_buzzes"), plain(result, "b_cluster", "b_bar"), result["p_cluster"]
        elif name == "evaluate_spec":
            whales = plain(result, "whales") or len({whale for day, whale in used if day in here.get("dvals", ())})
            found[here["spec"]] = plain(result, "days", "units"), whales, result["items"], result["mean_stat"], plain(result, "p_day", "p_val")
            used.clear()
        elif name == "run" and "pair_ids" in here:                 # T-3121
            found["primary"] = len(here["paired"]), len({tag for tag, *_ in here["pair_ids"]}), len(here["pair_ids"]), result["primary"]["forecast"]["gain"], None
    with tempfile.TemporaryDirectory() as folder:
        for name in ("Supplement_data.csv", "s299r_supplement.csv"):
            Path(folder, name).write_bytes(table)
        alone = program.name == "joint_search.py" or "flanking" in str(program)
        sys.argv, text = [str(program), *([f"{folder}/Supplement_data.csv"] if alone else ["--data-dir", folder, "--json-out", f"{folder}/out.json"])], io.StringIO()
        sys.setprofile(watch)
        try:
            with contextlib.redirect_stdout(text):
                runpy.run_path(str(program), run_name="__main__")
        except SystemExit as end:
            if end.code:
                raise RuntimeError(f"{program.parent.name}: {end.code}") from None
        finally:
            sys.setprofile(None)
    for day, line in re.findall(r"^(182|186) primary (.+)", text.getvalue(), re.M) if program.name == "joint_search.py" else ():
        x = line.split()                                           # forecasts, with a switch, matched, endings, two rates, the lead
        found["1 July" if day == "182" else "5 July"] = 1, 2, int(x[2]), 100 * float(x[6]), None
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table", type=Path); p.add_argument("study", nargs="*"); p.add_argument("--controls", type=int, default=20); p.add_argument("--apart", action="store_true"); p.add_argument("--write", type=Path)
    a = p.parse_args()
    head, rows, at = C.table(a.table)
    tables, got = {"published": a.table.read_bytes()}, []

    def made(name):
        if name not in tables:
            kind, _, seed = name.partition("_")
            tables[name] = C.copy(head, rows, at, C.chosen(rows, at, int(seed) if seed else None, bool(seed) and a.apart), kind)
            Digest.copies.add(SHA256(tables[name]).hexdigest())
        return tables[name]
    hashlib.sha256 = Digest
    for study in a.study or STUDIES:
        folder, kinds, checks, unit = STUDIES[study]
        program = HERE.parents[1] / folder if folder.endswith(".py") else HERE.parents[1] / folder / "score.py"
        groups = {} if a.apart else {"published": ["published"]}
        for kind in kinds.split():
            lot = [f"{kind}_{n}" for n in range(1, a.controls + 1)]
            groups |= {kind: [kind], f"controls of {kind}": lot} if not a.apart else {f"controls of {kind} without its trains": lot} if kind in ("trains", "gone", "all") else {}
        runs = {name: count(program, made(name)) for names in groups.values() for name in names}
        for check in checks.split(",") if "," in checks else checks.split():
            for group, names in groups.items():
                if not names:
                    continue
                columns = list(zip(*(runs[n][check] for n in names)))
                say = lambda v, form: "" if None in v else form(min(v)) if min(v) == max(v) else f"{form(min(v))} to {form(max(v))}"
                row = dict(study=study, check=check, table=group, days=say(columns[0], str), whales=say(columns[1], str), cases=say(columns[2], str), unit=unit,
                           effect=say(columns[3], lambda x: f"{x:.5g}"), p=say(columns[4], lambda x: f"{x:.4f}"))
                got.append(row)
                print(" ".join(f"{k} {v}" if k in ("effect", "p", "days", "whales") else v for k, v in row.items() if v), flush=True)
        for name in [n for n in tables if "_" in n]:               # the controls are drawn again for the next study
            del tables[name]
    if a.write:
        with open(a.write, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, got[0], lineterminator="\n")
            w.writeheader()
            w.writerows(got)


if __name__ == "__main__":
    main()
