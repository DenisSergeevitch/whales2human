"""Boundary checks for the phase test. Pass both TSVs to verify the full replay."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from within_gap_phase import MS, Case, Clock, Series, attempt, select


def demo(a, times=(0,100,200,305), extra=(), shift=0):
    b = Series("sw106a", 2, 1, tuple(t*MS for t in times))
    other = Series(b.rec, 3, 2, (50*MS, a*MS+shift))
    return b, Clock((b, other, *extra))


def candidate(a, *args, **kw):
    b, clock = demo(a, *args, **kw)
    return attempt(b, 2, clock)


def test():
    assert candidate(175).gain() == 5
    assert candidate(125).gain() == -5
    assert candidate(150).s() == 0
    assert candidate(102) == candidate(198) == "edge"
    assert candidate(102, shift=1).s() == -1 and candidate(198, shift=-1).s() == 1
    assert candidate(175, extra=(Series("sw106a", 4, 1, (200*MS,)),)) == "crowded"
    assert candidate(155, (0,100,220,330)).s() == -1
    assert candidate(155, (0,100,221,330)) == "irregular"
    b, _ = demo(175, (0,100,200))
    result = list(select([b, Series(b.rec, 3, 2, (50*MS,175*MS))], "S01"))
    assert len(result)==1 and result[0].y is None
    f = candidate(150, (0,100,200,300))
    for t in (-2*MS,2*MS):
        assert f.error("mean",t)==3 and f.error("phase",t)==2
        assert f.error("synthetic",t)==2 and f.error("prior",t)==3
    print("Passed timing, eligibility, missing-outcome and shared-boundary tests.")


def load(path):
    records = {}
    for text in Path(path).read_text().splitlines():
        fields = text.split("\t")
        key = tuple(fields[:2])
        if len(fields)!=15 or key in records:
            raise ValueError(key)
        records[key] = fields
    return records


if __name__ == "__main__":
    test()
    if len(sys.argv)>1:
        left, right = map(load,sys.argv[1:])
        if left != right or not left:
            raise ValueError("Decision lists differ or are empty")
        print("Matched",len(left),"decisions over all 15 fields. Scored",
              sum(r[8]!="NA" for r in left.values()))
