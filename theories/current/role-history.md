# Do neighboring voices improve on simple timing forecasts?

T-922 · [#922](https://github.com/DenisSergeevitch/whales2human/pull/922)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory
· [Plan](https://github.com/weals-theater/whales2human/commit/1e2e6e385226b2c50a113ab43aa25bb2671d8416)
· [Replay](../../experiments/README.md#neighboring-voices)

**Retire three forecasts. Leave five open.** The two pulse cues
lost their small advantages over history on adding other receivers.
One spectral cue still lowered error against history. All three
lost to the training median under every omission of one scored day.
The measurements might reflect the receiver or a shared rhythm.

## Eligibility in both directions

At the marked end of A, condition on B starting next at least 50 ms
later in the same recording. Use earlier P of B's local role. Only
P and A enter predictors. Annotations may only be available offline.
These are reused Dominica Sperm Whale Project recordings.

1. **Other role to wearer.** On every [S19A](../../SOURCES.md#s19a-retagged-deployment)
   tag, keep consecutive P,A,B with the same credited wearer at P
   and B and unassigned local role 2 at A. Of 378 such triples with
   usable A, 374 pass the unique-start and gap checks (at least three
   marks, first two gaps at least 10 ms). A competing same-day wearer
   credit on another tag with all gaps within less than 2 ms removes
   ten. Require P to finish before A, two successive onset separations
   at most 30 s and the A to B gap above, leaving 99 triples on 12
   dates (261 distinct rows). All have the first three inter-pulse
   intervals (IPIs) in 1–10 ms for both P and A. B pulses are unused.
   Assignment remains uncertain, see [#748](https://github.com/DenisSergeevitch/whales2human/pull/748).
2. **Wearer to other role.** Reproduce [T-910](https://github.com/DenisSergeevitch/whales2human/pull/910)
   using Assayag et al. S19A and [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels).
   Take a five-click wearer A between two local role 2 calls. Use the
   most recently completed eligible P ending 50 ms to 60 s before A
   starts, and B within 10 s of its end. The same veto now includes
   equality at 2 ms for A. Of 933 credited calls, 234 have an eligible
   next call, 228 pass the veto and 199 survive history, name, duration
   and label checks (509 rows on 12 dates). All 199 have five complete
   [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
   spectra. One singleton date drops out. P and B could be different
   animals. No direct arrival path or evidence of hearing is assumed.

## What could the cues predict?

Each row expects a positive association. Prior cue losses for 1–3
and 8 come from [the earlier screen](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen)
on 81 pulse and 161 spectral triples. Items 4–7 retain the T-910 tasks.
Loss is date-balanced absolute error except for clipped Brier on 3,6,7.

| # | Cue in A | Target | Prior cue loss |
|---|---|---|---:|
| 1 | Second minus first absolute IPI change per second | Log B/P mean gap ratio | .154947 |
| 2 | Negative absolute second IPI error under time interpolation | Negative absolute change in first gap share of span | .040035 |
| 3 | Count of strict crossings of P's median initial IPI | First vs final gap order reverses | .052302 |
| 4 | Manual vs automatic majority disagreement | Log seconds to B | .836152 |
| 5 | Isolated third label | Change in log second/first gap ratio | .116254 |
| 6 | Late minus early label changes | B has three clicks | .039774 |
| 7 | Adjacent minority pair in a 3 to 2 split | Both opening gaps exceed P's | .314912 |
| 8 | Common spectral mass across five clicks | Negative absolute log B/P final gap ratio | .152134 |

History includes P and A timing. For pulses retain earlier IPI levels,
changes and opening rhythms. For labels use the T-910 timing, activity
and category controls. For 8 also include the earlier spectral changes,
centroid, width and level controls. Normalize each click over [2,10)
kHz and sum the binwise minima. After question filters discard dates
with fewer than two cases. Leave out whole dates, fit ridge 10 with
training standardization and free intercept, then average within date
and across dates. Replace only the added scalar with each other value
from that date in turn. Average substitute losses, a specificity check
using annotations unavailable in real time.

| # | Cases / dates | History | With cue | Training median or rate | Substitution | Decision |
|---|---:|---:|---:|---:|---:|---|
| 1 | 99 / 12 | .150284 | .151984 | .074777 | .154908 | Retire |
| 2 | 99 / 12 | .038164 | .038582 | .020201 | .040009 | Retire |
| 3 | 99 / 12 | .069633 | .070574 | .061428 | .069346 | Seven events |
| 4 | 181 / 10 | .861331 | .836152 | .737644 | .840363 | Four varying dates |
| 5 | 198 / 11 | .115708 | .116254 | .103838 | .116134 | Five nonmodal values |
| 6 | 198 / 11 | .039692 | .039774 | .018113 | .039779 | Seven events |
| 7 | 13 / 6 | .311303 | .314912 | .299578 | .292622 | Thirteen cases |
| 8 | 198 / 11 | .155768 | .154620 | .134453 | .157160 | Retire |

The plan requires 30 cases, five days of variation, eight nonmodal
cues and eight per binary class. On supported tests losing to even
one rival suffices for retirement. In particular this follow-up asks
if the small gains survive the simpler rule already known to be
competitive. Items 3–7 stay open regardless of their point scores.

## How much could a single date change?

Training median loss minus cue loss, resampling 9,999 sets of scored
days without refitting. Multiple tags can observe a single encounter.

| # | Mean | Central 95% | Omit one date | Dates beating median |
|---|---:|---:|---:|---:|
| 1 | −.077207 | −.134779 to −.032713 | −.085216 to −.053608 | 2/12 |
| 2 | −.018382 | −.031895 to −.007637 | −.020580 to −.013064 | 1/12 |
| 8 | −.020167 | −.054937 to +.024962 | −.038528 to −.013146 | 3/11 |

On S19A lines 3324–3326 (header included), 16 April 2014, losses
for 1 and 2 reached 2.642331 and .382831 against .081510 and .005766
for the training median. For 8, lines 1843/1845/1846 on 26 March 2015
gave 1.910245 against .065026. The uncertainty range for 8 includes
zero. Its retirement concerns the specified rule, with no inference
about all spectral information.

- Refitting after greedily keeping earliest eligible A per tag without
  sharing rows, the two pulse cues still lose to medians (.151464 vs
  .085109 and .048993 vs .021961, 75 triples). The spectral cue loses
  to history and median (.185582 vs .185507 and .133398, 134 triples).

  *Added 2 January 2027 by @sergey-nechaev
  ([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
  with [every click listed once](../../experiments/s19a-rows/README.md)
  the spectral cue loses to the median only: .17878 against .17883 for
  history on 135 triples, and .17997 against .18037 with the joined
  codas cut apart too.

- Allow intervening nonoverlapping calls of the same credited wearer
  with unique starts and no competing credit. Use the earliest A per
  B for each question. In this changed population 4 still has four
  varying dates, 5 has three nonmodal cues, 6 has seven events and
  7 has 14 cases. Item 8 on 200 cases loses to history and median
  (.196730 vs .196082 and .144144). No earlier decision changes.

Codex checked all locators, cues and outcomes by walking backward from
B. Initially this second reader split 31 March 2015 by two spellings
of the month, admitting extra triples. Grouping by deployment day and
checking against normalized dates restored agreement. A raw-unit fit
with explicit substitutions reproduces all 1,024 date losses to nine
decimals. It shares the history matrix and final nonreuse filter. This
checks arithmetic on prior observations. The next useful test needs
new dates with assigned speakers and sufficient events for 3–7.
