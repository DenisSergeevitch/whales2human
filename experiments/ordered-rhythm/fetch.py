import json, concurrent.futures, hashlib, subprocess, sys
from pathlib import Path

root = Path(sys.argv[1])
root.mkdir(exist_ok=True)


def fetch(x):
    p = root / x["filename"]
    if not p.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                x["content_details"]["download_url"].replace(
                    "data.mendeley.com", "elsevier.digitalcommonsdata.com"
                ),
                "-o",
                str(p),
            ],
            check=True,
        )
    assert (
        hashlib.sha256(p.read_bytes()).hexdigest()
        == x["content_details"]["sha256_hash"]
    )
    print(p.name, flush=True)


files = [
    x
    for x in json.load(Path(__file__).with_name("cat.json").open())
    if x["filename"].endswith(("prh10.mat", "prh13.mat"))
    and x["filename"][5:9]
    in "106a 114b 119a 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split()
]
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    list(pool.map(fetch, files))

for filename, url, h in [
    (
        "retag.csv",
        "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv",
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    ),
    (
        "dialogues.csv",
        "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    ),
    (
        "pairs.csv",
        "https://raw.githubusercontent.com/lemonleks/whales2human/687b7040b39ddfaafcff44c9f993b8d835f5032b/tools/coda-pairs.csv",
        "35412c58c9c43d9fd2d93aa51c34b2687f21fbbf893a04aaf59c83aa04f78128",
    ),
]:
    fetch(
        dict(filename=filename, content_details=dict(sha256_hash=h, download_url=url))
    )
