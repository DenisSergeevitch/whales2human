# Export changes affect pair eligibility while the selected peaks agree

[PR #3041](https://github.com/DenisSergeevitch/whales2human/pull/3041)
compares S19A with the S01 dialogue file. [#3023](id-bandstereo.md)
uses a different S01 file, DominicaCodas, for rhythm, count and
interval-guided peak selection on sw061b, March 2, 2015. It uses
S19A for crop timing, grouping, durations and background screening.
[#2993](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-finepolicy.md) uses 231 mono clips from 2005, outside
the seven #3041 tag dates. Neither decision uses S58B manual labels.

**All 231 matched pairs retain exactly the same pulse centers when
S19A gaps replace catalogue gaps.** Of 98 participating clips, 96
have unique reciprocal S19A to dialogue links. Those links preserve
every role, onset and gap, including all 53 clips eligible for the
#3041 manual cue join. Ten linked duration fields differ, with no
change to the 1.10 duration gate on the 228 linked pairs. Two clips
lack a reciprocal counterpart. Their three pairs cannot be checked
against the dialogue gaps.

| Frozen pool | Clips | Pairs | Identical cuts with S19A | Identical cuts with dialogues | Missing dialogue link |
|---|---:|---:|---:|---:|---:|
| Before earlier-window screening |144|459|459|454|5|
| Matched |98|231|231|228|3|
| Greedy matched |56|28|28|27|1|

**Post-score count check.** Two matched clips differed in annotated
count between DominicaCodas and S19A. Applying the equal-count
criterion with S19A instead would exclude three matched pairs,
including one greedy pair. These are exactly the pairs lacking
complete dialogue support. The original catalogue rule remains
unchanged. No replacement pairs or new performance estimates.

## Scope and checks

The [plan](id-bandstereo-exports-plan.md) preceded the center replay,
with the count check added separately. The [code](id_bandstereo_exports.py)
checks hashes, recreates the crop join and verifies the 172 original
center lists from audio. One clip outside the original pair pool
cannot provide the required S19A vector. The dialogue comparison
searches all 1,270 S19A and 1,284 dialogue rows on this tag, with
six and two respectively lacking qualifying vectors. An independent
recount from saved crop membership and cumulative click times gave
the same 96 clips and 228 pairs. [Clip counts](id-bandstereo-exports-clips.csv)
distinguish incomplete vectors from unmatched rows.
[Pair counts](id-bandstereo-exports-pairs.csv) report inclusion
checks separately from center equality.

This audit holds the original crop timeline, guard masks, types and
recording groups fixed. It cannot certify alternative background
screens, newly eligible pairs, subsequent responses or physical
source identity. Agreement between exports of one recording gives
no independent attribution.

Replay with Python 3.11.6, NumPy 2.4.6 and SciPy 1.17.1. Supply
`S01/DominicaCodas.csv`, `S01/sperm-whale-dialogues.csv`,
`S19A/retagged.csv`, `S58B/codamd.csv`, the 172 used March 2015
`S07/<clip>.wav` files in the [inventory](id-audiochannel-inventory.csv)
and the [mono component table](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-fineminimal.md#replay) under
`../inputs/`.

```sh
python3 -IB experiments/id_bandstereo_exports.py ../inputs
```

Exploratory audit by @alitsvin with Codex. Credit to the Dominica
Sperm Whale Project, Sharma et al. ([S01](../SOURCES.md#s01-dominica-dialogues)),
Paradise et al. ([S07](../SOURCES.md#s07-wham-clips)), Assayag et al.
([S19A](../SOURCES.md#s19a-retagged-deployment)) and Beguš et al.
([S58B](../SOURCES.md#s58b-spectral-labels)).

[Repeating the analysis on the 228 supported pairs](id-bandstereo-portable.md) preserves the advantage over earlier sound. Time remains confounded.
