# When a five-click return has seven marks on another recorder

T-974 · [#974](https://github.com/DenisSergeevitch/whales2human/pull/974)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[First plan](https://github.com/weals-theater/whales2human/commit/9515416fc98fe50cbbf1a1841acb9bdea12a5b0c)
· [Alignment plan](https://github.com/weals-theater/whales2human/commit/75e642a3abc58f70594f30c5b0505225530774d7)
· [Onset plan](https://github.com/weals-theater/whales2human/commit/c6be2bf23e2b532b85b2ae538e994fc6d43db3dc)
· [Replay](../../experiments/README.md#second-recorder-returns)

**A return marked with five clicks has seven on the other tag.
The two readings move a forecast target by 3.55 log units.** The
alternative alignment misses our 2 ms limit by 2.6 microseconds.
That margin is smaller than the spacing of stored onset times.
This is a reason to check the two recordings. Neither annotation
can identify the right direct arrivals on its own.

## A sensitive case on 31 March 2015

In [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
take a previous call P, a five-click wearer call A and the next
marked return B in P's local slot. On sw090a these are lines
2029/2032/2033 counting the header. A matches line 2317 on sw090b.
The next mark there starts a seven-click call on line 2318. Its
start relative to A differs by only 0.8 ms between the two tags.
A and the return have different nonwearer role labels on sw090b.
This is **not** reciprocal evidence for two specific wearers.

The forecast asks how much log(gap 2 / gap 1) changes from P to B.
Keep P and the forecast fixed. The target is −0.077406 on the
original record and +3.472396 on the alternative. On the latter
the first gap is just 13.21 ms. An apparent large shift can
arise from which arrivals were marked.

After seeing this, we tried every way to omit two internal marks
from the longer return keeping its endpoints. Omitting positions
**2 and 4**, counting from one, gives the unique smallest maximum
timing discrepancy. On the retained marks alone the log change
would be −0.077106. The original targets and losses stay unchanged.
This alignment is a diagnostic selected after seeing the case.

## What had to agree

Use two origins for each train. Subtract either the preceding A
onset from all return times on its tag or the first mark of that
return itself. Only the first preserves the delay from A. For a
candidate require **one** alignment within 2 ms under each convention
and the same indices both times. For each disagreement, also try
every other positive train of the longer count on its tag and date
at the return's own origin. Require no such alternative within 2 ms.

| Short and long lines | Best from A (ms) | Best from B (ms) | Passing alignments A / B | Other calls, nearest (ms) |
|---|---:|---:|---:|---:|
| 2033 / 2318 | 2.0026 | 1.2026 | 0 / 1 | 7, 79.9071 |
| 2484 / 2197 | 0.2660 | 0.0660 | 2 / 2 | 5, 28.8973 |
| 2617 / 2708 | 0.3079 | 0.0535 | 2 / 2 | 4, 54.6966 |

**No count disagreement passes the rule.** No alternative call
passed either. On the latter two pairs removing mark 3 or 4 both
work. For equal counts use every mark. The 55 ordered comparisons
give 24 agreements within 2 ms from both origins, 18 only from
the return itself and 13 from neither. Some pairs contribute in
both directions under different questions.

## Could rounding decide a match?

We chose this sensitivity check after seeing the first near miss.
All 3,933 S19A start values lie on a 0.1 ms grid at the stored
resolution. If separately rounded to nearest, each of the four
onsets could differ by up to 0.05 ms. Keep all gaps fixed. The
change in the difference between two onset lags can span ±0.2 ms.
This shifts every discrepancy in a given alignment by one common
amount. It leaves times from B alone unchanged.

For each alignment intersect that offset range with the closed
interval satisfying the 2 ms criterion for **every** retained
mark. Take the union over alignments and independently evaluate
all endpoints and intervening cells. Counting an unordered return
pair once, 17 of 38 pass for all allowed offsets, 19 for none and
**two can switch**. With both directions included the counts are
24, 29 and 2. Adding 0.0026 to 0.2 ms to the longer annotation's
A-to-B lag admits the unique solution on 2033 / 2318. The other
switch, 2045 / 2330, starts at +0.0135 ms on the second tag.
The other count mismatches remain ambiguous. These are possible
offsets, with no probabilities assigned. We do not know the actual
clock errors, origin of the grid or uncertainty of the gap markings.

## Which forecasts could be checked?

[#961](https://github.com/DenisSergeevitch/whales2human/pull/961)
found fewer than five informative dates within recordings for each
question. Here we test a different limit. A second recorder may
change the answer even when A is recognizable. The observations
were previously seen. Two views cannot supply independent dates.

Reuse the original role 2 S19A opportunities from
[#946](https://github.com/DenisSergeevitch/whales2human/pull/946)
and [#947](https://github.com/DenisSergeevitch/whales2human/pull/947).
Keep recording keys with a suffix, unique starts, positive gaps,
at least three marks and two qualifying triples per scored date.
Exclude competing focal credits across tags that match in all gaps
within 2 ms, including equality for the label questions. A known
wearer is Whale 1 with Focal=1 and positive IDN other than 9999.
The other slot is Whale 2 with Focal=0 and IDN=0.

- At the end of five-click wearer A, expect longer log waits to B
  after disagreement of the manual label and automated majority,
  greater opening log-ratio change after an isolated middle label,
  more three-click returns after later label switches, or both
  opening gaps lengthening after adjacent minority labels in a
  3–2 split. Use [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels)
  matched by coda number, name, focal status and duration within
  1 ms. Keep the last eligible P ending 50 ms to 60 s before A.
  The next B must start 50 ms to 10 s after A ends.
- For consecutive wearer P, other A, same wearer B use successive
  starts within 30 s, P finished before A and each opening gap pair
  ≥10 ms per gap. At A end, count how often its first three pulse
  spacings cross P's median for those marks. Require 1–10 ms
  spacings, B starting ≥50 ms later. Predict reversal of the
  first versus last gap order from P to B.
- For the same consecutive roles, at B click three given four,
  predict its third gap above P's opening median or above both
  prior gaps of B from the analogous flag at A. Require all three
  opening gaps ≥10 ms, one tag per date with most known wearer
  calls (lexical tie break), and A click four at least 50 ms before
  B click three. The end subset additionally requires A finished
  ≥50 ms before B started. B has already started at prediction.

### Anchor first

Apply the [#217](https://github.com/DenisSergeevitch/whales2human/pull/217)
anchor rule to S19A, including already spent later dates. Across
23 tags, 233 recording keys and 14 dates there are 22,352 available
marks. Use at least five clicks and every gap within 1 ms, same
date, same length, unique in both directions per tag pair. Find
the largest group of onset offsets within 100 ms of a member,
earliest signed offset on ties. Require five members and stay
within 100 ms of their median. Reject multiply linked rows and
anchors with a different row's mark within 2 ms on either tag.
This leaves **278 anchor pairs on five dates**, zero after moving
offsets ±1 through ±10 whole seconds. This retrospective screen
uses all marks including A's later marks. It supplies no predictor.
The offset check only challenges gross time mismatches.

Find the very next start after the matched A within that alternative
recording. Do not skip a conflicting mark or search for a similar
B first. Require unique onsets, a switch between two positive local
roles, the corresponding A-to-B gate and onset lags within 100 ms.
Keep all linked A cases here, even when B has a different number
of marks or differs by more than 1 ms on a gap. All linked cases
happened to pass the next-start and readability checks. Coverage
is conditional on both records having usable annotations.

| Panel | Original | Paired / dates | Count or gap mismatch | Opposite credit | Positive answers |
|---|---:|---:|---:|---:|---:|
| Pulse | 99 | 21 / 3 | 5 | 20 | 2 |
| Disagreement | 181 | 33 / 3 | 13 | 24 | continuous |
| Isolated middle | 198 | 33 / 3 | 13 | 24 | continuous |
| Late switches | 198 | 33 / 3 | 13 | 24 | 0 |
| Adjacent minority | 13 | 1 / 1 | 1 | 1 | 1 |
| Median, end | 72 | 10 / 2 | 2 | 10 | 1 |
| Median, opening | 130 | 11 / 3 | 2 | 10 | 1 |
| Maximum, end | 72 | 10 / 2 | 2 | 10 | 0 |
| Maximum, opening | 130 | 11 / 3 | 2 | 10 | 0 |

The 55 distinct ordered comparisons use 133 rows in 24 recordings,
5 comparisons on 29 April 2014, 13 on 31 March 2015 and 37 on
1 April 2015. The unordered counts are 4, 12 and 22 respectively.
No unordered pair repeats inside a single panel. The opposite
credit column requires the other slot to receive a known wearer
credit on the second tag and the first wearer to have a nonwearer
credit there. The maximum absolute change in opening asymmetry
drops to .123988 among those 24 cases. The two annotations share
underlying sounds and may share marking choices.

### Same forecasts, two readings

Leave each date out, training on all other eligible original
triples. Use #961 timing, activity, label or pulse histories as
applicable, with and without A's cue. No alternative recording
supplies model inputs. Standardize on training rows, ridge 10
with free intercept. Compare also the training median or prevalence,
zero change for opening asymmetry and every other same-date cue at
fixed history as a retrospective diagnostic. Average losses by date.
A label or role screen can use annotations obtained after prediction.

| Outcome | History | Added | Constant | Substitution |
|---|---:|---:|---:|---:|
| Pulse | .166799 | .166666 | .167728 | .166772 |
| Disagreement, original | .880862 | .848289 | .877764 | .856236 |
| Disagreement, alternate | .882994 | .850421 | .879733 | .858368 |
| Isolated middle, original | .069511 | .070084 | .082868 | .069156 |
| Isolated middle, alternate | .185002 | .185566 | .187518 | .184639 |
| Late switches | .082686 | .083025 | .001679 | .083003 |
| Adjacent minority | 1 | 1 | .36 | 1 |
| Median, end | .178505 | .126303 | .213325 | .200954 |
| Median, opening | .121335 | .080573 | .146267 | .116227 |
| Maximum, end | .003364 | .002846 | .002089 | .002846 |
| Maximum, opening | .006489 | .006112 | .001572 | .006603 |

Binary answers and clipped Brier losses were unchanged. This can
reflect scarcity. For example all 33 returns in the late-switch
comparison exceeded three marks. Both continuous answers changed
on all 33 pairs. We use absolute errors in natural log units.
Zero change for opening asymmetry gave .085086 and .189426.
The full-model loss rose markedly across readings, yet its loss
relative to history barely changed. The history gains on the two
readings were −.000573 and −.000564. Their 95% fixed-date resample
ranges were −.001343 to +.000858 and −.001343 to +.000886.
Omitting one scored date at a time kept both gains negative.
On the disagreement question just one paired A had disagreement.
The +.032573 gain spanned −.007410 to +.087075. Three dates give
very coarse uncertainty. Full results include 9,999 resamples with
seed 45961 and every omission range where defined.

**Keep all seven questions open.** None has five paired dates,
let alone five varying in both cue and outcome. No supported
gain, independent speaker assignment or evidence of hearing follows.
A different first return, a reflected arrival or a change of mark
can change the endpoint. Missing marks do not establish silence.

The second implementation independently re-read the timings and
rebuilt the 278 links, checked the alternative readings and refit
using raw-unit least squares. It shares original triple eligibility
and design. An initial check stopped on a train exceeding the
40 gap columns, then on inconsistent language in month strings.
The check now uses year and tag day, with only the available prefix
in crowding checks. Removing 13 placeholder marks on the single
unpaired 2 March date changed no links or scores. All 1,370
individual losses agree to 1e−9. The alignment script compares
every retained-index choice with a separate deletion enumeration.

For a direct test obtain the synchronized 31 March audio sought
in [#789](https://github.com/DenisSergeevitch/whales2human/pull/789).
Use the locators here, independently identify direct paths and
check for competing clicks at marks 2 and 4 of line 2318 before
evaluating either forecast. The day and deployment names are shared.
This is no identification of an original clip.
