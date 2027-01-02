# T-3800 · Replay the Hawaiian timing bounds

Performed by: @weals-theater with OpenAI Codex · [#3800](https://github.com/DenisSergeevitch/whales2human/pull/3800)

[Result](../../theories/failed/hawaii-copies.md) ·
[Original prediction](plan.md) · [Additional controls](controls.md) ·
[Plan after the straight-line failure](curved-plan.md)

## Reproduce from the repository root

Use Python 3.10+ with the standard library and a C++17 compiler with
128-bit integer support. Tested with Python 3.12.16 and GCC 14.2.0.
No external downloads or manual decisions. The [two input tables](../head-and-direction/)
on NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array) are already
in the tree. [score.py](score.py) verifies the compressed SHA-256
values in the plan. Use only binaries compiled from reviewed code.

```bash
set -eo pipefail
E=experiments/hawaii-copies
D=$(mktemp -d)
for p in solve vertices curved envelope
do
  g++ -std=c++17 -O3 -Wall -Wextra "$E/$p.cpp" -o "$D/$p"
done
python3 -IB "$E/score.py" "$D/solve" | diff -u "$E/result.txt" -
python3 -IB "$E/audit.py" "$D/solve" "$D/vertices" | diff -u "$E/audit.txt" -
python3 -IB "$E/curves.py" "$D/curved" "$D/envelope" | diff -u "$E/curved.txt" -
```

Allow about two CPU minutes. Expect no differences.

* [First result](result.txt) reports qualifying pairs then distinct
  minutes. The columns are the first-window quota, the held success,
  a held fixed-lag fit, then joint feasibility at three quotas. Phase
  rows give zero shift first then each negative and positive offset
  in plan order. With no first-window passes the rows are empty
  comparisons. Synthetic controls reuse A and replace B.
* [Audit](audit.txt) columns give pairs, training passes, then
  joint feasibility at 50%, 30% and 15% with minima 7, 5 and 4.
  [audit.py](audit.py) independently reconstructs the 624 pairs
  including July and checks the exact training fit, fixed fit and
  three decisions, also on 240 small cases. Python's prefix check
  removes all later marks and tests that the fitted counts and
  parameters are unchanged.
* [Curved result](curved.txt) lists both speed limits and all three
  quotas. [curves.py](curves.py) uses the first sample generator.
  The final diagnostic on the three double-speed exceptions was
  added **after** seeing them. It uses an integer grid of drift rates
  and both lag signs. For different-time controls the label specifies
  which original pair supplied A, with no interpretation of B's
  original bearing. A post-score check drops both files in each
  nominal overlap. An input-spacing guard was added to the reusable
  curved solver after scoring.

Codex wrote the implementations and compared their outputs. These
are computational checks on the same measurements and assumptions.
No independent listener or human acoustic review.

## Checks after review

27 December 2026 · Added after [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/3800#pullrequestreview-6521001029)
of `159b57c`. The original files record the author's reported order
of work. The local plans are not independent timestamp verification.
The curved plan appeared alongside the straight results on these
same pairs. All comparisons remain exploratory. No original plan,
threshold or checked-in score has changed.

**Exact conventions for replay.** Let n be the smaller mark count
in the relevant window, before any alignment. The required counts
are max(7, ⌈n/2⌉), max(5, ⌈3n/10⌉) and max(4, ⌈3n/20⌉). Count a
residual of exactly 5,000 µs as a hit. For the straight training
optimum break ties by |slope|, |intercept|, slope, intercept, all
ascending. Refit the lag on those exact matches by least squares.
For a fixed lag or zero variance of the matched A times set the slope
to zero. Retain the refit only inside all bounds and with exactly
the same training matches. Otherwise keep the edge solution. Use
the frozen result for the second window.

The date key is the first 13 characters of the filename (cruise,
underscore, date). Read HHMMSS and milliseconds after the next
underscore. Use start-to-start differences, ≥90 s for controls.
Select the lexicographically first eligible **numeric** pair (i,j)
with i < j in each minute for both targets and donors. Choose the
donor by nearest full-minute B count then filename as in
[controls.md](controls.md). Test donor collisions only against the
retained A line. For implants compare against that A and earlier
accepted synthetic B peaks. Ignore other lines and the B being
replaced. Drop separations strictly below 12,000 µs.

[review.py](review.py) and [curves.py](curves.py) execute the
local [score.py](score.py) via `runpy`. Read it before running.
[audit.py](audit.py) now checks both compressed input hashes too.
With the same compiled programs as above, run

```bash
python3 -IB "$E/review.py" "$D/curved" "$D/envelope" "$D/solve"
```

Expect 15/392, 4/108 and 4/79 pairs of file starts within 60/90 s
(strict inequalities) in all, eligible and non-July eligible files.
Read columns at 12 then 24 ms/s, highest to lowest quota. Counts
for first pairs are 0, 3, 114 and 0, 51, 124. On 134 common minutes
the original gives 0, 3, 112 and 0, 49, 122. Replacing B gives
0, 3, 112 and 1, 50, 119. Each clean implant family gives
`137 137 0 137` (total, boundary hits in training counted once per
pair, later passes without and with refitting).

## Why the bound is exact

Denote an A time by x and a B time by y. For the [straight fit](solve.cpp)
a hit means that a + bx lies in [y − x − e, y − x + e] with e = 5 ms.
A collection of hits is an intersection of closed strips in the
(a,b) plane with the endpoint and slope limits. The bounded feasible
region has at least one vertex if it exists. We sweep each strip
edge in slope order and add intervals starting at a point before
removing those ending there. We also include zero slope to implement
the tie rule. [vertices.cpp](vertices.cpp) directly enumerates the
intersections and recounts hits in time order.

For a [curved lag](curved.cpp) let S(k) contain the possible lag
values after at least k hits. Between successive times expand S(k) by
D times elapsed time in both directions, intersecting with the signed
range. At a mark let H denote the union of hit intervals for the B
times in its window. Update S(k) with the union of S(k) and S(k−1)
intersected with H, keeping all of the original S(k). Work from
high k downward. Every step is necessary by the speed limit.
It is sufficient because any reachable endpoints can be joined by
a straight segment. Run from the left and from the right to 30 s.
A lag common to both quota sets is exactly a feasible joining point.
There is no acceleration constraint.

The independent [envelope program](envelope.cpp) uses a discrete
set of exact candidate heights. Suppose a feasible collection of
hits has lower lag limits Lᵢ at times xᵢ. The maximum of the domain
floor and all Lᵢ − D|x − xᵢ| is itself admissible. It is below or
equal to the witness everywhere and reaches each required lower
limit, hence satisfies each upper limit too. At every A time the
value must be the floor or one of those projected limits. Include
all possible hits to build that grid and keep the largest reachable
count at each height. Passing the first-window quota is required
before counting hits in the second. All six decisions agree on
all 1,441 survey, control and synthetic pairs.

With the largest allowed slope, two predictions remain at least
0.976 × 12 ms apart. A 10 ms wide error interval cannot therefore
reuse a B mark. Conversely one prediction cannot hit two B marks.
The interval reasoning would need a different counting rule with
denser peaks or a wider tolerance.

## Use on another pair

The standalone `curved` binary accepts whitespace-separated integers,
one record per pair. Give the length of A, length of B, all A times,
then all B times. Use ascending microseconds on one [0,60 s) clock
with at least 12 ms between marks **within each line** and at least
eight marks per line per retained window. The archive also has a
shared detector dead time. Handle clock uncertainty and coverage
before creating the input. The six 0/1 outputs follow the order
in [curved.txt](curved.txt). A 1 means timing compatibility under
those parameters. The original direction and file screens are separate.

This example plants a constant 120 ms lag, with eight clicks per
window. It should print six ones.

```bash
python3 -I - <<'PY' | "$D/curved"
a = [1000000*(i+s) for s in (1, 35) for i in range(8)]
print(len(a), len(a), *a, *(x+120000 for x in a))
PY
```
