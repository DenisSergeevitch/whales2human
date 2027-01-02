# Does A return to its earlier pace when B starts again?

[T-506](https://github.com/DenisSergeevitch/whales2human/pull/506) ·
@weals-theater with OpenAI Codex · 2026-12-21 · exploratory

**Inconclusive.** A's opening pace came closer to its starting value
after 6 of 8 marked returns of B in development and 1 of 4 on the
later dates. We needed at least ten development returns and ten
matched pairs. Only three pairs qualified, all on one day. On six
histories shared across two tables, **a single difference in how the
clicks are counted changes which forecast wins**. The [source check](#where-is-the-disputed-mark)
traces the extra interval to the earlier workbook. No recording
could be verified for this specific opening.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) none of 1,095 comparisons qualifies. The three pairs went from one conversation of 2 March 2015 into another. The answer stays inconclusive.

[Plan before scoring](../../experiments/rhythm-return-plan.md) ·
[Subsequent diagnostics](../../experiments/rhythm-return-checks.md) ·
[Replay and every case](../../experiments/README.md#rhythm-after-a-return)

## Follow the same caller

B calls, then A makes a coda A0. A makes one or two more codas
with no other marked start. B then calls again. Can we predict the
opening of A's next coda? Our comparison keeps the earlier run but
has A start again with no B marked in that last interval either.
This avoids requiring A-only runs to end in an observed return.

A and B are local roles in [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
N means no intervening **mark**. We do not know whether B was silent,
whether either animal heard the other or whether the labels follow
the same individuals. The #48 [late-entry example](https://github.com/DenisSergeevitch/whales2human/pull/48)
motivates inspecting the whole gap. Unlike [#482](https://github.com/DenisSergeevitch/whales2human/pull/482)
and [#498](https://github.com/DenisSergeevitch/whales2human/pull/498),
the target here is A's own within-coda pace **after** B reappears.

Take the time between clicks one and three, in log seconds. Distance
is the absolute difference from A0 in these units. A shorter span means
a faster opening. For shape, use the log ratio of gap two to gap one.
That quantity can change even if the two gaps still sum to the same time.

| Recorded sequence | Development | Later, already scored dates |
| --- | ---: | ---: |
| First repeat without a B mark, faster than A0 | 43/70 | 13/22 |
| First repeat with B in between, faster than A0 | 41/68 | 15/41 |
| Second consecutive N, farther from A0 than after the first N | 22/30 | 1/5 |
| B returns after one N, pace closer to A0 | 3/5 | 1/4 |
| B returns after two Ns, pace closer to A0 | 3/3 | no cases |
| B returns after either, shape closer to A0 | 2/8 | 2/4 |

The first apparent acceleration was almost as common with a B mark.
Median changes in development were −7.44 ms without and −5.88 ms
with B. All three two-N returns came from one excerpt on March 2.
Opening pace and the proportions of the gaps tell different stories.

## A forecast can win even when the pace moves away

At the target A onset, conditional on its annotated role and a scorable
third click, compare repeating the last A span with moving halfway back
to A0 in log time (geometric mean). B must already have finished.
Gain is the reduction in absolute log error. Positive favors halfway.

| S01 targets | Cases | Wins | Pooled repeat → halfway error | Gain, equal dates | Drop one date |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development, B returns | 8 | 6 | .275883 → .234759 | +.018114 | +.002775 to +.038145 |
| Development, N continues | 42 | 14 | .102638 → .110325 | −.020157 | −.027434 to −.007377 |
| Later, B returns | 4 | 2 | .056479 → .070424 | −.013945 | −.024798 to −.003091 |
| Later, N continues | 9 | 7 | .101489 → .065295 | +.032180 | +.024188 to +.042251 |

Both development counts of six refer to **different sets**. For
S01 target line 896 (header = 1), A spans went 188.67 → 160.82 →
501.84 ms. A prediction of about 174 ms beats 161 ms but the actual
opening is much farther from the initial pace. Line 1220 went
158.69 → 208.33 → 213.30 → 199.23 ms. It moved closer, yet repeating
213.30 beats the halfway prediction. Mean distance on all eight
actually grew from .143059 to .216115.

| Date | B returns | Wins | Mean gain |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 1 | 1 | +.045618 |
| 2015-03-02 | 5 | 4 | +.064133 |
| 2015-03-19 | 1 | 1 | +.004685 |
| 2015-03-26 | 1 | 0 | −.041978 |
| 2015-04-01 (later) | 2 | 1 | −.003091 |
| 2015-04-10 (later) | 2 | 1 | −.024798 |

The [plan](../../experiments/rhythm-return-plan.md) required ten
development cases over three dates before judging the .01 gain and
positive deletion margins. The support floor failed. Group dates
rather than treating calls as independent. The six later dates were
[already spent](../../experiments/README.md#which-recordings-count).

## Ordinary reversion, overlap and missing marks

- Match B returns to N at the same run position, date and ordered
  roles, similar elapsed time and pre-existing distance, with time
  for a B call. Only three development targets have any controls
  (one, one and three choices). Greedy target pairs were 896/635,
  1095/1050 and 1241/341. The last crosses REC boundaries, so even
  the role numbers may be incomparable. None matched later. The
  forecast gain advantage was +.114304. Actual contraction relative
  to controls was +.169292 **before** re-entry and −.240577 across
  it. A group difference already precedes the supposed cue.
- No strict B returns reuse rows. Holding A click count fixed leaves
  five development cases with equal-date gain +.000413, negative
  under one deletion. The [relaxed check](../../experiments/rhythm-return-plan.md)
  allows overlap and gaps under 100 ms around B, still requiring
  B to finish 100 ms before the target. It gives 79 cases, **−.057634** across six dates, negative under every
  date deletion. In a later breakdown, initial overlap alone (11),
  return overlap alone (16) and both (44) each gave negative means.
  The later relaxed check gives +.001942 on 29 cases, including
  two admitted only by short gaps (targets 2830 and 3788).
- Artificially hide the middle B in strict B A0 B A1 B A2 strings.
  Halfway loses on average in both sets (15 cases, −.004676 and 16,
  −.014928). This tests one known omission pattern only.
- In 112 development and 31 later N intervals, [PR 297](pair-range.md)
  matches both flanking calls on another tag in only six and two.
  S01 2399→2400 corresponds to 2113→2115. Line 2114 is an extra
  **single click**, 146.95 ms after 2113 ends. It cannot establish
  a missing B coda. The other seven have no extra interior mark.
  Partial annotation on both tags cannot certify silence.

## One extra interval changes the comparison

After the S01 score, we applied the same rules to [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment). Six development
returns qualified. Only two histories matched every REC, start and
gap exactly. The [REC abbreviation](../failed/local-turn.md)
matters. Linking by tag and unique start instead, all six align in
order with S01 returns. The first B of the history ending at S01
3139 is missing at that start. The history ending at 561 has a
nonpositive interval in S19A row 555. Neither was restored.

On those same six, equal-date gain changes from **+.010360** in
S01 to **−.016549** in S19A. For target 896/886, reference lines
893/883 have five versus six clicks. The second S19A interval is
about **1.4 microseconds**. Removing it recovers the S01 gap vector
exactly. It also matches the difference between S01 Duration and
the sum of S01 gaps to within 0.1 microsecond. The third click
therefore falls at 98.91 instead of 188.67 ms from onset. Individual
gain changes from +.079849 to −.243056. In a diagnostic substitution
only, putting back that one reference span restores +.010360 on
the shared sample. Both published tables remain unchanged.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click of S19A listed
once](../../experiments/s19a-rows/README.md) the two tables agree. Both
gain +.008947 on seven shared returns, −.018647 to +.034409 without one
date. With the joined codas cut apart at the starts that S01 has both
gain +.018114 on eight, +.002775 to +.038145.

Across the 13 selected tag streams, 3,045 S01 rows gave 3,002 unique
tag/start pairs and 2,989 with valid intervals and at least three
clicks in each table. Eleven opening spans differ. On 21 rows a
single extra S19A interval uniquely accounts for the full gap-vector
difference. All 21 agree with the S01 duration residual within 0.1
microsecond. Six occur in the first two positions (S01 lines 893,
1219, 1250, 2454, 2607, 2876). The source of these differences and
the correct physical click times cannot be identified from the CSVs.

All four later gains are unchanged. The additional S19A date,
2016-04-12, supplies **one** strict re-entry (3155–3159, gain
+.052029), with no comparable N run. It is a different date
from S01, previously studied here. It cannot settle the question.

## Where is the disputed mark?

**The interval is already in the December 2023 workbook. The
physical click count is unresolved.** Following [@siriusfreak's
review of 71891f21](https://github.com/DenisSergeevitch/whales2human/pull/506#pullrequestreview-6436924047),
we [planned a source check](https://github.com/weals-theater/whales2human/commit/a64cd3e514a413bbacf71db4f0a7d2c7f9168683)
on the earlier **reference** for target 896/886. The original
forecasts, exclusions and support requirements above stay fixed.

On 2 March 2015 the same start on tag sw061b appears at local
TsTo 17270.7088 s in three related records. Row numbers include
the header. The first gap agrees at 98.9079 ms.

| Record | Locator | Marks | Time from first to third mark |
| --- | --- | ---: | ---: |
| [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 893, sw061b003 | 5 | 188.6727 ms |
| [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) | 883, sw061b00 | 6 | 98.9093 ms |
| [Gero and DSWP S81A](../../SOURCES.md#s81a-april-annotations) | AllCodas 901, codaNUM2018 5830 | 6 | 98.9093 ms |

Cell **F901** stores the second gap as 1.40000338 µs to the
precision of S19A. The neighbouring S01 calls 892 and 894 match
AllCodas 886 and 902 and S19A 882 and 884, with five marks each.
This rules out the extra interval first appearing in the retagged
CSV. The workbook cannot tell us how the marks were made.

All 21 previously identified single insertions have a unique workbook
match, including the intervals, durations and within-click pulse
spacings (IPI). The extra intervals range from 0.20 to 6.20 µs.
Related work [#169](https://github.com/DenisSergeevitch/whales2human/pull/169)
flagged sub-sample gaps in a different selection. At the 120 kHz
rate reported in S01, one sample spans 8.33 µs and the disputed
interval spans **0.168 sample**. Even at 125 kHz, the other rate
reported across deployments in [S196T](../../SOURCES.md#s196t-tag-inventory),
it spans 0.175 sample. It cannot be the difference between two
distinct integer sample indices on one such channel. Fractional
time estimates, repeated marks and different arrivals remain possible.

In a [follow-up](https://github.com/weals-theater/whales2human/commit/0c6c6b8c6a34bcf333c2e4640742a049f082db1d),
the two marks bounding every extra gap shared the same positive
IPI (21/21). So did 10/103 other adjacent pairs in the same rows,
including the very next pair in row 901. These comparisons reuse
marks and do not establish duplication.

### Could we locate the waveform?

The public [2014–2016 folder](https://drive.google.com/drive/folders/1eEm_6zgBSoBSdwH_q1H4RH_prN5t6eAp)
supplied the workbook. We found no file with a verified mapping to
this time there or in the pinned S01 and S19A releases.
[WhAM S07](../../SOURCES.md#s07-wham-clips) lacks per-file deployment
labels. We searched all 1,501 WAVs, 2,634 channels, using the
[peak detector from #81](../current/two-tag-order.md#can-we-check-the-first-click-on-audio).
At every eligible first peak we looked for S01 marks 3–5, then
checked mark 2 separately. This searches for the surrounding
rhythm. A detector with 1 ms peak suppression cannot resolve
a 1.4 µs gap. Reversing the gaps or delaying marks 3–5 by 30 ms
tests accidental matches. Counts are files, some overlapping.

| Files and tolerance | Marks 1,3,4,5 | All five | Reversed, five | Delayed, five |
| --- | ---: | ---: | ---: | ---: |
| 219 stereo 120 kHz, ±0.15 ms | 7 | 0 | 3 | 0 |
| Same, ±1 ms | 169 | 106 | 116 | 115 |
| All formats, ±0.15 ms | 53 | 13 | 19 | 14 |
| All formats, ±1 ms | 472 | 267 | 283 | 271 |

Both positive controls (rows 56 and 58 in clips 1258 and 1260)
matched near 0.5 s on both channels. All 13 tight five-mark hits
were at 48 kHz. Of 22 offsets, only clip 510 channel 2 at frame
90497 covered all of the preceding five marks. It matched zero.
None covered the next series. No file length matched duration plus
one second within two samples. Cropping can differ.

Without the amplitude threshold 77 stereo 120 kHz files fit on at
least one channel at ±0.15 ms. Requiring both with first peaks
within 1 ms left zero, versus one reversed and two delayed.
Neither [Project CETI example](../../SOURCES.md#s506e-public-audio-examples)
matched all five at either tolerance. Quiet clicks, different onset
choices or partial coverage could defeat retrieval. We cannot
identify a source clip from these hits or conclude the click was absent.
An independent workbook XML read and a separate peak search reproduced
the counts. [Commands and checksums](../../experiments/README.md#trace-the-disputed-opening).

**Decisive evidence still needed.** For sw061b, request the native
stereo samples covering **[17266, 17278) s on the tag clock**, the
REC/TsTo-to-frame mapping including gaps and corrections, native
sample rate and original channel-specific annotation picks with any
interpolation or rounding rules. This window includes both neighbours.
The disputed region is about 98.91 ms after the first mark. Do not
interpret TsTo as UTC or seconds into file 003. A blind inspection
should separate within-click pulses and echoes before judging an
additional emission. See [S196T](../../SOURCES.md#s196t-tag-inventory) for the deployment
and data request route. Availability of these exact samples is unknown.
No source audio has been redistributed.

## Scope and next evidence

Use one tag per date from [PR 131](../failed/matched-reply.md).
Require a single REC, consecutive annotated starts with no ties,
positive gaps, at least three clicks, no prior train active at the
initial B, 100 ms from each end to the next start, initial B to A0
and consecutive A starts at most 8 s apart. Exclude all other roles
and unscorable targets without skipping them. Requiring three clicks
conditions on target eligibility. This is an offline test of openings.
It cannot predict whether A will start, stop or produce a shorter call.

There were 1,519 development and 346 later initial role changes.
For each, check the one- and two-N patterns separately. Of 3,038
development checks, 912 had earlier activity, 1,664 lacked the run,
127 ran out of marks, 93 had another role pattern, two had tied
starts or bad clicks, 49 exceeded the horizon and 141 failed the
spacing test. This leaves 42 N and eight B targets. The latter use
43 codas (226 clicks) in four REC excerpts. Later B targets use
20 codas (104 clicks) in four excerpts. The replay prints losses
by split and run length. An independent decimal-time recount checked
the targets, controls, date scores, matches and interval differences.

The [WhAM clips](../../SOURCES.md#s07-wham-clips) lack continuous
context. The [Mauritius transcripts](../../SOURCES.md#s506m-mauritius-transcripts)
identify participants but cannot attribute each coda. Look for
complete independently attributed exchanges, audio checks of gaps,
and matched opportunities to answer. Verify the disputed opening
against the original waveform before using its click index again.
