# Can a coda's sound predict how far another whale tilts?

[T-244](vowel-move.md) follow-up · [#467](https://github.com/DenisSergeevitch/whales2human/pull/467)
· @Waland2 with OpenAI Codex · 21 December 2026 · exploratory

**The prediction failed on the same 172 calls.** At the last click of
one whale's coda, we predicted how much the other tagged whale would
tilt in five seconds. Adding a human label for the sound increased
mean squared error from **170.80 to 174.27 deg²**. Adding the automatic
label raised it to **181.61**. Each date gets equal weight.

There was a striking exception. When we kept only nonoverlapping
outcomes, the automatic label helped in **999 of 999** sampled sets.
After removing one April exchange and refitting, it helped in **0 of
the same 999**. These sets reuse the same recordings.

[Initial plan](https://github.com/Waland2/whales2human/blob/43270255824872cc9edfee97b4d88898f43ac7ae/experiments/pitch-labels-plan.md)
· [Decisions and added checks](../../experiments/pitch-labels-plan.md)
· [Replay and every miss](../../experiments/README.md#pitch-on-the-same-calls)

## Why hold the calls fixed?

The [earlier test](vowel-move.md#result-by-date) found a secondary lead
for tilt. Its corrected hand and automatic results used different
samples. We reproduced both. Beguš et al. assign *a* or *i* to the
spectrum of the caller's clicks. The [automatic method](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md)
can abstain when clicks disagree. All 34 hand-only cases had a `?`
there. A further 19 cases had only an eligible automatic label.

We fit on the other dates and tested on the date left out. The baseline
uses both animals' depth, preceding ten seconds of vertical travel and
30-second counts of marked focal codas, the recipient's current pitch
and previous five-second absolute pitch change, plus the caller's click
count and 1+1+3 rhythm indicator. Ridge regression uses training-only
scaling, penalty 1 and a free intercept. Add just the *i* indicator.
A **positive saving** means smaller squared error in predicting the
absolute change in pitch, in degrees, from one endpoint to the other.

| Date | Calls / directed exchanges | Disagreements | Baseline error | Hand saving | Auto saving | Range over all disputed labels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 12 / 1 | 0 | 41.12 | +21.73 | +18.93 | +16.86 to +23.41 |
| 2015-03-19 | 43 / 6 | 12 | 557.25 | −4.83 | +5.87 | −7.90 to +7.37 |
| 2015-03-31 | 76 / 10 | 1 | 52.85 | −10.66 | −55.07 | −59.90 to −6.48 |
| 2015-04-01 | 41 / 7 | 4 | 31.98 | −20.12 | −12.95 | −28.84 to −5.32 |

All four dates had at least ten cases and both labels by either method.
By plan, a nonpositive average for either method fails. The hand
forecast improved 57/172 cases, the automatic one 77/172. Repeating
the previous tilt magnitude gave 269.03 deg² overall but beat the
ridge baseline on three dates.

For example, on 1 April, S19A row **2689**, both methods called the
sound *i*. B tilted 2.82°. The baseline predicted 2.29°, the hand
model 13.28° and the automatic model 13.77°. Both helped instead on
31 March row **2180**. B tilted 31.27° against forecasts of 9.38°,
13.40° and 21.20°. Both events have corresponding marks on B
(rows 2759 and 2467, header counted).

## Changing which calls teach the model

| Training set | Test set | Hand saving (deg²) | Auto saving (deg²) |
| --- | --- | ---: | ---: |
| All eligible for that method | All eligible for that method | +3.559 | −11.448 |
| Common | All eligible for that method | −5.888 | −21.638 |
| All eligible for that method | Common | +5.905 | −1.474 |
| Common | Common | −3.470 | −10.805 |

Even with exactly the same test cases and hand labels, restricting
training flips +5.905 to −3.470. Switching from the full hand result
to the full automatic result costs 15.007 deg². Going through the
intersection and averaging the two orders of changing training and
test coverage gives +0.350 from training, −8.022 from testing and
−7.335 from relabelling. The small net training term hides large,
similar losses from restricting each method's training set.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
the same split gives +0.895 from training, −8.441 from testing and
−7.563 from relabelling. With the joined codas cut apart too the
training set costs as well, −0.719, beside −8.156 and −5.631.

We checked leverage after seeing this. Adding just row 1338 to common
hand training flips the saving to +1.079 on the common test. None of
the other 33 single additions did that. Yet removing 1338 alone from
full hand training still gives +2.884. No single removal erased the gain.

## Could disputed labels restore the lead?

Both methods agreed on 155 calls (97 *a*, 58 *i*). Refitting there
gave −9.878 deg². All 17 disagreements were hand *i*, automatic *a*.
No single change from either reading restored a gain.

The plan limited exhaustive refits to 16 disputes. **After scoring**
we extended that check to all 2¹⁷ assignments with the other 155 fixed.
Only five gave positive averages, at best +0.216. None won three dates.
Even dates with no disputes can change because the training labels
change. The ranges above are conditional bounds, not probabilities.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with every click listed once none gives a positive average, at best
−0.317. With the joined codas cut apart too 520 do, at best +1.088. None
wins three dates on either table.

## What could fool this comparison?

- **Shared activity.** Rotating the two readings together within directed
  pair and rhythm type matched or beat the real saving in 628/999 hand
  and 946/999 automatic refits. Only 107 and 113 cases could change label.
  Moving the two histories and target ten seconds earlier put all
  targets before the first click. Three histories now touched a disputed
  credit. On 169 cases the earlier savings were −2.39 and −1.14, against
  −3.95 and −11.74 at the call. The earlier calculation uses the later
  coda as a placebo.
- **Timing.** B's tag had a unique matching nonwearer mark for 95 cases
  (12, 5, 49, 29 in date order). The other 77 had no match. Require the
  same count, each gap within 2 ms and start within 1.5 s of its mapped
  time, unique both ways. Only row 2131 still had disputed labels.
  B's marked ending differed from the estimate by −90 to +87 ms.
  It moved 19 cutoffs back one sample and eight forward one. On these
  same 95 cases the mapped savings were −19.74 and −10.06, the marked
  savings −20.75 and −11.44. Excluding seven with another annotated
  click within 10 ms on B gave −24.47 and −13.62.
- **One influential date.** Dropping a date from both training and test
  gave the following savings. Omitting either deep date can leave only
  depths up to 13.71 m in training for a test reaching 198 or 215 m.
  The linear model can then predict impossible tilt magnitudes.
  Bounding both forecasts at 0–180° also left the main result negative
  (−2.64 and −10.18). Deleting one directed exchange at a time gave
  −19.62 to −0.28 by hand and −35.33 to +2.71 automatically.

| Date removed | Raw hand / auto | Bounded hand / auto |
| --- | ---: | ---: |
| 2014-04-29 | −19.62 / −35.33 | −17.61 / −33.95 |
| 2015-03-19 | +0.59 / +2.47 | +0.63 / +2.47 |
| 2015-03-31 | −3171.20 / −17271.67 | −17.05 / −5.81 |
| 2015-04-01 | −1298.96 / −6268.02 | −9.40 / −14.91 |

### The exception when overlapping outcomes are removed

In a separate count, 95 windows overlapped an earlier target on the
same recipient. **Post hoc**, we kept the earliest, then the next start
at least 50 samples later, per recipient. The 116 remaining forecasts
gave −2.26 by hand but **+5.44 automatically** (3/4 dates). On the
seven calls from 29 April 2014 alone the automatic saving was +20.60.
After dropping that date and refitting it fell to −9.53 overall.
124/999 rotations matched or beat +5.44.

There are 15,925,248 ways to retain the maximum 116 windows. Every
set includes the same seven calls on 29 April (rows 3604, 3607, 3611,
3614, 3616, 3618 and 3622). We sampled 999 sets uniformly with
replacement, then repeated the omission on those same draws.

| Label | Positive averages | Median saving (range) | Positive without 2014 | Median without 2014 (range) |
| --- | ---: | ---: | ---: | ---: |
| Hand | 463/999 | −0.15 (−6.28 to +4.64) | 0/999 | −7.56 (−15.69 to −0.53) |
| Auto | 999/999 | +5.34 (+1.29 to +9.18) | 0/999 | −7.78 (−14.15 to −2.03) |

The deletion changes training and evaluation together. These draws
describe sensitivity to sampling. They do not provide 999 encounters.

## Evidence limits and checks

- [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supply
  dates. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
  supply calls credited to A on its own tag (both focal fields agree).
  B wears a different tag. [Beguš et al., S58B](../../SOURCES.md#s58b-spectral-labels)
  supply labels on A. [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
  supply the sensors. All four dates were reused, including the
  [spent April 2015 date](../../experiments/README.md#which-recordings-count).
- Of [832 candidate row–tag pairs](vowel-move.md#every-candidate-accounted-for),
  304 lacked a pair clock and 129 touched disputed wearer credits.
  Unusable categories removed 47 hand and 78 automatic cases. B's
  first-to-last focal mark screen then removed 146 and 130 respectively.
  No sensor gaps remained. The 206 and 191 retained cases shared 172
  codas (929 clicks, seven directed pairs, 24 runs with gaps under 30 s).
  No common case crossed a known W02 release buffer.
- The [pair clock](vowel-move.md#the-test) is calibrated retrospectively
  from matched calls. Features use the last available sample at or
  before each cutoff (10 Hz here). Marks need not be direct arrivals.
  Missing marks cannot establish silence. [Caller credits](../current/pair-range.md)
  can be wrong even with a timing match. A tag recording a call cannot
  establish that B heard it.
- Codex designed and ran the test. A separate local recount used decimal
  times, direct window searches and augmented least squares. It recovered
  all common keys, both sets of forecasts to six decimals and the coverage
  table. [Direct refits](https://github.com/Waland2/whales2human/blob/903252f27afe8135d1ebccd33dc773fd940f8c32/experiments/pitch_labels.py)
  matched the faster calculation's extrema and win counts. Explicit
  enumeration within each tag independently reproduced the number of
  sets, the sampled medians and all four positive counts.

Retire this robust-improvement prediction. On new simultaneous tags,
verify callers and direct arrivals independently, label every coda
blind to motion and freeze the spacing of forecasts before scoring.
