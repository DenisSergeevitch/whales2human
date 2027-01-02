# Does a fourth waveform expose a false turn?

27 December 2026 · @ormeilu with OpenAI Codex · exploratory measurement plan

Closest is @mussolene's [T-3111](../../theories/failed/multi-timing.md) on the same
13 April 2018 [S06](../../SOURCES.md#s06-depth-and-posture) recording as
[T-3109](../../theories/current/multi-scene.md) and this audit. If the second
arrival is an image of the first, the withheld hydrophone should often repeat
the first waveform even when an independently inserted pulse has **exactly
the same arrival geometry**. Test this distinction on the first 85 ± 15 ms
leg only. The published 87 triples and the independent-clock excess are known.
Do not start from their four-channel selections. See also [the timing
ambiguity](../../theories/current/second-emitter.md) and [chance guide](../../theories/current/chance-summary.md).

Use Jacobs et al. (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0,
deployment 1, whole WAVs 003 and 009 (first and later donor-rich minutes,
[container hashes](../vertical.sha256)), and [selection.csv](../multi-scene/selection.csv)
at 78ebb7ad31. All channels, blocks, cuts and simulations on this date form
one spent group. No fit or reservation. No overlapping tag, movement or
animal labels. S06 tag faults do not concern the array. [T-1218](../../theories/current/vertical-line.md)
supports sample synchrony (assume zero drift and offset, stress ±1 native
sample) and roughly 25 m spacing with bend. Do not recover depth or animal
order from this assumption. Skip dead input 2. Source catalogue and WAV
hashes checked before planning, no new waveform scores seen.

## Marks and decisions

* Number channels from 1. Convert signed samples to float /32768. On each
  file separately resample 288 to 48 kHz with SciPy resample_poly(1,6)
  defaults, then causal fourth-order Butterworth bandpass 3–19.5 kHz
  (SOS), as in [T-3110](../multi-split/separate.py). Use double throughout.
  All times are filtered peaks. Common filter, no phase compensation.
* On channel 3 take absolute maxima of nonoverlapping 24-sample bins from
  file start. From bin 200 through the penultimate, require strictly above
  previous and at least next, ≥6 times median of previous 200 bin maxima
  (floor 1e-8), retain earliest maximum. Ignore peaks less than 4 ms after
  last retained peak (before cross-channel checks). Use centers 110 ms
  through length minus 60 ms. For each, locate a copy on 5 and 4 within
  ±17 ms. Compare 76 samples [-38,38) at all integer lags by absolute cosine
  times min(candidate norm/reference norm,1.25)^0.45, earliest maximum,
  norm floor 1e-12. Require both winning absolute cosines ≥.65. This
  three-channel mark can issue at peak +20 ms, allowing lookahead for
  resampling, adjacent bin and matching. Do not use channel 1 to issue.
* Forecast the next retained three-channel mark after each A with ≥210 ms
  to file end. Predict a different direction (max absolute lag change on
  5,4 ≥1 ms) at 70–100 ms inclusive. Compare an equally wide later window
  (100,130] ms at the same A, same water and detector. Count other next
  marks and no next mark separately. This tests a selected arrival window,
  not a fitted response probability. Describe continuation by finding
  marks in [A−1 s,A−20 ms) within 1 ms on both lags of observed B.
  With two or more, project last plus last interval and count predictions
  within 15 ms of B. This retrospective history check uses B's direction,
  so it cannot identify B prospectively. Masking and arrivals already in
  flight remain possible. No mark establishes hearing or even two animals.
* Audit each different-direction hit in both windows after B. Match each
  reference separately on hidden channel 1 as above within ±52 ms. Abstain
  if either cosine <.65 or hidden centers <4 ms apart. Report competing
  picks (any alternative ≥4 ms away within 5% of winning objective), raw
  clipping in either reference or witness cut (±1 ms, either signed rail),
  reverse or unresolved order on any channel, also after allowing 2/288 ms
  uncertainty in each gap. Keep these cases visible.
* Geometry G calls an echo if the changes in relative lag (B minus A,
  channels 5,4,1 in ms) fit either (−1,1,−3) × gap × 25/90 for surface or
  (1,−1,3) × gap × 25/170 for bottom within (6,6,18) ms inclusive.
  These are local linear gap gradients for assumed image ranges (90 m
  above or 170 m below reference to boundary), with latitude for bending,
  not localization. W requires G and absolute cosine ≥.80 between the
  two hidden cuts, best shift −6 through +6 samples of second center
  (allow inversion). Compare the same veto on channel 3 instead. Count
  missed copies as false exchanges and vetoed independent pulses as false
  echoes. Keep unresolved pairs separate.

## Matched interventions

Use each file as background for 180 trials i=0..179, A centered at
0.2 + 0.3i s. Use all donor rows of the **other** file in CSV order,
zero-based row i modulo count for A, offset by half count rounded down
cyclically for unrelated B. At block × 10 s + sample/288000 on channel 3
take [-160,310) native samples × Hann(470), resample and bandpass as
above after padding 600 zeros each side. Take 96 samples [-48,48) around
the absolute maximum, normalize to unit peak. Inject into filtered recordings
without quantizing amplitude. Scale A at reference to 60 times median
absolute reference amplitude over [A−100,A) ms. Use nearest-even sample
arrival and inverse-distance amplitudes.

Adapt [T-3109](../multi-scene/plan.md) flat surface, speed 1500 m/s,
coefficient −.68. Set receiver depths 90,65,115,15 m in order 3,5,4,1.
Source horizontal range 150,180,210 m by i modulo 3 and depth 160,190,220 m
by floor(i/3) modulo 3. Direct and mirror distances use ±source depth,
time zero at direct reference. Skip geometries outside 70–100 ms. Make
paired versions with identical timing and gains, one with the same pulse
and one with the unrelated template on the late paths. The latter is a
digital timing impostor, not a localized animal. Repeat with the late
pulse in **both** arms replaced by itself plus 0.8 times itself delayed
eight samples (zero fill, truncate to cut, renormalize), to challenge
shape invariance. Also consider identical templates from different sources,
indistinguishable by construction.

Run the same detector on each [A−150,A+150) ms local buffer. Find nearest
mark within 1 ms of A (earliest tie), require its next mark within 1 ms
of intended B and satisfying the primary window and direction. Report
losses by stage, background-only matches, and hidden abstentions. Compare
only jointly scored arms. Check picked lags against oracle within 1 ms
each, report all and clean subset. No credit for missing trials.

Require ≥20 paired trials per file per condition and ≥10 percentage points
higher balanced accuracy (mean of the two class recalls) than G in each
file and condition, with ≥80% copy recall. Otherwise insufficient support
or failed rule respectively. Show file sensitivity, all errors and
counterexamples. One date gives minimum one-sided sign probability 1/2,
zero dates after deletion. This can resolve a detector failure only.
For each file and condition apply measured copy miss m and false echo f
to N field decisions: with hypothetical image fractions p=.1,.5,.9
expect Npm false turns and N(1−p)f lost turns. Compare predicted flags
N[p(1−m)+(1−p)f] with actual, also give full possible range over p.
Do not assume transfer to other paths, infer prevalence or discount
the original triples. Independently recount decisions from saved scores,
check timing arithmetic and verify issue invariance to later audio.

### 27 December, before scoring · #3726

The original 150 ms right edge with 60 ms reserved for the witness
would censor B after 90 ms. Extend just that edge to +170 ms, keeping
the same background starts and 300 ms spacing (buffers can overlap).
Report how many joint decisions also fit the old edge. Apply center
bounds before 4 ms suppression. Use the complete-file filtered signal
for background slices. A buffer trial checks background alone at the
same geometry once. Oracle errors compare picked relative lags with
rounded per-channel centers minus rounded reference. Check clipping
only on real recordings. At least one nonpositive gap means reversal
or tie, at most 2/288 ms fails the clock guard. Earlier history needs
a full second, otherwise label it missing. For the timing null count
the next mark of any direction first, then check direction. For a
cutoff check zero all native samples from the issue time of the first
eligible A per minute and compare the entire issued prefix. Apart
from the declared matching lookahead, no future data enter an issue.

### 27 December · exploratory follow-up after the surface result

All ten primary field G flags fit the **bottom** gradient and none the
surface one. The surface calibration (75/111 plain copies and 5/154
spread copies found) cannot describe this subset. Before trying a second
path, freeze the following stress test. Same controls and rules, change
only the image family to the 260 m bottom in T-3109 (+0.32 gain, virtual
depth 520−z). Use depths 165,170,175 m in place of 160,190,220 to place
bottom gaps in the target band. Keep the range and indexing, skip any
out-of-window geometry as before. Report the same paired errors,
including the clean restriction, and abstain if fewer than 20 pairs.
For a separate conditional calculation restrict to paired trials where
both arms pass G (so an image-like schedule survives). Apply W rates in
this stratum only to the 6 and 4 field G positives respectively at the
same assumed fractions. Show actual flags, errors and support even on
failure. The remaining 69 field decisions have no such calibration.
This cannot restore a failed primary prediction or validate a flat bottom.
