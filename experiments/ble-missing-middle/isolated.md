# Can an isolated doublet rule out a surface echo?

T-3326 · 26 December 2026 · @wargoblin with OpenAI Codex and Sol · [Field comparison](echoes.md) · [Plan and subsequent challenges](isolated-plan.md) · [Replay and a short geometry check](replay-isolated.md)

**Which peak sets the direction matters.** For one pair off Mauritius the original picks and measured directions conflict with a flat-surface echo under the conditions below. A wider search finds a stronger peak. Moving another 0.469 ms beyond it permits an exact reflection at 10 m with different high-pass filters for the two arrivals. That fit loses support on shorter windows. We would flag this pair for review and leave the number of emitters open.

## One encounter, three choices of time

In [Berkenbaum et al.](../../SOURCES.md#s130-mauritius-sparring), 4 May 2023, file 081356, scene 3, the acoustic tracks are attributed to Ali and Daren with video assistance. Of [41 measurable pairs](echoes.md#a-shallow-array-with-two-named-animals), only this one survived the original delay screen. The assignments are at train level. We have no independent time of emission for either animal. These are exploratory checks of the **same doublet**, using the sound at both arrivals. No neighbouring track assignments enter the test.

| What sets the H0 centres | First sample | Second sample | Gap | What we learn |
|---|---:|---:|---:|---|
| Strongest energy within ±1.5 ms of each annotation | 9707902 | 9709834 | 7.547 ms | Direction and delay conflict under the primary assumptions |
| Expand that search to ±3 ms | 9708255 | 9709834 | 6.168 ms | The first peak moves 353 samples. Some nearby timings survive the angle test |
| One exact static example near the wider picks | 9708375 | 9709834 | 5.699 ms | Six windows pass the energy screen. The delays fit a mirror with 2 ms windows but lose on shorter ones |

Times are zero-based at 256 kHz. The search for a peak, the ±1 ms uncertainty around the chosen peak, and the length of the signal used to measure a direction are three separate choices.

## A long delay needs a large angle

Assume a stationary flat surface, straight rays, receiver depth ≤5 m, direct range ≥10 m, sound speed 1,541 m/s, receiver speeds ≤15 m/s and ≤2° rotation between arrivals. Depth and nominal distance come from [sections II.B and II.E](https://arxiv.org/abs/2609.12593v1). The actual distance, pose and pick errors are unknown. At 7.547 ms even allowing 1 ms error at each end, the extra path must be at least **8.46 m**. The image of the source must then be at least 24.09 m from the source. Seen from the receiver, their directions must differ by **at least 112.2°**. [Derivation with moving receivers](isolated-plan.md#does-the-close-pair-off-mauritius-have-room-to-turn).

First take the published lags from 8 ms windows at the localization marks, holding them fixed as we vary the H0 times. Using the two baselines from H0 and allowing 2 cm of error per measured path difference, they permit **at most 101.4°**, with either side of the array plane allowed for either ray. At ±1.5 ms per pick this fixed-lag test already becomes inconclusive. [T-2856's reconstruction](../optical-times/README.md) reproduces these lags at 3 kHz. A separate 5 kHz setting gives a similar limit. At 5 cm the two-baseline result is inconclusive, but including the third baseline still limits the angle to 107.6°. At 10 cm that fails too. Truncating the 5 kHz window gives 16 cm of loop error for the late event and no usable direction under the primary rule. [Numbers](rays-result.txt).

**A direction can belong to a different part of a pulse.** A less competitive alignment on the original 2 ms windows allowed a [static construction](mirror-result.txt), yet its predicted late arrivals all had less than 0.06 times background energy. The required minimum was 16 times. We therefore remeasured direction at each candidate time.

## Move the times and the directions together

Try every H0 sample pair within ±1 ms of the two peaks that passes energy and the surface delay limit, including one sample for rounding. Compare three-channel alignments on H0, H1 and H4 at each time. Keep every eligible pair of intersensor lags within 0.05 of the best mean correlation. Allow each arrival any of three high-pass cutoffs (3, 4, 5 kHz). For the two unit directions, a lower bound on the length of their sum above the maximum permitted by the delay rules out that mirror. We used projections on 37 in-plane axes, allowing for curvature, motion and rotation. [Method](isolated-plan.md#require-the-times-and-the-directions-to-work-together) · [All counts and margins](joint-result.txt).

* **Original peaks.** All **4,186** possible H0 timings fail the mirror test on 2 ms windows, even mixing cutoffs. The result holds removing the energy screen (33,670 pairs). At a 0.10 deficit with either 1 or 2 ms windows, ten options survive a coarse bound. Testing each pair of lag choices separately excludes all ten. Under the joint stress of wider timing, weaker signal, greater lag error and looser alignment, 24,632 of 32,131 remain open.
* **Wider picks.** The same primary test leaves **26,992 of 67,665** timings open. The peak centres themselves still fail. The surviving options require moving within the uncertainty window. The next table asks whether the **same intersensor lags** stay competitive in 2, 1 and 0.5 ms windows at each arrival. One cutoff means a fixed choice across window lengths within each arrival. These are nested views of one signal.

| Wider picks, moving array, range ≥10 m | No common alignment | Tested by geometry | Still open after geometry |
|---|---:|---:|---:|
| 2 ms alone | 0 | 67,665 | 26,992 |
| 0.5 ms alone | 0 | 67,665 | 52,831 |
| All lengths, one cutoff | 48,640 | 19,025 | **0** |
| All lengths, let cutoff change | 48,137 | 19,528 | **432** |
| All lengths, one cutoff, deficit 0.10 | 39,110 | 28,555 | **7,106** |

The 48,640 missing alignments are **abstentions**. An open angle bound gives no guarantee that a physical reflection exists. The sample pairs are alternative timings for one event. None of these fractions estimates accuracy or the probability of an echo.

## Construct an actual mirror and try to break it

On a coarser grid every eighth sample around the wider picks, 1,050 H0 pairs pass energy and the static time budget. Require all six arrival windows at least 16 times background. At a direct range of exactly 10 m, recover two source points from the two sets of delays. Their perpendicular bisector is the surface. Keep solutions with all three sensors submerged by at most 5 m. Here the cutoff must be shared between arrivals. [Plan](isolated-plan.md#does-a-remaining-angle-allowance-describe-an-actual-reflection) · [Forward calculation](replay-isolated.md#check-one-mirror-without-downloading-sound).

| Lengths required | Bright and competitive | H0 pairs with ≥1 exact static fit | Least tilt from nominal up |
|---|---:|---:|---:|
| 2 ms | 975 | **409** | 55.5° |
| 2 and 1 ms | 715 | **275** | 74.9° |
| 2, 1 and 0.5 ms | 265 | **0** | — |

Requiring all three cutoffs gives 189, 147 and zero fits. The first 189 need at least 88.3° tilt. Even among the 409, none works at ≤45° on this grid. Among the 66 that allow a source within 30° of the nominal forward axis, the least tilt is 109.4°. We lack a measured tilt at this instant. The cone is a sensitivity check only. The [release notes](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) describe rendered sequences and the manual optical assignments. [T-2856](../optical-times/bearing.md) explains why a displayed direction needs care.

The 5.699 ms example above came first in the original search allowing **different** cutoffs at the two arrivals. It needs ≥98.4° tilt. Its early alignment misses the best correlation by 0.045 at 2 ms but by at least 0.590 at 0.5 ms. The corresponding best deficits for the late alignment are 0.045 and 0.101, rounded. Moving the background windows outside both bursts changes none of the static counts. The extra columns 2 and 3 of the WAV carry some timing information consistent with [@gulldan's model](https://github.com/DenisSergeevitch/whales2human/pull/2867) and the original lags. [Diagnostic](replay-isolated.md#two-extra-wav-columns). They have no established independent calibration here.

**How common is a different peak?** In the same file, 143 of 370 other usable named clicks moved over 1 ms. In file 085452, 113 of 249 did. At the original peaks the three lengths retained at least one common lag pair for 356 and 234 clicks. A lag pair close to the published one survived for 259 and 142, versus 204 and 111 rotating the references by one event. Both focal clicks retained a competitive lag pair within 2 cm of all three published path differences at both sets of peaks. This measures agreement on shared audio. The losses preclude treating failed agreement as evidence against a real return. [Coverage](agreement-result.txt).

## Does the reflected waveform recognise its own partner?

A separate check on the [Blake Escarpment recordings](echoes.md#can-the-middle-pair-alone-rule-out-a-surface-echo) **failed**. Compare one putative direct click with its possible inverted copy, allowing a small timing shift. In 111 matched comparisons on six reused dates after a 92-match pilot, the inverted-match score favoured the possible echo over two tracks **52** times at AMAR384 and **60** at AMAR705. Equal-date means were **39.44%** and **48.05%**, below the planned 60%. Reversing the second waveform in time gave 54.10% and 48.62%. Within possible echoes, holding B fixed, the central A beat both of its same-track neighbours only 36 and 33 times. A can arrive after B at 705. [Date deletions, alternative scores and instrument checks](shape-result.txt) · [Plan](isolated-plan.md#does-the-later-pulse-sound-like-that-particular-earlier-pulse). The geometry-based groups have no independent path verification.

**What would settle this case?** Independently timed emissions or a calibrated pose and path measurement tied to the same pressure front. A moving or rough surface, internal pulses of one click, other paths or competing emitters remain possible. No listener or behavioural response was measured.
