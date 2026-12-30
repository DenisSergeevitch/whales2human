"""Optional acquisition of the two public, pinned inputs. No credentials or R execution."""

from hashlib import file_digest, sha1
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
LINKS = "https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd"
MOVEMENT = "https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata"
SOURCE_BLOB = "a9266164bad0b654e898418ddc45ed483e2b7b89"


def fetch(url, path):
    if '"' in url or any(c.isspace() for c in url) or not url.startswith("https://"):
        raise ValueError("URL format")
    subprocess.run(
        [
            "curl",
            "-q",
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--max-time",
            "600",
            "--retry",
            "2",
            "-o",
            str(path),
            "-K",
            "-",
        ],
        input=('url = "' + url + '"\n').encode("ascii"),
        check=True,
    )


def main(root):
    if root.is_relative_to(HERE.parents[1]) or root.exists():
        raise ValueError("Choose a new directory outside the source tree")
    with TemporaryDirectory(dir=root.parent) as tmp:
        src = Path(tmp) / "source.txt"
        fetch(LINKS, src)
        b = src.read_bytes()
        if sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest() != SOURCE_BLOB:
            raise ValueError("Supplement changed")
        (url,) = re.findall(
            r"https://www\.dropbox\.com/scl/fi/\w+/clall\.txt\?rlkey=\w+&dl=0", b.decode()
        )
        data = Path(tmp) / "inputs"
        table = {"S160W/Supplementary_data.Rdata": MOVEMENT, "S429C/clall.txt": url[:-1] + "1"}
        for row in (HERE.parent / "pressure-time.sha256").read_text().splitlines():
            pin, name = row.split()
            path = data / name
            path.parent.mkdir(parents=True, exist_ok=True)
            fetch(table.pop(name), path)
            with path.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != pin:
                    raise ValueError("Unexpected file " + name)
            print(name, pin, flush=True)
        if table or root.exists():
            raise ValueError("Manifest or destination changed")
        data.rename(root)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("fetch_inputs.py NEW_EXTERNAL_DIRECTORY")
    main(Path(sys.argv[1]).resolve())
