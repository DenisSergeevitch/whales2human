"""Optional network step. Use a private folder outside the repository."""
import concurrent.futures
import sys
import time
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from files import local, selected

BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"


def obtain(row):
    rel = row["file"]
    assert rel.startswith("aeon/audio/") and ".." not in rel
    path = folder / Path(rel).name
    if not path.exists():
        for n in range(3):
            try:
                with urlopen(BASE + rel, timeout=100) as response:
                    size = int(row["bytes"])
                    data = response.read(size + 1)
                    if len(data) != size or sha256(data).hexdigest() != row["sha256"]:
                        raise ValueError(f"{path.name} received {len(data)} bytes, check hash")
                with path.open("xb") as f:
                    f.write(data)
                break
            except OSError:
                if n == 2:
                    raise
                time.sleep(2**n)
    return local(folder, row).name


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(obtain, r) for r in selected()]
        for job in concurrent.futures.as_completed(jobs):
            print(job.result(), flush=True)
