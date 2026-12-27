"""Eleven programs stop when the table has another number of days, calls or rows. This answers that one check and runs them on the published table and the four copies.

  python3 -I experiments/pacific-steps/by_hand.py WORK [PART OF A NAME]        WORK is a folder that `again.py run` has made

A copy of the program with the line changed goes to a new folder, everything else of the checkout is linked beside it. Prints by-hand.txt.
"""
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COPIES = {"plain": "published", "without": "rows out", "loose": "smoothed", "sham1": "other days 1", "sham2": "other days 2"}
CLOSE = ("np.testing.assert_allclose(", "(lambda *a, **k: None)(")                       # these two also compare with numbers of the published table
G4, S02 = ("if len({}) != expected_dates:", "if False:"), "$D/S02/pacific_coda_data.csv"
E = "experiments/"


def gap_order(text):
    d = json.loads(text)
    o, p = d["observed"], d["permutation"]
    low, high = o["date_bootstrap_999_seed2026_ci95"]
    return [f"{o['calls']} calls of {o['groups']} groups on {o['dates']} dates: slope {o['beta']:+.4f} ({low:+.4f} to {high:+.4f}), "
            f"order of gaps permuted {p['null_beta_median']:+.4f}, p {p['positive_tail_p']:.3f}"]


def extra_mark(text):
    d = json.loads(text)
    return [f"{d['verdict']}: smoothing {d['overall']['smooth']:.4f}, keeping every row {d['overall']['keep']:.4f}"]


def lines(pattern):
    return lambda text: [re.sub(r"(\.\d{5})\d+", r"\1", x.strip()) for x in text.splitlines() if re.search(pattern, x)]


def pacific(text):
    return lines(r"^Pacific|adjusted odds ratio \d|gain from|verdict")(text[text.index("\nPacific"):])


def primary(text):
    return lines(r"^five|^n dates|gain, CI")(text[text.index("\nS02 primary"):])


# study, program, what is changed in it, what it is handed, what we show of its output
JOBS = [
    ("T-743", "width_library_repair_check.py", [CLOSE], ["$D", "$D"], lines(r"^S02/")),
    ("T-743", "width_library_transfer_check.py", [CLOSE], ["$D", "$D"], lines(r"S02|pacific")),
    ("T-1843", "conditional_gap_permutation.py", [("or abs(obs - 0.527) >= 0.002:", "and False:")], [S02], gap_order),
    ("T-2050", "greeting/g4-label-bound/score.py", [tuple(x.format("rows") for x in G4)], [S02], lines(r"dates=|unknown|adversarial")),
    ("T-2050", "greeting/g4-label-bound/check.py", [tuple(x.format("dates") for x in G4)], [S02], lines(r"dates=|unknown|adversarial")),
    ("T03, #1308", "extra_mark.py", [("    assert len(kept) == 177\n", "")], [S02], extra_mark),
    ("T-607", "middle_order.py", [('raise ValueError("Unexpected seven-click panels")', "pass")], ["$D", "--review"], lines(r"shape trend gain|^gain 95|^S02 seven")),
    ("T-1422", "subdivision/transfer.py", [("if bad != [19264, *range(21927, 21963)]:", "if not bad:")], ["$D"], primary),
    ("W01, #1500", "w01_prefix_rise.py", [("if locator == 19264 or 21927 <= locator <= 21962:", "if len(day) != 10:")], [S02], lines("^Gain|^Decision|^Targets")),
    ("W04", "w04_fifth_click.py", [("if counts(rows) != want:", "if False:")], None, pacific),
    ("W04", "w04_tail_opening.py", [("if got != want[k]:", "if False:")], None, lines(r"^Pacific|against")),
]


def handed(program):
    """The arguments as the first command of experiments/README.md gives them"""
    text = (ROOT / E / "README.md").read_text()
    text = text[text.index(f"python3 -I {E}{program} --dialogues"):].split("```")[0]
    return [a.strip('"') for a in re.split(r"\npython3", text)[0].replace("\\\n", " ").split()[3:]]


def mirror(home, program, changes):
    at, there = home, ROOT
    for part in (*Path(E + program).parts, None):
        if part is None:
            break
        for f in there.iterdir():
            if f.name != part and f.name != ".git" and not (at / f.name).exists():
                (at / f.name).symlink_to(f)
        at, there = at / part, there / part
        if there.is_dir():
            at.mkdir(exist_ok=True)
    text = there.read_text()
    for a, b in changes:
        assert a in text, (program, a)
        text = text.replace(a, b)
    at.write_text(text)


def run(job):
    (_, program, changes, given, show), work, copy = job
    with tempfile.TemporaryDirectory() as home:
        home = Path(home).resolve()
        mirror(home, program, changes)
        (home / "log").write_text("")
        given = [a.replace("$D", str(work / "in" / copy)) for a in given or handed(program)]
        optimise = ["-O"] if program.startswith("width") else []                       # their other counts stand in assert statements
        r = subprocess.run([sys.executable, "-P", "-s", "-B", *optimise, str(ROOT / E / "pacific-steps/again.py"), "--child", "log",
                            str(work / f"{copy}.hashes"), E + program, *given], cwd=home, capture_output=True, text=True)
    return show(r.stdout) if r.returncode == 0 else ["stops: " + (r.stderr.strip().splitlines() or [""])[-1]]


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__ if sys.argv[1:] != ["--help"] else print(__doc__))
    work = Path(sys.argv[1]).resolve()
    jobs = [(j, work, c) for j in JOBS if not sys.argv[2:] or sys.argv[2] in j[1] for c in COPIES]
    with ThreadPoolExecutor(3) as pool:
        for ((study, program, *_), _, copy), out in zip(jobs, pool.map(run, jobs)):
            if copy == "plain":
                print(f"\n{study} · {program}")
            print("\n".join(f"  {COPIES[copy] if n == 0 else '':<13}{x}" for n, x in enumerate(out)), flush=True)


if __name__ == "__main__":
    main()
