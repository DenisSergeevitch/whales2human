"""Download the nine pinned input files for T-4091 outside the repository."""

import hashlib
import sys
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
S19 = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
RETAG = ("https://raw.githubusercontent.com/MaorAssayag/"
         "coda-sequences-relations-and-prediction/"
         "aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/")
HOST = "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/"
# Mendeley Data, msvscjgtfp v2. See SOURCES.md, S06.
IDS = {
    "14_119a": "db0de7b4-56c8-41eb-826a-b4d0aa7cbc72",
    "14_119b": "aee25f53-1201-420d-abaf-8125b012f5c8",
    "15_078a": "db5224fd-a9de-4309-a43d-734e19d1a3d3",
    "15_078c": "ada762ea-9210-4f48-af5c-1316204ad967",
    "15_090a": "b3458fd3-b4bd-416a-ac1f-814f1c34def1",
    "15_090b": "47108743-c5e1-4ebc-a4c4-f35ef2bf8df0",
    "15_091a": "f002e98a-51bc-4a7e-adf4-414984bdb90b",
    "15_091b": "d93e9108-2c46-4301-b5cc-4563c22951cf",
}


def fetch(directory):
    pins = dict(s.split()[::-1] for s in
                (ROOT / "experiments/inputs.sha256").read_text().splitlines())
    links = {S19: RETAG + Path(S19).name}
    links.update({f"S06/sw{tag}prh10.mat": HOST + uid + "/file_downloaded"
                  for tag, uid in IDS.items()})
    for key, url in links.items():
        path = (directory / key).resolve()
        if path.is_relative_to(ROOT) or not path.is_relative_to(directory):
            raise ValueError("Choose a data directory outside the repository")
        if path.exists():
            blob = path.read_bytes()
        else:
            with urlopen(Request(url, headers={"User-Agent": "s06-host-check"}), timeout=180) as r:
                blob = r.read(80_000_000)
        if hashlib.sha256(blob).hexdigest() != pins[key]:
            raise ValueError(f"{key} does not match experiments/inputs.sha256")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as file:
                file.write(blob)
        print("Verified", key)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]).resolve())
