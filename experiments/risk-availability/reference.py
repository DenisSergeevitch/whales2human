"""Check all rows against the three pinned upstream programs. Offline."""

import runpy
import sys
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import issue, train_fn
from samples import ALTERNATE, DAYS, LATER, prepare
from transport import fit_weights

SHA = {
    "third_click.py": "5c79b0ff88474fdea353650484e468c001230f153dc04029af4e3641ea5256cd",
    "timing_risk.py": "87e16cd517c0905722bfc43a5037236ef97a0ccea57863a8fc29dc69338922f0",
    "risk_bound.py": "48afc259a1143c5de0d33a8612ad4dbeaa0c7f9118126459bc1ec41d5dd0f782",
}


def compare(data, root):
    early, later, alt, folds = prepare(data)
    with TemporaryDirectory() as d:
        for name, digest in SHA.items():
            raw = (root / "experiments" / name).read_bytes()
            if sha256(raw).hexdigest() != digest:
                raise ValueError("Unexpected source: " + name)
            (Path(d) / name).write_bytes(raw)
        parent, t156, t932 = [runpy.run_path(str(Path(d) / name)) for name in SHA]

        def extract(tags):
            parent["DAYS"].clear()
            parent["DAYS"].update({**DAYS, **tags})
            with redirect_stdout(StringIO()):
                a = parent["read"](data)
                return parent["opportunities"]({key: v for key, v in a.items() if key[:6] in tags})

        def check(rows, queries, ref, compare156=False):
            upstream = t932["issue"](queries, ref)
            assert len(upstream) == len(rows)
            for q, r in zip(queries, rows, strict=True):
                assert r.q.src == q.b.row
                s = upstream[r.q.src]
                assert (r.y, r.z, r.p, r.n(r.z), r.d(r.z)) == (
                    s["y"],
                    s["z"],
                    s["p"],
                    s["n"],
                    s["d"],
                )
                assert r.q.clear == q.clear() and r.q.feat == q.features()
                assert r.q.now == q.b.start + q.b.gaps[0] and r.q.raw == q.a.start + sum(
                    q.a.gaps[:2]
                )
                for z in (0, 1):
                    assert (r.e - r.adjust(z)) ** 2 == s["losses"][z]
                if compare156:
                    z, y, p, risks = t156["estimate"](q, queries)
                    assert (z, y) == (r.z, r.y) and abs(r.p - p) < 1e-14
                    assert all(
                        abs(float(r.p + r.adjust(f)) - prob) < 1e-14 for f, prob in enumerate(risks)
                    )
            _, rot = issue(rows, train_fn(rows, "plain"))
            assert all(u == upstream[r.q.src]["shift"] for r, u in zip(rows, rot, strict=True))
            assert fit_weights(rows)[0] == t932["bound"](list(upstream.values()), ("z", "n"))
            assert fit_weights(rows, None, True)[0] == t932["bound"](
                list(upstream.values()), ("day", "z", "n")
            )

        bank = extract(DAYS)
        check(early, bank, None, True)
        for day, rows in folds.items():
            check(rows, [q for q in bank if q.day != day], None)
        for tags, panel in [(LATER, later), (ALTERNATE, alt)]:
            check(panel, extract(tags), bank)
    print("Matched #156 risks and labels on 509 rows.")
    print("Matched #932 fixed and date-specific bounds and 509 + 133 + 74 + 3054 row checks.")
    print(
        "Compared feature vectors, clocks, events, flags, cell sizes, p, d, both losses and rotations."
    )


if __name__ == "__main__":
    if not (__debug__ and sys.flags.isolated):
        raise SystemExit("Use python -IB")
    compare(Path(sys.argv[1]), Path(__file__).resolve().parents[2])
