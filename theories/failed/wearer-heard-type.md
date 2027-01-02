# T-1443 · Does the coda type a tagged whale just heard predict its own next type?

**Retire this cue, with a power limit.** Holding out groups of wearers and dates [linked after tag exclusions](#a-tag-with-one-call), adding the heard coda's type to the wearer's own last type made the forecast of the wearer's next type slightly **worse**: **−0.0286 bits** per opportunity pooled (−0.0522 averaged over groups), against a shuffle that matched or beat it in **62%** of 2,000 tries (p = 0.619). The frozen verdict is `FAIL`. With only 155 opportunities and the full frozen rule, the test finds a planted 20% copy rate 49% of the time and a 10% one 7% of the time. Only post hoc rates of 30% and 40% are found 88% and 98% of the time. The later [limit on copying](#when-the-decision-lasts) depends on how long the decision lasts.

**Checked again on 24 December 2026:** with faulty input removed the verdict is still `FAIL`, at −0.002 bits. The 30% above came from a power figure. A [direct limit](#corrected-input-and-a-limit-on-copying) supports it for independent decisions at each call, with a limit of about 22%, or about 30% if the wearer’s own habit is left in.

@cheack with Claude Code · [PR #1443](https://github.com/DenisSergeevitch/whales2human/pull/1443) · [Frozen plan](../../experiments/wearer-heard-type-plan.md) · [Replay](../../experiments/README.md#t-1443) · Exploratory: every date is spent or development ([register](../../tools/encounters.csv)).

## The idea and its rival

If a wearer follows what it hears, the type of the last other-voice coda should help forecast the wearer's next type. **Rival:** the wearer continues its own repertoire, and both whales share one bout state. The wearer's own last type already matches its next type in **123 of 155** opportunities. The heard type matches it in 81 of 155. That raw 52% is no evidence by itself, because heard and wearer types are both drawn from the same bout.

Earlier forecasts of this kind ([T-257](matched-repeats.md), [T-135](type-switch.md)) split by date. [SOURCES](../../SOURCES.md#which-recordings-overlap) says several wearers were tagged on more than one date, so a date split leaves the same whale on both sides. After excluding sw114a and sw133b, this test unites the remaining tags that share a wearer `IDN` or a date and leaves one such group out at a time.

## What was scored

[S19A](../../SOURCES.md#s19a-retagged-deployment) wearer codas P then X within 1 to 20 s, with at least one completed other-voice coda H between them (ending 0.5 s or more before X). Types: `1+1+3`, `5R1`, `4R2`, `10i`, `5R2`, other. M0 predicts X from P. M1 predicts X from P and H, shrunk toward M0. Score: held-out log loss, leave one group out. Full definitions are in the [frozen plan](../../experiments/wearer-heard-type-plan.md), committed before any score.

| | Result |
| --- | ---: |
| Opportunities (wearer pairs with a heard coda) | 155 |
| Groups left out in turn | 8 |
| Pooled gain of H over P alone | **−0.02857 bits** |
| Equal-group mean gain | −0.05217 bits |
| Shuffle of H within tag, 2,000 runs | p = 0.6187 |
| Groups with 20+ opportunities improving | 2 of 3 (+0.0343, +0.0036, −0.0421) |
| Drop-one-group pooled range | −0.02854 to +0.00015 |
| Placebo cue (next other-voice coda after X starts, unheard) | pooled +0.0429, p = 0.365 on 138 opportunities |
| Real cue on the same 138 | +0.0127 |
| Verdict | `FAIL` |

The largest group is the 2 March 2015 tag sw061b with 56 opportunities (36%) and a loss of 0.0421 bits per opportunity. Small groups swing from −0.20 to +0.09 on 3 to 10 opportunities each.

The placebo, which the wearer could not have heard, scored higher than the real cue (+0.0429 against +0.0127 on the same subset) without being distinguishable from its shuffle (p = 0.365). Neither cue carries a signal here.

## Checks

- **Independent recount.** A second script written separately from the analysis code recounts 155 opportunities, 81 with X = H and 123 with X = P ([recount](../../experiments/README.md#t-1443)).
- **Power.** Planting a copy rate q (X replaced by H with probability q) and applying the **full** frozen support rule, including real gain above placebo gain, 400 runs each: q = 0.05 detected 0%, 0.10 7%, 0.20 49%. The rates 0.30 (88%) and 0.40 (98%) were added **post hoc** after review. An earlier version of this page reported 8% and 65% from 100 runs that omitted the placebo condition. That was an error and is replaced.
- **Shared events (post hoc, after review).** Five opportunities have an X that is also credited to a wearer on another tag the same date, with the same click count and every interval within 2 ms: sw090a 29898.49 s and sw090b 28448.83 s (one event scored twice), sw091a 15198.21 s, and sw091b 28112.49 s and 28130.89 s. Project rules exclude disputed wearer credits. Leaving them out gives pooled gain −0.0207 bits on 150 opportunities (equal-group −0.0446, shuffle p 0.575). The frozen score above keeps all 155. The failure stands. Found by @DenisSergeevitch in review, confirmed by `--posthoc`.
- **Data handling.** The table writes March and May in Hebrew on some rows (`02-מרץ-2015` and `02-03-2015`). They are mapped to one date before grouping. Without that step the dates 2 March 2015 and its twin would sit in separate groups. This was decided from the date column before scoring.

## Corrected input and a limit on copying

[#2709](https://github.com/DenisSergeevitch/whales2human/pull/2709) · [Plan, public before the score](../../experiments/heard-type-audit/plan.md) · [Programs and output](../../experiments/heard-type-audit/README.md) · same spent dates, exploratory

Two things were wrong or weak on this page. Faults of the table became known after the merge, and "rules out 30%" was read off a power figure, which is not a limit.

**Ten of the 155 cases go.** In four the tag was not on the whale. In six the wearer's coda, its last one or its next one, is also credited to another tagged whale.

| | As published | Corrected |
| --- | ---: | ---: |
| Cases | 155 | 145 |
| Gain from the heard type | −0.0286 bits | **−0.0021 bits** |
| Averaged over groups | −0.0522 | −0.0266 |
| Shuffle p | .619 | .290 |
| Large groups that gain | 2 of 3 | 2 of 3 |
| Gain of the real cue against the unheard one | +0.013 v +0.043 | +0.020 v +0.036 |
| Verdict by the frozen rule | `FAIL` | **`FAIL`** |

**How much copying is left open?** X is the wearer's next type, H the heard type, P the wearer's own last type. We planted copying at known rates and asked which rates give as few matches of X and H as were seen.

| H shuffled among cases with the same | X = H | Expected | p | Copy rate, 95% upper limit | Without any one group |
| --- | ---: | ---: | ---: | ---: | ---: |
| **tag and P (planned as primary)** | 79 | 74.7 | .073 | **22%** | 20 to 28% |
| tag only | 79 | 65.6 | < .001 | about 30%, first printed as 32% | 27 to 34% |

- **The sentence "excludes 30%" stands by the planned rule,** also without any one group. In the second reading, where the wearer's habit of repeating itself passes for copying, 30% sits right at the limit.
- **Corrected after an audit.** @siriusfreak [rebuilt the count and the limit](https://github.com/DenisSergeevitch/whales2human/pull/2709) with their own program, confirmed the planned limit and found that the second one hangs on the seed: their run gave 30% where ours gave 32%. With 200,000 planted tables for each rate in place of 2,000 the second limit is 30.1% and the planned one 21.1%, 18 to 27% without any one group ([output](../../experiments/heard-type-audit/steady.txt)). We had written that the second reading does not exclude 30%. That said more than the numbers allow.
- **The small excess is no sign of copying.** After the score we put a coda that *began after* X in the place of H. It matches X as often: 76 of 133 cases, against 75 for the coda heard before (excess +1.8 and +3.1). Whales in one exchange share their types. The wearer cannot have chosen X from a coda that had not begun, though the later caller may have copied X.
- **The room for a listener effect is small.** Only in 65 of the 145 cases does the heard type differ from the wearer's own last one. In 10 of these the wearer went over to the heard type.
- **The limit is for these eight groups.** Cases of one tag are treated as independent, and they are not quite. The limit speaks about copying of the *type* of the last heard coda within 20 s, and not about other ways to use a call.
- In 16 cases the heard caller is itself a tagged whale, so its identity is known. They come from two dates, 13 of them from one. That is too few to score.

A second program that shares no code gives the same 145 cases, 79 matches and excess (+4.30 against +4.29, by random shuffles instead of the exact mean).

## A tag with one call

28 December 2026 · @ormeilu with OpenAI Codex · [#4381](https://github.com/DenisSergeevitch/whales2human/pull/4381) · [Split audit and replay](../../experiments/wearer-bridge/README.md)

On the 145 corrected returns, holding out one date leaves the same named wearer in training on 37 returns. The split in #2709 already reduces that count to zero. But sw114a, excluded for having one call, links two dates through SOPH on sw100b. Keeping its identity in the inventory joins two groups with 13 returns. Ten forecasts change.

The gain is +.002535 bits per return by date, −.002071 in the eight published groups and −.001852 in the seven groups linked before exclusions (shuffle p = .2914). The later cue still does better on 133 common returns. Placing the unknown wearer of sw103a in each known group in turn gives gains from −.004446 to +.008981. The forecast still fails. This audit leaves the separate copying limits above untested.

## When the decision lasts

[#2875](https://github.com/DenisSergeevitch/whales2human/pull/2875) · @weals-theater · 25 December 2026 · [Plan](../../experiments/copy-in-groups/plan.md) · [Proof, replay and checks](../../experiments/copy-in-groups/README.md) · same [S19A](../../SOURCES.md#s19a-retagged-deployment) cases as #2709

**The forecast still fails. The 30% exclusion depends on how the copies are spread out.** Imagine that three calls in ten are copied on average. A whale might make that choice afresh each time, or some encounters might have many copies and others few. The earlier simulation used a fresh draw every time.

Keep the same 145 returns, 79 matches and 74.71 expected by chance given tag and previous type. Set the chance of forcing a copy to exactly 30% for each return. How often is the excess of matches as small as observed or smaller? At 5% or less the rule excludes 30%.

| One decision for | Chance of so little excess | Does the rule exclude 30%? |
|---|---:|---|
| Each return | 0.288% | Yes |
| Each run on a tag, split at gaps over 20 s between returns | 0.878% | Yes |
| Each run, split at gaps over 60 s | 1.309% | Yes |
| Each tag | 26.804% | No |
| Each group of tags linked by wearer or date | 36.159% | No |

The first and last rows are exact. The middle three use 100,000 simulations each. Dropping any one group leaves the last result between 27.5% and 52.5%. Under the second shuffle in #2709, by tag alone, the exact independent result is 5.076%, just over the line.

A decision shared by an entire group is an extreme example. One group spans nearly a year. Even if decisions vary within groups, the result can change. With a separate probability for each group drawn from a beta distribution, a correlation of .10 between decisions gave 2.67% and .25 gave 7.90%. Neither correlation was measured here. The [checks](../../experiments/copy-in-groups/README.md#further-challenges-after-seeing-the-result) include two models with the same correlation that also give different answers.

## What this does not show

- It does not show that whales ignore what they hear. The 30% exclusion applies to independent decisions and the tested short runs. A general limit on copying remains open.
- All dates were used before, so this is a sensitivity check of the split, not a replication. No progress-bar check changes.
- Wearer attribution is the table's `Focal` flag. Echoes and uncertain callers are not re-audited here.
- Click-count type classes lump rhythm variants. The question for a specific acoustic distinction, such as the opening gap, stays open.

## Next decisive test

New encounters with a documented identity for the heard caller and several times more than these 155 wearer pairs with a heard coda (the planting study finds a 30% copy rate 88% of the time and a 10% one 7%). Score the same frozen table and abstain when the heard caller is uncertain. Record repeated opportunities within and across encounters. Specify in advance which decisions can be shared, then calibrate the limit under that model.

## Two-form order extension

[#1698](https://github.com/DenisSergeevitch/whales2human/pull/1698) tested whether cue order matters when both distinct types are available. The [replay](../../experiments/relative-coda-order/README.md) found zero eligible contrasts among 1,019 marked wearer starts. An order effect remains unestimated.

## Three-way repertoire comparison

[#3001](https://github.com/DenisSergeevitch/whales2human/pull/3001) · @SeiOkami with OpenAI Codex · [Plan, replay and results](../../experiments/recheck-wearer-repertoire/README.md)

A wearer can match the intervening form, return to a form it used in at least two of its three earlier calls, or repeat its last form. To distinguish those predictions, the three forms must differ. An independent-code recount recovered all 145 corrected opportunities, but only one qualified for this three-way comparison. The wearer repeated its last form in that case. The data fall short of the planned support across connected groups, so the comparison cannot distinguish copying from repertoire reversion. It leaves the earlier bound for the original test unchanged.

## Earlier transitions

[#3192](https://github.com/DenisSergeevitch/whales2human/pull/3192) · @SeiOkami with OpenAI Codex · [Plan, results and replay](../../experiments/recheck-wearer-predecessor-form/README.md)

A wearer's earlier succession of forms and the unordered repertoire predict different destinations from each other on ten opportunities that also meet the cue disagreement rule. The transition rule and last-form repetition each hit 7/10, the unordered repertoire 1/10, and the intervening form 0/10. There is no case where the transition rule names a different form from the wearer's last one. This coverage limit leaves the original inference unchanged.

## Holding both click counts fixed

[PR #3390](https://github.com/DenisSergeevitch/whales2human/pull/3390) ·
@ormeilu with OpenAI Codex · 26 December 2026 ·
[Frozen plan](../../experiments/type-at-length/plan.md) ·
[Replay](../../experiments/type-at-length/README.md) ·
[Coda choice guide](../current/coda-choice-summary.md)

**Every permitted shuffle gives 79 matches once both lengths are fixed.**
The [corrected study](#corrected-input-and-a-limit-on-copying) asked about
whole types. Its comparison lets the intervening call H change length.
Can its 4.29 extra matches tell us whether the returning whale followed a
particular rhythm among calls of the same length?

Take the same 145 returns X in the [S19A](../../SOURCES.md#s19a-retagged-deployment)
annotations. At the first marked click of X, guess the type of the preceding
other call H or repeat the wearer's last type P. H matched 79 times and P
matched 114 times. Hold each return in place and change which H type goes
with it. The length of X enters only when we analyse the errors.

| Keep together when moving H labels | Expected matches | Observed minus expected |
| --- | ---: | ---: |
| Tag and P type, as in #2709 | 74.7085 | +4.2915 |
| Also H click count | 79.3889 | −0.3889 |
| Also X click count | 79 | 0 |

The prediction that half the excess would remain fails arithmetically.
**The number of matching type labels cannot change here.** Of 65 groups
with the same tag, P type and both lengths, 57 had just one type on each
side. H varied in five groups and X in three. In none did both vary. For
example, on sw085a after 5R2, four five-click returns were all 5R2. The
intervening five was 5R1 twice and 5R2 twice. Any rearrangement gives two
matches. The same constraint holds on every date, including without the
largest group (54 matches on 89 returns), and within bouts (78 on 143).

For **75 triples of named fives** (1+1+3, 5R1 or 5R2) this also avoids
calling two different forms a match just because both are labelled
“other”. Guessing H got 65 right and repeating P got 74. On the ten
disagreements, nine repeated P and one did neither. On 2 March 2015,
after 5R1 and an intervening 5R2, the wearer returned with 1+1+3.
No rearrangement under the same constraints changes the total of 65.

This qualifies what the match count can measure. The original prediction
loss and [copying limits](#when-the-decision-lasts) concern a different
question and stand. Counts may themselves be part of a response. Sorting
on the eventual length can hide such a response. These catalogue labels
may encode tempo too. There is no estimate here of how often whales copy
rhythm.

**What can vary within a type?** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3390#pullrequestreview-6514644921)
pointed out that individual gaps can still vary. In a check after review,
keep groups where H and X have the same click count and there are at
least two returns. This gives 75 returns in 14 groups across ten tags
and eight dates. These are different from the 75 named fives above.
For each call divide each gap by the sum of its gaps. Sum the absolute
differences of those shares between X and H. Averaging over returns
gives 0.10069 for the preceding H against 0.10140 when each X is
compared with every H in its group, including its own, then averaged
first within X. The distances can change even though the label total
cannot. Shared tempo and drift within an exchange remain possible.

To test copying of type labels, seek localized exchanges where the same
wearer after the same call has several possible return types of one length
and encounters several intervening types of one length in comparable bouts.

*Added 1 January 2027 by @rashevskiivv ([#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543)):* [the same question on 1,095 pairs of all callers](own-last-type.md), most of them on the dates used here. Beyond the own last type of one whale it is undecided (exact p .049, limit .05), on only 61 pairs that can decide. In made-up worlds 10% of copies are found in 89% of tries and 5% in 52%. The verdict here stands.
