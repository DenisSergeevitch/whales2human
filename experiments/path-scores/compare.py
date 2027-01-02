"""Run from the project root. Optional argument points to the pinned pairs.py."""

from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np


def load(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected revision of {path.name}")
    return runpy.run_path(str(path))


def count(mask):
    return int(np.count_nonzero(mask))


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    fixture = load(
        Path(sys.argv[1]) if len(sys.argv) > 1 else root / "path-pairs/pairs.py",
        "19ca9beeb57f02ac29e99cbc6c10855117ff724b03123e17af5680a377f7a72d",
    )
    test = load(
        root / "echo-filter/check.py",
        "6de70491a54fac3693e6fbc8aa888dff1261980b78239c21763091f5ef09008a",
    )
    arms = {
        "fixed": [8] * 8,
        "ramp": [4, 5, 6, 7, 9, 10, 11, 12],
        "step": [4] * 4 + [12] * 4,
    }
    for arm, delay in arms.items():
        x, y = map(np.stack, zip(*(fixture["snippets"](i, delay) for i in range(96))))
        scores = test["scores"](x, y)
        np.testing.assert_allclose(scores, test["replay"](x, y), rtol=0, atol=1e-10)
        if arm == "fixed":
            cut = np.sort(scores[:32, 1], axis=0)[30]
            print("cuts", cut)
        flags = scores[32:] > cut
        if arm == "fixed":
            baseline = flags.copy()
        print(arm)
        for k, world in enumerate(["copy", "distinct"]):
            f = flags[:, k]
            print(
                world,
                "FIR and correlation",
                f.sum(0),
                "only FIR",
                count(f[:, 0] & ~f[:, 1]),
                "only correlation",
                count(~f[:, 0] & f[:, 1]),
            )
            print("blocks", f.reshape(4, 16, 2).sum(1).tolist())
        print(
            "lost",
            (baseline[:, 0] & ~flags[:, 0]).sum(0),
            "rescued",
            (flags[:, 0] & ~baseline[:, 0]).sum(0),
        )
        loss = baseline[:, 0].astype(int) - flags[:, 0].astype(int)
        delta = loss[:, 0] - loss[:, 1]
        print(
            "net FIR loss minus correlation",
            delta.sum(),
            "omit one",
            delta.sum() - delta.reshape(4, 16).sum(1),
        )
