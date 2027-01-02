import json, struct, subprocess, datetime, concurrent.futures, hashlib
from pathlib import Path


def get(url, *args):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "2", *args, url])


root = "https://elsevier.digitalcommonsdata.com/public-api/datasets/msvscjgtfp/files?folder_id=root&version=2"
data = json.loads(get(root))
pins = Path(__file__).resolve().parents[1] / "vertical.sha256"
assert {
    x["filename"]: x["content_details"]["sha256_hash"]
    for x in data
    if x["filename"].endswith(".wav")
} == {s.split()[1]: s.split()[0] for s in pins.read_text().splitlines() if s.strip()}


def read(x):
    d = x["content_details"]
    h = get(
        "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/"
        + x["id"]
        + "/file_downloaded",
        "--max-filesize",
        "44",
        "-r",
        "0-43",
    )
    assert len(h) == 44 and h[:4] == b"RIFF" and h[36:40] == b"data"
    fmt, ch, hz, rate, align, bits, _, n = struct.unpack("<HHIIHH4sI", h[20:])
    assert (fmt, ch, hz, bits, align, rate, n + 44) == (
        1,
        5,
        288000,
        16,
        10,
        2880000,
        d["size"],
    )
    return (
        datetime.datetime.strptime(x["filename"].split("__")[1], "%Y%m%d_%H%M%S.wav"),
        n / rate,
    )


with concurrent.futures.ThreadPoolExecutor(5) as pool:
    files = sorted(pool.map(read, [x for x in data if x["filename"].endswith(".wav")]))
for (t, n), (u, m) in zip(files, files[1:]):
    assert (u - t).total_seconds() == n
print(
    len(files),
    files[0][0],
    files[-1][0] + datetime.timedelta(seconds=files[-1][1]),
    sum(x[1] for x in files),
)
