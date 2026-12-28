# Does a chorus of 1+1+3 codas come before a dive?

T-474 · [#474](https://github.com/DenisSergeevitch/whales2human/pull/474) · @gulldan · 2026-12-21 · exploratory replication, reused recordings

**Inconclusive. The observed difference was smaller than the published one,
and the public tags hold too few all-`1+1+3` bouts to tell the two apart.**
[Sharma et al. 2024, a preprint](https://doi.org/10.1101/2024.10.31.621071),
report a dive after 67.35% of exchanges in which every coda is of the long
`1+1+3` type against 19.61% of other exchanges. The planned test here used
a [wider label](#the-label-is-wider-than-the-preprints), any `1+1+3`. On 14
dates, one tag per date, the tagged whale
started a deep dive within 15 minutes after 6 of 15 all-`1+1+3` bouts (40.0%)
and after 19 of 70 other bouts (27.1%). Shuffling the labels within each tag
gave a difference that large in 18% of draws. The plan needed at least 20
all-`1+1+3` bouts and found 15, so its reading is inconclusive. With the
long type only, cut post hoc on coda duration, the count is 6 of 13 against
19 of 72. Checks
[added after review](#changes-after-review) show how little these counts
decide: resampling whole dates puts the difference between −0.10 and +0.57,
and other choices of one tag per date move it from +0.07 to +0.47.

**Follow-up correction, 2026-12-25.** Using the [T-2403 release limits](../../experiments/off-whale-audit/inside.py),
the count is **6/14 against 19/69**, difference +0.153, p = .176. The 14 qualifying bouts
still fall short of 20. The original scores below show how the comparison was made.
[Replay and earlier scores](../../experiments/companion-wait/review.md#replay-and-result).

[Plan, committed before any depth file was read](../../experiments/chorus-dive-plan.md) ·
[script](../../experiments/chorus_dive.py) ·
[replay](../../experiments/README.md#chorus-before-a-dive) ·
sources [S19A](../../SOURCES.md#s19a-retagged-deployment),
[S06](../../SOURCES.md#s06-depth-and-posture) and the
[preprint](../../SOURCES.md#s-wlm-whalelm-preprint)

## Why this test

It is one of the few published statements that ties a kind of coda exchange
to what a whale does next. The preprint's main text does not define an
exchange and names no baseline from the whale's own earlier movement. Its
supplement, read on 2026-12-22, calls an exchange a period in which codas
are made by more than one whale and gives no gap rule. It also tests one
baseline: the next behaviour most common after the whale's current state,
with that state predicted from the calls and not measured. Our bouts take
codas from any whale the tag recorded and do not require two callers. A
whale that has been at the surface for a while may be about to dive
whatever it hears. [F04](../failed/dive-state.md) and [W02](../../discoveries/dive.md)
here already found that coda type follows dive state and that earlier
motion predicts the dive as well. So the question has two parts: does the difference replicate, and
does the label add anything to the wearer's own state.

## What was counted

- **Tables.** The retagged Dominica table of Assayag et al. (3,933 codas,
  type in `guy_coda_type`) and the pressure records of Jacobs et al. for 14
  tags.
- **One tag per date.** The seven development tags and, on later dates, the
  tag with the most rows.
- **Bout.** Codas of one tag with starts at most 60 s apart, at least 3
  codas, from any whale the tag recorded. All-`1+1+3` if every coda has
  that type.
- **Outcome.** A dive onset of the tag wearer within 900 s after the last
  coda ends. Onset: the wearer crosses 20 m downward and reaches 300 m
  before it next rises above 20 m.
- **Follow-up rule.** A bout with a dive seen in its 900 s is kept even
  when the record ends before the 900 s are over. A bout with no dive seen
  and less than 900 s of record is dropped. So short follow-up keeps
  positives and drops negatives. One bout was kept this way (sw090b, not
  all-`1+1+3`, 775 s of record) and one was dropped.
- **Shallow bouts.** Those whose last coda ended above 20 m. Only these
  leave the wearer free to start a dive.

Of 89 bouts, 3 fell outside the depth record and 1 had no follow-up. 85
were scored.

| Sample | All-`1+1+3` dives | Other dives | Difference | Shuffle tail |
| --- | ---: | ---: | ---: | ---: |
| All bouts | 6/15 (40.0%) | 19/70 (27.1%) | +0.129 | 0.183 |
| Shallow bouts | 5/7 (71.4%) | 16/35 (45.7%) | +0.257 | 0.244 |
| All bouts, scored once the bout is known to be over (post hoc) | 6/15 (40.0%) | 21/70 (30.0%) | +0.100 | 0.220 |
| Shallow at that moment (post hoc) | 5/7 (71.4%) | 17/35 (48.6%) | +0.229 | 0.312 |
| All bouts, long `1+1+3` only (post hoc) | 6/13 (46.2%) | 19/72 (26.4%) | +0.198 | 0.086 |
| Shallow bouts, long `1+1+3` only (post hoc) | 5/7 (71.4%) | 16/35 (45.7%) | +0.257 | 0.244 |

Leaving one date out moved the all-bouts difference between +0.041 and
+0.312. Only 6 of 14 dates had any all-`1+1+3` bout, and 5 of the 15 came
from one tag (sw133b).

## The label is wider than the preprint's

The preprint's two percentages are for exchanges in which every call, from
the tagged whale and from others, is "of the long 1+1+3 type". It also
writes that type as `1+1+3/5`, the `1+1+3` rhythm with tempo category 5.
The [plan](../../experiments/chorus-dive-plan.md) quoted "long" in its
claim and then defined the test on any coda with `guy_coda_type == "1+1+3"`.
Neither the plan nor the first versions of this page said that the two
differ. The table has no tempo label. Its 2,181 `1+1+3` codas last from
0.54 to 1.69 s and fall into groups near 0.8, 1.0 and 1.25 s.

Thirteen of the 15 all-`1+1+3` bouts have every coda at 1.11 s or longer.
The other two have every coda at 1.04 s or shorter: sw114b ending at
4,358 s (five codas, 0.95 to 0.99 s) and sw133b ending at 2,514 s (14
codas, 0.94 to 1.04 s). Neither was followed by a dive, and both were heard
below 20 m. Counting a bout as long only if every coda lasts at least
1.075 s moves those two to "other" and gives 6/13 against 19/72, a
difference of +0.198 with a within-tag shuffle tail of 0.086. Any cut above
0.95 s and up to 1.11 s moves the same two bouts. The shallow rows do not
change.

This line is post hoc. The cut was chosen after the durations and the
outcomes had been seen, and we do not know where the preprint's tempo
category 5 begins. Thirteen bouts are still fewer than the 20 the plan
needs, so the reading stays inconclusive. The
[maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6453447942)
raised this and found the same counts.

## When the forecast starts

The plan placed the prediction at the end of the last coda. A bout is only
known to be over 60 s after its last start, because one more coda inside
that gap would extend it and could change its label. The first two rows of
the table therefore use a moment at which the bout could not yet be told
apart from an unfinished one. The two post hoc rows start the 900 s, and
measure the wearer's depth, 60 s after the last start. The difference
shrinks a little, from +0.129 to +0.100, and the reading does not change.
The [automated review](https://github.com/DenisSergeevitch/whales2human/pull/474#discussion_r4997910206)
raised this.

## How little these counts can show

All of this was added after review and none of it enters the reading.

- **By date.** Resampling whole dates gives a 95% interval of −0.095 to
  +0.569 for the all-bouts difference. It contains zero and the published
  gap of 0.48.
- **Power.** With 15 against 70 bouts and the 27% seen after other bouts,
  a one-sided Fisher test at 0.05 would find a true rate of 40% in 18% of
  samples, 60% in 69% and the published 67% in 85%. It reaches 80% at a
  true rate of about 65%, a difference of about +0.38. These figures treat
  bouts as independent, which they are not, so the real power is lower.
- **One tag cannot score a dive.** The pressure record of sw133b never
  passes 287 m. Under the 300 m rule none of its nine bouts, five of them
  all-`1+1+3`, could be followed by a dive. Those zeros come from the
  definition and were not observed. Without that tag the count is 6/10
  against 19/66 (+0.312). Its `Focal` field is also empty on all 157 rows.
- **Two bouts may have no real follow-up.** After 16,748 s the sw133b
  record stays at the surface for more than four hours, and the sw103a
  record does the same after 21,957 s. The tags had probably left the
  whales. The last bout on each was scored as no dive. Dropping both gives
  6/14 against 19/69 (+0.153). With sw133b left out as well: 6/10 against
  19/65 (+0.308). The recount found both tags motionless in the
  accelerometer from shortly before those times. The later release limits
  explain the two exclusions separately. On 2016-04-12 sw103a's bout ended
  at 21,828.1 s with only 289.9 s left before the 22,118 s limit. On 2016-05-12
  sw133b's bout ended at 16,283.4 s, already past the 16,260 s limit.
- **The choice of tags matters most.** Across all 384 ways to take one tag
  per date, the difference runs from +0.066 to +0.470 with a median of
  +0.251. The planned choice sits at the 28th percentile. With every tag
  at once the count is 13/23 against 29/101 (+0.278), but second tags on a
  date can hear the same exchange and are not independent.

## Beyond the whale's own state

On the 42 shallow bouts a logistic model with one date held out used depth
at the end of the bout, vertical speed over the last minute, minutes since
the wearer last surfaced and the number of codas. Adding the all-`1+1+3`
label changed its log loss by −0.030, so the forecast got slightly worse.
The 95th percentile of label shuffles was +0.070 and the tail 0.61. The
baseline itself scored 0.797, worse than a coin (0.693), so with 42 bouts
this part says little either way. Four dates had both kinds of shallow
bout. The plan needed five.

**How the model is fitted.** The plan said "ridge logistic, L2 = 1" and
left the scale open. The script centres each feature and divides it by its
SD on the training dates. It minimises the summed log loss plus half the
sum of squared coefficients, with the intercept left free, by Newton
steps. The recount tried other readings of the plan and got baselines of
0.70 to 0.81 and changes of −0.070 to +0.001, all inside the shuffle
range.

## Checks

- **Independent recount by @siriusfreak**, two implementations written
  from the plan
  ([review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6436167421)).
  It reproduced the 89 → 85 bouts, 6/15 against 19/70, 5/7 against 16/35,
  the leave-one-date-out range and every sensitivity line. Its power
  figures, date interval, sw133b ceiling and spread over 384 tag choices
  agree closely with the ones computed here.
- **Earlier recount.** Separate pandas code with a centred median filter
  gave 6/15 and 18/69, difference +0.139, shuffle tail 0.165. The one-bout
  gap is the follow-up rule above: the recount dropped the sw090b bout
  that the script keeps.
- **Sensitivity, not used for the reading.** A 600 m dive: +0.122. Horizon
  300 s: 0/15 vs 3/70. Horizon 1,800 s: +0.110. Bout gap 30 s: +0.069.
  Gap 120 s: +0.091.
- **Share of `1+1+3` codas.** Bouts followed by a dive held 0.75 of that
  type on average and others 0.41. Most of the gap comes from bouts heard
  while the wearer was already descending, which hold few `1+1+3` codas
  and cannot be followed by a new dive onset. This is the
  [F04](../failed/dive-state.md) pattern.
- **Against the published rate.** 6 of 15 is 40%, against the published
  67.35%, and 6 of 13 long-only bouts is 46%. 19 of 70 is 27%, against
  19.61%. Among shallow bouts 5/7 is
  close to the published figure, but other shallow bouts were followed by
  a dive almost half the time. Our bouts are not the preprint's exchanges,
  so this compares sizes and does not test their table.
- **Reported by the recount, not recomputed here.** Swapping only sw133b
  for sw133a gives 8/12 against 19/68 (+0.387, tail 0.065). Those bouts
  were heard during an ascent and the next dives came 12 to 13 minutes
  later, as in an ordinary foraging cycle. By the wearer's state at the
  end of the bout: at the surface 5/7 against 16/35, descending 0/2
  against 0/28, deep and level 0/3 against 2/3, ascending 1/3 against
  1/4. Two other bout definitions do not recover the preprint's 67%
  against 20%: a 5 s gap gives 25/61 against 44/186, and bouts with both
  the wearer and another whale give 2/4 against 16/48.
- **First launch.** It stopped while reading the coda table, before any
  depth file was opened: some rows spell the month in Hebrew. Only the date
  parsing changed, in its own commit.

## What it means

The direction agrees with the preprint and nothing more can be said. With
the planned tags the gap is 13 points, or 20 with the long type only,
where the preprint reports 48.
Other choices of tags give 7 to 47 points, and the planned tags include
one that could not score a dive. So these recordings neither confirm nor
reject the published size. Whether the gap reflects how long the wearer
had been at the surface is **not tested here**. Both
groups are calling bouts, and the own-state model scored worse than a
coin. The recount found two surface clocks pointing in opposite directions:
time since rising above 20 m (medians 2.5 against 7.7 minutes) and time
since last below 100 m (26 against 7 minutes). No check passes and the bar
does not move.

## What would settle it

- The preprint's own exchange table or gap rule, to score the same
  units. Its glossary only says that an exchange has more than one caller.
- More tags with coda types and depth. About 60 all-`1+1+3` shallow bouts
  across at least 10 dates would let the own-state baseline be fitted
  properly.
- Bouts in which the wearer is silent and only other whales call, so that
  the label is a cue from outside the wearer.

## Changes after review

The verdict and every planned number are unchanged. Three reviews led to
the changes: the
[automated review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6436042264),
the
[independent recount](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6436167421)
and, on 2026-12-22, the
[maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6453447942),
which recomputed the planned result with separate code.

- **Withdrawn: a binomial comparison with the published rate.** The first
  version said that 6 or fewer of 15 has probability 0.027 at the
  published rate and gave exact intervals of 0.16 to 0.68 and 0.17 to
  0.39. They treat bouts as independent. The 15 bouts come from six dates
  and five from one tag, so the figures overstated the evidence. The date
  bootstrap replaces them.
- **Withdrawn: a sentence on the surface clock.** The first version said
  that the remaining gap "is what a whale resting at the surface would
  show without hearing anything". No analysis here supports that. It is
  now stated as untested.
- **Corrected: sw133b.** The first version said that none of its five
  all-`1+1+3` bouts was followed by a new dive. That was fixed by the
  300 m rule and was not an observation.
- **Added.** Scores from the moment the bout is known to be over, the date
  bootstrap, power, the two bouts without real follow-up, the spread over
  tag choices, the follow-up rule and the way the own-state model is
  fitted. The "all tags" line now runs, since the depth files of all 23
  tags were read.
- **Corrected on 2026-12-22: the published claim.** This page, the log, the
  source entry and the discovery review said "exchanges made only of
  `1+1+3` codas". The preprint says the long `1+1+3` type. All four now say
  so, the [difference in label](#the-label-is-wider-than-the-preprints) is
  stated and a long-only line is printed, post hoc.
- **Corrected on 2026-12-22: the odds ratio.** The plan and the source
  entry printed "Fisher odds ratio 8.94, p = 8.2e−7" beside the two
  percentages. In the bioRxiv text that test stands in the next sentence,
  on pre-dive call sequences that mostly contain a repeated `1+1+3/5`
  coda. A later version on OpenReview attaches it to the percentages. It
  does not follow from them: they give an odds ratio of 8.46 whatever the
  counts, and no counts that round to them give that p. The preprint gives
  no counts. The size compared here is the gap between the percentages.
- **Added on 2026-12-22: the supplement.** Two passages were read, the
  glossary and the baseline in section 2.2. They are reported under
  [Why this test](#why-this-test).
- **Corrected on 2026-12-22: the source records.** The preprint's entry
  now states its licence, and the plan's source label is corrected in its
  amendment.
