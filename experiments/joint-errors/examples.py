"""Reproduce the constructed example and the two public T-3386 summaries."""
import sys
from pathlib import Path
from fractions import Fraction as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import gain, harm

EMPTY = (0, 0, 0)
STRESS = (
    EMPTY, EMPTY, (9, 1, 8),
    (40, 0, 40), (1003, 0, 0), EMPTY,
    (9, 9, 0), EMPTY, (254, 0, 254),
)


def stress():
    print("Constructed example. All differences in percentage points")
    n = sum(cell[0] for cell in STRESS)
    for side in (0, 1):
        answered = sum(row[0] for k, row in enumerate(STRESS) if divmod(k, 3)[side] < 2)
        assert F(answered, n) == F(4, 5)
    print(f"Each answered {answered}/{n}")
    for title, pair in [("A-B error", gain(STRESS)),
                        ("A-B shared error", gain(STRESS, shared=True)),
                        ("B-A false alarms", harm(STRESS, 0)),
                        ("B-A misses", harm(STRESS, 1))]:
        low, high = pair
        print(f"{title}  [{100*float(low.value):.6f}, {100*float(high.value):.6f}]")
    assert gain(STRESS)[0].value == F(32, 1052) > F(2, 100)
    assert harm(STRESS, 0)[1].value < F(1, 100)
    assert harm(STRESS, 1)[1].value == F(1, 2)
    for y in (0, 1003, harm(STRESS, 1)[1].signals[4]):
        difference = F(9, 9+y) - F(1, 1+y)
        assert (difference < F(1, 100)) == (y != 3)
        print(f"  shared signals {y:4d}, excess misses {100*float(difference):.6f}")


def marked(label, n, a, b, losses, gains):
    """Use only the aggregate counts printed in the linked study."""
    common = a - losses
    neither = n - (common + losses + gains)
    assert common + gains == b and min(common, losses, gains, neither) >= 0
    cond = F(neither, n - a)
    base = F(n - b, n)
    extra = F(min(losses, gains), n)
    print(label, "both A-only B-only neither", common, losses, gains, neither)
    print(f"  missed by B after A miss {neither}/{n-a} = {100*float(cond):.3f}%"
          f" vs {n-b}/{n} = {100*float(base):.3f}% overall")
    print(f"  either minus better {min(losses,gains)}/{n} = {100*float(extra):.3f} pp")


def surveys():
    print("\nPublished T-3386 totals. Same marks, different comparisons")
    marked("14 dB original/shifted", 456, 268-13, 268-3, 3, 13)
    marked("equal unmatched original/combined", 456, 257, 262, 2, 7)
    # First ignore the extra date evidence and enumerate from survey totals alone.
    totals = [(422, 253, 257), (34, 4, 5)]
    expected = sum(F((n-a)*(n-b), n) for n, a, b in totals)
    print(f"Product reference within surveys {float(expected):.3f} joint misses")
    print("From survey totals alone: possible PASCAL losses | joint misses CCES PASCAL | conditional miss %")
    for losses in range(3):
        both = []
        for (n, a, b), lost in zip(totals, (2-losses, losses)):
            hit = a - lost
            new = b - hit
            missed = n - a - new
            if min(hit, new, missed, lost) < 0:
                break
            both.append(missed)
        if len(both) == 2:
            assert sum(both) == 192
            c, p = both
            print(f"{losses}  {c}  {p}  {100*c/169:.3f}  {100*p/30:.3f}")
            # Review #4976 identified two distinct CCES loss dates out of two losses.
            if losses == 0:
                supported = c, p
    assert supported == (163, 29)
    c, p = supported
    print(f"With date evidence (CCES losses 2, PASCAL losses 0): {c}/169 and {p}/30")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    stress()
    surveys()
