# Two local clocks and one ordered triple

T-4014 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4014) ·
[Failed prediction](../../theories/failed/earlier-tag.md)

Performed by: @weals-theater with OpenAI Codex

[First plan](plan.md) · [Before the first score](note.md) ·
[After seeing mark reversals](choice-plan.md) · [All output](result.txt)

## Replay

Use Python 3.12 with NumPy and SciPy. From the repository root
let D point to a directory with S19A/retag.csv and S06/ as in the
[checksum manifest](../heard-call.sha256). The nine files used
end in prh10.mat, with tag names sw14_119a and b, sw15_078a to c,
sw15_090a and b, sw15_091a and b. The program checks the manifest,
the linked and wear tables and every file used.

```sh
python3 -IB experiments/earlier-tag/examples.py
python3 -IB experiments/earlier-tag/score.py "$D"
python3 -IB experiments/earlier-tag/choice.py "$D"
```

[Examples](examples.py) use no data. [Scoring](score.py) starts
from Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging at aab40e2 and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 (CC BY 4.0), Dominica Sperm Whale Project fieldwork. Link only
for the retagged CSV, no source rows or movements included here.
S01, S19A and S06 overlap. These encounters have been analyzed before.
[@lemonleks' T-3074](../../tools/coda-pairs.md) supplies duplicate
links, [@yesetsissenov's S1821W](../../SOURCES.md#s1821w-wear-estimates)
supplies estimates of wear. Use nominal local time with the
discontinuity exclusions in the [plan](plan.md). The positions
of the sensors relative to the animals are uncertain.

Of 461 links exclude 10 without both sensor files in the manifest,
six repeated endpoints within a tag pair and 12 invalid rows. The
433 surviving links form 43 lists. Of 348 triples, 160 fail the
spacing test. All 188 remaining pass time and energy checks. Right
and left refer to the catalogue columns and have no anatomical meaning.
The nine energy centers span 0.8 seconds with samples from one step
before to one step after the centers. No rate, lag or gain is fitted.

## What the clocks cancel

Let u = (L2−L1)/(L3−L1) and v = (R2−R1)/(R3−R1).
Any positive affine clock change multiplies numerator and
denominator by the same positive factor. Thus q = (u+v)/2 and
Y = sign(u−v) are unchanged, even with different clock changes.
The right residual measured as predicted minus observed time in
milliseconds is 1000(u−v)(R3−R1). Its sign is Y. A positive Y
means earlier on the right relative to the outer calls. No absolute
arrival order follows. Median absolute residuals on the four dates
range from 0.100 to 0.259 ms, far below a 100 ms sensor interval.

On each tag take log energy at call 2 minus (1−q) and q times the
log energies at calls 1 and 3. Subtract the left result from the
right to get X. A constant scale in any one sensor multiplies
energies by a common factor, so it cancels on the log scale.
Second differences remove constant or linear trends on each axis.
These properties apply to the scores on a fixed roster. The spacing
screen and windows in seconds need reliable local time units.

* Three calls at 75, 225 and 75 m along a 300 m baseline, sound
  speed 1,500 m/s, emit at 9.95, 14.95 and 19.95 s. This can be
  two alternating positions. At each arrival put a unit impulse
  on one axis, doubled on the nearer tag. A second axis alternating
  ±1/4 gives unit background energy in the second difference.
  An impulse of size p at the first center adds 5p²/9, so
  Y = +1 and X = 2 log(29/14).
* Identical signals on both tags have unit impulses at 10, 15 and
  20 s with the same background. List the right middle call at
  15.2 after missing its first click. Now Y = −1 and X = −log(14/9).
  Both agree even with a single stationary source. Moving both middle
  windows to their projected positions gives a tie in this example.

The projected comparison on field data keeps the same overall score.
Combining the two adjacent dates gives 51.36%. Magnetic energy gives
47.52% against 49.23% shifted. Restricting to 183 triples with equal
counts across tags gives 54.31% using first marks and 38.91% with
second marks. Shifts may hit other starts. Multiple triple appearances
are dependent and there are only four date units. No binomial
inference at the triple level.

## One choice per linked call

[Choice calculation](choice.py) uses a connected component of the
full S19A link table as the unit. It links rows even across pairs of
tags. Each of the 288 represented units has a binary choice. The
alternative analysis uses 294 separate links. In both cases a mark
can influence several triples. We hold the sensor measurements and
the roster fixed. Thus this is sensitivity to timing assignment,
without conflating it with changing the window or selection.

For each triple tabulate every allowed local choice, dropping
nonincreasing times on either side. Give two points for an agreement,
one for a tie. The gain in quarter units is twice the score minus
the two shifted scores. Process triples in order, keeping the number
of distinct changed units so far and the choices of every previously
encountered unit that can recur. A new local choice must agree on
shared units. Charge its new second choices only once. Store the
maximum and minimum for each objective separately, with witnesses.

This suffices by induction. Two histories reaching the same state
have exactly the same continuations, since forgotten choices never
appear in a later triple. Future rewards and additional costs then
coincide for each common continuation. Retaining just the best
history for each objective loses no extremum. Combine dates by
splitting the total budget over them. Multiplying by the least
common multiple of date sizes makes the equal weighting exact.
Check every date witness, both constant choices and small instances
by full enumeration. A separate Codex agent independently reconstructed
the windows and used exhaustive enumeration within connected blocks
plus a budget calculation. Both sets of bounds and thresholds agreed.

| Date omitted | Reach .60 | At most .50 | Reach +.05 gain | Erase gain |
| --- | ---: | ---: | ---: | ---: |
| None | 24 | 1 | 1 | 1 |
| 29 Apr 2014 | 14 | 1 | 0 | 1 |
| 19 Mar 2015 | 14 | 2 | 0 | 2 |
| 31 Mar 2015 | 8 | 1 | 0 | 2 |
| 1 Apr 2015 | impossible | 0 | 21 | 0 |

Each entry is the minimum number of units assigned their second
mark in that panel. The separate-link sensitivity gave the same
numbers. The extrema of overall agreement are 26.15% and 61.18%.
Allowing inconsistent choices from triple to triple gives 24.03%
to 63.34%. The gain with consistent choices ranges from −28.56 to
+14.44 percentage points. These are separate optima. One cannot
combine a maximum gain and maximum agreement inferred separately.
The optimistic agreement ceiling on dropping 1 April (57.49%) alone
rules out passing every required comparison with a single rule.
