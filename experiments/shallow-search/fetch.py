"""Get the 11 pinned inputs, storing them outside the checkout."""
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def request(url, *options):
    return subprocess.check_output(["curl", "--disable", "-fsSL", "--proto", "=https",
                                    "--retry", "3", "--retry-all-errors",
                                    "--speed-limit", "1024", "--speed-time", "60",
                                    *options, url])


def main(root):
    here = Path(__file__).resolve()
    if root.resolve().is_relative_to(here.parents[2]):
        raise SystemExit("Choose a data directory outside the repository")
    (root/"S06").mkdir(parents=True, exist_ok=True)
    pins = dict(line.split()[::-1] for line in here.with_name("files.sha256").read_text().splitlines())
    urls = {}
    if not (root/"clall.txt").exists():
        # Extract just the data hyperlink from text. Never run the R notebook.
        text = request("https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/"
                       "f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd")
        link, = re.findall(r"https://www\.dropbox\.com/scl/fi/\w+/clall\.txt\?rlkey=\w+&dl=0",
                           text.decode())
        urls["clall.txt"] = link[:-1]+"1"
    if any(not (root/n).exists() for n in pins if n.startswith("S06/")):
        api = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files"
        for r in json.loads(request(api+"?folder_id=root&version=2")):
            name = "S06/"+r["filename"]
            if name in pins and not (root/name).exists():
                urls[name] = json.loads(request(api+"/"+r["id"]+"/file_downloaded?version=2"))["url"]

    def fetch(name):
        dest = root/name
        path = dest
        if not dest.exists():
            path = dest.with_suffix(dest.suffix+".part")
            request(urls[name], "-o", str(path))
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pins[name]:
                raise ValueError(f"Wrong version or incomplete file for {name}")
        if path != dest:
            path.rename(dest)
        print("verified", name, flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, pins))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
