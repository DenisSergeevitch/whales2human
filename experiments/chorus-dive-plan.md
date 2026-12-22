# Plan: does a 1+1+3 chorus come before a dive, beyond what the whale was already doing?

Owner @gulldan. Written 2026-12-21 by Claude (Anthropic) **before any depth file was opened in this work**. Status: **exploratory replication**. Every date in the tables below has been scored in this repository before, so nothing here can count as a held-out test.

## The published claim

[Sharma et al. 2024, preprint](https://doi.org/10.1101/2024.10.31.621071) ([S-PUB](../SOURCES.md)) report on the Dominica tags that exchanges in which every coda, from the tagged whale and from others, is of the long `1+1+3` type were followed by a dive in 67.35% of cases, against 19.61% of other exchanges (Fisher odds ratio 8.94, p = 8.2e-7). Pre-dive calls are those within 15 minutes before the onset of a foraging dive. The main text does not define an exchange and names no baseline from the whale's own earlier movement. We read an automatic account of the full-text page, not the supplement.

## Question

1. Does the difference reappear with this repository's units and nulls?
2. If it does, does the chorus label add anything to a forecast made from the tagged whale's own depth, vertical speed and time at the surface?

- **Acoustic distinction:** a bout in which every annotated coda has `guy_coda_type == "1+1+3"`, against any other bout.
- **Prediction time:** the end of the last coda of the bout.
- **Caller and recipient:** the bout mixes the wearer and other whales, as in the claim. The behaviour is the **wearer's**. This is a caller-and-chorus forecast, not a listener test.
- **Behaviour and horizon:** the wearer starts a foraging dive within 900 s after the prediction time.
- **Expected direction:** more dives after an all-`1+1+3` bout.
- **Strongest rival:** the surface clock. A whale that has been breathing at the surface for some minutes is about to dive whatever is said, and `1+1+3` codas may simply be commonest at that moment. [W02](../discoveries/dive.md) already found that earlier swimming speed predicted a dive as well as the opening did, and [F04](../theories/failed/dive-state.md) that coda type varies with dive state.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`: `Tag`, `TsTo`, `Duration`, `guy_coda_type`, `Focal`.
- [S06](../SOURCES.md#s06-depth-and-posture) v2 pressure `p` and `fs` for the same tags, checked against [inputs.sha256](inputs.sha256). `TsTo` is read as seconds on the tag clock and the index is floored, as in [vowel_move.py](vowel_move.py). A tag whose file is missing from the archive is dropped and named. A file not yet in `inputs.sha256` is reported with its hash.
- One tag per date: the seven development tags 106a 114b 119b 061b 078a 085a 090b, and for each later date the tag with most rows. Dates are the independent groups.

## Units and rules

- **Bout:** codas of one tag with start-to-start gaps of at most 60 s. At least 3 codas. Rows with an empty type make the bout "other" and are counted.
- **Depth:** five-sample median of `p`, first sample replaced, stopping 30 s before the release flags in [dive.py](dive.py).
- **Dive onset:** the wearer crosses 20 m downward and that descent reaches at least 300 m before it next rises above 20 m (the F04 rule). The record must continue long enough to see either the 300 m mark or the return above 20 m. Otherwise the bout is dropped as "no follow-up" and counted.
- **Outcome:** 1 if a dive onset falls in the 900 s after the bout ends.
- **Two samples.** *All bouts* reproduces the claim as stated. *Shallow bouts* keeps only bouts whose last coda is above 20 m, where a dive can still start. The second question uses shallow bouts only.

## Scores

1. **Replication.** Difference in dive share, all-`1+1+3` minus other, pooled over bouts, in both samples. Null: shuffle the label among bouts within the tag, 9,999 draws, seed 113, one-sided upper tail. Table by date. Leave one date out.
2. **Beyond own state.** On shallow bouts, ridge logistic forecast (L2 = 1) of the outcome, fitted with one date held out. Baseline features: depth at the bout end, mean vertical speed over the last 60 s, minutes since the wearer last rose above 20 m (capped at 60), number of codas in the bout. Full model adds the chorus label. Gain is the drop in log loss on held-out bouts, pooled and by date. Null for the gain: the same within-tag shuffle of the label, 999 draws.

## Reading, fixed now

- **Not replicated:** replication tail above 0.05 in the all-bouts sample, or the difference is negative.
- **Replicated, explained by own state:** replication tail at most 0.05, and the pooled gain is at most zero or inside the shuffled range (below its 95th percentile).
- **Replicated beyond own state:** replication tail at most 0.05, pooled gain above the 95th percentile of the shuffle, positive on at least 70% of dates that have both kinds of bout, and the same sign with any one date left out.
- **Inconclusive:** fewer than 20 all-`1+1+3` bouts, or fewer than 5 dates with both kinds of shallow bout. We report the counts and stop.

Sensitivity, reported and not used for the reading: 600 m instead of 300 m (the depth the preprint names for foraging dives), horizon 300 s and 1,800 s, bout gap 30 s and 120 s, all tags instead of one per date, the share of `1+1+3` codas as a continuous label.

## What we have already seen

Published in this repository: the F04 table of coda type against dive state, the depth tables of open [#345](https://github.com/DenisSergeevitch/whales2human/pull/345), W02. Our own earlier work on these tags scored coda timing against ship noise and a planted-reply diagnostic and used no depth. We have computed no statistic linking `1+1+3` bouts to dives. A [separate diagnostic](https://github.com/gulldan/whales2human/tree/research/reply-sensitivity) suggests that forecasts held out by date on this many dates miss moderate effects, so a null on question 2 will be read as "not shown", not as "absent".

## Limits

Observational. A positive result would be a pattern in the caller-and-chorus stage and no evidence that the chorus causes the dive. Bout boundaries depend on a partial annotation. Role and focal labels are local to a tag.

## Changes after review

Added 2026-12-21 after the first result and the reviews of [#474](https://github.com/DenisSergeevitch/whales2human/pull/474). The text above is unchanged, and so are the reading and every planned number.

- **Prediction time.** The plan scores from the end of the last coda. A bout is only known to be over one gap (60 s) after its last start. The script now also scores from that moment, as a post hoc line.
- **Follow-up.** The plan drops a bout when the record ends before a dive can be ruled in or out. As coded, a bout with a dive already seen is kept even if the record ends inside the 900 s, and a bout with no dive seen is dropped. The rule is now stated on the result page.
- **Own-state model.** "Ridge logistic (L2 = 1)" is fitted on features standardised with the training dates, with a penalty of half the sum of squared coefficients added to the summed log loss and a free intercept.
- **Post hoc lines**, not used for the reading: a date bootstrap, the power of a one-sided Fisher test, tags whose record never reaches 300 m, bouts whose follow-up runs past the last time the tag was below 20 m, and the spread over every choice of one tag per date. The last one reads the depth files of nine more tags.
- **Withdrawn** from the result page: a binomial comparison with the published rate, which treated bouts as independent.

Added 2026-12-22 after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/474#pullrequestreview-6453447942). The text above is still unchanged.

- **Source label.** The claim section cites "S-PUB". In [SOURCES.md](../SOURCES.md) that entry holds other papers. The preprint's entry is [S-WLM](../SOURCES.md#s-wlm-whalelm-preprint).
- **Long `1+1+3`.** The claim section says the long `1+1+3` type. The acoustic distinction below it then takes any `guy_coda_type == "1+1+3"`, and the plan did not say that this is wider. The planned label stays as written. The script now also prints a long-only line, post hoc, with a cut of 1.075 s on coda duration chosen after the outcomes were seen.
- **Odds ratio.** "Fisher odds ratio 8.94, p = 8.2e-7" does not follow from the two percentages, which give 8.46. The bioRxiv text prints it in the next sentence, on pre-dive call sequences that mostly contain a repeated `1+1+3/5` coda, and a later version attaches it to the percentages. The preprint gives no counts.
- **Exchange and baseline.** The claim section says that the main text defines no exchange and names no baseline, and that the supplement was not read. Two passages of the supplement were read on 2026-12-22. Its glossary calls an exchange a period in which codas are made by more than one whale. Its section 2.2 tests a baseline from the whale's current state as predicted from the calls. Neither changes a planned rule.

Details are on the [result page](../theories/current/chorus-dive.md#changes-after-review).
