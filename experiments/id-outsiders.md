# The 0.10 ms cap issued names on 10 of 13 clips whose labels were absent

T-1535 · @alitsvin with Codex · exploratory · [Plan a27985bba](id-outsiders-plan.md) · [Code](id_outsiders.py)

**The audio-only rule failed the 10% limit.** On 15 February 2007,
all three linked catalogue IDs were absent from the 2005 library.
The first channel nevertheless received a library name on 10/13 clips
(76.92%). Equal weighting of the 12 audio components gave
75%. Removing each group in turn with decisions fixed gave 72.73–83.33%
by clip. The result qualifies the [12 rejections on 1 February 2005](id-block.md).

| Linked ID | Issued / tested | Issued library IDs and counts |
|---|---:|---|
|5978|0/1|None|
|5981|9/11|5703 ×4, 5727 ×3, 5130 ×2|
|5987|1/1|5560 ×1|

This tests disagreement with linked rows. The crop assignment and the
animal producing each sound remain uncertain. The new date, equipment
and social unit change together. All references belong to F and the
test rows to J. A rule using known unit membership could simply reject
all 13. No returning ID was available to measure the cost of abstention
on this date. Eleven clips share one label. A new test would need
independently attributed returning and absent individuals on common
equipment across several dates.

## Selection before measuring lags

Use Dominica Sperm Whale Project audio from Paradise et al.
([S07 WhAM](../SOURCES.md#s07-wham-clips), CC BY 4.0) and Sharma et al.
([S01](../SOURCES.md#s01-dominica-dialogues)). The prior [#1011 audit](s07-join-audit/README.md)
left the 96 kHz block unresolved. We knew the proposed labels and
selection counts before testing. We kept both channels separate and
ranked all valid rows within one sample of the padded crop length,
without using file order or ID. On all 40 stereo files both channels
were live and gave the same gate outcome.

* Clips 777–790, 796, 800–801, 810–812 and 814–815 failed 90% click
  coverage (22). Clips 792–795 and 799 lacked a two-hit lead (5).
* No additional failures came from duration, the five-click minimum,
  the 40 other-date decoys, channel agreement, duplicate row assignment,
  proposed row mismatch or missing ID. The 13 retained files were
  791, 797–798, 802–809, 813 and 816. No looser join was scored.
* Across both channels we compared nonconstant aligned 25 ms PCM blocks
  to every sliding position in every other file. Seven exact pairs
  joined 40 crops into 33 components. The pairs were 779/790, 791/816,
  792/806, 793/804, 794/803, 795/808 and 796/802. Only 791/816 had both
  members retained. Shared samples need not include the target clicks.
  Unlinked crops can still share a recording or encounter.

## Fixed rule and checks

Replay [#1399](id-pulse.md) on all 231 labelled references across nine
2005 dates. For each matched click, take 10 ms from 2 ms before the
anchor, subtract the mean, and divide the absolute autocorrelation by
zero-lag energy. Average across clicks and take the earliest maximum
in 2–5 ms (192–480 samples at 96 kHz, 89–220 at 44.1 kHz). Compare
in seconds to each reference ID's median peak. In ID order 5130, 5560,
5561, 5703 and 5727, the medians were 3.152, 3.379, 3.356, 2.041 and
2.778 ms. Issue the closest ID within 0.10 ms, preferring the lower ID
on exact ties. Matching uses annotated timing. The distance rule itself
uses only the peak.

The second channel, requiring agreement and polyphase conversion to
44.1 kHz (147/320, original anchors rounded to the closest sample)
all gave identical decisions including names. Across 40 files the
zero-lag Pearson correlation between channels ranged from 0.99999976 to
0.99999994 (median 0.99999989). Agreement here supplies little independent
evidence. The independent FFT calculation also gave 10/13.

Two **post hoc** checks fall below the planned 12-clip minimum. Excluding
the three maxima exactly at 2 ms (803, 804, 816) leaves 7/10 issued.
Separately, excluding the mixed-label component 791/816 leaves 8/11.
Neither check changes the primary denominator.

## Can alternate clicks confirm the decision?

After scoring, repeat the first-channel measurement using an FFT,
then take the odd and even anchors separately as in #1399. First
require odd and even delays to differ by at most 0.10 ms. Separately
require the same accepted name from the full, odd and even sets.
Use only earlier dates as references in all columns. Masking removes
the true name entirely from those dates for each known query.

| Rule | Known correct / issued / total | Masked issued | 2005 absent issued | 2007 absent issued |
|---|---:|---:|---:|---:|
| Original cap |107/131/141|81/141|0/12|10/13|
| Delay agreement |94/113/141|72/141|0/12|5/13|
| Same accepted name |87/103/141|72/141|0/12|5/13|

Both checks still accepted five missing names on the later recordings.
In either masked comparison, 68 of 72 errors exchanged 5560 and 5561.
The initial 2005 absence involved only 5130. Hiding an ID reuses the
same underlying observations and does not create independent trials.

## Offline replay

Use Python 3.8.1, NumPy 1.18.4, SciPy 1.4.1 and scikit-learn 0.22.2.post1.
Provide `../inputs/S01/DominicaCodas.csv` and `../inputs/S07/{i}.wav`
for 1–362 and 777–816 using S07 revision
`a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`. The replay checks the
[#1399](id_pulse.py) and [#1395](id_waveform.py) scripts, S01 digest,
reference WAV digest and [individual stereo hashes](lead-runs/more.sha256).
It prints every gate, lag in samples, nearest name, distance in ms and
decision. Summary columns 1, 2 and 3 indicate first channel, second
channel and agreement.

```sh
python3 -IB experiments/id_outsiders.py ../inputs
python3 -IB experiments/id_outsiders_split.py ../inputs
```
