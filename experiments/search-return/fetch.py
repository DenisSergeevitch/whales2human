"""Fetch T-496 originals outside the checkout, or verify existing files."""
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def curl(url, *args):
    result = subprocess.run(["curl", "-fsSL", "--retry", "3", "--retry-all-errors",
                             "--speed-time", "60", "--speed-limit", "1024", *args, url],
                            stdout=subprocess.PIPE)
    if result.returncode:
        raise SystemExit("Download failed. Check archive availability and retry.")
    return result.stdout


def links():
    source = "https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/"
    text = curl(source + "f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd")
    # Parse only the published link. Do not run the R code.
    link, = re.findall(r'https://www\.dropbox\.com/scl/fi/\w+/clall\.txt\?rlkey=\w+&dl=0',
                       text.decode())
    api = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files"
    index = json.loads(curl(api+"?folder_id=root&version=2"))
    ids = {r["filename"]: r["id"] for r in index}
    return link[:-1]+"1", api, ids


def main(root):
    here = Path(__file__).resolve()
    if root.resolve().is_relative_to(here.parents[2]):
        raise SystemExit("Choose a directory outside the checkout")
    (root/"S06").mkdir(exist_ok=True, parents=True)
    pins = [line.split() for line in here.with_name("files.sha256").read_text().splitlines()]
    urls = links() if any(not (root/name).exists() for _, name in pins) else None

    def verify(pin):
        digest, name = pin
        path = root/name
        part = path.with_name(path.name+".part")
        if not path.exists():
            url, api, ids = urls
            if name != "clall.txt":
                url = json.loads(curl(api+"/"+ids[path.name]+"/file_downloaded?version=2"))["url"]
            curl(url, "-C", "-", "-o", str(part))
        with (path if path.exists() else part).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError("Check version or incomplete download of "+name)
        if not path.exists():
            part.rename(path)
        print(name, "verified", flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(verify, pins))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
