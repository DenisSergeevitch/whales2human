# Could an hourly interruption cover window 9?

T-4954 · [#4954](https://github.com/DenisSergeevitch/whales2human/pull/4954) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**A ten-second interruption at any fixed period between 59 and
61 minutes cannot touch window 9 under this model.** Other hours on
the same recorder contain too many listed marks. The conclusion
holds even allowing a 30 s difference between the tables, ±1 s of
jitter at each occurrence, one spurious mark in every interruption
and one completely missed repeat. This wider test came after the
first result. A single dropout or an unmarked coda remains possible.

[Primary plan before scoring](https://github.com/weals-theater/whales2human/blob/8d187dcc271b5bd76da9bf4b22401b404f59cd8d/experiments/hourly-gaps/plan.md)
· [Counts and examples](check.txt) · [Sensitivity plan](sensitivity-plan.md)
· [Wider periods](sensitivity.txt) · [Predictive check](predict.txt)
· [Proof and reusable tool](method.md) · [Independent test](exact.md)

## Why this particular gap?

In the original [T-4557 analysis](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/README.md),
239 hypothetical starts can erase an excess of changes between
labels. Every reconstruction at that minimum needs a start in
each of 16 specific gaps on sw15_061b off Dominica, 2 March 2015.
Two listed starts t,u with 10 < u−t ≤ 20 s can be joined by a
single start in W=[u−10,t+10]. There are 32 such windows after
exclusions. Window 9 is the shortest required one at 1.4731 s.
At 306 insertions no single window is required.

The [D3 manual](../../SOURCES.md#s4954d-dtag-3-timing-metadata)
describes temporarily bypassing hydrophones to check self-noise.
One example lasts ten seconds. The manual mentions roughly hourly
use. It separately describes reopening a file while keeping all
samples. We know the device family from the Dominica studies.
**We found no evidence that a particular schedule was enabled on
these tags.** If a technical break did recur, an apparent pause in
a click list could reflect recording or annotation practice. The
test asks whether such breaks could cover this window at all.

## Hide the target hour

Keep all 22,812 distinct 061b search times from S429C but ignore
a guard extending 1,800 s on each side of W. Consider an
interruption that touches even one point of W. Other interruptions
have the same fixed period, with up to one second of jitter
chosen separately for each. Allow 1 ms uncertainty per mark. With up to 5 s of
constant offset between S19A and S429C and a 5 s half-duration,
the unknown nominal center spans **23.4751 s**. Test every period
from 3599.82 to 3600.18 s. The [interval method](method.md)
covers 36 closed cells of width 0.01 s each. Every possible
period is inside a tested cell.

Seven other occurrences fit wholly inside the observed time span.
For each occurrence below, the lower bound counts marks which
cannot all escape the interruption for **any** permitted center
and period. The particular marks can change with the schedule.

| Cycle relative to W | −4 | −3 | −2 | −1 | +1 | +2 | +3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Width of the entire candidate interval, s | 36.9151 | 36.5551 | 36.1951 | 35.8351 | 35.8351 | 36.1951 | 36.5551 |
| Guaranteed marks, all | 7 | 15 | 8 | 13 | 0 | 13 | 11 |
| Guaranteed marks, regular trains only | 6 | 15 | 8 | 13 | 0 | 13 | 11 |

**Each of six cycles suffices alone to rule out the schedule.**
This is logical sufficiency on a single encounter. The cycles are
not independent observations. Keeping just the 22,386 inner marks
of trains with at least nine clicks and gaps strictly between 0.2
and 3 s gives the same verdict.

The coda list alone is too sparse to reject the schedule. With
1,230 distinct eligible starts it covers six other cycles. One
example has period 3599.825 s and zero jitter, centered 0.00035 s
after the midpoint of W. This also clears the ignored marks. The
two lists use the same recorder. Different annotation choices can
produce very different constraints from one recording.

## How many false marks would rescue it?

After those results we [recorded additional tests locally](sensitivity-plan.md)
before evaluating the wider intervals and the joint threshold. There
was no public timestamp for this follow-up. Its LF text SHA-256 is
`8f6244cdee29146dba14e0c4da1c6324df74e7894b4f76d7950ed91db24da91a`.

For the original period range and offset, **19 is the smallest
uniform allowance of spurious marks per interruption** that works.
At 18 no common phase and period work. At 19 the following example
fits all seven cycles. The number depends on the stated timing bounds. It estimates
neither the detector's error rate nor actual lost clicks.

* Add −4.591 s to coda times. In search-list seconds set the
  nominal center 9.91865 s before the unshifted midpoint of W.
  Use P=3599.825 s. Move cycles −3 and −1 earlier by 0.609 and
  0.512 s. Use zero jitter elsewhere.
* At cycles −4 through +3, including the previously ignored
  target cycle, [direct substitution](verify.txt) gives
  12, 19, 13, 18, **0**, 1, 18 and 18 marks strictly inside
  the respective 4.999 s half-widths. The 1 ms mark error allows
  the other boundary marks to escape. This example touches W.

**Correction after review.** The guaranteed counts in the earlier
table are lower bounds. Their largest value of 15 cannot establish
an additional cost for fitting all cycles together.
[@YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/4954#issuecomment-6544584942)
and [@DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/4954#issuecomment-6550021508)
found separate minima of **7, 19, 11, 16, 0, 16, 15** in the same
order. Cycle −3 alone requires 19, exactly the joint threshold.

[We reproduced each minimum](minima.txt) by [sweeping](minima.py)
the entire allowed range of the displaced center for that cycle.
A mark counts strictly inside 4.999 s. Test both endpoints and
every mark time ±4.999 s in the range. The count is constant between
contacts and at a contact cannot exceed either adjacent count.
Exact band elimination gives the same answer for each cycle alone.
Dropping −3, the largest remaining separate minimum is 16 and the
joint minimum is 17. Dropping any other one leaves both at 19.
These are checks of the same marks after seeing the review.

| Period range, s | Clock offset | Nominal center span | Closed cells covered | After dropping any one repeat |
| --- | ---: | ---: | ---: | --- |
| 3599.82–3600.18 | ±5 s | 23.4751 s | 36/36 | Excluded |
| 3599.82–3600.18 | ±30 s | 73.4751 s | 36/36 | Excluded |
| 3540–3660 | ±5 s | 23.4751 s | 12,000/12,000 | Excluded |
| 3540–3660 | ±30 s | 73.4751 s | 12,000/12,000 | Excluded |

All four rows use one spurious mark per occurrence. In the last
row the search tested 127 groups with one omitted cycle. The seven
candidate intervals span 205.4751 to 565.4751 s each. These are
ranges for a ten-second interruption, not continuous audio coverage.
The [independent calculation](exact.md) eliminates the common center
algebraically without a period grid.

## Is window 9 unusual?

**The search list excludes 10/16 required and 10/16 other windows.**
The required exclusions are 8, 9, 12, 13, 16, 18, 19, 21, 29 and
30. Examples survive for 2, 5, 20, 22, 23 and 24. No special
susceptibility of the required set is apparent. In total the 32
tests use 201 eligible cycle occurrences, with repeated and
overlapping times. On the separate coda list the number is 188.
Dropping this deployment removes every targeted comparison.

| Change one condition | Required excluded | Other excluded |
| --- | ---: | ---: |
| Allow one entire repeat to fail | 7 | 10 |
| Inner marks of regular trains | 10 | 10 |
| Coda starts alone | 3 | 4 |
| Center periods at 3540 / 3660 s | 9 / 10 | 10 / 14 |
| Translate W by −3600 / +3600 s | 10 / 8 | 10 / 10 |
| Translate W by −60 / +60 s | 11 / 9* | 10 / 11 |

The initial method left required window 20 unresolved at +60 s. A later [stronger jitter test](method.md#how-to-check-a-surviving-phase)
excludes it, bringing that comparison to 10. Hour shifts change
which cycles the guard hides. They are strongly dependent controls.
The [full table](check.txt) gives every window, comparison and
abstention. Without a common time origin or if a file omits elapsed
time, these tests need a different model.

## Can we predict an interruption?

Separately search a full period of possible centers on each tag
using only complete cycles. Each tag gets its own phase, starting
12 s after its first search mark. An example only means the list
permits one schedule on the cycles tested. Uncovered hours, a
different tag and another source of marks can still contradict it.

| Date and tag | Marks | Complete cycles | Whole phase search | Losing one cycle | Widest early phase range, s |
| --- | ---: | ---: | --- | --- | ---: |
| 2 Mar 2015 · 061b | 22,812 | 7 | Example | Example | 919.8 |
| 2 Mar 2015 · 061c | 24,058 | 5 | Example | Example | 869.9 |
| 29 Apr 2014 · 119a | 34,648 | 8 | Excluded | Example | 1164.6 |
| 29 Apr 2014 · 119b | 23,139 | 7 | Example | Example | 1106.7 |
| 31 Mar 2015 · 090a | 28,071 | 9 | Excluded | Unresolved* | 758.4 |
| 31 Mar 2015 · 090b | 25,531 | 8 | Excluded | Example | 593.8 |

The stronger jitter test also excludes 090a with one lost cycle.
Thus an arbitrary phase is possible on 061b even though none can
hit window 9. Both comparison dates have an exclusion. Removing
either leaves one date with an exclusion. The two tags of a date
share an encounter. [T-4599](../gap-order-depth/transfer.md) uses
these same dates for a movement forecast.

**The separate positive test failed for lack of precision.**
At P=3600 s we proposed estimating phase from just three cycles,
then predicting later interruptions on active stretches with
both flanks populated. All six early ranges in the last column
exceeded the 30 s limit. No late trial was issued. There was no
positive prediction to check at ±60 s, against the coda list or
against synchronized audio. The planned recurrence criterion failed
on the full set and with either comparison date removed.

[Planted gaps](predict.txt) show the limitation. Insert the
scheduled gaps on copies of each search list by deleting all but
the earliest interior mark. Try zero drift and both period endpoints
with alternating jitters, at a fixed phase on six tags and also
at W9. The exclusion method retained the true phase in **21/21**
trials. The forecasting rule abstained on **21/21**, even after
29 to 131 marks were removed per trial. Survival is a check against
false exclusion on these examples. There is no demonstrated ability
to detect an actual schedule.

## Coverage and next evidence

A recurring dive phase, a change of annotation file and a disabled
hydrophone can all leave empty stretches. There is no list of raw
file boundaries here. The [S07 inventory](https://github.com/weals-theater/whales2human/blob/b56d15284459ab07beb86c7bf40b2b00d8b4fd4d/experiments/hidden-boundary/audio.md)
inferred from S19A covers only part of window 2 among the required
windows. There is no independent timing for these clips.
[T-4932](https://github.com/DenisSergeevitch/whales2human/pull/4932)
also warns that another tag's arrival may fall outside a narrow
projection. A local clock skip, pauses of another duration,
nonperiodic missing audio, weak calls and annotation omissions
remain open. See the [start detection guide](../../theories/current/start-detection-guide.md).
This test neither recovers a caller nor measures a listener.

Check XML AUDIO MUTE events, raw sample-block timestamps and flags
for gap versus zero-fill for both streams before inferring whether
an interruption actually happened. Compare them with the export
origins of sss and TsTo and with continuous sound early and late.
[Known skips on other tags](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
make a common time base conditional.

## Replay and sources

Use Python 3.11+ and only the standard library. Keep the original
files outside the repository. Set `CSV` and `CLICKS` to their
absolute paths. The [reader](archive.py) checks SHA-256 before
reading either file. From the repository root run

```sh
cd experiments/hourly-gaps
python3 -IB tests.py
python3 -IB check.py "$CSV" "$CLICKS"
python3 -IB predict.py "$CSV" "$CLICKS"
python3 -IB sensitivity.py "$CSV" "$CLICKS"
python3 -IB verify.py "$CSV" "$CLICKS"
python3 -IB exact.py "$CSV" "$CLICKS"
python3 -IB minima.py "$CSV" "$CLICKS"
```

Compare the first four field outputs with [check.txt](check.txt),
[predict.txt](predict.txt), [sensitivity.txt](sensitivity.txt)
and [verify.txt](verify.txt). Compare the last with [exact.txt](exact.txt).
Append `--all-examples` to the
check command for every surviving window. The [boundary tests](tests.py)
include 2,592 small parameter combinations. Codex wrote the
interval screen and checked all 19 printed examples. A separate
Codex implementation reads the inputs again and checks the exclusion
counts (20 search and 7 coda), all four wider tests and the
threshold of 19.

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques and original tag teams including the Dominica
  Sperm Whale Project (DSWP). Use clall.txt under Related Files in
  the [analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
  Only distinct sss per tag. No depth used.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, DSWP fieldwork. [Retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use the original 1,266 starts after ties and nonbinary exclusions
  to derive the 32 windows. For the coda screen use distinct starts
  of rows with at least four clicks and all gaps present and positive.
  No 061c coda list. Separate data terms unclear for both tables.
  No source rows, absolute mark times or audio redistributed.
* [S4954D](../../SOURCES.md#s4954d-dtag-3-timing-metadata), Mark
  Johnson's [D3 XML manual](https://soundtags.wp.st-andrews.ac.uk/files/2013/01/d3xmlfiles.pdf#page=5)
  and [cue reader](https://github.com/animaltags/tagtools_matlab/blob/19c4f38abd376cd2e16b1928091e874e30863a55/tagiofuns/get_d3_cuetab.m)
  describe possible acquisition states. [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
  and [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)
  describe the campaign. [Paradise et al., S07](../../SOURCES.md#s07-wham-clips)
  for the earlier clip coverage only.
