#!/usr/bin/env python3
"""Nine numbers of published studies with many other sets of days left out. Is the number without the coarse rows out of the ordinary?

  draws.py INPUTS [SETS [JOBS]]     INPUTS is the folder given to `again.py run`; 100 sets and 3 processes if not given

A set holds whole days outside the coarse time, drawn at random until about as many rows are gone as there are coarse ones (`sham` of coarse.py, seeds 1, 2, 3 ...). Prints for each number:
  published, without the coarse rows, with their steps smoothed
  5%, 50% and 95% of the sets
  as far: the share of sets in which it moves at least as far from the published one, in the same direction, as without the coarse rows
  limit, past it: the share of sets in which it stands on the other side of this limit than published
Then every number of every set. The programs are the published ones. The runner of T-2793 starts them and lets the changed table pass their check of the hash.
Needs what they need: numpy, pandas, scipy, openpyxl. 200 sets take about twelve minutes with four processes.
"""
import importlib.util, json, multiprocessing, os, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / "tools")]; import coarse, rerun
TABLE, ATLANTIC, MED = "pacific_coda_data.csv", "{D}/DominicaCodas.csv", "{D}/med.csv"
NUMBERS = [  # study, what, program, arguments, where the number stands, a limit if the page has one
    ("T-1844", "near-copies counted", "tools/check_corpus_hygiene.py", ["--corpus", "s02", "{T}"], r"near_dup_rows_within_date_clan_nclicks: (\S+)", None),
    ("T-948", "gain from an earlier gap", "experiments/repeat_grid.py", [ATLANTIC, "{T}", "{D}/rsos211737_si_002.xlsx"], r"gain native S01 S02 history (\S+)", 0),
    ("T-975", "lower limit for local peaks, .01 asked", "experiments/round_order.py", [ATLANTIC, "{T}"], r"summary S02 maxima \S+ \S+ \S+ \S+ (\S+)", .01),
    ("T03 #1048", "all clans less the same clan", "experiments/sixth_abroad.py", ["{T}"], r"(?m)^gains \S+ (\S+)", 0),
    ("T-1139", "guide right", "experiments/coda_1139.py", ["{T}", MED, ATLANTIC], r"S02 guide omit None cases \d+ years \d+ means (\S+)", None),
    ("T-676", "gain without the Galapagos", "experiments/unseen.py", ["{T}", "--details", "{O}/unseen.tsv"], r"exclude GAL[\s\S]*?gain \[\s*\S+\s+(\S+?)\s*\]", 0),
    ("T-852", "six correlations less one", "experiments/gap_covariance.py", ["{T}", "--details", "{O}/gaps.tsv"], r"(?m)^full minus shared (\S+)", 0),
    ("T-625", "gain without the Galapagos", "experiments/field_season.py", ["{T}", "--details", "{O}/season.tsv"], r"without GAL[\s\S]*?gain (\S+)", 0),
    ("T-1805", "order in the Slow-Increasing clan, p", "", [], "", .05)]


def clan(table):
    """p of T-1805 for this clan alone, with the program's own functions and the seed that its run gives the clan."""
    spec = importlib.util.spec_from_file_location("score", ROOT / "experiments/call-entropy/score.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    data = m.pacific(table); k = next(k for k in data if k.startswith(("SI", "Slow"))); *_, c, null, _ = m.one((k, data[k], "real", 7 + list(data).index(k))); return (1 + sum(x <= c for x in null)) / (1 + len(null))


def one(job):
    inputs, kind = job; got = []; published = Path(inputs, TABLE)
    with tempfile.TemporaryDirectory() as work:
        table = Path(work, TABLE); stdout, sys.stdout = sys.stdout, open(os.devnull, "w"); coarse.write(str(published), str(table), kind); sys.stdout = stdout
        known = dict(zip(rerun.digests(table), rerun.digests(published))); known[str(table)] = published.stat().st_size; Path(work, "known").write_text(json.dumps(known)); Path(work, "log").touch()
        for _, _, program, args, where, _ in NUMBERS:
            if not program: got.append(clan(str(table))); continue
            run = subprocess.run([sys.executable, "-P", "-s", "-B", "experiments/one-day-two-names/again.py", "--child", str(Path(work, "log")), str(Path(work, "known")), program, *(a.format(D=inputs, T=table, O=work) for a in args)],
                                 cwd=ROOT, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1"})
            found = re.search(where, run.stdout); got.append(float(found[1]) if found else float("nan"))
    return kind, got


def main(inputs, sets=100, jobs=3):
    inputs = str(Path(inputs).resolve())
    with multiprocessing.Pool(jobs) as pool: got = dict(pool.imap_unordered(one, [(inputs, k) for k in ("same", "without", "loose", *(f"sham{i}" for i in range(1, sets + 1)))]))
    print(f"study\twhat\tpublished\twithout\tloose\t5%\t50%\t95%\tas far\tlimit\tpast it\tsets")
    for i, (study, what, *_, limit) in enumerate(NUMBERS):
        was, out, smooth = (got[k][i] for k in ("same", "without", "loose")); v = sorted(got[f"sham{s}"][i] for s in range(1, sets + 1) if got[f"sham{s}"][i] == got[f"sham{s}"][i])
        far = sum((x - was) * (1 if out > was else -1) >= abs(out - was) for x in v) / len(v); past = "" if limit is None else f"{sum((x > limit) != (was > limit) for x in v) / len(v):.1%}"
        print(study, what, *(f"{x:.6g}" for x in (was, out, smooth, *(v[round(q * (len(v) - 1))] for q in (.05, .5, .95)))), f"{far:.1%}", "" if limit is None else limit, past, len(v), sep="\t")
    print("each set:", *(f"{s}: " + " ".join(f"{x:.6g}" for x in got[f"sham{s}"]) for s in range(1, sets + 1)), sep="\n")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3, 4) or sys.argv[1] == "--help": print(__doc__); sys.exit(sys.argv[1:] != ["--help"])
    main(sys.argv[1], *map(int, sys.argv[2:]))
