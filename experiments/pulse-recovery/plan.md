# Could a recording make a second whale look early?

T02 · @khakhulin with OpenAI Codex · 21 December 2026. Freeze before new scores.
Exploratory. Both May 2018 dates in [S04](../../SOURCES.md#s04-may-recordings)
have been used extensively. Earlier work includes our studies of clipping (#389),
history (#413), entry order (#564) and a local study of pauses sensitive to a 5 ms shift.
We know the May results in #737, #794, #829, #864 and #865. The shared excess
in #865 was 0.2–1 s before the wearer's onset. Its proposed masking pattern on
older tags failed a duration check. #404 and #888 looked for missing calls.
We will put the **same first pulse** on both sides of a wearer start to measure
a recording bias directly. We are testing the availability of a transient.
A listener, the original annotators and a detector may behave differently.

## Sample

Use the first sheets of the 27 launch clips and matching mono 60 kHz FLACs.
Require both roles and exclude disputed sw140b 27 and sw143a 8.
Screen all 30 sheets including three omitted views. Flag conflicting wearer
credits across tags that day for equal counts and all corresponding gaps
within 2 ms, and opposite roles sharing a click within 2 ms on one sheet.
Exclude an affected scoring clip rather than making a new silence. No time
alignment between recorders. B is the local wearer label, A pools nonwearer
rows. Use each exchange from one view. No verified identities, movement record,
direct path or proof of hearing. Use rounded sample times and report omissions.

## Measurement challenge

Use B starts at least 1.1 s from each file edge. Count A first marks 0.2 to
under 1 s before and after each. Count pairs, including ties in neighboring
windows. A first mark passes the audio screen if the largest absolute first
difference within ±25 ms lies within ±5 ms and reaches 12 times the median
absolute difference from 75 to 25 ms before the mark (floor one PCM count).
The screen is available after 25 ms at a supplied mark. It cannot identify
a caller or tell a first click from a later one. Compare with the same screen
100 ms earlier. Report the raw counts and those passing.

For each B start plant the same set of A pulses from its clip in both directions,
one at a time. Use every A first mark at least 75 ms from each edge with
no other marked click within 25 ms. Exclude any donor within 1.1 s of this B
to avoid self-insertion. Copy ±5 ms with a 1 ms cosine taper at each edge.
Add at recorded gain, saturate to signed PCM16. Repeat at half amplitude.
Use 16 equally spaced midpoints 0.225, 0.275, …, 0.975 s from B, paired
by donor and distance. Recovery requires the screen to change from fail to
pass and the winning peak to be within 1 ms of the tapered donor peak.
Also show already positive sites, clipping, gains and losses by direction.
Challenge the timing with all placements 2 s later relative to B where fully
covered. This retains local sound and moves the center off the exact onset.

Question one is whether this physical bias could match the direction and
size of the marked imbalance. For B with at least one donor and nonzero
combined recovery, allocate its observed total A pairs between sides in
proportion to its two recovery rates. Compare observed before pairs with
this expectation and with a 50:50 split. This calibrated comparison assumes
balanced underlying incidence and equal distribution across tested delays
and donors. It is a diagnostic, never an estimate of actual annotation misses.
Show both dates separately, all clip deletions, and the half-level result.
No pooled inference from artificial trials. Require at least 20 supported B
starts and 10 A pairs per date. Treat this masking model as insufficient only
if before counts exceed both expectations on both dates, including half gain
and every single clip deletion. Otherwise leave the rival open. A detector
failing to see a sound cannot establish that an animal missed it.

## Forecast on the original recordings

Question two is whether the earlier **marked and acoustically supported**
opening improves a prediction after controlling for prior pace and recent
clicks. Starting 1.2 s after each B onset, step by 0.2 s through 7.8 s while
no B restart has occurred through the issue. Include terminal waits. Require
1.1 s of audio either side for common placebo coverage. Target a new marked B
start in the next (0, 0.2] s. Group within clip and exact elapsed step.
Conditional on k positive waits, weight each possible k-subset by the product
of its weights and normalize. Report negative log probability in nats per
observed positive, counting uninformative sets at zero. This ranks waits
given their total, without claiming continuous annotation or silence.

- Start at equal weight. Double it if the preceding B onset interval puts
  the projected restart within 0.5 s of issue. No previous interval gives no
  boost. Multiply by 1.5 for any A click in the previous 0.8 s. This is the
  full baseline. Show each step. Only prior marks enter the forecast.
- Multiply the baseline by 1.5 once for an audio-supported A opening
  0.2 to under 0.8 s old at issue. Compare unscreened A openings, an
  older supported cue (2 s earlier) and a future supported opening reflected
  about the bin midpoint, 0.4 to under 1 s ahead. The latter leaks the
  future and is only a control. Challenge with ±5 ms A clock shifts,
  moving mark times with their screen results, and separately require no
  B click in the preceding 250 ms including issue.
- Require at least 10 positives in mixed-cue sets containing both outcomes
  per date, else insufficient support. Require positive gain each date,
  mean across dates at least .005 nats per positive, beating both time
  controls on each date and positive after each deletion and challenge.
  Retire a losing forecast even if the measurement question stays open.
  Give counterexamples, group counts, date and file sensitivity. No fitting
  or threshold changes. Few correlated groups preclude a population claim.

Run `python -I experiments/pulse-recovery/score.py DATA` with the
[pinned inputs](files.sha256) outside the repository. Verify the main counts,
waveform recovery and forecast gains by a separate implementation from
source. Preserve failures. A successful forecast would still require
independent source assignment and unseen encounters to address T02.

### Implementation notes before scoring

The 30-sheet eligibility check found nine pairs of conflicting wearer
credits, removing sw140a 15 and 16. There are 11 remaining files. A data
check also found two overlapping B rows (sw140b 25 rows 52 and 54). A
blanket assertion of non-overlap would have failed. Keep every B onset
as planned. Check the quiet restriction against all earlier B clicks.
Report the existing whole-file deletion for this ambiguous case.

Use the difference at sample i against i−1. Resolve ties at the earliest
sample. Round the tapered pulse to the nearest integer after applying
gain, then add. Use the same donors for the +2 s check and its unshifted
reference, excluding donors too close to either center. "Previous 0.8 s"
means age in (0,0.8]. No role assignment uses recovery. Assay donors may
be later in the same file and never enter the forecast. The primary set
requires a complete forecast bin and the symmetric edge allowance at
issue. Include the first sample at 1.2 s only if B has not restarted.
