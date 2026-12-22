"""Download T-238 originals outside the checkout, reusing the #162 archive reader."""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lead-runs"))
import fetch

# Entries missing from the #162 sensor manifest. S06 v2, inclusive ZIP ranges.
EXTRA = {
    "sw14_119bprh10.mat": ("aee25f53-1201-420d-abaf-8125b012f5c8", 52236160, 626995915, 676034664),
    "sw15_078cprh10.mat": ("ada762ea-9210-4f48-af5c-1316204ad967", 56072576, 302494977, 355225601),
    "sw16_133aprh10.mat": ("d0af1f15-e019-4f98-baca-01ae7c4bf321", 38356864, 842137832, 877895304),
}
PAPER = "https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf"


def sources(root, clock):
    files = {"S01": "dialogues.csv", "S19A": "labels.csv"}
    for key, digest, _, url in fetch.manifest("inputs.tsv"):
        if key in files:
            yield root / files[key], digest, url, None
    for job in fetch.jobs(root, {"sensors"}):
        if job[0].name[5:9] in {"114b", "061b", "078a", "085a", "090a", "133b"}:
            yield job
    hashes = {name: h for h, name in (line.split() for line in
              (HERE / "inputs.sha256").read_text().splitlines())}
    hashes["S06/sw16_133aprh10.mat"] = "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"
    for name, (uid, *bounds) in EXTRA.items():
        if "133a" in name and not clock:
            continue
        url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
        yield root / "S06" / name, hashes["S06/" + name], url, bounds
    if clock:
        yield (root / "T18.pdf", "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf",
               PAPER, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--clock", action="store_true", help="also get the paper and adult clock file")
    args = parser.parse_args()
    if args.root.resolve().is_relative_to(HERE.parent):
        parser.error("keep the inputs outside the checkout")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch.obtain, sources(args.root, args.clock)))
