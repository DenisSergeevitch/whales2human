"""Reproduce the masked 3x6 questions from the verified 3x3 bank."""

import csv
import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np


def h(s):
    return hashlib.sha256(s.encode("ascii")).digest()


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build(src, out):
    src, out = Path(src), Path(out)
    ref = Path(__file__).resolve().parents[1] / "episode-or-pulse"
    for line in (ref / "stages.sha256").read_text().splitlines():
        digest, name = line.split()
        if name != "reader.tsv" and sha(src / name) != digest:
            raise ValueError(f"{name} changed, check the input version")
    with (src / "key.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    data = np.load(src / "packets.npy", allow_pickle=False, mmap_mode="r")
    assert len(rows) == 1040 and data.shape == (1040, 2, 3, 256, 4)
    qs = []

    def key(a):
        return int(a["case"]), a["link"], int(a["u"])

    for (case, link, u), entries in itertools.groupby(sorted(rows, key=key), key=key):
        r, s = sorted(entries, key=lambda a: a["v"] != a["u"])
        assert r["v"] == r["u"] == s["u"] and s["v"] != r["u"]
        assert all(r[k] == s[k] for k in ("day", "file", "label", "adjacent", "i", "j"))
        i, j = int(r["row"]), int(s["row"])
        assert np.array_equal(data[i, 0], data[j, 0])
        tag = f"{case}|{link}|{u}"
        perm = sorted(range(6), key=lambda k: h(f"pool-v1|{tag}|{k}"))
        a = "".join(str(perm.index(int(k))) for k in r["want"])
        b = "".join(str(perm.index(3 + int(k))) for k in s["want"])
        assert sorted(a + b) == list("012345")
        meta = (
            case,
            r["label"],
            r["day"],
            r["file"],
            r["adjacent"],
            link,
            u,
            i,
            j,
            "".join(map(str, perm)),
            a,
            b,
        )
        qs.append((h(f"question-v1|{tag}"), meta))
    assert len(qs) == 520 and len({q[0] for q in qs}) == 520
    out.mkdir(exist_ok=True, parents=True)
    bank = np.lib.format.open_memmap(
        out / "masked.npy", mode="w+", dtype="<f8", shape=(520, 9, 256, 4)
    )
    with (out / "answers.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "row",
                "case",
                "label",
                "day",
                "file",
                "adjacent",
                "link",
                "u",
                "self",
                "other",
                "perm",
                "assigned",
                "swapped",
            ]
        )
        for n, (_, meta) in enumerate(sorted(qs)):
            i, j, seq = meta[-5:-2]
            bank[n, :3] = data[i, 0]
            y = np.concatenate((data[i, 1], data[j, 1]))
            bank[n, 3:] = y[list(map(int, seq))]
            w.writerow((n, *meta))
    bank.flush()
    for name in ("masked.npy", "answers.tsv"):
        print(sha(out / name), name, sep="  ")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python make_pool.py GROUPED_BANK SCRATCH")
    build(*sys.argv[1:])
