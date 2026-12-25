# Does a late click-rate peak in one whale predict a late peak in another?

@SeiOkami with OpenAI Codex. Exploratory extension of
[T02](../theories/current/shared-rhythm.md) to two individually tagged
whales foraging off Norway. Does the position of a peak transfer between
animals, even if the duration of each pursuit is different?

## Before scoring

I checked all 148 PR titles and bodies and searched related experiment
files (#95, #100, #101, #119, #121, #123, #127) for this endpoint and the
binned CSV. Studies of peak height, peak count, tilt, effort, buzz duration,
time to the next buzz or strokes (#148) address different outcomes.
I saw archive documentation, sample rows, time ranges, quality counts,
alignment of bins to boundaries and potential matches based on timestamps
and flags. I have not computed the peak positions or forecast errors.
The same pairs have been studied. No untouched dates or fitted parameters.
Treat each overnight deployment pair as one group.

Use Isojunno & Miller (2018) [Data Sheet 1](https://doi.org/10.3389/fevo.2018.00200)
ZIP SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5`.
Join `btab` audited buzzes to `ltab` half-second bins by tag and time.
Use [Lam et al., 3S-2017](https://publications.tno.nl/publication/34627071/pohdo8/TNO-2018-R10958.pdf)
Tables 3.7–8 and the clock conventions of [#127](https://github.com/DenisSergeevitch/whales2human/pull/127).
Round to ms and add seconds since attachment. UTC hours extend past 24.

| sw17 pair | Tag a | Tag b | Joint windows outside runs, end exclusive |
| --- | --- | --- | --- |
| 182 · July 1 | 17:00:35 | 17:17:16 | 17:36–22:18, 22:58:01–24:54, 25:34:01–27:28, 28:08:19–29:39 |
| 186 · July 5 | 17:03:51 | 23:08:53 | 23:40–28:12, 28:52:01–32:32, 33:12:01–34:33 |

Stop after the last full gap before the final active run on each pair.
Omit the short window after 35:13 on 186. No history crosses a run.
No animal hearing, proximity, prey identity or independence across
successive buzzes assumed. Depth and shared prey could shape both trains.
Two tags identify separate wearers. Other whales can leak into detections.

## Forecast and challenges

- At each audited B onset in a window, in both directions, use the two
  latest usable B buzzes completed in that window within 1,800 s and the
  most recent usable A buzz ending 30–600 s earlier there. Do not select
  forecasts by the current B duration, depth, rate, quality or outcome.
  Keep every forecast. Mark unscorable targets separately. This is conditional
  on the audited onset, not a detector of new pursuits.
- Usable marks must be wholly in the window. Require `filtBool1` TRUE
  at buzz level and at least four full 500 ms bins with TRUE flags.
  Use only these bins, starting within the audited interval. The binned
  series extends 10 ms beyond the audited end. Allow that rounding offset.
  Reject discontinuous or absent series and nonpositive maxima.
- For each usable buzz take the midpoint of its earliest fastest eligible
  bin, minus onset, divided by audited duration. At B onset predict this
  fraction through B's audited end. Start at the mean of B's last two
  fractions. Move one quarter of the way toward A's fraction. Compare
  repeating B's last mark, the opposite move (clamp to [0,1]) and the
  same move toward 0.5, which requires no second whale.
- Score mean absolute error in percentage points of a buzz by deployment
  pair, then weight pairs equally. Count better, tied and worse forecasts.
  Compute the exact mean error over all nonzero circular shifts of distinct
  A fractions within window and donor tag, keeping repeated uses of each
  donor together. Hold singletons fixed. Count movable forecasts.
  This preserves local context and the receiver's own history. Report
  each direction, distinct donors and the range of gains after dropping
  all forecasts from any one donor without rematching.
- Check latest tied peaks, require every full bin to pass quality, and
  move tag b's clock by ±10 s, rebuilding forecasts. Separately keep only
  cases with the last B buzz and donor within 100 m mean depth. Use no
  depth from the target. Compare recorded baseline windows alone (first
  window per pair). All sensitivities are descriptive.

Require ≥10 scores from ≥3 distinct donors per pair, else inconclusive.
Retire the signed update here for nonpositive equal-pair gain over B's
history. Keep a candidate only if it saves ≥2 percentage points on each
pair, beats all four controls on each with ≥5 movable forecasts, and has
positive gain after every donor deletion and in every sensitivity with
both pairs represented. Otherwise inconclusive. Two pairs cannot establish
population uncertainty. A new test needs fresh synchronized tags with
confirmed arrivals and measured spacing.

Run `python3 -I experiments/peak_position.py feed1.zip --details`.
Report all misses, exclusions and decision history. Recount independently.
