"""Optional T-358 downloads. Reuse the repository's verified ZIP reader."""
import argparse
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
FETCH = run_path(str(HERE / "lead-runs" / "fetch.py"))


def inputs(root):
    yield (root / "vachon.xlsx", "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
           "https://ndownloader.figshare.com/files/35056751", None)
    for job in FETCH["jobs"](root, ["tables", "sensors"]):
        path = job[0]
        if path.parent.name in ("S01", "S19A") or (
            path.parent.name == "S06" and path.name[5:9] in
            ("106a", "114b", "061b", "078a", "085a", "103a")
        ):
            yield job
    # Two views absent from lead-runs/motion.tsv. Compressed member ranges in S06 v2.
    hashes = {p: h for h, p in (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())}
    for name, uid, span in [
        ("sw14_119bprh10.mat", "aee25f53-1201-420d-abaf-8125b012f5c8", (52236160, 626995915, 676034664)),
        ("sw15_090bprh10.mat", "47108743-c5e1-4ebc-a4c4-f35ef2bf8df0", (46236544, 400662416, 443835713)),
    ]:
        url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{uid}/file_downloaded"
        yield (root / "S06" / name, hashes["S06/" + name], url, span)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root.resolve()
    if root.is_relative_to(HERE.parent):
        parser.error("Choose an input directory outside the repository.")
    root.mkdir(parents=True, exist_ok=True)
    for job in inputs(root):
        FETCH["obtain"](job)
