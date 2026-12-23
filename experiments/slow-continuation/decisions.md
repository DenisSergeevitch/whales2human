# T-2105 · Decision record

23 December 2026 · [PR #2105](https://github.com/DenisSergeevitch/whales2human/pull/2105).

1. [Plan](plan.md) `777573b04`, [checks](checks.md) `f2a47cc5b`, both public
   before scoring. Two implementations at `d691ee02a` agreed on all 428
   eligible rows. On the main 196 matches, 142 continuations versus
   136.60064 expected. D +2.7548 points (−5.3990 to +10.4721). Unresolved.
   Preserve that decision. Calibration against earlier pseudo-onsets on
   the 137 comparable cases gave −4.8649 (−14.5473 to +5.2813).
2. The four planned audio checks reproduced all 24 bins. Both apparent
   breaks had activity history 110. Thinning put one below the eligibility
   floor. In the main table 20 of the 54 misses had an inactive last
   history bin. That suggests checking whether the next usual interval
   was **already overdue**. An inactive bin allows one arrival, and the
   slow click itself can lie almost five seconds after the bin boundary.

## After the primary score, before looking at the other audio

This is a measurement audit of the **54 missed continuations only**,
including the two illustrated above. It cannot estimate a new effect.
Keep every miss including disagreements. Inspect all 50 corresponding
AMAR511 and AMAR370 files from the same S-AEONL manifest, using the same
hash checks and [acoustic extraction](checks.md) as before. No extra
encounters. Count changes of eligibility and continuation under thinning
but retain the original classifications. Never take a detection gap as
proof of silence.

**Question.** Could A's first marked arrival have interrupted B's next
regular gap, assuming unchanged propagation and complete direct marks?
Use the parent's upper limit of 1.6 s for a usual gap, a convention of
the detector. At the array the route via B cannot beat a direct arrival
from A under the [W03 assumptions](../../discoveries/paired-starts.md).
If the previous B arrival plus 1.6 s would precede even the earliest A,
a gap longer than that was already present on the receiver clock. This
cannot exclude a change in the length of a pause, a lost detection, an
unseen earlier A pulse, or an animal changing direction.

- Let t be the catalogue start. Use a ±20 ms screen around t (5 ms
  rounding plus 15 ms allowance for relative picking and filtering,
  **not** a physical bound). Require a detected A within 6° and 20 ms,
  both strict, and reproduction of the six original B activity bits for
  the timing check. Report failures separately. Exclude no file by ear.
- Require a prior B mark in [5k−15, t−1.62) and **none** in the closed
  interval [t−1.62, t+0.02] for the overdue count. Count an exact
  boundary as ambiguous. Challenge by widening the B sector to <12°
  without the other-bout angle veto (accept extra arrivals as possible
  B), and separately by requiring 3.2 s instead of 1.6 s. Also count
  whether any two consecutive retained B arrivals strictly between
  t+0.02 and t+15 are >.25 and <1.6 s apart. This checks for marks in
  the skipped bin or across bin edges. It can overlap the overdue count.
- For a timing comparison use earlier control windows of these same
  cases **whose target also missed**, their reference clock placed at
  t + 5(j−k). Use the narrow B sector without thinning. Require the
  same three pre and three post bin flags as the table at each control
  before including it in this comparison. No A required there. Average
  overdue flags over controls per case, then equally over cases with
  controls and usable real timing. Report paired difference and the
  same week interval. Conditioning on failures can bias this comparison.
- Report counts by recorder, number of dates and influence of each day.
  No p-value, new forecast, selection of preferred cutoffs or new vote.
  Independently recheck the timing classifications from the detections.
