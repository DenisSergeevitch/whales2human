# Does an angular split make nearby tracks look alike?

28 December 2026 · @ormeilu · exploratory measurement audit. The closest
result is [T-4259 by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4259).
We reuse all four 2024 sites and ask whether a near-minus-far excess survives
**swapping paths between bearings while keeping simultaneous drift intact**.
Independent tracks can look alike by selection. Even if that fails, a common
angular drift (e.g. frame motion) can favour the near bin because the score
reverses sign past 90 degrees. A positive residual above both controls within
the same windows would distinguish a local association from those explanations.

We saw the published +0.300 vs −0.010 and annual score, the other-day
replacement and [@sergey-nechaev's reflection about track centres](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8134968708)
for the **pooled** score. Neither answers this paired comparison.
See also [T-1976](../../discoveries/shared-course-hatteras.md#weak-points),
[the corrected frame test](../../theories/failed/recorder-turns.md),
[study design](../../theories/current/chance-summary.md) and
[listener limits](../../theories/current/listener-summary.md).

## One spent panel

Only the [published track table](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/experiments/pacific-boxes/tracks-2024.csv.gz)
from [S-ONC-BOX](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays),
Ocean Networks Canada Society, bearings by @abarsegov, SHA256
`09eef43ac5d054d01d31e36fa29d9f8f5a0fbf82944b26be047d391d7eb984bb`.
No raw audio, no fitting or new test set. Use all records in 2024 from CQSH,
CBCH and KEMFH together **outside the development site** as primary.
Repeat with BACNH added to bridge to T-4259. Barkley 2021 set their rules.
All other years stay closed. The local launch register and known faults
list no such panel. Do not divide a date, array or view between splits.
Before scoring, time fields alone showed 159 possible triple overlaps on 30
UTC dates across four sites, 68 triples away from Barkley.

The [source plan](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/experiments/pacific-boxes/plan.md#settings-as-they-came-out-of-the-development-half)
groups hunting clicks by four-channel delays and screens machines and echoes.
Use its final unwrapped tracks as supplied. Within each recording the seconds
are centres of 60 s windows stepped by 30 s on one recorder clock. No offsets,
alignment across stations or interpolation. Equal visibility means identical
reported windows, with missing windows removed for everyone. It cannot match
unreported SNR, range, beam direction or detection failures. A track label is
local. No independent check of direct paths, timing errors or individual identity
from this table. No sender, listener, cue arrival or next-move forecast. All
slopes need the last window to finish. This tests a measurement used to describe
shared movement, with no inference about a missing response or progress check.

## Rules

1. Reproduce the [parent metric](../adeon/far.py) on every unordered pair in
   each ten-minute recording. Restrict both to their inclusive common span
   (later first to earlier last), at least 120 s, at least four rows each.
   Within that span compute angle as absolute difference of mean bearings
   wrapped to [−180,180) degrees. Use near [12,45], far (45,180]. For each
   track centre time in minutes, S = sum of squared centred times. Regress
   bearing on time with intercept. Divide slope by sqrt(2 max(residual sum
   of squares / (n−2), 0.05²) / S), clip to [−3,3] to get z. Sum products
   cos(angle) z1 z2 divided by sum of absolute products separately per bin.
   D is near minus far. A zero denominator is unsupported. Repeat on only
   common timestamps with at least four spanning at least 120 s.
2. Primary matched comparison. For every unordered triple in one recording
   intersect all three timestamp lists, use only those centres, same minimum
   four and span 120 s. Require all three mean gaps at least 12 degrees.
   Use each track as focal once if one neighbour is near and one far.
   Each such focal contributes one pair per bin on exactly the same times.
   Pool products as above, including repeated pairs. Also show D with the
   cosine replaced by 1 to isolate the effect of scoring opposite bearings.
3. For each common-time pair and triple separately, enumerate all 4 or 8
   independent reflections. Hold each first bearing and multiply the rest
   of its displacements from that start by its own constant +1 or −1. This
   preserves each track's history of absolute steps, slope magnitude, gaps
   and precision. Recompute mean gaps, membership and weights from scratch,
   including initially excluded cases. The stronger alternative, for triples,
   holds the three starts and assigns the three whole signed displacement
   histories to them in all six permutations including the original. This
   keeps actual coincident drift and any shared additive angle path. No
   second simulated turn. For each control sum numerator and denominator
   over all assignments before taking ratios (population of replayed cases,
   not average of ratios). These are conditional benchmarks under independent
   signs or exchangeable histories, not globally simulated seas or p-values.
4. Calculate paired excess D observed minus each benchmark. Group all dates
   with time-qualified cases, before angular cuts, into maximal consecutive
   UTC runs across sites in each panel. Show contributions per run, omit each
   in turn, and sample as many runs with replacement 10,000 times (Python
   Random(4259), randrange, chronological list, reset per analysis). Give
   sorted supported values at zero-based floor((n−1) p) for p=.025,.975
   and count unsupported draws. Descriptive only. Require positive observed D
   and both excesses with positive lower endpoints, positive after each omission,
   at least 8 contributing runs and at least 9750 supported draws for a robust
   local excess. A nonpositive point excess fails against that control, otherwise
   call insufficient support inconclusive. Report a counterexample if available.
   Do not change the angle split after seeing scores.

Run `python3 -I experiments/pacific-neighbours/audit.py tracks-2024.csv.gz`.
Independently recount the matched observations and controls by a second
calculation. Check reflection, rotation and a shared turn on synthetic tracks.
