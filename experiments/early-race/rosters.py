"""Count every eligible decision, including those with no labelled winner."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reproduce as base


def report(args, root, name):
    from score import P
    base.checked(root / "retagged.csv", name)
    P.HERE = root
    (root / "inputs.sha256").write_text(f"{base.PINS[name]}  retagged.csv\n")
    marks, _ = P.read_s19a(root)
    P.mark_disputed(marks)
    study = P.Study([c for c in marks if c.tag in P.FIRST])
    dates = sorted({k.date for k in study.all})
    assert len(dates) == 13
    for d in [None] + (dates if name in {"original", "both", "s01-time"} else []):
        cases = [k for k in study.all if d is None or k.date == d]
        counts = []
        for joined in (True, False):
            arm = [k for k in cases if bool(k.cue) == joined]
            t = Counter(k.y for k in arm)
            assert set(t) <= {0, 1, None}
            counts.extend([len(arm), t[None], t[0], t[1],
                           sum(k.y == 1 and k.next.t <= k.t + 4 for k in arm)])
        print(name, d or "all", *counts)


if __name__ == "__main__":
    args = base.setup()
    print("version date joined unresolved W C early_C plain unresolved W C early_C")
    with TemporaryDirectory() as tmp:
        path = Path(tmp)
        for key in base.generate(args, path):
            report(args, path, key)
