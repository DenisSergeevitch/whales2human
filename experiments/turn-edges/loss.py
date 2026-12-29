"""T-4402. Sensitivity to exclusion of both roles after suspected tag loss."""

from decimal import Decimal
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support
import turns
import verify


def check(path):
    panel = turns.Sample(path)
    rows = verify.verified(path, turns.DIGEST)
    chosen = panel.raw[panel.problem]
    late = {x.line for x in chosen if x.at >= 30625}
    assert panel.late < late and len(late) == 59
    (runs, counts, flags), = [(v, c, f) for name, v, c, f
                             in verify.groups(path) if name == "main"]
    # In a time-ordered chain, dropping a suffix only truncates the
    # final part. Check against a fresh cut before chain construction.
    tag, = {rows[i-2]["Tag"].strip() for i in panel.late}
    clipped = []
    for r in runs:
        keep = [i for i in r if (rows[i]["Tag"].strip() != tag or
                Decimal(rows[i]["TsTo"]) < 30625)]
        assert keep == r[:len(keep)]
        if keep:
            clipped.append(keep)

    print("late rows / retained / triples / appearances / lost appearances / net matches")
    for cut, direct in ((panel.late, runs), (late, clipped)):
        panel.late = cut
        chains = panel.chains("main")[0]
        assert direct == [[x.line-2 for x in r] for r in chains]
        s = turns.totals(chains)
        checks = [verify.direct([counts[i] for i in r], int(flags[r[0]]))
                  for r in direct]
        assert sum(v[3] for v in checks) == s["lost"]
        assert sum(v[1]-v[0] for v in checks) == s["boundary"]
        print(len(cut), s["rows"], s["triples"], 2*s["triples"], 2*s["lost"], s["boundary"])
    support.report(panel, "main")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(Path(sys.argv[1]))
