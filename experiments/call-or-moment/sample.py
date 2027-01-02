#!/usr/bin/env python3
"""Six of the 591 units read again from the public recordings and compared with the tables, line by line.

    python3 sample.py draw DATA      the lot (seed 20270102), writes sample.csv; done once
    python3 sample.py check FOLDER   fetches the recordings of sample.csv (23 GB, none kept), compares SHA-256, makes envelope, lines and marks anew and compares all of it with tables/
"""
import csv, hashlib, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np
import bundle, front, tables
HERE = pathlib.Path(__file__).parent; GET = front.get


def read(job):
    name, out = job; d = GET(name); front.get = lambda n: d; front.one((name, out)); return name, len(d), hashlib.sha256(d).hexdigest()


def recordings(names, out):
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork"), max_tasks_per_child=None) as p: return {n: (size, sha) for n, size, sha in p.map(read, [(n, str(out)) for n in names])}


def draw(data):
    g = np.random.default_rng(20270102); a, b = [{r["card"]: r["word"] for r in csv.DictReader(open(HERE / f))} for f in ("words_A.csv", "words_B.csv")]; K = list(csv.DictReader(open(HERE / "cards-key.csv"))); K = [r for r in K if r["what"] == "fresh"]; C = list(csv.DictReader(open(data / "cases.csv"))); P = {r["block"]: r for r in csv.DictReader(open(HERE / "pool.csv"))}
    block = lambda w: sorted({r["block"] for r in K if a[r["card"]] == b[r["card"]] == w}, key=int); took, struck = block("call"), block("not"); every = {r["block"] for r in K}; import gzip
    marked = {r["unit"] for r in csv.DictReader(gzip.open(HERE / "tables/marks.csv.gz", "rt")) if r["kind"] != "0"}; none = [n for n in P if "pool_" + n not in marked]; J = {n: (dep, clock, f, lo, hi) for n, dep, clock, f, lo, hi, _ in [*tables.jobs("case", data), *tables.jobs("pool", data)]}
    pick = lambda v: v[g.integers(len(v))]; U = [("a mark that both readers took", "pool_" + pick(took)), ("a mark that both struck out", "pool_" + pick([n for n in struck if n not in took])), ("no mark of a call", "pool_" + pick(none)), ("no mark of a call", "pool_" + pick(none)), ("old call, known", f"case_{pick([i for i, r in enumerate(C) if r['set'] == 'known'])}"), ("old call, new", f"case_{pick([i for i, r in enumerate(C) if r['set'] == 'new'])}")]
    S = recordings(list(dict.fromkeys(f for _, u in U for f in J[u][2])), data / "sample-env")
    with open(HERE / "sample.csv", "w", newline="") as h: W = csv.writer(h, lineterminator="\n"); W.writerow("unit why recorder clock from to file size sha256".split()); W.writerows([u, why, J[u][0], J[u][1], J[u][3], J[u][4], f, *S[f]] for why, u in U for f in J[u][2])


def check(out):
    R = list(csv.DictReader(open(HERE / "sample.csv"))); new = out / "new"; (new / "ridges").mkdir(parents=True, exist_ok=True); S = recordings(list(dict.fromkeys(r["file"] for r in R)), new / "env"); bad = [r["file"] for r in R if S[r["file"]][1] != r["sha256"]]; print(f"{len(S)} recordings, {sum(v[0] for v in S.values()) / 1e9:.1f} GB, SHA-256 differs in {len(bad)}", *bad); bundle.unpack(out / "old"); wrong = len(bad)
    for u in dict.fromkeys(r["unit"] for r in R):
        q = [r for r in R if r["unit"] == u]; assert tables.one((u, q[0]["recorder"], float(q[0]["clock"]), [r["file"] for r in q], float(q[0]["from"]), float(q[0]["to"]), new)) == 0
        a, b = np.load(new / "ridges" / f"{u}.npz"), np.load(out / "old/ridges" / f"{u}.npz"); lo = float(a["half"][0]); same = [np.array_equal(bundle.turn(a[k], lo), bundle.turn(b[k], lo)) for k in ("ridges", "back")] + [np.array_equal(a[k], b[k]) for k in ("clicks", "loud")] + [np.allclose(a["codas"][:, [0, 5]], b["codas"][:, [0, 5]])]; wrong += not all(same); print(f"{u} ({q[0]['why']}): {len(b['ridges'])} lines forward, {len(b['back'])} turned round, {len(b['codas'])} groups of clicks,", "all the same" if all(same) else f"DIFFERS {same}")
    sys.exit(bool(wrong))


if __name__ == "__main__": {"draw": draw, "check": check}[sys.argv[1]](pathlib.Path(sys.argv[2]))
