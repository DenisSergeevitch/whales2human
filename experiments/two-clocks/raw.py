"""Read the public T-3326 manifests. Fetch the selected NOAA data outside this tree."""

from pathlib import Path
import argparse
import csv
import hashlib
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent / "ble-missing-middle"
ROOT = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble"


RECS = {384: "BLE2018-384", 705: "BLE2019-705"}
PINS = {
    384: "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
    705: "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
}


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def selected():
    a = [r for r in table(PANEL / "cases.csv") if r["shift"] == "0"]
    b = table(PANEL / "echo-pairs.csv")
    assert len(a) == 24 and len(b) == 134
    return a, b


def verified(folder, fetch=False, extension=None):
    dst = Path(folder).resolve()
    if dst.is_relative_to(HERE.parents[1]):
        raise ValueError("Use a separate data directory")
    if fetch:
        dst.mkdir(exist_ok=True, parents=True)
    rows, controls = selected()
    names = {
        f"AMAR{d}." + r["file" + d] + ".flac" for r in rows + controls for d in ("384", "705")
    }
    if extension is not None:
        names.update(
            f"AMAR{d}." + r["file" + d] + ".flac" for r in extension for d in ("384", "705")
        )
    blocked = {
        r["path"].split("/")[-1]
        for r in table(HERE.parent / "adeon-coupling-files.csv")
        if r["split"] == "held"
    }
    nameset = {}
    for manifest in (PANEL / "audio.sha256", PANEL / "echo.sha256", HERE / "extra.sha256"):
        for line in manifest.read_text().splitlines():
            sha, name = line.split()
            assert re.fullmatch("[0-9a-f]{64}", sha)
            assert nameset.setdefault(name, sha) == sha
    if (
        len(names) != (50 if extension is not None else 42)
        or not names <= nameset.keys()
        or names & blocked
    ):
        raise ValueError("Inventory mismatch")
    total = 0
    for n, name in enumerate(sorted(names), 1):
        m = re.fullmatch(r"AMAR(384|705)\.20191[01]\d{2}T\d{6}Z\.flac", name)
        if not m:
            raise ValueError("Unrecognized filename")
        path = dst / name
        if path.is_symlink():
            raise ValueError("Unsafe destination")
        if not path.exists() and fetch:
            url = f"{ROOT}/adeon_ble_amar{m[1]}.1-2-3-4.16/audio/{name}"
            with tempfile.TemporaryFile() as tmp:
                subprocess.run(
                    [
                        "curl",
                        "--disable",
                        "-fsS",
                        "--max-time",
                        "120",
                        "--max-filesize",
                        "100000000",
                        "--retry",
                        "2",
                        "--proto",
                        "=https",
                        url,
                    ],
                    stdout=tmp,
                    check=True,
                )
                tmp.seek(0)
                body = tmp.read()
            if hashlib.sha256(body).hexdigest() != nameset[name]:
                raise ValueError(f"Wrong release for file {n}")
            with path.open("xb") as out:
                out.write(body)
        with path.open("rb") as fh:
            if hashlib.file_digest(fh, "sha256").hexdigest() != nameset[name]:
                raise ValueError(f"Hash mismatch on file {n}")
        total += path.stat().st_size
        if fetch:
            print("Verified", n, "of", len(names), flush=True)
    print(len(names), "pinned recordings,", total, "bytes")
    return dst


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--fetch", action="store_true")
    args = cli.parse_args()
    verified(args.folder, args.fetch)
