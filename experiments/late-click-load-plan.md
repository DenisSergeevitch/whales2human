# T02 · Does a dense late burst yield fewer turns to the wearer?

2026-12-22 · @apodgaiko with Codex · [#1306](https://github.com/DenisSergeevitch/whales2human/pull/1306) · base c663921778a90c117abad4b855755629fb91c18d.
Exploratory, reused dates. Freeze before scoring. I saw prior studies, schema,
quality flags and marginal support, no new cue/outcome comparison. Unlike
[#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246) the
next start and pause are unknown at issue. Unlike [split openings](../theories/failed/next-role.md)
or [onset hazard](../theories/failed/omnibus-voices.md), test the burden
of clicks in a fixed late window on who starts next. A caller still producing
closely spaced clicks might retain the floor. Shared activity, the listener's
own recovery and simple elapsed time since the last click could mimic this.

## Evidence and blind support gate

Read only Assayag et al. (2026), DSWP [S19A](../SOURCES.md#s19a-retagged-deployment)
[CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
2,258,170 bytes, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Repository Apache 2.0, separate data terms unclear, link only.
Screened the [existing context](galapagos-ocean/extensions/DOMINICA.md)
for release and dual credit only (retag_context.csv SHA-256
dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda,
[S06](../SOURCES.md#s06-depth-and-posture), Jacobs et al. 2024 v2 CC BY 4.0).
Use one named tag per date. Drop entire conflicting dates 2014-04-29,
2015-03-31 and 2015-04-01, and unnamed sw103a (2016-04-12).
Choose sw106b over release-sensitive sw106a, otherwise most rows with
known focal status. sw133b lacks focal credits so cannot clear conflicts.
No selected marks flagged released or dual. A missing flag cannot verify
attachment. Dates by deployment as in [extension](galapagos-ocean/extensions/dominica/deployments.csv).
All REC within date together, no S01 copies, no second view or independent
replication. Later dates spent, no tuning. Each row below is one test fold,
train on all other dates. Repeat wearers do not establish individual transfer.

| Date | Tag | Issued | Wearer next | Other next |
|---|---|---:|---:|---:|
|2014-04-16|sw106b|21|8|7|
|2014-04-24|sw114b|13|9|3|
|2015-03-02|sw061b|326|141|162|
|2015-03-19|sw078a|52|21|27|
|2015-03-26|sw085a|90|51|28|
|2015-04-07|sw097a|16|4|11|
|2015-04-10|sw100b|30|18|9|
|2016-04-24|sw115b|10|5|4|
|2016-05-12|sw133a|11|2|6|
|2016-05-13|sw134a|9|3|4|

Gate 578 issued, 523 scored (262/261), ten dates with both classes.
Earlier feasibility screens used onset history alone and prior completion
at cue onset. These are marginal checks only. Counts pass 200 and 100/class
but ten dates limit precision. For a 0.010 Brier floor, at zero mean gain
the one-sided 95% upper bound clears the floor if date SD <0.01725.
Do not infer power for tiny effects or treat starts as independent.

## Decision

Within tag and REC sort by decimal TsTo, then CSV line (header 1).
At nonfocal A onset t + 0.8 s forecast whether the next unique annotated
start through t + 6.8 s is named focal B (1 vs any nonfocal 0).
Require a B onset in [t−30,t), all such B calls ended by decision
(TsTo + Duration), no other onset in [t,t+0.8]. Censor ties at target
and missing targets, never infer silence. No later starts enter features.
Use retrospective Focal, checked against role 1, and Name on focal rows.
Other roles pooled. Annotation on one clock provides no direct-path,
echo, masking, attachment or heard-signal verification. Abstain on causality.

Sum A's ICI fields from zero up to nClicks−1. Stop on first sum >0.8,
reject nonpositive gaps encountered or truncated prefix before 0.8 if
more than 40 gaps required. Dense = at least two clicks in (0.5,0.8].
No use of eventual total or end as a predictor.

## Fixed forecasts and verdict

Use seconds relative to t. Start with pooled training wearer fraction.
Successively refine with nested cells, each probability (training positives
+ 12 × parent probability)/(training count + 12). Use these keys in order:

1. Age of latest B onset (bins cut at 2,4,8, lower inclusive), then last
   B inter-start interval in that 30 s history (<4, ≥4, absent). Own baseline.
2. Add whether latest B ended after t, then number of earlier nonfocal
   starts in [t−6,t) capped at 2. Shared context baseline.
3. Add A prefix click count including onset capped at 5 and whether any
   A click in (0.7,0.8], jointly. Timing and count baseline.

Fit one common density slope within final cells. Sum within-cell centered
cross products of dense and outcome over training, divide by summed
within-cell dense squared deviations + 20 (ridge). Add slope × (dense −
training cell dense fraction) to timing probability, clip to [0,1].
Unseen final cell gets no update. Expect negative slope.

Primary gain = timing minus augmented Brier, equal mean of date means.
Report all losses and gains, date SD, approximate one-sided 95% limits
(mean ± 1.833113 × sample SD / sqrt(10)), and full refits deleting each
date. Rotate dense labels right within scored tag/REC order by
integer SHA-256 of UTF-8 "k|tag|REC" modulo block length for k=1..199,
refit including training labels of density, upper tail (1 + ties or better)/200.
As timing guard refit on scored rows with latest B ended by t and target
strictly after t+1.1 (300 ms grace), report only supported dates.
Report censoring by cue. No thresholds selected from comparisons.

CONFIRMED for this operational forecast only if gain ≥0.010, lower limit
positive, beats both simpler baselines, negative slope in ≥8 folds,
rotation tail ≤0.05, positive every deletion and positive guard gain.
REFUTED if upper limit <0.010 and every deletion gain <0.010.
Otherwise INCONCLUSIVE. No claim about all possible cues or biological
absence. Independent implementation must match IDs, forecasts and summaries
rounded to nine decimals. Stop here on these spent recordings.
