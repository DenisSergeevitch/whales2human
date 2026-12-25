"""Optional T-338 downloads. Use the repository's verified range reader."""
import argparse
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
fetch = runpy.run_path(str(HERE / "lead-runs/fetch.py"))
# The launch manifests already identify the CSV, sheets, FLACs and tag bytes.
hashes = {name: h for file in ("inputs.sha256", "may-audio.sha256")
          for h, name in (line.split() for line in (HERE / file).read_text().splitlines())}
hashes.update({"S04/"+name: h for h, name in
               (line.split() for line in (HERE / "sensor-shape.sha256").read_text().splitlines())})
catalogue = "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv"
pacific = "https://osf.io/download/9hwmj/?version=2"
# Public S04 identifiers for alternate sheets and the audio check.
files = {
    "sw140b_Coda_19.xls": "11uCNIr3LQDI7ya0ketazq1UB9VRq8uBD",
    "sw140b_Coda_21.xls": "1ehTFaGLJ4E_ehJcrbof2nP7MYCv-X1CY",
    "sw140b_Coda_26.xls": "1LJsx3yjueXD6J0oALJSXTpFoSfO3TSwJ",
    "sw140a_Coda_15.flac": "1QkmCfDL35eTLE6vNf59HyI46lxTiWTbp",
    "sw140a_Coda_2.flac": "14Puj-V9z7OmwBRiK4IW4XPVg0OLko64w",
    "sw140b_Coda_11.flac": "1l4s_8KP_ntskbxwYu029oA2hmVgfl2Vf",
    "sw140b_Coda_13.flac": "12bEn3KAViz5NM7mQx03rJUpL6b5i_kyd",
    "sw140b_Coda_19.flac": "1eaZReWQArZxxszkEoo7uT-YPMz7a9DEs",
    "sw140b_Coda_25.flac": "1oJ2PVN5ukJW2kSTtZ0XFgYHnkYQq3ST-",
    "sw143a_Coda_2.flac": "1_SG1s-1u_GVVJLRuPAGsEYn8JLEHvXly",
}


def downloads(root, checks):
    for dest, sha, url, _ in fetch["jobs"](root, ["tables"]):
        if dest.name == "sw103a.csv":
            dest = root / "dswp-2014-2016-retagged-maor-2025.csv"
        yield dest, sha, url, None
    for name, url in [("S01/DominicaCodas.csv", catalogue), ("S02/pacific_coda_data.csv", pacific)]:
        yield root/name, hashes[name], url, None
    for file, code in files.items():
        if checks or file.endswith(".xls"):
            name = "S04/"+file
            url = "https://drive.usercontent.google.com/download?export=download&id="+code
            yield root/name, hashes[name], url, None
    if checks:
        for job in fetch["jobs"](root, ["sensors"]):
            if job[0].name[5:9] in ("114b", "061b", "078a", "085a"):
                yield job
        # Additional tag ranges in the same 3,033,204,681-byte S06 v2 ZIP.
        for name, code, size, start, end in (
            ("sw14_119b", "aee25f53-1201-420d-abaf-8125b012f5c8", 52236160, 626995915, 676034664),
            ("sw15_090b", "47108743-c5e1-4ebc-a4c4-f35ef2bf8df0", 46236544, 400662416, 443835713),
        ):
            file = f"S06/{name}prh10.mat"
            url = f"https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/{code}/file_downloaded"
            yield root/file, hashes[file], url, (size, start, end)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--checks", action="store_true", help="also get six tag files and seven FLACs")
    args = parser.parse_args()
    for item in downloads(args.root, args.checks):
        fetch["obtain"](item)
