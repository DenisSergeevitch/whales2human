# The only scored type change had no personal transition history

T-920 · [#920](https://github.com/DenisSergeevitch/whales2human/pull/920) · Exploratory coverage audit · @weals-theater with OpenAI Codex · 21 December 2026
· [T02](shared-rhythm.md) · [Plan](../../experiments/prefix-order/plan.md)
· [Reproduce](../../experiments/prefix-order/README.md)
· [Related work](../../experiments/prefix-order/related.md)

**Earlier individual frequencies made 23 forecasts possible, but none
combined a change of type with previous timed transitions for that caller.**
A model using the previous type saved 0.2616 bits per target against personal
frequencies with equal weight for five dates. Ignoring the source type saved
exactly as much. A single repeat probability saved 0.5224 bits. These data
leave order beyond repetition and the effect of position unresolved.

## A forward test

At the first click of the next coda in a screened fragment of one named
wearer, predict the timing category recorded in Sharma et al.'s
[S01](../../SOURCES.md#s01-dominica-dialogues) catalogue. We condition
retrospectively on the next mark being attributable and usable. We never
predict who will speak next. Caller screening is offline. The target's
duration, future turn length and final position are unavailable to the models.

We read all 3,933 marks from Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment). Within a tag, require the
same named focal IDN, role 1, REC and Bout, one-speaker agreement with
Beguš et al. [S58B](../../SOURCES.md#s58b-spectral-labels), complete intervals,
no overlapping mark or conflicting tag credit, valid pulse spacing and a
unique S01 counterpart. Follow the [frozen screen](../../experiments/prefix-order/screen-plan.md)
including suspected release, the unreliable 29 April 2014 date and the
sw133a clock correction. Resolve the abbreviation sw061b00 to a unique
full S01 section before pairing. Check consecutive numbers and extra
marks in Diamant et al. [S82R](../../SOURCES.md#s82r-recording-identifiers).

Break on any intervening mark on either timeline, rejection, section or
bout boundary, or a pause outside **(0, 3 s]** from last click to next onset.
The median pulse spacing within clicks may change by at most 0.10 ms.
These are annotation fragments, with no guarantee of complete acoustic
coverage, echo rejection or independent identification. All releases
overlap. A shared recording can never be an independent test of itself.

## The historical extension

The [earlier screen](../../experiments/prefix-order/benchmark.py) using S19A categories
reproduced exactly. It had 489 marks, 40 edges, six switches, but only 13
targets on two later dates and every target repeated 1+1+3. A−B was
+0.4182 bits. All its 9,999 order shuffles tied. The original position update
saved 0.0480 bits but gave extra training weight to the same outcomes.
The [plan for this extension](https://github.com/weals-theater/whales2human/blob/b6ac1a5af42d3f1f7f6dfdbc7c8c8c2085824d09/experiments/prefix-order/plan.md)
discloses these observations. It was saved locally in 73c3648 before this
extension was scored and copied to GitHub afterwards with the same tree.
All dates, including the F04 dates, are reused.

For this extension the unique section match recovers 73 additional marks.
Of 562 screened marks, 29 carry an S01 noise label, which breaks a fragment.
Sixteen retained labels differ from S19A. We use S01 in both eras instead
of mixing classifications. This leaves 533 calls (2,835 clicks, 13 wearers,
12 dates), including 462 singletons and 28 multi-coda fragments. The 43
edges include four changes. [Full counts](../../experiments/prefix-order/tables/coverage.csv)

Only the historical **frequencies** use untimed rows. Of 4,930 early calls,
1,619 had a plain code and consistent unit, two duplicated credit, and 107
more had noise labels. Among 1,510 available, 445 matched seven screened
wearers by code and unit. No aliases merged. Unknowns supply no observations.
[History by individual](../../experiments/prefix-order/tables/historical.csv)
These recordings may differ in sampling, age, circumstances and classification
from later visits. For instance, none of Fork's 34 usable earlier calls from
four dates was 1+1+3. Both 2015-03-19 targets repeated this type.

| Version | Targets | Dates | Changes | Changes with past personal transitions | A−B | D−B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01 types, timed days alone | 13 | 2 | 0 | 0 | 0.4100 | 0 |
| Add historical frequencies | 23 | 5 | 1 | 0 | 0.2616 | 0 |
| Also require S58B ordered pair with matching pause | 18 | 5 | 1 | 0 | 0.2616 | 0 |

## What a better score means here

Only strictly earlier whole dates can train a forecast. All tags on the
same date are held together. A assigns half a count to each of 25 labels
plus all earlier individual counts. B adds the earlier destinations observed
after the previous type, with four pseudocounts distributed as A. D does the
same using every earlier destination of that individual. R estimates a single
repeat probability (half a count for each outcome) and distributes change
probability according to A excluding the previous type. Without earlier
personal edges all three return A.

Negative log probability in bits per target. Lower is better. The last line
averages dates equally. The 23 transitions come from 14 scored fragments of
three wearers. [Detailed scores](../../experiments/prefix-order/tables/dates.csv)
· [Absolute shuffles](../../experiments/prefix-order/tables/shuffle_dates.csv)

| Date | Wearer | Earlier calls / edges | Targets / changes | A | B = D | A−B | Mean shuffled B | R |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-24 | Jocasta | 64 / 0 | 1 / 0 | 1.7655 | 1.7655 | 0 | 1.7655 | 1.7655 |
| 2015-03-19 | Fork | 34 / 0 | 2 / 0 | 6.5392 | 6.5392 | 0 | 6.5392 | 6.5392 |
| 2015-03-26 | Fork | 64 / 2 | 6 / 0 | 1.7655 | 0.9175 | 0.8480 | 0.9175 | 0.2630 |
| 2015-03-31 | Pinchy | 143 / 0 | 7 / 1 | 2.5232 | 2.5232 | 0 | 2.3099 | 2.5232 |
| 2016-05-12 | Jocasta | 81 / 1 | 7 / 0 | 1.5245 | 1.0647 | 0.4598 | 1.0647 | 0.4150 |
| Equal dates | | | 23 / 1 | 2.8236 | 2.5620 | 0.2616 | 2.5194 | 2.3012 |

At ten targets B had no prior transition to learn from. At the other 13
it had only 1+1+3 → 1+1+3 in training and the same pair in testing. Thus
B and D gave the same **entire probability vector** at all 23 targets.
A missed 17 top choices, B, D and R each missed 10. Always predicting a
repeat missed one. This last deterministic rule has infinite log loss on
the switch. Pooled across targets A−B is 0.3612 bits. Removing a scored date
gives 0.1150 to 0.3270 bits. Removing a scored wearer gives
[0.1533 to 0.3270 bits](../../experiments/prefix-order/tables/influence.csv)
(0.1533 without Fork, 0.2827 without Jocasta and 0.3270 without Pinchy).
D−B remains zero throughout, including [whole-date refits](../../experiments/prefix-order/tables/refit.csv).

Only three of 28 fragments admit reordering. They have 6 × 3 × 2 = 36
distinct combined orders. Refit after each within-fragment permutation,
preserving label counts, lengths, dates, speaker and pause slots. Just
one of the 14 test fragments can change order. Reversing it changes which
type is scored and moves both A and B together. Every permutation yields
the same A−B gain, with 36/36 at least as large as observed.
[Reference distributions](../../experiments/prefix-order/tables/randomization.csv)

## Changes and position

- **Pinchy, 31 March 2015.** S19A keys 6957→6958, rows 2026→2027
  including the header. The change 1+1+3 → 7i followed a 2.39935 s pause.
  Both models cost 4.5803 bits, or exactly 4 bits given a switch. Her only
  history was untimed. Of 143 calls, 51 were 1+1+3 and six were 7i.
  Thus (6 + 0.5) / (143 + 12.5 − 51 − 0.5) = 1/16 conditional on a change.
  The conditional score is undefined on all other test dates.
- **Nalgene, 19 March 2015.** 6390→6391→6392 has two changes. Tweak
  6447→6448 has one. Both lack eligible earlier individual observations.
  Treating the composite historical ID 6070/6068 as Tweak would invent
  certainty. Dropping intervening records would also create a false
  neighbor at rows 1954→1956 across another voice at row 1955.
- **Position at onset.** G updates B by previous type and pause bin
  (up to 1, 2 or 3 seconds). P splits that cell into second vs third or
  later with the same four-count prior B, returning G for an empty cell.
  M scales G's empirical counts to the same training weight as P. No
  personal cell has both ordinals in the past. G = P = M costs 2.4426
  bits. All 9,999 within-date, individual, type and pause-bin ordinal
  shuffles tie. This comparison has zero discriminating opportunities.

As a separate diagnostic use all earlier wearers' edges with personal A.
B costs 0.8970 versus R at 0.6787. On the one change conditional B costs
4.4582 vs A at 4.0000. G−P is +0.0050 bits and M−P +0.0099. Only 18
forecasts distinguish P and M. The G−P sign reverses without Pinchy
(−0.0093), and all ordinal draws at least match it. A shared update
cannot establish individual ordering. [Influence](../../experiments/prefix-order/tables/influence.csv)

## Can another tag verify the change?

[After-plan checks](../../experiments/prefix-order/checks-plan.md) ·
[Clocks](../../experiments/prefix-order/tables/guards.csv) ·
[Rebuilt fragments](../../experiments/prefix-order/tables/checks.csv)

No scored endpoint exceeded 0.10 ms from its tag's descriptive pulse
reference. Similar spacing cannot identify a caller. Eleven pairs fall
within the outermost marks on another aligned tag, all repeats. With the
[#71 clock fit](../../theories/current/voice-marker.md), the two starts
of Pinchy's change project to −236.8127 and −233.0896 seconds on sw090b.
That recorder cannot corroborate this sequence. Its absence proves nothing.

Two nominal intervening marks on other recorders affect 7070→7071 and
8636→8637. Allowing ±1 s adds 8635→8636. None remains strictly between
the endpoints throughout the clock range. These could be alternate
views. Removing all three links leaves 20 targets and the same personal
contrast. Requiring linked copies of both endpoints and no such interference
leaves six test pairs on two dates, all repeats, and A−B = 0. No complete
waveform review or independent source localization is established.

## Decision and next test

Coverage fails the [planned](../../experiments/prefix-order/plan.md)
minimum for informative positions and switch destinations. No conclusion
about biological absence, meaning, a listener, or progress toward translation.
Seek continuously reviewed revisits with independently localized speakers
and category assignment blind to neighbors. Freeze the same pause and
models. Collect all qualifying fragments, including uniform ones. Before
interpreting results require at least 20 changes with applicable timed
history and 20 genuinely contrasting position opportunities across at least
three dates and two callers for each comparison. These minima are screening
rules. Power needs a separate assessment. Replication needs untouched encounters.
