"""Run our studies with other random numbers.

  python3 run.py INPUTS WORK SEEDS [STUDY ...]
  python3 run.py INPUTS WORK more STUDY ...     stage 3: the published seeds, with the draws raised as in more.csv

INPUTS holds S01/ S02/ S03/ S19A/ S782M/ and IDcallR_SpermWhaleCodas.csv, WORK is a folder outside the checkout, SEEDS is
a list like 0,1,2. Every run goes through ../seed-audit/seeded.py (K = 0 keeps the published seeds). WORK/<study>/<K>.txt
gets the printed text, <K>.json the result file, <K>.meta the state. A run with state ok is not repeated.
AUDIT_LIMIT is the time for one run in s (600), AUDIT_JOBS the number at a time (2). Start it from anywhere in the checkout."""
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S19A = "{D}/S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01, S02, S03 = "{D}/S01/DominicaCodas.csv", "{D}/S02/pacific_coda_data.csv", "{D}/S03/codasp.galapagos.20260423.csv"
MED, DIA = "{D}/S782M/data_MedSpermWhales_AnalysedCodas.csv", "{D}/S01/sperm-whale-dialogues.csv"
THREE = ["--s02", S02, "--s782m", MED, "--s01", S01]
DIR, OUT = ["--data-dir", "{D}"], ["--out", "{O}"]
JSON = ["--json-out", "{O}"]
# study: arguments. "{O}" is the result file. The program is score.py unless named first.
STUDIES = {
    "bout-menzerath-compression": DIR + OUT,
    "bout-rhythm-warmup-fatigue": DIR + OUT,
    "clan-acoustic-packing": ["--data-path", S02] + OUT,
    "clan-repertoire-evenness": THREE + OUT,
    "coda-click-count-transitions": DIR + OUT,
    "coda-duration-allometry": DIR + OUT,
    "coda-profile-transfer-cross-ocean": ["--s782m", MED, "--s01", S01] + OUT,
    "coda-transition-irreversibility": ["--inputs-dir", "{D}"] + JSON,
    "coda-type-novelty-timing": DIR + JSON,
    "file-tempo-contamination-audit": [MED] + JSON,
    "first-gap-duration-predictability": DIR + OUT,
    "frequency-precision-law": THREE + OUT,
    "gap-entropy-scaling": ["--inputs-dir", "{D}"] + OUT,
    "ipi-anatomical-invariance": ["--data", S19A] + JSON,
    "ipi-anatomical-invariance:repaired": ["repaired.py", "--data", S19A],
    "marking-error-4click": [MED, S02],
    "match-response-latency": DIR + ["--null-dir", "{O}.nulls"] + JSON,
    "min-ici-refractory-floor": DIR + JSON,
    "near-collision-cross-ocean": ["--s782m", MED, "--s01", S01, "--s03", S03] + OUT,
    "one-whale-gaps": [S01, "--score"],
    "opening-gap-all-starts": DIR,
    "opening-tempo-closing": [DIA, S02],
    "opening-tempo-cross-ocean": ["--s782m", MED, "--s03", S03] + OUT,
    "opening-tempo-within-whale": [S19A, S01] + OUT,
    "pacific-character-displacement": ["--s02", S02] + OUT,
    "paired-starts-copies": ["copies.py", DIA, S01],
    "partner-bout-termination": DIR + ["--null-dir", "{O}.nulls"] + JSON,
    "partner-click-count-convergence": ["--s19a", S19A, "--null-dir", "{O}.nulls"] + OUT,
    "post-overlap-perturbation": ["--s19a", S19A, "--dialogues", DIA, "--dominica", S01, "--null-dir", "{O}.nulls"] + JSON,
    "pre-post-pause-asymmetry": ["--input-root", "{D}"] + OUT,
    "raw-final-gap-within-type": [S02],
    "rhythm-ratio-quantization": ["--inputs-dir", "{D}"] + OUT,
    "s03-vowel-switch-gaps": ["--s03", S03] + OUT,
    "t2018-circularity": [S02],
    "tempo-agreement-scale": [DIA, S19A],
    "tempo-agreement-windows": ["--s01", DIA, "--s19a", S19A] + OUT,
    "tempo-class": [DIA, S19A],
    "tempo-decades-confounds": [S02, S01],
    "tempo-memory-decay": DIR + JSON,
    "terminal-gap-ratio-scaling": ["--inputs-dir", "{D}"] + OUT,
    "watkins-opening-gap-test": ["{D}/IDcallR_SpermWhaleCodas.csv"] + OUT,
    "weber-4click-audit": ["--s02", S02, "--s19a", S19A] + OUT,
    "weber-all-clans": [S02],
    "weber-galapagos": ["--s03", S03] + OUT,
    "weber-mediterranean": ["--s782m", MED] + OUT,
    "within-coda-ipi-drift": ["--s19a", S19A] + OUT,
    "within-type-tempo-bimodality": THREE + OUT,
}
# study: the file that the program writes next to itself
BESIDE = {"marking-error-4click": "results.json", "opening-gap-all-starts": "results.json", "t2018-circularity": "results.json",
          "ipi-anatomical-invariance:repaired": "repaired.json"}


def copy(work, name="repo"):
    """The tracked programs and tables of the checkout, so that no published result file is written over."""
    repo = work / name
    if not repo.exists():
        names = subprocess.run(["git", "ls-files", "-z", "tools", "experiments/*.py", "experiments/*.csv", "experiments/*.tsv", "experiments/*.txt",
                                *[f"experiments/{s.split(':')[0]}" for s in STUDIES], "experiments/seed-audit"],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0")
        for name in filter(None, names):
            (repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, repo / name)
    return repo


def raised(work, study):
    """A copy in which the counts of draws of more.csv stand. The checkout keeps its programs as they are."""
    repo = copy(work, "repo-more-" + study.replace(":", "-"))
    edits = [r for r in csv.DictReader((HERE / "more.csv").open()) if r["study"] == study]
    if not edits:
        sys.exit(f"more.csv has no line for {study}")
    for r in edits:
        file = repo / "experiments" / study.split(":")[0] / r["file"]
        text = file.read_text()
        if r["new"] not in text:
            if r["old"] not in text:
                sys.exit(f"{file.name} of {study} has no {r['old']!r}")
            file.write_text(text.replace(r["old"], r["new"]))
    return repo


def one(repo, data, work, study, k):
    out = work / study.replace(":", "-")
    out.mkdir(exist_ok=True)
    meta = out / f"{k}.meta"
    if meta.exists() and json.loads(meta.read_text())["state"] == "ok":
        return
    args = STUDIES[study]
    program = args[0] if args[0].endswith(".py") else "score.py"
    folder = repo / "experiments" / study.split(":")[0]
    result = out / f"{k}.json"
    args = [a.replace("{D}", str(data)).replace("{O}", str(result)) for a in args if a != program]
    log = out / f"{k}.log"
    log.write_text("")
    env = {**os.environ, "MENDED_LOG": str(log), "AUDIT_SERIAL": "1", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "VECLIB_MAXIMUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "WHALES2HUMAN_INPUTS": str(data)}
    seeded_py = [sys.executable, str(repo / "experiments/seed-audit/seeded.py"), "0" if k == "more" else str(k)]
    start = time.time()
    try:
        if study == "partner-click-count-convergence":  # its plan builds the null worlds first: 20 of each kind
            for world in ("turned", "family"):
                subprocess.run([*seeded_py, str(repo / "tools/no_answer.py"), f"{result}.nulls", *[a.replace("{D}", str(data)) for a in (S19A, DIA, S01)],
                                "--world", world, "--first", "1", "--tables", "20"], cwd=repo, env=env, check=True, capture_output=True,
                               timeout=float(os.environ.get("AUDIT_LIMIT", 600)))
        r = subprocess.run([*seeded_py, str(folder / program), *args],
                           cwd=repo, env=env, capture_output=True, text=True, timeout=float(os.environ.get("AUDIT_LIMIT", 600)),
                           start_new_session=False)
        state, text, err = "ok" if r.returncode == 0 else f"exit {r.returncode}", r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        state, text, err = "timeout", "", str(e)
    if study in BESIDE and state == "ok":
        shutil.copy(folder / BESIDE[study], result)
    (out / f"{k}.txt").write_text(text)
    (out / f"{k}.err").write_text(err)
    seeded = log.read_text().count("[seeded]")
    meta.write_text(json.dumps(dict(state=state, seconds=round(time.time() - start, 1), seeded=seeded)))
    print(study, k, state, f"{time.time() - start:.0f} s, {seeded} seeds", (err.strip().splitlines() or [""])[-1][:200] if state != "ok" else "", flush=True)


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    data, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    more = sys.argv[3] == "more"
    seeds = ["more"] if more else [int(k) for k in sys.argv[3].split(",")]
    work.mkdir(parents=True, exist_ok=True)
    repo = None if more else copy(work)
    with ThreadPoolExecutor(int(os.environ.get("AUDIT_JOBS", 2))) as ex:
        jobs = [ex.submit(lambda s: [one(raised(work, s) if more else repo, data, work, s, k) for k in seeds], s)
                for s in sys.argv[4:] or (() if more else STUDIES)]
        for j in jobs:
            j.result()


if __name__ == "__main__":
    main()
