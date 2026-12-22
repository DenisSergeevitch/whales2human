# T02 · Two interleaved click trains off Taiwan

@vezmenov with OpenAI Codex · 2026-12-21 · [parent](../theories/current/array-pace.md)

Can an intervening A click delay B's next pulse? Transfer the specific
10% extension in [#459](https://github.com/DenisSergeevitch/whales2human/pull/459)
and [#462](https://github.com/DenisSergeevitch/whales2human/pull/462)
to ASACTER. Repeated internal pulse spacing is a candidate separator
independent of *between*-click synchrony, following [#71](../theories/current/voice-marker.md).
One moving or reflected source, or a missed B pulse when A overlaps,
could produce two apparent trains or an apparent delay.

I know the Figshare metadata, article counts and the [ling inventory and
IPI cautions](https://github.com/acordivari/ling/tree/ad6a46ea517569dfdf3a1635a44aae34d5b3dcf3).
No prior timing score here. The first WAV checks, including on 2025 files,
show exact channel copies. Audit all samples, duplicate files and excerpts.
No independent bearings if copied. Do not equate patches of different
pulse spacings with two animals. Identify the actual need for a second
receiver even if no two paths qualify.

- Pin all 114 WAV deposits found by ASACTER search with sperm or sperrm
  in title. Group by filename day. Separate 2023–24 development from
  2025–26 transfer. Do not carry duplicated cuts across days. Only click
  labels without bursts, codas, whistles or ticker in the primary panel.
  Exclude ambiguous date metadata. Other clips for coverage diagnostics.
  Develop detector and internal-delay checks on early audio only. Freeze
  exact implementation before scoring. No tuning on later files.
- At B2 +40 ms, two similar internal-delay measurements B1 and B2,
  predict first subsequent B-like arrival by B2 +1.5 s. A different
  repeated spacing must appear most recently between B1 and B2. Last
  B gap L in 0.25–1.2 s, prediction 1.1 L against L on identical cases.
  Require a clear, distinct A history. Abstain on ambiguous histories,
  short coverage and potential repeats of one mark. Report missing
  targets, not silence. Unknown propagation and exposure at B.
- Compare absolute errors in ms, averaging within date then equally
  across dates, show individual losses, omit each date, exact date sign
  flips, disjoint histories, and the most favorable missing-target bound.
  Compare extension without the cue and scramble internal delays within
  clip, preserving times. Require ≥10 scored cues per day on ≥3 later days,
  at least 5 ms saving overall and positive every day, better than no cue
  and more supported histories than 95% of scrambles. Nonpositive saving
  rejects the rule for scored paths. Insufficient support or assignment
  leaves the animal question inconclusive. No rescue by widening gates.
- Verify with a second channel and excerpt audit, recount decisions from
  marks and publish hashes and exact commands. Report all attempts.

## Before scores

Development inspection included times and internal lags. For example
28246010 shows interleaved peaks near lags 185 and 205 at 48 kHz,
and 28377671 shows many near 128 at short intervals. The provisional
2–9 ms search sometimes picked endpoints. Keep only interior peaks
102–426 samples with absolute waveform autocorrelation ≥.20, envelope
peak within five samples in the same window. No inference of head size.
Use the causal filter on channel one. The 15 ms peak and 20.1 ms
waveform lookahead both fit inside 40 ms. The two unequal channel
pairs were inspected for scaling. The whole archive was screened for
copies including normalized envelope overlap before later detections.
Only 30326683 duplicates another plain clip. Keep lower article ID.
Mark other date or label exclusions as in the manifest.

Use last match within six samples of B2 for B1. Require both gaps
0.25–1.2 s, no intervening near miss (7–11 samples from B2), no
truncated horizon. Take the immediately preceding retained mark for
A2 if inside B1–B2, at least 40 ms from both and separated by ≥18
samples in lag from both. Take its last match within six for A1,
also separated in lag from both B marks and in time by ≥40 ms.
No cue otherwise. Target first retained match within six samples
of B2 after the decision through 1.5 s. Keep earlier or very late
matches even when inconsistent with pace. Report any B-like matches
between B2 and issue separately. A common echo could defeat these
screens. Flag similar signed cross-delays (within 5 ms). Thin by
retaining earliest issues with no reused time through the horizon.
Shuffle lags 999 times, counting scored cues. Keep early and later
runs separate. All mark times are integer 48 kHz ticks.

## Before later measurements

Frozen 9ea92719 gave 139 early cue issues, 116 scores and 15 wins.
Mean gain −24.904 ms. Just one day above ten. Shuffles median 32,
95th percentile 43. The recurrent delays merit testing on separate
days despite the timing loss. Keep the primary unchanged. The two
early B-like marks between B2 and issue motivate reporting the cue
score after omitting such histories. Also require both A and B gaps
to agree within 20% of B as a diagnostic against skipped multiples,
and calculate the best single multiplier from 1 through 1.1 with
hindsight. Keep these out of the decision.

## After later score

213 later scores, 57 wins, all five scored days lose, −30.532 ms.
73 unknowns. The equal-day bound on gain is +3.106 ms. Shuffled
internal delays yielded a 95th percentile of 95 scores. An arbitrary
shuffle also destroys short runs of similar delays, so additionally
rotate the entire lag sequence by one random offset per clip. Keep
the joint order and test alignment to arrival times. No change of rule.
Recheck at least five supporting marks for each win or loss, from raw
audio. Report whether any individual whole day benefits even from a
smaller positive extension.
