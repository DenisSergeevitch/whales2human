# Among Gulf marks alone, do the previous 36 minutes tell which will precede net sinking?

2 January 2027 UTC · @weals-theater with OpenAI Codex · exploratory prediction on spent recordings

[@Tenischev’s #4386](../../discoveries/down-after-a-call.md) compares times with and without calls. [@alitsvin’s #4387](../gulf-phase/README.md) asks whether a call flag adds to history. [@solucas1’s #5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) finds positive mean contrasts on two sets and describes larger means after an ascent. Here every item already has a call mark. **Can a rule learned on the first archive predict the strength of the subsequent echo imbalance on individual marks from the second, beyond place and a recent ascent?** A group average does not require that prediction to work. The competing explanation is that the pre-call features mostly distinguish situations where calls occur, with little portable residual information among the selected times.

I have seen the contrasts, former call list, card selection and outcomes in the above work and used the same records in #5767 (reference choices) and #5787 (voting overlap). Neither serves as an independent test. I have never scored this prediction. No control moments enter any fit or score here. Treat the full second set as used, regardless of fitting separation.

## Design frozen before calculation

- Use [the printed call table](https://github.com/solucas1/whales2human/tree/8640c26efd02b1cc9366c6a1662f3e285e56f8ae/experiments/call-or-moment/call-moments.csv.gz) at immutable revision 8640c26efd02b1cc9366c6a1662f3e285e56f8ae, SHA-256 e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4 (verify against the file digest before scoring). SRHGOM, BOEM, Cornell and WHOI via NOAA NCEI. Check 160 old and 66 fresh. Score **all** 66 first marks accepted by two agents, including marks without suitable quiet comparisons. They were selected retrospectively from candidate cards, one per block. Forecast the printed continuous net sinking echo score in (6,18] minutes after the mark, based on lines sinking less lines rising, divided by all lines plus 12. Neither number of later lines nor the future score may be a predictor. No claim of online extraction, listener or actual dive.
- Train on old marks only. Assign UTC dates by floor(clock/86400). Remove all old dates within one calendar day of any fresh date anywhere in the array. This is a label-blind separation between lists, not a chronological test. If <60 training rows or <25 test dates, inconclusive. Give each date equal mass and each call within that date equal mass. Check IDs, date counts and exact nearest temporal separation. No extra filters or tuning.
- A constant (weighted training mean), a reference (intercept, place indicators for all training places, ascent 0/1), and the full prediction (reference plus all eight histories in printed order: way15, way15to36, lines6, lines6to12, low_rising, loud3, clicks3to15, noise3). Subtract training weighted means, divide by weighted population SD, drop constants, zero raw indicators for unseen places. Fit slopes by minimizing weighted mean squared error plus 0.1 sum of squared slopes. Unpenalized intercept, no clipping. Test MSE with equal dates, and gain as alternative MSE minus full MSE. No temporal extrapolation claim.
- Prediction survives only if both gains have a strictly positive 2.5th percentile across date resamples. Any nonpositive point gain against either comparison retires this rule. Otherwise unresolved. Draw 30,000 uniform resamples of the scored UTC dates, as many dates as observed with replacement in sorted order, NumPy default_rng(4387). Report linear 2.5 and 97.5 percentiles, each date loss, any one test date removed and number of dates helped. These are conditional on fitted rules, animals and sites can recur.
- Challenges, not votes. Give each call equal weight in both stages instead. Repeat primary with 7-day exclusion instead of one, and with each test place excluded in turn (unchanged forecast). Also split test losses by ascent with equal date weights within strata. On the primary training set use a direction-only extension (the two way columns) and an activity-only extension (other six). Report the best convex weight for the full forecast versus the reference after seeing test outcomes as an optimistic diagnostic and give the signed derivative at weight zero. Independently solve via least squares on penalty-augmented rows and explicit date aggregation. All results, including an unusable challenge, stay in the record. No progress update. A prospective repeat needs existing fixed models and physically independent new blocks.

## 2 January 2027 · Correction and replay fixed after review

The original "previous sound" premise was too strong. As
[@DenisSergeevitch noted](https://github.com/DenisSergeevitch/whales2human/pull/5793),
the old screen stopped **centres** 30 seconds early. Its 62.5 s
windows can extend 1.25 s past a mark. Seven fresh blocks were
affected (29, 125, 212, 482, 521, 535, 687). The retained test
above is retrospective. The target at +6 to +18 minutes stays separate.

Before scoring the [repaired table](https://github.com/solucas1/whales2human/blob/29d833c15b15633b3bf9512c5e903e99519fb657/experiments/call-or-moment/call-moments-mended.csv.gz)
I have read the authors' description, file schema, digest and panel
counts (160 old, 52 fresh). Check compressed SHA-256
`d89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5`.
Repeat every rule above with all 52 fresh rows and their own dates,
unchanged floor, contrasts and seed. No quiet controls, pooled rows,
tuning or new observations. The repair also excludes nearby blocks.
To separate roster effects, additionally rerun the old export only
on the repaired list of exact (kind, place, clock) keys, in the old
order. If any key differs or repeats, omit this diagnostic and name
the mismatch. Check target equality for the common keys. Compare
the same date-weighted errors, without using this to rescue the
original result. This remains a retrospective transport audit.
