"""Optionally fetch the 17 pinned T-392 inputs outside the checkout."""

import hashlib
import sys
from pathlib import Path

import requests


def main(folder):
    experiments = Path(__file__).resolve().parents[1]
    if folder.is_relative_to(experiments.parent):
        raise ValueError("Choose a directory outside the checkout")
    tags = "106a 114b 119b 061b 078a 085a 090b 091a 097a 100a 115b 133b 134a 103a".split()
    sha = {"S01/ornaments.p": "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"}
    for manifest in ("inputs.sha256", "recipient-pace.sha256"):
        for line in (experiments / manifest).read_text().splitlines():
            digest, name = line.split()
            sha[name] = digest
    raw = "https://raw.githubusercontent.com/"
    ceti = raw + "Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/"
    alt = (raw + "MaorAssayag/coda-sequences-relations-and-prediction/"
           "aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/")
    names = ["S01/sperm-whale-dialogues.csv", "S01/ornaments.p",
             "S14/dswp-2014-2016-retagged-maor-2025.csv"]
    for tag in tags:
        name, = [f for f in sha if f.startswith("S06/") and f"_{tag}prh" in f]
        names.append(name)

    archive = "https://data.mendeley.com/"
    links = {}
    for name in names:
        dest = folder / name
        if not dest.resolve().is_relative_to(folder):
            raise ValueError(f"Outside the input directory: {name}")
        exists = dest.exists()
        if exists:
            data = dest.read_bytes()
        else:
            if name.startswith("S06/"):
                if not links:
                    endpoint = archive + "public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
                    with requests.get(endpoint, timeout=60) as stream:
                        stream.raise_for_status()
                        links = {f["filename"]: f["content_details"]["download_url"]
                                 for f in stream.json()}
                url = links[dest.name]
                if not url.startswith(archive + "public-files/datasets/msvscjgtfp/"):
                    raise ValueError("Check Mendeley v2 download links")
            else:
                url = (ceti if name.startswith("S01/") else alt) + dest.name
            with requests.get(url, timeout=180) as stream:
                stream.raise_for_status()
                data = stream.content
        if hashlib.sha256(data).hexdigest() != sha[name]:
            raise ValueError(f"Unexpected bytes in {name}")
        if not exists:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(data)
        print("verified" if exists else "saved", name, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser().resolve())
