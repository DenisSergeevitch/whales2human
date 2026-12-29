"""Offline replay for the coda ending study.

All prior project files are checked by SHA-256 before executing any of them.
No network, credentials, shell commands or data downloads. Requires a trusted
checkout (or bare Git object store) with the revisions named in pins.json.
"""

from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summary


ROOT = Path(__file__).resolve().parent


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def versioned_files(repo, work, full):
    pins = json.loads((ROOT / "pins.json").read_text())
    count = 0
    for key, pin in pins.items():
        if not full and (
            "pause-prefix/" in key or "missed-codas/" in key or key.endswith("/pool.py")
        ):
            continue
        count += 1
        result = subprocess.run(
            [
                "git",
                "-C",
                str(repo),
                "cat-file",
                "blob",
                pin["commit"] + ":" + pin["path"],
            ],
            check=True,
            capture_output=True,
        )
        if hashlib.sha256(result.stdout).hexdigest() != pin["sha256"]:
            raise ValueError("digest mismatch for " + key)
        target = (work / key).resolve()
        if not target.is_relative_to(work):
            raise ValueError(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(result.stdout)
    return count


def install_inputs(src, data, full):
    """Link only the named files. Check the digest before reading any data."""
    n = 0
    for line in (ROOT / "INPUTS.sha256").read_text().splitlines():
        expected, key = line.split()
        name = Path(key).relative_to("data")
        if not full and (
            name.suffix == ".flac"
            or name.parts[0] not in ("S01", "S04", "S19A", "deployments.csv")
        ):
            continue
        if ".." in name.parts:
            raise ValueError(key)
        target = data / name
        path = (src / name).resolve(strict=True)
        if digest(path) != expected:
            raise ValueError("input digest mismatch for " + key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(path)
        n += 1
    assert n == (57 if full else 33)
    return n


def check_output_path(out, repo, src, root=ROOT):
    if any(out.is_relative_to(p.resolve()) for p in (root.parents[1], repo, src)):
        raise ValueError("Output must be outside the checkout, Git store and inputs")
    if out.exists():
        raise FileExistsError(out)


def run(args):
    if not __debug__:
        raise ValueError("Assertions must be on")
    repo = args.repo.resolve()
    src = args.inputs.resolve()
    out = args.out.resolve()
    check_output_path(out, repo, src)
    if args.full and (not args.rscript or not args.lean_bin):
        raise ValueError("--full requires --rscript and --lean-bin")
    py = Path(sys.executable)
    stats = Path(args.stats_python or py).absolute()
    rpath = args.rscript.absolute() if args.rscript else None
    sdk = args.lean_bin.absolute() if args.lean_bin else None
    stamp = time.monotonic()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="when-done-", dir=out) as tmp:
        work = Path(tmp).resolve()
        data = work / "data"
        bench = work / "bench"
        scratch = work / "tmp"
        scratch.mkdir()
        n = install_inputs(src, data, args.full)
        count = versioned_files(repo, work, args.full)
        print(f"Checked {n} inputs and {count} project files.", flush=True)
        env = {
            "HOME": tmp,
            "TMPDIR": str(scratch) + "/",
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C",
            "OMP_NUM_THREADS": "1",
            "VECLIB_MAXIMUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
        }

        def capture(name, cmd):
            started = time.monotonic()
            result = subprocess.run(
                list(map(str, cmd)),
                check=True,
                cwd=bench,
                env=env,
                stdout=subprocess.PIPE,
            )
            (out / name).write_bytes(result.stdout)
            print(f"{name}    {time.monotonic() - started:.1f} s", flush=True)

        def calc(name, script, *extra, python=py):
            capture(name + ".json", [python, "-IB", ROOT / (script + ".py"), *extra])

        def earlier(name, relative, *extra):
            capture(name, [py, "-IB", bench / "experiments" / relative, data, *extra])

        earlier("2015-standard.txt", "early-arrival/primary.py")
        earlier("2015-forward.txt", "early-arrival/primary.py", "--forward-only")
        gaps = scratch / "gaps.csv"
        extra = scratch / "extra.csv"
        calc(
            "sample",
            "prepare",
            bench,
            data,
            gaps,
            *(() if args.full else ("--labels-only",)),
        )
        calc("transfer", "transfer", bench, data, gaps)
        calc("fixed", "fixed_clock", bench, data, gaps)
        calc(
            "tick_check",
            "tick_check",
            data,
            out / "fixed.json",
            *(("--audio",) if args.full else ()),
        )
        if args.full:
            earlier("replayed.txt", "pause-prefix/run.py")
            assert (out / "replayed.txt").read_bytes() == (
                bench / "experiments/pause-prefix/output.txt"
            ).read_bytes()
            earlier("recheck.txt", "pause-prefix/check.py")
            calc("weights", "baseline", bench, data)
            # This process writes the private event file only under 'scratch'.
            subprocess.run(
                [py, "-IB", bench / "experiments/early-arrival/pool.py", data, scratch],
                cwd=bench,
                check=True,
                env=env,
            )
            cache = scratch / "candidates-private.csv"
            basic = [data, cache, out / "weights.json"]
            calc("grid", "audit", *basic)
            calc("envelope", "envelope", *basic)
            calc("crosscheck", "check", bench, *basic)
            calc("verified", "validate", bench, *basic, out / "envelope.json")
            calc("endpoint", "endpoint", gaps, python=stats)
            calc(
                "archives", "archives", data, gaps, "--local-cache", extra, python=stats
            )
            both = scratch / "joint.csv"
            assert (
                gaps.read_bytes().splitlines()[0] == extra.read_bytes().splitlines()[0]
            )
            both.write_bytes(gaps.read_bytes() + extra.read_bytes().split(b"\n", 1)[1])
            capture("rjoint.csv", [rpath, ROOT / "verify_endpoint.R", both])
            calc("lengths", "local_lengths", gaps, python=stats)
            capture("rlength.csv", [rpath, ROOT / "verify_lengths.R", gaps])
            calc("repaired", "role_grid", data, cache, gaps, out / "transfer.json")
            calc(
                "independent",
                "independent",
                bench,
                data,
                out / "transfer.json",
                cache,
                out / "repaired.json",
            )
            new = [data, cache, gaps, out / "transfer.json"]
            calc("overlap", "overlap", *new)
            calc("witness", "witness", bench, *new)
            calc("interior", "interior", *new)
            calc("box", "probability_box", *new)
            calc("checked_box", "verify_box", bench, *new, out / "box.json")
            calc("stability", "stability", bench, data, gaps, out / "transfer.json")
            calc("stream", "stream", bench, data, gaps, out / "transfer.json")
            calc("algebra", "verify_lean", sdk, "--fresh")
            calc("validation", "audit_results", out)
            calc("five", "challenge", bench, data)

        # Compare only after all estimates have been written.
        actual = summary.aggregate(out, args.full)
        summary.check_tables(actual)
        ref = json.loads((ROOT / "expected.json").read_text())
        if not args.full:
            ref = {k: ref[k] for k in ("all", "omit", "standard", "forward")}
        summary.compare(actual, ref)
        (out / "summary.json").write_text(
            json.dumps(actual, indent=2, allow_nan=False) + "\n"
        )
    print(
        f"PASS. Public estimates match. Total {time.monotonic() - stamp:.1f} s",
        flush=True,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=ROOT.parents[1])
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--stats-python", type=Path)
    ap.add_argument("--rscript", type=Path)
    ap.add_argument("--lean-bin", type=Path)
    run(ap.parse_args())
