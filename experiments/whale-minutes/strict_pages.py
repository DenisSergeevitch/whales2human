"""The programs of eleven pages on stricter tables: does each answer stay? All from this repository, without the internet, in a minute

    python3 halved.py strict TABLES                 the three stricter versions of the tables
    python3 strict_pages.py TABLES WORK             prints strict.txt
    python3 strict_pages.py list TABLES             writes strict-tables.csv, the SHA-256 of every table of every version. Only for new tables

TABLES and WORK are new folders outside the repository. It is linked into WORK four times, or copied (4 GB) if that is another disk.
Before anything runs, all tables of this folder and of the three versions have to be those of strict-tables.csv, none more and none missing.
Each program runs as its page has it, only the tables are others. Six pages check the digests of their tables by a list. In the copies these lists have the digests of the
version, so the pages check the stricter tables as they check the whole ones. Needs numpy, scipy and numba"""

import csv
import datetime as dt
import gzip
import hashlib
import json
import math
import multiprocessing
import os
import pathlib
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT, VERSIONS = HERE.parents[1], ("whole", "loud", "first", "second")
PROGRAMS = {  # page: (folder in experiments, program and arguments). It runs in its folder if that is asked for, else at the root
    "T-3356": ("tide-north", "tide_north.py score 2023:123.2:1.9:-1 2024:-142.8:1.3:-1", True),
    "T-3007 Blake": ("place-hour", "recount-years.py", True),
    "T-3007 planned": ("place-hour", "elsewhere.py score", True),
    "T-3781": ("depth-return", "returns.py", False),
    "T-3851": ("group-pace-agreement", "context_score.py tables tables/inputs.json", False),
    "T-3419": ("flank-pace", "score.py", False),
    "T-3795": ("pair-drift", "score.py --rows pair.csv", False),
    "T-3368": ("pace-depth-choice", "score.py", False),
    "T-3245": ("opposite-drift", "score.py --rows opposite.csv", False),
    "T-3657": ("hatteras-water", "water.py score", True),
    "T-3274": ("slow-click-guide", "supply.py", False),
}
percent = lambda x: f"{100 * math.expm1(float(x)):+.1f}%"


KINDS = ("whales", "minutes", "recordings", "hours", "slow")
PINS = ("depth-return/inputs.sha256", "flank-pace/inputs.csv", "pair-drift/inputs.sha256", "pace-depth-choice/inputs.sha256", "opposite-drift/inputs.sha256", "opposite-drift/metadata-3158.sha256")


def listed(folder):
    """Every table of a version and the SHA-256 of what is in it. A .gz is unpacked for that, because zlib may pack the same rows in another way"""
    names = [f"{k}/{p.name}" for k in KINDS for p in sorted((folder / k).glob("*.csv.gz"))] + ["days.csv", "recorders.csv", "moved.csv"]
    raw = {n: (folder / n).read_bytes() for n in names}
    return {n: hashlib.sha256(gzip.decompress(b) if n.endswith(".gz") else b).hexdigest() for n, b in raw.items()}


def write_list(tables):
    with open(HERE / "strict-tables.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(["version", "table", "sha256"])
        o.writerows([v, *x] for v in VERSIONS for x in listed(HERE if v == "whole" else tables / v).items())


def check(tables):
    """Stops if a table of any version is not the one in strict-tables.csv"""
    want = {v: {} for v in VERSIONS}
    for r in csv.DictReader(open(HERE / "strict-tables.csv")):
        want[r["version"]][r["table"]] = r["sha256"]
    for v in VERSIONS:
        have = listed(HERE if v == "whole" else tables / v)
        odd = sorted(n for n in want[v].keys() | have.keys() if want[v].get(n) != have.get(n))
        if odd:
            sys.exit(f"{v}: {len(odd)} tables are not those of strict-tables.csv, the first is {odd[0]}. Nothing was run")


def link(a, b):
    try:
        os.link(a, b)
    except OSError:  # another disk
        shutil.copy2(a, b)


def make(tables, work, version):
    root = work / version
    shutil.copytree(ROOT, root, copy_function=link, ignore=shutil.ignore_patterns(".git", ".ruff_cache", "__pycache__"))
    there = root / "experiments/whale-minutes"
    if version != "whole":
        mine = {}
        for n in listed(HERE):
            (there / n).unlink()
            shutil.copy(tables / version / n, there / n)
            mine[hashlib.sha256((HERE / n).read_bytes()).hexdigest()] = hashlib.sha256((there / n).read_bytes()).hexdigest()
        for pin in PINS:
            p = root / "experiments" / pin
            t = p.read_text()
            p.unlink()  # a link, so the list of the page itself is not touched
            p.write_text(re.sub(r"\b[0-9a-f]{64}\b", lambda m: mine.get(m.group(), m.group()), t))
    # T-3851 wants its tables in a folder of their own, and their digests in a list. Two of the tables are newer than its list, so it gets a new one for every version
    pins = json.loads((HERE.parent / "group-pace-agreement/inputs.json").read_text())
    for f in pins["files"]:
        name = f["path"].split("whale-minutes/")[1]
        (root / "tables" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(there / name, root / "tables" / name)
        b = (there / name).read_bytes()
        f["sha"] = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
    (root / "tables/inputs.json").write_text(json.dumps(pins))


def one(job):
    work, version, page = job
    root = work / version
    folder, call, inside = PROGRAMS[page]
    program, *rest = call.split()
    file = root / "experiments" / folder / program
    r = subprocess.run([sys.executable, "-W", "ignore", str(file), *rest], cwd=file.parent if inside else root, capture_output=True, text=True, env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1"})
    if r.returncode:
        raise RuntimeError(f"{page}, {version}: {r.stderr[-600:]}")
    return page, version, r.stdout


def codas(work, version):
    """T-3170: the rows of its test that still have a whale with pulses within two hours, by its own functions"""
    sys.path[:0] = [str(HERE.parent / "coda-makers"), str(HERE.parent)]
    import makers as M

    when = lambda s: dt.datetime.strptime(s, "%Y%m%dT%H%M%SZ").timestamp()
    rows = [r for r in M.fresh(M.read(HERE.parent / "coda-makers/results/sets.csv")) if r["kind"] == "run" and r["group"] == "blake-near"]
    whales = {n: [when(w["recording"]) for w in csv.DictReader(gzip.open(work / version / f"experiments/whale-minutes/whales/{n}.csv.gz", "rt")) if w["pulses"] and int(w["clicks"]) >= 60] for n in {r["recorder"] for r in rows}}
    rows = [r for r in rows if any(abs(t - when(r["recording"])) <= 7200 for t in whales[r["recorder"]])]
    k, n, met, share, low, high = M.share(rows)
    return f"{k} of {n} rows, {share:.0%} ({low:.1%} to {high:.1%} by its 10,000 random draws), {met} encounters. Of all draws {below(rows, M):.3%} fall to {M.LIMIT:.0%} or less, 2.5% would be too many. It asks for {M.LEAST} rows"


def below(rows, M):
    """Share of all ways to draw the encounters again that fall to the line of the page or below it, listed and not drawn at random. Shown by @sergey-nechaev"""
    e = M.encounters(rows)
    n, k = np.bincount(e), np.bincount(e, [int(r["clear"]) for r in rows]).astype(int)
    half = len(n) // 2
    a, b = (np.indices((len(n),) * m).reshape(m, -1) for m in (half, len(n) - half))
    x, y, p, q = k[a].sum(axis=0), n[a].sum(axis=0), k[b].sum(axis=0), n[b].sum(axis=0)
    return sum(int(((x + c) / (y + d) <= M.LIMIT).sum()) for c, d in zip(p, q)) / len(n) ** len(n)


def key(page, t):
    """The line of the output on which the page rests"""
    find = lambda pattern: re.search(pattern, t, re.MULTILINE).group()
    if page == "T-3356":
        return find(r"^BY THE RULE.*")
    if page == "T-3007 Blake":
        return "; ".join(" ".join(x.split()) for x in t.splitlines()[1:3])
    if page == "T-3007 planned":
        return "; ".join(re.sub(r" encounters, worth.*?: (?=[A-Z])", " encounters: ", x) for x in t.splitlines()[:2])
    if page == "T-3781":
        d, (low, high) = re.search(r"^Main pairs .*T- (\S+)", t, re.MULTILINE).group(1), re.search(r"D central 95% (\S+) (\S+)", t).groups()
        return f"{percent(d)} ({percent(low)} to {percent(high)}). {find(r'^Screen: .*')}"
    if page == "T-3851":
        return "; ".join(f"{k} {a['n']} cases, gain {a['gain']:+.1%}, cases enough: {a['support']}, a candidate: {a['candidate']}" for k, a in json.loads(t)["arms"].items())
    if page in ("T-3419", "T-3795", "T-3245"):
        head, line = {"T-3419": (r"^subset .*", r"^all .*"), "T-3795": (r"^rows .*", r"^BLE .*"), "T-3245": (r"^rows .*", r"^main .*")}[page]
        return f"{' '.join(find(head).split())} | {' '.join(find(line).split())}" + (f" | {t.strip().splitlines()[-1]}" if page == "T-3245" else "")
    if page == "T-3368":
        return find(r"^total .*")
    if page == "T-3657":
        return f"{' '.join(t.splitlines()[0].split())}: {t.splitlines()[-1]}"
    return "pairs of a beginning and another whale: " + ", ".join(f"{a.strip()} {b.split()[3]}" for a, b in re.findall(r"^(Northeast Channel, 3 recorders|the other 29)(.*)", t, re.MULTILINE))


def main(tables, work):
    tables, work = pathlib.Path(tables).resolve(), pathlib.Path(work).resolve()
    if work.is_relative_to(ROOT) or tables.is_relative_to(ROOT) or work.exists():
        sys.exit("TABLES and WORK have to lie outside the repository, and WORK must be new")
    check(tables)
    work.mkdir(parents=True)
    for version in VERSIONS:
        make(tables, work, version)
    with multiprocessing.Pool(4) as pool:
        said = {(page, version): t for page, version, t in pool.imap_unordered(one, [(work, v, p) for p in PROGRAMS for v in VERSIONS])}
    print("T-3170", *(f"   {v:6s} {codas(work, v)}" for v in VERSIONS), sep="\n")
    for page in PROGRAMS:
        print(page, *(f"   {v:6s} {key(page, said[page, v])}" for v in VERSIONS), sep="\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    if sys.argv[1] == "list":
        write_list(pathlib.Path(sys.argv[2]).resolve())
    else:
        main(*sys.argv[1:])
