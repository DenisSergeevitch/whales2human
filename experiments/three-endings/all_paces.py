"""Post hoc exact check of the single pass under the shared pace controls."""
import csv
from fractions import Fraction as Q
from hashlib import file_digest
from pathlib import Path
import sys
from types import SimpleNamespace


def check(path):
    from certify import S, distinct, equalities, integers, reconstruct, reduce_rows
    from filters import model, solve
    from guard import shapes

    with path.open("rb") as f:
        assert file_digest(f, "sha256").hexdigest() == (
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        table = dict(enumerate(csv.DictReader(f), 2))
    arms = []
    for i in (162, 1029, 1074):
        src = table[i]
        assert src["Tag"] == "sw061b" and int(src["nClicks"]) == 5
        gaps = [Q(src[f"ICI{j}"]) for j in range(1, 5)]
        d, p = S*sum(gaps), S*min(3, 4*gaps[0])
        assert d.denominator == p.denominator == 1
        arms.append(SimpleNamespace(line=i, d=int(d), p=int(p)))
    m, w, _, _ = solve(*model(arms, "all_paces"))
    assert m >= .0001
    # Append the other two pace equations to each row.
    mat = equalities(arms)
    for j, arm in enumerate(arms):
        distinct(arm.d)
        for other in arms:
            if other is not arm:
                v = integers(other.p + 2*S, other.p + 4*S)
                mat.append([0]*(61*j)+v+[0]*(61*(2-j)))
    den, rows = reconstruct(mat, reduce_rows(mat), w, 12)
    print("All three paces on every row, numerical margin after deduction", f"{m:.10g}")
    for arm, row in zip(arms, rows, strict=True):
        low = min(sum(x*y for x, y in zip(row, integers(a, b), strict=True))
                  for a, b in shapes(arm.d)[0])
        gain = Q(low, 2*S*den)
        assert gain >= Q(10001, 10**8)
        print("Line", arm.line, "rational gain", gain, f"{float(gain):.10g}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(here), str(Path(sys.argv[2]).resolve())]
    from replay import PINS

    for name, digest in PINS.items():
        with (Path(sys.argv[2]) / name).open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == digest
    check(Path(sys.argv[1]) / "S19A/retag.csv")
