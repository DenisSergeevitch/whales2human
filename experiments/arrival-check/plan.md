# Which side of three hydrophones did a pulse come from?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Exploratory measurement test.** [@raphaelorlev's #4683](https://github.com/DenisSergeevitch/whales2human/pull/4683)
found 56 waveform hits in 65 predictions during apparent four-second
gaps. Four passed the extra direction screen. [@abarsegov's audit](https://github.com/abarsegov/whales2human/blob/0250631309998c846cc1ede6219dfb1ce5349b22/experiments/gap-sector/README.md)
found the two unlisted candidates (probes 168 and 220) lost that
classification a sample later. I know these results, the controls,
the earlier 307 visible probes, the input schema, the two candidates'
earlier angles and the [calibration](https://github.com/raphaelorlev/whales2human/blob/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound/plan.md).
I have not measured this contrast.

On exactly those recordings, ask a microphone **withheld from peak
selection** to choose between two wave directions predicting identical
relative delays on the three used for selection. The earlier direction
should beat its mirror in the plane of the three microphones more
often at the predicted time than at shifted times. Our main test
withholds the mast. A return arriving from underneath the array
can have the same delays on the three base sensors as a pulse from
above. The four orientations let us ask which directional components
are actually supported. Related [#2812](https://github.com/DenisSergeevitch/whales2human/pull/2812)
predicts a late mast lead for putative surface returns and [#4254](https://github.com/DenisSergeevitch/whales2human/pull/4254)
tests late copies. This test compares two exact alternatives for the
**same peak** in apparent gaps. It cannot distinguish a direct arrival
from a surface return arriving from the same direction, assign a caller
or recipient, or establish that an animal stopped or responded.

## Fixed inputs and exclusions

Use the [#4683 release](https://github.com/raphaelorlev/whales2human/tree/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound).
Check SHA-256 after normalizing CRLF to LF.

| File | Digest |
|---|---|
| cases.csv | `818f4425ed29487f272d179ed2977331473e405c6ee00c574a7e9136a8e68f3d` |
| probes.csv | `f11c5555b35816ee2d47920b97b5ba0242d48f94924a0ac995ac92ce45ccc553` |
| audio.sha256 | `6a90304587b784316968c991bde82848152361008d26f241594cceaa64f8451d` |
| objects.csv | `cd3b25377998cd7ebbb35dbb72fe00e6e31873beecea56b9dbab581882da8358` |

Take the supplied sample, kind and listed flag for **every** probe
in file order, one-based after the header. Join case to file705,
UTC day, panel, bearing and height. Keep the 18 gaps without a
prediction as abstentions. All views of these 40 cases on 10 dates
are reused (28–31 October and 1, 2, 4, 5, 6, 11 November 2019).
No new split or fitting. The transferred time comes from
384 with the earlier offset. The original selection and absence of a
mark depend on all four channels. This is a retrospective location
check given the published roster. We do not regenerate its detections
or rely on a track number, range, compass heading or speed estimate.
See [known faults](../../tools/known-faults.csv), [listener guide](../../theories/current/listener-summary.md)
and the [timing plan](https://github.com/raphaelorlev/whales2human/blob/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound/plan.md).
Verify the 35 unmodified four-channel 16 kHz AMAR705 FLACs using
audio.sha256. Stop on mismatch or missing coverage. University of
New Hampshire and JASCO Applied Sciences, 2020, ADEON, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
No source files in the contribution.

## One choice of peak for both directions

Use [T-4683's filter, axes and basic screen](https://github.com/raphaelorlev/whales2human/blob/7fa1a12b5fb94c987165f10a1fd3f359cfe83e9b/experiments/gap-sound/measure.py).
Decode signed int32 divided by 2³¹, float64. Causal fourth-order
Butterworth bandpass from 2 to 7.6 kHz, second-order sections with
zero state at sample zero. In metres the positions of channels
1 to 4 are (0,0,.504), (.487,0,0), (0,0,0), (0,.488,0).
Let up = (sin 1.7° cos 125°, sin 1.7° sin 125°, cos 1.7°),
e = unit(up × (1,0,0)), f = up × e. For published bearing b and
height j in degrees set u = cos j (cos(b−90°)e + sin(b−90°)f) + sin j up.

* Hold out channel k, primarily 1. Let v be a unit normal to the
  triangle of the remaining three. The rival is w = u − 2(u·v)v.
  Use the **centroid of the three retained sensors** as the time
  origin for both. For sensor at r and direction d use offset
  −(16000/1500)(r−centroid)·d samples. Linearly interpolate filtered
  pressure at sample i plus that offset. The three retained offsets
  coincide for u and w. No refitting or shifting the held-out channel.
* Search all integer centres within ±240 samples inclusive of the
  supplied time q. Pick the earliest maximum of mean squared sum
  of the three aligned channels divided by three on [i−4,i+4).
  Require at least four times the median over the 2,000 disjoint
  eight-sample blocks in the whole second containing q of the
  unaligned mean square over these three filtered channels and
  samples. Reject nonpositive reference and raw absolute amplitude
  ≥0.999 anywhere on all four channels in [i−32,i+32).
* On [i−12,i+20) require minimum pairwise signed normalized dot
  product on the retained channels ≥0.35. No centering. Compare
  the sum of these three to the fourth at each prediction. Zero
  norm or failed checks give a tie counted as zero. Square the two
  normalized dot products to get A for u and B for w. This is the
  fraction of held-out energy fitted by a single gain of either sign.
  Give +1 if A ≥0.25 and A−B ≥0.10, −1 if B ≥0.25 and B−A ≥0.10,
  else zero. The 0.25 corresponds to the original 0.5 correlation
  magnitude. The margin demands ten points of explained energy.
  Show signed correlations for the two unlisted candidates.

## Decision and diagnostics

For gap probes repeat the whole search at q−1920 and q+1920 samples
(±120 ms). Average votes within gap, then equally over supported
gaps. Subtract the larger of zero and the two shifted means from
the unshifted mean. Require at least 30 probes in ten gaps and
five dates, at least 100 visible probes with **70% or more +1**
among all visible probes at q. Otherwise inconclusive. With support
require **≥0.15** net advantage (15 additional net wins per 100
gaps) and a positive advantage after dropping each UTC date and
each file in turn. Otherwise the prediction fails. These scales
follow T-4683, with a stronger visible check. Report raw counts
including ties, dates and omission ranges. No inference from
independent clicks or interpretation of a miss as silence.

* Show the 18 gap probes without a listed mark and the coda
  probes separately. Also show how many earlier directions have
  positive mast component, and how many have less than half a
  sample between the two held-out forecasts. No exclusions.
* Repeat for k = 2, 3, 4 separately. These votes reuse channels.
  Report all-four wins on the same probe with chosen centres
  within 16 samples of one another (max minus min ≤16, allowing
  for the different time origins). This is descriptive only.
* At fixed selected peaks repeat the correlation windows one
  sample earlier and later, keeping energy and clipping fixed.
  Report both candidates and visible retention. Show results
  requiring positive correlation instead of either polarity
  (replace negative correlations by zero before squaring).
* Check the reflected delays algebraically and independently
  reproduce the main decisions from the audio with a separate
  implementation. Preserve failures. This check measures directional
  evidence without turning a waveform hit into an edit of a gap.
