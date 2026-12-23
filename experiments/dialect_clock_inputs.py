"""Optional T-611 input fetch. Reuse the repository's verified S06 ZIP reader."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
DEPTH = run_path(str(HERE / "clan_depth_inputs.py"))
FETCH = DEPTH["FETCH"]


def inputs(root):
    for path, digest, url, span in DEPTH["inputs"](root):
        if path.parent == root / "S19A":
            # This source contains the full table, despite its local alias in T-358.
            yield root / "retag.csv", digest, url, span
        elif path.parent in (root / "S01", root / "S06"):
            yield path, digest, url, span
    for job in FETCH["jobs"](root, ["more", "sensors"]):
        path = job[0]
        if path.name == "DominicaCodas.csv" or (
            path.parent.name == "S06" and path.name[5:9] in ("091b", "097a", "100b", "133b", "134a")
        ):
            yield job

    pins = {}
    for manifest in ("inputs.sha256", "recipient/inputs.sha256"):
        for line in (HERE / manifest).read_text(encoding="utf8").splitlines():
            digest, name = line.split()
            pins[name] = digest
    table = "S02/pacific_coda_data.csv"
    yield root / table, pins[table], "https://osf.io/download/9hwmj/?version=2", None
    # The one remaining S06 v2 member. Size in bytes and inclusive archive range.
    name = "S06/sw16_115bprh10.mat"
    uid = "92ff96cd-594c-4ec4-a3cd-61081fb17c0f"
    url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
    yield root / name, pins[name], url, (12153984, 773866438, 785302192)


def download(url, cap, extra=()):
    # Retry smaller ranges independently on slow connections, keeping the
    # shared reader's checks of the ZIP header, member size limit and digest.
    fetch = FETCH["download"]
    if not extra or extra[0] != "--range":
        return fetch(url, cap, extra)
    lo, hi = map(int, extra[1].split("-"))
    if hi - lo + 1 != cap:
        raise ValueError("Unexpected archive range")
    step = 8 * 1024 * 1024
    pieces = []
    for start in range(lo, hi + 1, step):
        end = min(start + step - 1, hi)
        piece = fetch(url, end - start + 1, ("--range", f"{start}-{end}"))
        if len(piece) != end - start + 1:
            raise ValueError("Incomplete archive range")
        pieces.append(piece)
    return b"".join(pieces)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root.resolve()
    if root.is_relative_to(HERE.parent):
        parser.error("Choose an input directory outside the repository.")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(partial(FETCH["obtain"], download=download), inputs(root)))
