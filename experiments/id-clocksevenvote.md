# The ambiguity veto agrees with exhaustive minute subsets

[Plan](id-clocksevenvote-plan.md) · [Test](id_clocksevenvote.py) · [Voting implementation](id_clockseven.py)

All **2,063 synthetic cases** matched on peak support, smallest winning lower edge and ambiguity veto. Each case used three representations of the same origins, giving 6,189 comparisons. The test compares a set, a list and a reversed list followed by the original, checking order and repeated indices.

| Cases | Number | At least three separated minutes | Vetoed |
|---|---:|---:|---:|
| Fixed | 15 | 11 | 4 |
| Generated | 2,048 | 962 | 249 |

The reference enumerates all subsets of the X minute numbers inside each observed lag band. It tests every pair of qualifying lower edges for the veto. Exactly two seconds counts inside the band and does not trigger a veto. Moving just beyond two seconds separates the bands. A remote three-minute band can veto a four-minute winner, while a two-minute band cannot.

These checks assume nonnegative elapsed times on each list. They allow negative differences between lists. The test starts from supplied origin pairs and checks only voting. It cannot validate the origin search, the sensitivity of the threshold or independence of observed trains.

Run `python3 -IB experiments/id_clocksevenvote.py` with Python 3.11 and NumPy. An optional first argument points to the voting script with its sibling helpers. The tested script SHA-256 was `a67f96e70315686f90e0b6d859622926500c79f14afdbeae6ab2b63ae74abe18`. No source recordings, compiler or planted clocks are needed.
