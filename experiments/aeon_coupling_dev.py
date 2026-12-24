"""Usage: python3 -s -E experiments/aeon_coupling_dev.py --join OUT.npz PART.npz ...                       # parts of one run (--first)
       python3 -s -E experiments/aeon_coupling_dev.py --mix OUT.npz PUSH.npz ... --shares S ... [--copies N]
       python3 -s -E experiments/aeon_coupling_dev.py --luck TABLE.csv.gz ... --shares S ...           # one more table than shares
       python3 -s -E experiments/aeon_coupling_dev.py --turns CLICKS_DIR FILES.csv TURNS.csv         # needs numba
       python3 -s -E experiments/aeon_coupling_dev.py --fit TURNS.csv
       python3 -s -E experiments/aeon_coupling_dev.py --pack PUSH.npz TABLE.csv.gz [--sizes MS ...]
       python3 -s -E experiments/aeon_coupling_dev.py --unpack TABLE.csv.gz PUSH.npz --files FILES.csv
       python3 -s -E experiments/aeon_coupling_dev.py --never TABLE.csv NEVER.npz ...                # never-met sets by encounter
       python3 -s -E experiments/aeon_coupling_dev.py --recount TABLE.csv
       python3 -s -E experiments/aeon_coupling_dev.py --rows SOUND.csv.gz CONTROL.npz ...            # the sound control as a table
       python3 -s -E experiments/aeon_coupling_dev.py --rows-back SOUND.csv.gz CONTROL.npz
       python3 -s -E experiments/aeon_coupling_dev.py --sums CLICKS_DIR FILES.csv TABLES.csv [--check]
       python3 -s -E experiments/aeon_coupling_dev.py --test

The development steps behind the tables of power in aeon-coupling-plan.md, added on 23 December 2026 after review, before any
score. --mix draws the range of a file's whales by given shares of files, --fit finds shares from how fast bearings turn, and
--pack writes the sums of aeon_coupling_lag.py as text that aeon_coupling_score.py can use again after --unpack. --sums lists
SHA-256 of click tables. No step here pairs two whales. Only --sums opens held-out tables, and only to hash them.
"""

import argparse
import contextlib
import csv
import gzip
import hashlib
import io
import multiprocessing
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

SAME = ("unit", "met", "date", "many", "sizes")
SCORE, INFO, MANY = 0, 2, 3
SLIDES = 25
UNIT = 100  # a packed score or information is a whole number of hundredths
EDGES = (0.3, 3, 6, 10, 15, 20, 30, 60)  # km, classes of the fit
SPEEDS = (0.5, 1.0, 1.5)  # m/s over the ground
FACTS = ("file", "encounter", "degrees", "seconds", "error_degrees", "level_db", "elevation_degrees", "clicks")


def load(path):
    with np.load(path) as z:
        return dict(z)


def same(runs, keys=SAME):
    for z in runs[1:]:
        for k in keys:
            if not np.array_equal(z[k], runs[0][k]):
                raise SystemExit(f"these runs differ in {k}")


def join(paths):
    """Parts of one run: never-met worlds follow each other, layouts of a push lie side by side."""
    z = [load(p) for p in paths]
    never = str(z[0]["what"]) == "never"
    same(z, [k for k in (*SAME, "what") if not (never and k == "unit")])
    out = z[0]
    out["sums"] = np.concatenate([q["sums"] for q in z], 0 if never else 1)
    if never:
        out["unit"] = np.concatenate([q["unit"] for q in z])
        if len(np.unique(out["unit"], axis=0)) != len(out["unit"]):
            raise SystemExit("a world is there twice")
    return out


def mix(runs, shares, copies, seed=6):
    """Every layout of a file, copies times over, takes its sums from one of the runs, drawn by shares. The shares are
    of files. With one copy the draw is made once for all data sets, and its luck is in all of them."""
    same(runs)
    out, blocks = dict(runs[0]), []
    rng, shape = np.random.default_rng(seed), runs[0]["sums"].shape
    for _ in range(copies):
        of = rng.choice(len(runs), size=shape[:2], p=shares)
        block = np.empty(shape, "f8" if copies == 1 else "f4")
        for n, z in enumerate(runs):
            block[of == n] = z["sums"][of == n]
        blocks.append(block)
    out["sums"] = np.concatenate(blocks, 1)
    out["what"] = "mix " + ", ".join(f"{s:.2f} {z['what']}" for s, z in zip(shares, runs, strict=True))
    return out


def luck(runs, shares, seeds=range(1000, 1400)):
    """How much of the push one draw of the ranges gives a layout: the score at slide 0 over the mean of all slides, summed over
    the files, mean of the layouts. Two mixtures that differ in the last band only, the last two runs; the draw is that of mix."""
    same(runs, ("unit", "sizes"))
    more = [z["sums"][:, :, 0, 0, SCORE] - z["sums"][:, :, 0, :, SCORE].mean(-1) for z in runs]
    ends, base = (len(runs) - 2, len(runs) - 1), range(len(runs) - 2)

    def both(seed):
        of = np.random.default_rng(seed).choice(len(shares), size=more[0].shape, p=shares)
        return [sum(more[k][of == n].sum() for n, k in enumerate((*base, end))) / of.shape[1] for end in ends]

    first, x = np.array(both(6)), np.array([both(s) for s in seeds])
    a, b = (runs[k]["what"] for k in ends)
    for n, what in enumerate((a, b)):
        print(f"last band {what}: {first[n]:.2f} by the draw of --copies 1 (seed 6); {len(x)} other draws (seeds {seeds[0]} to {seeds[-1]}) {x[:, n].mean():.2f}, sd {x[:, n].std():.2f}")
    d, d6 = x[:, 1] - x[:, 0], first[1] - first[0]
    many = int((d >= d6).sum())
    print(f"{b} minus {a}: {d6:+.2f} by seed 6; other draws {d.mean():+.2f}, sd {d.std():.2f}; as high as seed 6 in {many} of {len(d)} ({100 * many / len(d):.1f}%)")
    return first, x


# ---------------------------------------------------------------- how fast the bearings turn


def turn(job):
    """Per track of a file: angle between its mean direction in the first and in the last third of its stretches of 10 s."""
    import aeon_coupling_lag as lag

    n, met, path = job
    out = []
    for A in lag.whales(path)[0]:
        q = np.flatnonzero(A.way[:, 0] < 5)  # 9 stands for no direction
        if len(q) < 12 or q[-1] - q[0] < 18:  # three minutes or more
            continue
        w, k = A.way[q], len(q) // 3
        ends = [w[:k], w[-k:]]
        mean = [v.mean(0) / np.linalg.norm(v.mean(0)) for v in ends]
        error = [((v - v.mean(0)) ** 2).sum(1).mean() / k for v in ends]
        up = np.degrees(np.arcsin(w.mean(0)[2] / np.linalg.norm(w.mean(0))))
        angle = np.degrees(np.arccos(np.clip(mean[0] @ mean[1], -1, 1)))
        out.append((n, met, angle, 10 * (q[-k:].mean() - q[:k].mean()), np.degrees(np.sqrt(sum(error))), np.median(A.level), up, len(A.t)))
    return out


def turns(folder, files, out, procs):
    import aeon_coupling as ac
    import aeon_coupling_lag as lag

    with files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "dev" and r["species"] != "thin"]
    met = lag.halves(rows)[0]
    jobs = [(n, met[n], path) for n, (path, _) in enumerate(ac.scanned(folder, rows))]
    with multiprocessing.get_context("fork").Pool(procs) as pool, out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FACTS)
        w.writerows([r[0], r[1], *(f"{v:.6f}" for v in r[2:7]), r[7]] for o in pool.imap(turn, jobs, 8) for r in o)


def turned(low, high, speed, time, error, rng, times):
    """Angles that whales low to high km away would show at a net speed in drawn directions, with the error of the bearing."""
    out = []
    for _ in range(times):
        r = 1000 * rng.uniform(low, high, len(time))
        across = speed * time * np.abs(np.sin(rng.uniform(0, 2 * np.pi, len(time))))
        a, b = rng.normal(size=(2, len(time))) * error / 1.4
        out.append(np.hypot(np.degrees(np.arctan2(across, r)) + a, b))
    return np.concatenate(out)


def fit(path):
    """Shares of tracks by range whose mixture comes nearest to the distribution of the measured angles, for each speed."""
    from scipy.optimize import nnls
    from scipy.stats import spearmanr

    with path.open(newline="") as f:
        x = np.array([[float(r[k]) for k in FACTS] for r in csv.DictReader(f)])
    angle, time, error, level, up = x[:, 2:7].T
    q = lambda v: "{1:.2f} ({0:.2f} to {2:.2f})".format(*np.quantile(v, (0.25, 0.5, 0.75)))  # noqa: E731
    print(f"{len(x)} tracks; turn {q(angle)} degrees in {np.median(time):.0f} s; elevation {q(up)} degrees; middle halves in brackets")
    near = 1.5 * time / np.radians(np.maximum(angle, 1e-3))
    print(f"rank correlation of the level with the distance at 1.5 m/s: {spearmanr(near, level)[0]:+.2f}")
    rng, grid = np.random.default_rng(0), np.linspace(0, 12, 60)
    for low, high in ((0.3, 3), (1, 10), (5, 20), (10, 30)):
        print(f"whales {low} to {high} km away would turn by a median of", ", ".join(f"{np.median(turned(low, high, v, time, error, rng, 50)):.2f} at {v} m/s" for v in SPEEDS))
    for speed in SPEEDS:
        drawn = [turned(a, b, speed, time, error, rng, 40) for a, b in zip(EDGES, EDGES[1:], strict=False)]
        by = [(t[:, None] <= grid).mean(0) for t in drawn]
        A = np.vstack([np.array(by).T, np.full(len(by), 100.0)])  # the last row makes the shares sum to 1
        solve = lambda v: nnls(A, np.append((v[:, None] <= grid).mean(0), 100))[0]  # noqa: E731
        got = solve(angle)
        again = np.array([solve(angle[rng.integers(0, len(angle), len(angle))]) for _ in range(200)])
        print(f"{speed} m/s:", ", ".join(f"{a} to {b} km {s:.2f}" for a, b, s in zip(EDGES, EDGES[1:], got, strict=False)))
        for name, w, g in (("within 3 km", again[:, 0], got[0]), ("within 10 km", again[:, :3].sum(1), got[:3].sum()), ("beyond 20 km", again[:, 5:].sum(1), got[5:].sum())):
            print(f"  {name} {g:.2f} (tracks redrawn, 95% {np.quantile(w, 0.025):.2f} to {np.quantile(w, 0.975):.2f})")
        # post hoc, asked in review of #1863: every encounter weighs the same, in the drawn and in the measured curve
        _, which, size = np.unique(x[:, 1], return_inverse=True, return_counts=True)
        w = 1 / size[which] / len(size)
        B = np.vstack([np.array([w @ (t.reshape(40, -1)[:, :, None] <= grid).mean(0) for t in drawn]).T, np.full(len(by), 100.0)])
        seen = w @ (angle[:, None] <= grid)
        even, off = nnls(B, np.append(seen, 100))[0], lambda M, v, y: np.linalg.norm(M[:-1] @ v - y)  # noqa: E731
        print(f"  within 10 km if each of {len(size)} encounters weighs the same: {even[:3].sum():.2f}; "
              f"distance from the measured curve {off(B, even, seen):.3f}, by track {off(A, got, (angle[:, None] <= grid).mean(0)):.3f}")


# ---------------------------------------------------------------- tables that can be committed


def text(path, mode):
    if mode == "r":
        return gzip.open(path, "rt", newline="")
    raw = path.open("wb")  # no name and no time in the head, so equal tables are equal files
    return io.TextIOWrapper(gzip.GzipFile("", "wb", 9, raw, 0), newline="")


def write(path, head, rows):
    with text(path, "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(f"{path.name}: {path.stat().st_size / 1e6:.2f} MB")


def pack(z, path, sizes):
    """One row for a file, a layout and a size: the score at the 25 slides, in hundredths."""
    use = [n for n, s in enumerate(z["sizes"]) if sizes is None or s in sizes]
    if len(use) != len(sizes or z["sizes"]) or not str(z["what"]).startswith("push:"):
        raise SystemExit("not a run of pushes, or a size is not in it")
    head = [f"what={z['what']}", "layout", "size", "minutes", "information", *(f"s{n}" for n in range(SLIDES))]
    x = np.rint(z["sums"][..., SCORE] * UNIT).astype(int)
    info, many = np.rint(z["sums"][..., 0, INFO] * UNIT).astype(int), np.rint(z["sums"][..., 0, MANY]).astype(int)
    write(path, head, (
        [int(i), layout, z["sizes"][n], int(many[row, layout, n]), int(info[row, layout, n]), *x[row, layout, n].tolist()]
        for n in use for row, i in enumerate(z["unit"][:, 1]) for layout in range(x.shape[1])
    ))


def never(path, runs):
    """One row for a data set of never-met whales and an encounter: its score, and the mean and variance of what a comparison
    set gives it, exactly, since that set takes one of the 25 slides of each file at random."""
    out = []
    for z in runs:
        assert str(z["what"]) == "never"
        x, v, f = z["sums"][:, 0, 0], z["unit"][:, 0], z["unit"][:, 1]
        for w in np.unique(v):
            for e in np.unique(z["met"][f[v == w]]):
                i = (v == w) & (z["met"][f] == e)
                s = x[i][..., SCORE]
                out.append([int(w), str(z["side"][f[i][0]]), int(e), int(i.sum()), int(x[i, 0, MANY].sum()), *(f"{q:.5f}" for q in (x[i, 0, INFO].sum(), s[:, 0].sum(), s.mean(1).sum(), s.var(1).sum()))])
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("set", "half", "encounter", "files", "minutes", "information", "score", "mean", "variance"))
        w.writerows(out)


def recount(path):
    """The gate once more from the table alone, with a normal curve in place of drawn comparison sets."""
    from scipy.stats import norm

    with path.open(newline="") as f:
        x = np.array([[ord(r["half"]), *(float(r[k]) for k in ("set", "score", "mean", "variance"))] for r in csv.DictReader(f)])
    for half in ("A", "B", "AB"):
        y = x[np.isin(x[:, 0], [ord(h) for h in half])]
        by = np.array([y[y[:, 1] == v, 2:].sum(0) for v in np.unique(y[:, 1])])
        p = norm.sf((by[:, 0] - by[:, 1]) / np.sqrt(by[:, 2]))
        print(f"half {half}: {(p <= 0.05).sum()} of {len(p)} sets with p <= 0.05, smallest p {p.min():.4f}")


def files_of(files):
    """What aeon_coupling_lag.py knows of the development files, from the list alone."""
    import aeon_coupling as ac
    from aeon_coupling_score import encounters

    with files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "dev" and r["species"] != "thin"]
    day = np.array([ac.date(r) for r in rows])
    names, at = np.unique(day, return_inverse=True)
    return {"met": encounters(names)[at], "date": day, "many": np.array([int(r["ordered_pairs"]) for r in rows])}


def unpack(path):
    with text(path, "r") as f:
        r = csv.reader(f)
        what = next(r)[0][5:]
        x = np.array([[float(v) for v in row] for row in r])
    sizes, layouts = np.unique(x[:, 2]), int(x[:, 1].max()) + 1
    at = x[: len(x) // len(sizes) : layouts, 0].astype(int)
    x = x.reshape(len(sizes), len(at), layouts, -1)
    if not ((x[..., 0] == at[:, None]).all() and (x[..., 1] == np.arange(layouts)).all() and (x[..., 2] == sizes[:, None, None]).all()):
        raise SystemExit(f"{path.name} is not in order")
    sums = np.zeros((len(at), layouts, len(sizes), SLIDES, 4))
    sums[..., SCORE] = np.moveaxis(x[..., 5:], 0, 2) / UNIT
    sums[..., 0, INFO], sums[..., 0, MANY] = np.moveaxis(x[..., 4], 0, 2) / UNIT, np.moveaxis(x[..., 3], 0, 2)
    return {"sums": sums, "unit": np.column_stack([at * 0, at, at]), "sizes": sizes, "what": what}


SOUND = ("pair", "date", "side", "whale", "size", "in_sound", "score", "excess", "information", "minutes", "square", "its_information")


def rows(path, controls):
    """The rows and facts of aeon_coupling_control.py. Two tables in one: first the sums, then clicks laid and found."""
    z = [load(p) for p in controls]
    body = [[*map(int, r[:4]), r[4], int(r[5]), *(f"{v:.6g}" for v in r[6:])] for q in z for r in q["rows"]]
    facts = [["clicks", *(f"{v:g}" for v in r)] for q in z for r in q["facts"]]
    write(path, SOUND, [["used", sum(int(q["used"]) for q in z)], *body, *facts])


def rows_back(path):
    with text(path, "r") as f:
        r = list(csv.reader(f))[1:]
    of = lambda t: np.array([[float(v) for v in q[t:]] for q in r[1:] if (q[0] == "clicks") == bool(t)])  # noqa: E731
    return {"used": int(r[0][1]), "rows": of(0), "facts": of(1)}


def digests(job):
    """SHA-256 of the numbers of a click table, times in whole samples and all else in millionths: on another machine the last
    bits and the compression of the file may differ, and this does not."""
    path, md5 = job
    with np.load(path) as z:
        c, own = z["c"], str(z["md5"])
    if own != md5:
        raise SystemExit(f"{path.name} was not made from the listed recording")
    whole = np.rint(np.column_stack([c[:, 0] * 16000, c[:, 1:] * 1e6])).astype("<i8")
    return path.stem, len(c), hashlib.sha256(whole.tobytes()).hexdigest()


def sums(folder, files, out, check):
    with files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f)]
    here = [(folder / f"{Path(r['path']).stem}.npz", r["md5"]) for r in rows]
    if check:  # only the tables that are there
        with out.open(newline="") as f:
            want = {r["table"]: r["sha256"] for r in csv.DictReader(f)}
        some = [digests(j) for j in here if j[0].exists()]
        bad = [n for n, _, h in some if want[n] != h]
        if bad or not some:
            raise SystemExit(f"{len(bad)} of {len(some)} tables differ from the list {bad[:3]}")
        return print(f"{len(some)} of {len(want)} listed tables are here and all equal the list")
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("table", "clicks", "sha256"))
        w.writerows(map(digests, here))


def self_test():
    rng = np.random.default_rng(0)
    runs = [{"sums": np.full((400, 12, 2, SLIDES, 6), float(n)), "unit": np.column_stack([np.zeros(400, int), *[np.arange(400)] * 2]), "met": np.arange(400), "side": np.array(["A"] * 400), "date": np.array(["2022-01-01"] * 400), "many": np.ones(400), "sizes": np.array([0.0, 2.1]), "what": f"push:{n}"} for n in range(3)]
    one, many = mix(runs, (0.1, 0.57, 0.33), 1)["sums"], mix(runs, (0.1, 0.57, 0.33), 20)["sums"]
    assert (one == many[:, :12]).all() and many.shape[1] == 240 and np.ptp(many, axis=(2, 3, 4)).max() == 0  # a layout stays whole
    assert np.allclose([(many == n).mean() for n in range(3)], (0.1, 0.57, 0.33), atol=0.01)
    try:
        mix([runs[0], {**runs[1], "many": np.zeros(400)}], (0.5, 0.5), 1)
        raise AssertionError("runs of different files were mixed")
    except SystemExit:
        pass
    tops = [{**r, "sums": r["sums"] * (np.arange(SLIDES) == 0)[:, None], "what": n} for n, r in enumerate(runs)]  # a push of 0, 1 or 2 a file
    with contextlib.redirect_stdout(io.StringIO()):
        first, x = luck([*tops, tops[1]], (0.1, 0.57, 0.33), range(5))
    of = mix(runs, (0.1, 0.57, 0.33), 1)["sums"][:, :, 0, 0, 0]  # the same draw as --mix --copies 1
    assert np.allclose(first, [of.sum() / 12 * 0.96, np.minimum(of, 1).sum() / 12 * 0.96]) and (x[:, 0] > x[:, 1]).all()
    with tempfile.TemporaryDirectory() as folder:
        z = {**runs[0], "sums": rng.normal(size=(400, 12, 2, SLIDES, 6))}
        pack(z, Path(folder) / "t.csv.gz", None)
        back = unpack(Path(folder) / "t.csv.gz")
        assert np.abs(back["sums"][..., SCORE] - z["sums"][..., SCORE]).max() <= 0.5 / UNIT + 1e-9
        assert (back["unit"] == z["unit"]).all() and back["what"] == z["what"]
        z = {**runs[0], "what": "never", "met": np.arange(400) // 100, "sums": rng.normal(size=(400, 1, 1, SLIDES, 6))}
        never(Path(folder) / "n.csv", [z])
        with (Path(folder) / "n.csv").open() as f:
            r = list(csv.DictReader(f))
        assert len(r) == 4 and abs(float(r[1]["score"]) - z["sums"][100:200, 0, 0, 0, SCORE].sum()) < 1e-5
        a = {"rows": rng.integers(0, 9, (5, 12)).astype(float), "facts": rng.integers(0, 9, (3, 4)).astype(float), "used": 4}
        np.savez(Path(folder) / "c.npz", **a)
        rows(Path(folder) / "s.csv.gz", [Path(folder) / "c.npz"])
        assert all(np.array_equal(v, a[k]) for k, v in rows_back(Path(folder) / "s.csv.gz").items())
    time, error = np.full(4000, 170.0), np.zeros(4000)  # at 90 degrees 170 m are 9.6 degrees seen from 1 km
    assert abs(turned(1, 1, 1.0, time, error, rng, 1).max() - np.degrees(np.arctan(0.17))) < 0.01
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for step, many in (("join", "+"), ("mix", "+"), ("luck", "+"), ("turns", 3), ("fit", 1), ("pack", 2), ("unpack", 2), ("never", "+"), ("recount", 1), ("rows", "+"), ("rows-back", 2), ("sums", 3)):
        ap.add_argument(f"--{step}", nargs=many, type=Path)
    ap.add_argument("--files", type=Path, help="with --unpack: the list of files")
    ap.add_argument("--shares", type=float, nargs="+", help="with --mix: share of files for each run; with --luck: the last share is that of each of the last two tables")
    ap.add_argument("--copies", type=int, default=20, help="with --mix: draws of the range for every layout; 1 is the first version")
    ap.add_argument("--sizes", type=float, nargs="+")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--check", action="store_true", help="with --sums: compare the tables that are there with the list")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        self_test()
    elif a.join:
        np.savez_compressed(a.join[0], **join(a.join[1:]))
    elif a.mix:
        np.savez(a.mix[0], **mix([load(p) for p in a.mix[1:]], a.shares, a.copies))
    elif a.luck:
        if not a.shares or len(a.luck) != len(a.shares) + 1:
            ap.error("--luck needs one table more than shares")
        luck([unpack(p) for p in a.luck], a.shares)
    elif a.turns:
        turns(*a.turns, a.procs)
    elif a.fit:
        fit(a.fit[0])
    elif a.pack:
        pack(load(a.pack[0]), a.pack[1], a.sizes)
    elif a.unpack:
        np.savez(a.unpack[1], **unpack(a.unpack[0]), **files_of(a.files), var=6.0)
    elif a.never:
        never(a.never[0], [load(p) for p in a.never[1:]])
    elif a.recount:
        recount(a.recount[0])
    elif a.rows:
        rows(a.rows[0], a.rows[1:])
    elif a.rows_back:
        np.savez(a.rows_back[1], **rows_back(a.rows_back[0]))
    elif a.sums:
        sums(*a.sums, a.check)


if __name__ == "__main__":
    main()
