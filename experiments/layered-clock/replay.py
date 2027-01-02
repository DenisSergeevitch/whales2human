"""Run from a checkout or the documented clean export. Keep working files outside it."""

import argparse
import json
from pathlib import Path
import os
import subprocess
import sys
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = {
    "reading.py": "4d5bac5a8f5a4780899f9c15019288d15c66c27e5980607117cc35e0119954f3",
    "directions.py": "07aa715a760df6d9dfc4981370cb3e64ae5a5b26d7cf71ef984c00aafa555611",
    "independent.py": "fd5c2187944fbc992e94f323f163bc96959ae25766c421fe30c4917cbddb8d1e",
    "plan.md": "0b98cb97f6a1c896250584d4982f1653e2636b58892ba7cc9e6dd09ffd25befb",
}


def validate_inputs(base, manifest):
    for name, pin in manifest.items():
        f = base / name
        if sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != pin:
            raise ValueError("Unexpected source version for " + name)


def run(parent, cache, out, network=False, detail=False, lean=None, timing_only=False):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    protected = (ROOT, parent)
    for folder in [out, cache]:
        if any(folder.is_relative_to(x) for x in protected):
            raise ValueError("Choose data and output directories outside the source trees")
    if (
        out.exists()
        or cache.is_relative_to(out)
        or any(out.is_relative_to(cache / k) for k in ("waves", "speaker", "data", "more", "sweep"))
    ):
        raise ValueError("Choose a new output directory separate from the data")
    validate_inputs(parent, PARENT)
    files = {
        name: pin
        for pin, name in (
            s.split("  ", 1) for s in (HERE / "inputs.sha256").read_text().splitlines()
        )
    }
    validate_inputs(ROOT, files)
    out.mkdir(parents=True)
    deps = out / "comparison"
    deps.mkdir()
    # Use precisely these Python modules, with no other files from the PR directory.
    for name in PARENT:
        (deps / name).write_bytes((parent / name).read_bytes())
    validate_inputs(deps, PARENT)
    data, wave, speaker, extra, sweep = [
        cache / x for x in ("data", "waves", "speaker", "more", "sweep")
    ]

    def step(name, *args):
        print("Checking", name, flush=True)
        subprocess.run(
            [sys.executable, "-IB", str(HERE / (name + ".py")), *map(str, args)],
            check=True,
            cwd=out,
        )

    if network:
        step("nav", ROOT, data, deps / "plan.md")
        step("ctd", ROOT, data)
    if network and not timing_only:
        step("slices", deps, data, wave, "--fetch")
        step("calibration_data", speaker, "--fetch")
        step("transfer_data", extra, "--fetch")
        step("sweep_data", sweep, "--fetch")
        step("outside_data", deps, data, wave, "--fetch")

    def same(file, actual):
        reference = json.loads((HERE / "expected" / file).read_bytes())
        if json.loads(actual.read_bytes()) != reference:
            raise ValueError("Aggregate mismatch for " + file)
        print(file, "matched", flush=True)

    same("ctd.json", data / "ctd.json")
    step("study", deps, data, out / "timing.json")
    same("timing.json", out / "timing.json")
    if detail:
        step("audit", deps, data, "--detail")
    if lean:
        step("lean_check", lean)
    if timing_only:
        print("Timing check complete", flush=True)
        return
    table = out / "side-marks.tsv"
    step("export_sides", deps, data, wave, table)
    if table.read_bytes() != (HERE / table.name).read_bytes().replace(b"\r\n", b"\n"):
        raise ValueError("Side measurements differ from the published table")
    step("recount", table)
    if detail:
        step("check_sides", deps, data, wave)
    for name, target, paths in [
        ("acoustic", "waves.json", [deps, data, wave]),
        ("angle", "angles.json", [deps, data, wave]),
        ("rival", "rivals.json", [deps, data, wave]),
        ("intersection", "intersection.json", [deps, data, wave]),
        ("calibration", "calibration.json", [deps, data, wave, speaker]),
        ("front", "front.json", [deps, data, wave, speaker]),
        ("transfer", "transfer.json", [extra, speaker]),
        ("shared", "shared.json", [speaker, extra, sweep]),
        ("outside", "outside.json", [deps, data, wave]),
    ]:
        step(name, *paths, out / target)
        same(target, out / target)
    step("selection", deps, data, wave, out / "selection.json", *(["--verify"] if detail else []))
    same("selection.json", out / "selection.json")
    if detail:
        step("check_audio", deps, data, wave)
        step("check_angle", deps, data, wave)
        step("check_rival", deps, data, wave, out / "rivals.json")
        step("check_calibration", speaker, out / "calibration.json")
        step("check_front", speaker, out / "front.json")
        step("check_transfer", extra, out / "transfer.json")
        step("check_shared", speaker, extra, sweep, out / "shared.json")
        step("check_outside", deps, data, wave, out / "outside.json")
    print("Complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for label in ("parent", "cache", "output"):
        parser.add_argument(label, type=Path)
    parser.add_argument(
        "--fetch", action="store_true", help="Download only the required public chunks"
    )
    parser.add_argument(
        "--timing-only",
        action="store_true",
        help="Navigation only, without audio retrieval or pulse checks",
    )
    parser.add_argument("--detail", action="store_true", help="Run separate numerical audits")
    parser.add_argument(
        "--lean-bin", type=Path, help="Lean 4.33.1 bin directory for a kernel check"
    )
    args = parser.parse_args()
    for key in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "MKL_NUM_THREADS",
    ):
        os.environ[key] = "1"
    run(
        args.parent.resolve(),
        args.cache.resolve(),
        args.output.resolve(),
        args.fetch,
        args.detail,
        args.lean_bin.resolve() if args.lean_bin else None,
        args.timing_only,
    )
