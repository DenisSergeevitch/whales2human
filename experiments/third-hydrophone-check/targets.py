"""Post hoc only. Which previous minutes most warrant a third observer?"""

import csv
import hashlib
from pathlib import Path
import sys


def table(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    index = {r["utc"]: r for r in rows}
    assert len(rows) == len(index)
    return index


short, pulse, echo, joint = [
    table(Path(p), pin)
    for p, pin in zip(
        sys.argv[1:],
        [
            "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4",
            "30fcb407b2b43c8c066fe14ebda91fd8b43707706cf777e535a42f9ce70ae1f7",
            "4f9f0aa9d0d001030235a137f3d5fb6dd5622b5d9b575e7a6281b1b7a5d978ef",
            "1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1",
        ],
        strict=True,
    )
]
assert len(short) == 17
print(
    "utc,reciprocal_pulse,joint280,joint89,old_depth_order,echo_pairs,alternative_original_choices"
)
for t, r in sorted(short.items()):
    p = pulse[t]
    assert joint[t]["panel"] == "short" and p["short"] == echo[t]["short"] == "1"
    reciprocal = int(p["pulseAB"] == p["pulseBA"] == "1") if p["ok"] == "1" else ""
    print(
        t,
        reciprocal,
        joint[t]["L280"],
        joint[t]["L89"],
        r["depth_order_pass"],
        echo[t]["n"],
        r["multiple_original_choices"],
        sep=",",
    )
