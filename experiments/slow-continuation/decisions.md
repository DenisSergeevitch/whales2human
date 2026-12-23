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

## 23 December 2026 · Audit outcome and one remaining selection problem

The [replay](audio-results.txt) found 39/54 already overdue. The wider
sector gave 37, the double gap 33. A second calculation from the same
detector output using circular remainders, explicit bin counts and the
last mark before the guard agreed on all 54 cases and 71 control uses.
Among the 40 with earlier misses the paired count was 28 versus 27.87
expected. This comparison ignores 86 further cases where **only the
controls** missed. It cannot apportion the original difference.

### Before examining the remaining control waveforms

Complete the accounting on all 196 matched cases without conditioning
on both sides missing. This is exploratory, after seeing the scores, all
case labels and the above 71 control uses. The 258 missed control uses
and the 54 real misses together require 118 files, 67 more than already
inspected. Keep the same source, cases, clocks, thresholds and comparison.
No new prediction or independent data.

- Split each original **failure indicator** into three flags. A continuation
  scores zero on all three and needs no sound. For a failure, use the
  same six-bit agreement and, at real onsets only, the same A check as
  above. Failed verification goes to unknown. A verified failure goes
  to either already overdue or the remaining failures. The latter include
  ambiguous timing. A missing or corrupt source halts the replay.
- Repeat the split with the already defined wider sector and double gap,
  separately. Keep the original six-bit test in both. A control uses
  the same fractional position within its bin as the paired onset.
- For each component use every matched case, including zeros. Compare
  observed failures with the mean count expected from **all** its
  earlier controls. Report actual minus expected per case in points with
  the original week bootstrap, overall and by recorder. The three
  differences must sum to **minus** the frozen continuation difference.
  Give the range of the remaining component assigning unknowns either way.
  Recheck the arithmetic and every classification from the marks.
- This explains which kinds of observed gaps enter the count. Even the
  remaining failures cannot identify an animal's response. Stop here.
  A new prediction needs unseen encounters and defensible source timing.

## 23 December 2026 · Accounting result and stop

[Plan for this step](https://github.com/karasunokami/whales2human/commit/cd4cf7a72e5c8429058e6458a0f7b1c230a53b7e)
before additional control extraction. With the unchanged detector,
[all 312 missed uses](partition.txt) passed their timing inputs. Of
258 earlier misses, 170 were already overdue. The per-case comparison
gives 39 vs 45.54 already overdue, 15 vs 13.86 other breaks. The latter
difference is +0.58 points (−4.06 to +5.36). The deployment signs
disagree. No change to the main decision.

I separately rebuilt the directions from the same detector marks,
using circular remainders, floor bins and last-arrival comparisons
in hundredths, and added the control fractions exactly. All 312
classifications under each of the three screens, the counts and the
week intervals agreed. I also checked the sensitivity and placebo
calculations and the original 200 draws. These were arithmetic and
measurement checks by one agent. No independent biological replication.

The history breakdown, timing audit and accounting are post-score.
The [next test](../../theories/current/slow-continuation.md#what-would-settle-the-question)
requires a verified arrival at an independently tracked recipient
still clicking. No encounter is reserved and no data request was sent.
