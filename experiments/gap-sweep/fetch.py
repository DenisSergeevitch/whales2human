import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
if root.is_relative_to(Path(__file__).resolve().parents[2]):
    raise ValueError("Choose storage outside the checkout")
(root / "S06").mkdir(parents=True, exist_ok=True)


def read(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", url])


supp = read(
    "https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd"
)
(link,) = re.findall(
    r"https://www.dropbox.com/scl/fi/\w+/clall.txt\?rlkey=\w+&dl=0", supp.decode()
)
api = "https://data.mendeley.com/public-api/datasets/msvscjgtfp/files"
files = json.loads(read(api + "?folder_id=root&version=2"))
ids = {f["filename"]: f["id"] for f in files}
for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
    _, name = line.split()
    path = root / name
    if path.exists():
        continue
    url = link[:-1] + "1"
    if name != "clall.txt":
        url = json.loads(read(f"{api}/{ids[path.name]}/file_downloaded?version=2"))[
            "url"
        ]
    subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "-C", "-", "-o", str(path) + ".part", url],
        check=True,
    )
    Path(str(path) + ".part").rename(path)
