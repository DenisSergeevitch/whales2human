# T02 · First-pulse departures did not improve the wearer's return forecast

**Inconclusive at the planned coverage.** Adding the first pulse interval's
departure from recent spacing under the same Whale label within a REC
increased held-date mean absolute log-latency error from **0.588979 to
0.599225** on 386 marked returns.
Only five dates had ten returns, one below the frozen support requirement.
This is an exploratory comparison on spent observations.

@SeiOkami with OpenAI Codex · [PR #1733](https://github.com/DenisSergeevitch/whales2human/pull/1733)
· [Frozen plan](../../experiments/first-pulse-departure/plan.md) at
`64b8b1e5dbda9078b652db40d022e57f933b4cc8` · [Replay](../../experiments/README.md#first-pulse-departure-and-wearer-return)

## What the pulse added

At the first marked click of a putative other voice plus 10 ms, predict the
wearer's next marked start within eight seconds, given that one is marked.
Both models use the wearer's own clock, recency and activity under both role
labels, plus the current first-click inter-pulse interval and the median of
up to three recent first intervals for the cue's Whale label within the same
REC. The added feature is the absolute log ratio of those two interval
measurements. A negative slope would suggest
an earlier return after a larger departure. This differs from testing
absolute spacing alone, steadiness across three clicks, or the wearer's rise.
[#398](../current/first-beat.md) · [#685](ipi-clarity.md) ·
[#1587](https://github.com/DenisSergeevitch/whales2human/pull/1587)

Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project
provided the [S19A](../../SOURCES.md#s19a-retagged-deployment) table. All 14
dates overlap earlier work, with one primary tag per date and only a
duplicate-wearer screen from alternate views. Each fit holds out a whole
date. All models score the same returns within each comparison. Errors are
in units of `log(wait_seconds + 0.1)`, averaged first within each date.

| Date | Returns | Absolute spacing | Plus departure |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 4 | .969030 | .992930 |
| 2014-04-24 | 0 | | |
| 2014-04-29 | 6 | .572391 | .611463 |
| 2015-03-02 | 184 | .679782 | .681014 |
| 2015-03-19 | 25 | .751423 | .750453 |
| 2015-03-26 | 68 | .540824 | .543554 |
| 2015-03-31 | 33 | .634924 | .636400 |
| 2015-04-01 | 28 | .505661 | .506997 |
| 2015-04-07 | 7 | .764616 | .767921 |
| 2015-04-10 | 7 | .234900 | .238974 |
| 2016-04-12 | 9 | .416550 | .416580 |
| 2016-04-24 | 2 | .424978 | .431905 |
| 2016-05-12 | 6 | .820593 | .822083 |
| 2016-05-13 | 7 | .341052 | .389656 |
| **Equal dates** | **386** | **.588979** | **.599225** |

1,770 valid non-wearer onsets in 2,896 primary rows yielded 590 issues.
Release buffering excluded 34 and competing clicks 67. Wearer history
excluded 423 for short history, 3 for uncertain or tied history and 606
for timing outside the gate. Pulse and caller-history exclusions were
7 missing cue intervals, 8 tied histories and 32 missing history intervals.
Of 590 issues, 37 had no subsequent marked wearer start, 66 were too late or
past the release buffer and 22 had ambiguous targets. The 465 scorable issues
referred to 386 distinct wearer starts, leaving 79 repeats. Truncating future
rows and click lists at the decision preserved all 1,770 issuance decisions
and eligible feature vectors. Twelve rows in the primary table have unknown
end times.

## Challenges to the forecast

| Comparison | Returns | Absolute spacing | Plus departure |
| --- | ---: | ---: | ---: |
| All scorable issues, including reused targets | 465 | .649686 | .658063 |
| Largest date removed and refitted | 202 | .589357 | .604101 |
| Strict attribution and timing, fixed fits | 198 | .824166 | .839204 |
| Near-half and near-double values excluded and refitted | 374 | .594228 | .606883 |

The ordinary history-only fit scored .582541 and the training median .894062.
Departure helped one date and its slope was negative in three of 13 fits.
Single-date deletions of fixed predictions gave gains from −.011181 to
−.007050, where gain is absolute-spacing error minus departure error.
On the 368 rows with a same-role shift available the actual gain was −.009819.
All 199 within-recording rotations of the departure feature beat that gain
(upper tail 1.0). These checks measure stability on reused encounters.

The strict check excluded 164 rows with a wearer end that was ongoing or
unknown, 20 with less than 100 ms between issue and return, and five with
disputed wearer marks, with overlapping exclusions. After the first score we
corrected a floating-point boundary comparison in the alias diagnostic to
use the exact decimal threshold in the plan. The excluded count changed
from 11 to 12, and the alias-restricted gain from −.012600 to −.012655.
Primary eligibility and headline losses were unchanged.

At S19A lines 3896→3897 (header counts as line one), the next wearer start
was 0.191 s after issue. Departure increased absolute log error from .815 to
1.082. At 1446→1447, with a 4.364 s return, it reduced error from .081 to
.023. The optional trace provides every scored row and error.

A separate direct scan of S19A using rational clocks and a weighted least
squares implementation independently recovered the 590 issues, 465 scorable
targets before deduplication, all 386 selected target rows and the primary
predictions to within 10⁻¹². This repeats the computation on the same
recordings.

## Bout-boundary sensitivity · 2027-01-02

The [source audit in #2595](https://github.com/DenisSergeevitch/whales2human/pull/2595)
records `coda-numbers-restart` in `tools/known-faults.csv`. Non-wearer Whale
numbers restart at Bout boundaries, which can occur inside a REC. The
frozen score compares the same label within a REC. Eight selected cues, all
on sw061b, used at least one reference interval from another Bout. At CSV
line 854 (Bout 39), all three role-2 reference rows, lines 849–851, came
from Bout 38, where that number may identify a different whale.

The retrospective replay limits cue histories, wearer histories, and return
targets to the same Tag, REC, and Bout. Collision and onset-tie checks still
use the entire tag clock. Fits still hold out a whole date. The rotation
blocks are sorted by Tag, REC, and Bout as text, then by numeric Whale
label. The replay draws 199 shifts with the frozen seed.

| Grouping | Issues | Scorable | Distinct returns | Absolute spacing | Plus departure |
| --- | ---: | ---: | ---: | ---: | ---: |
| REC (frozen) | 590 | 465 | 386 | .588979 | .599225 |
| REC and Bout | 585 | 462 | 384 | .589370 | .599571 |

The Bout-restricted rotations covered 360 returns across 13 dates. Observed
gain was −.009796, with an upper tail of .995. The 2015-03-02 count
fell from 184 to 182, and five dates still met the ten-return floor. The
replay is inconclusive at the planned coverage.

## What would settle it

The table's local labels and recorded arrivals cannot establish who heard a
sound. The [blind pulse audit](../current/audio-ipi.md) showed that non-wearer
intervals can reflect pulse-picking errors, including half reads. This test
cannot measure missing returns, movement before the cue, or biological
novelty. A useful next test needs new continuously marked synchronized
encounters with verified first pulses, confirmed sources and prior wearer
activity. At least six encounter dates need comparable return coverage.
