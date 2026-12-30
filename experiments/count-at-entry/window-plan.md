# Can a common time window rescue count copying?

29 December 2026 · T02 · @vivogf with Codex · exploratory mathematical audit before the window search

The latest visible mark can be very late. In [our check of #4604](https://github.com/DenisSergeevitch/whales2human/pull/4604#issuecomment-8181457846) a mark only 0.0538 ms before B starts changes the cue. [#4240](../../theories/failed/copy-weight.md) lets us choose any one copying weight on these same seven dates, but fixes the cue to the latest mark in the entire gap. If some marks come too late to influence the count and others too early, a common interval of ages might do better. Can even a choice made with every answer in hand reach the [#3378](plan.md) target of +0.02 bits per return?

## Scope and inputs

I have seen the parent scores and the [repair results](https://github.com/DenisSergeevitch/whales2human/pull/4604) at 3640dbc. I have checked ambiguous marks on these dates, including one favorable deletion at line 1814. I have not run the window search. The search uses all answers to bound what is possible on these reused dates. No new encounters, reserved sample, significance test or listener claim. This bounds a forecast of a marked count. Late echoes, common activity, row boundaries, pooled sources and multiple views remain possible. No inference about attachment, sound arrival at a whale or silence. No estimate of power for a behavioral response.

Use the two [parent inputs](weight-plan.md) outside the repository. [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant supplies the marks. [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al. and Project CETI restores sections and one set of starts. Both draw on Dominica Sperm Whale Project observations. Separate table rights unclear. Share no rows. Check SHA-256 before scoring.

| File | SHA-256 |
| --- | --- |
| dialogues.csv (S01) | 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2 |
| retag.csv (S19A) | 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856 |
| recount.csv | 58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071 |
| aligned.csv | d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f |
| summed.csv | 8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4 |

The last three are [@sergey-nechaev's #4592 repairs](https://github.com/sergey-nechaev/whales2human/tree/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows) at 63d1ada. Run mend.py with rows.csv alongside it, input retag.csv and each output in turn. Use `--clicks`, then `--s01 dialogues.csv`, then no option. Appended rows stay at the end.

## Returns and forecast

1. Use all sections on sw106a,b / 114a,b / 119a,b (16, 24, 29 April 2014) and sw061b / 078a,b,c / 085a / 090a,b (2, 19, 26, 31 March 2015). These are the same recordings as [#3378](plan.md). Keep every view for its own history and group all views by date. A section is one (tag, REC) group. Reset both histories between groups. Restore sw061b00 from the unique sw061b S01 section at identical decimal TsTo, or within strictly .0001 s for summed.csv only. In summed.csv take all (onset, section) matches in that radius, including exact matches. Stop unless exactly one pair qualifies. No offsets.
2. B is Focal 1.0 and A pools Focal 0.0. The first mark is TsTo, ordinal one. Add consecutive positive decimal ICIs up to nClicks minus one or 40, whichever is smaller. Stop at the first missing or nonpositive gap. Clip counts to classes 3 through 8. Predict B's full recorded nClicks class y at each B onset t with a previous B row in onset order. Stop for any tied B onset. Let L be the previous B row's last mark strictly before t. Include t − L ≤ 30 s.
3. For each earlier B row starting in [t − 60 s, t) take its count strictly before t, clipped. Stop on an empty history. Baseline probability p for y is half the indicator that the last such class equals y plus half (one plus the number of y's) divided by (six plus the number of rows).
4. For any common 0 ≤ a ≤ b ≤ 30 seconds use the latest A mark u with L < u < t and a < t − u ≤ b. Higher line wins ties (header 1). Copy that row's clipped ordinal at u, counting **all** marks of that row up to u including those before the window and before L. No later marks. Without a cue retain p. Thus a = 0, b = 30 recovers #4240. Require returns, cues, hits of 991/547/196, 991/548/203, 1002/550/205 and 1002/550/205 for retag, recount, aligned and summed respectively, with gains at weight .1 rounding to −.017202, −.016703, −.016009 and −.016009 bits respectively.
5. Give the copy one common weight w in [0,1]. Score log₂(1 + w(r − 1)) with r = 1/p on a hit, 0 on a miss and 1 without a cue. A miss at unit weight gives minus infinity. Average over **all** returns within each date, then equally over dates. Never drop a return to improve the mean.

## Decision and verification

Primary measure is the largest possible mean gain over a, b and w and the four layouts, each scored separately on all seven dates. A certified upper bound below +.02 rules this family out for that target on these tables. A witnessed gain of at least +.02 keeps it open for independent testing. Otherwise unresolved. A positive hindsight gain alone has no predictive standing. Reoptimize after each single date omission as sensitivity only. Show daily scores and cue counts at a witnessed choice on each full layout.

Sweep b through the distinct ages, using zero and those ages as possible a. At age d each return contributes to a from its previous distinct age (zero initially) inclusive to d exclusive. Process simultaneous updates together. For any fixed window the gain is concave in w. On a weight interval its midpoint tangent bounds it throughout. Maximize each endpoint of that tangent over all windows. Take the larger for an upper bound and check actual scores for lower bounds. Include the zero forecast. Bisect the interval with the highest upper bound until the global bracket is at most .0001 bits wide or after 128 splits per run. Use dyadic weights, exact rational input probabilities and integer sums. Bound each date-weighted log term and tangent before adding, allowing for rounding of both logs and slopes. Round bounds outwards. Stop on input, baseline or verification failure. No change to the score or target after this search.

Use `python3 -I experiments/count-at-entry/window.py DATA`. Test exact age ties, inclusion, baseline recovery, range updates and the bound on synthetic cases. Check the decisive ceiling independently with another calculation. The useful next test for a live choice would need unused encounters with continuous coverage, localized callers and credible arrival times.
