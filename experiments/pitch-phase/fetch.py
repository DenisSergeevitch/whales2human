"""T-408. Optional downloads using the repository's S06 v2 ZIP reader."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from runpy import run_path

EXP = Path(__file__).resolve().parents[1]
FETCH = run_path(str(EXP / "lead-runs" / "fetch.py"))
CSV = "dswp-2014-2016-retagged-maor-2025.csv"
REV = "aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93"


def jobs(root):
    hashes = {Path(p).name: h for file in ("inputs.sha256", "recipient-pace.sha256")
              for h, p in (line.split() for line in (EXP / file).read_text().splitlines())}
    yield (root / CSV, hashes[CSV], "https://raw.githubusercontent.com/MaorAssayag/"
           f"coda-sequences-relations-and-prediction/{REV}/dataset/{CSV}", None)
    for job in FETCH["jobs"](root, ["sensors"]):
        if job[0].name[5:9] in "106a 114b 061b 078a 085a 091a 097a 100b 103a 134a".split():
            yield job
    # Extra MAT members. Bytes on disk after extraction, inclusive ZIP offsets.
    for name, uid, span in [
        ("sw14_119bprh10.mat", "aee25f53-1201-420d-abaf-8125b012f5c8", (52236160, 626995915, 676034664)),
        ("sw15_090bprh10.mat", "47108743-c5e1-4ebc-a4c4-f35ef2bf8df0", (46236544, 400662416, 443835713)),
        ("sw16_115bprh10.mat", "92ff96cd-594c-4ec4-a3cd-61081fb17c0f", (12153984, 773866438, 785302192)),
        ("sw16_133aprh10.mat", "d0af1f15-e019-4f98-baca-01ae7c4bf321", (38356864, 842137832, 877895304)),
    ]:
        url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
        yield root / "S06" / name, hashes[name], url, span


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    folder = parser.parse_args().root.resolve()
    if folder.is_relative_to(EXP.parent):
        parser.error("Choose an input directory outside the repository.")
    folder.mkdir(exist_ok=True, parents=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(FETCH["obtain"], jobs(folder)))
