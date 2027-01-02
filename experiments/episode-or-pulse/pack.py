"""Save a masked bank and a separate rejoining key in local scratch space."""

import csv
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import select_pairs


def main(base, tables, flac, d):
    roster, samples, orders = select_pairs.build(base, tables, flac)
    tasks = []
    for number, (label, day, block, i, j, adjacent) in enumerate(roster, 1):
        for link in ("AC", "BD", "AB", "CD"):
            for u, v in itertools.product((i, j), repeat=2):
                k, l = (u, link[0]), (v, link[1])
                expected = "".join(str(orders[l].index(a)) for a in orders[k])
                sig = hashlib.sha256(
                    f"paired|{number}|{link}|{u}|{v}".encode()
                ).digest()
                tasks.append(
                    (
                        sig,
                        (
                            number,
                            label,
                            day,
                            block,
                            adjacent,
                            i,
                            j,
                            link,
                            u,
                            v,
                            expected,
                        ),
                        k,
                        l,
                    )
                )
    tasks.sort()
    assert len(tasks) == 65 * 4 * 4 and len({q[0] for q in tasks}) == len(tasks)
    d.mkdir(exist_ok=True, parents=True)
    b = np.lib.format.open_memmap(
        d / "packets.npy", mode="w+", shape=(len(tasks), 2, 3, 256, 4), dtype="<f8"
    )
    with (d / "key.tsv").open("w", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "row",
                "case",
                "label",
                "day",
                "file",
                "adjacent",
                "i",
                "j",
                "link",
                "u",
                "v",
                "want",
            ]
        )
        for n, (_, meta, k, l) in enumerate(tasks):
            writer.writerow((n, *meta))
            b[n, 0] = samples[k]
            b[n, 1] = samples[l]
    b.flush()
    del b
    for name in ("key.tsv", "packets.npy"):
        with (d / name).open("rb") as f:
            print(hashlib.file_digest(f, "sha256").hexdigest(), name)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
