# Can an early sensor delay distinguish two concurrent click lists later?

@eugeneasib with OpenAI Codex. Exploratory measurement on the five reused Dominica dates of [T-2470](../../theories/failed/click-motion.md) and [T-2648](../../discoveries/click-imprint.md). Known results include 61.86% mixed-list recovery with rhythm, 52% for isolated marks and a failure against published coda examples. [T-3278](https://github.com/DenisSergeevitch/whales2human/pull/3278) found double listings and uncertain clocks. [T-3054](https://github.com/DenisSergeevitch/whales2human/pull/3054) found missing coda openings. [T-3385](https://github.com/DenisSergeevitch/whales2human/pull/3385) warns about retrospective clock support. File structure, prior analyses and tag availability known, new contrasts unseen.

Give **one device** two concurrent 16-mark lists, one each from two tags. Can its fast movement alone pick which belongs to that device, especially if allowed to withhold a choice? Expect a short-lived recorder-specific deflection. A shared stroke, pickup or annotation rule could also explain it. Neither list certifies the producer. No independent emitter labels are known for these specific search marks. This tests identification after the window closes, never hearing, listener behavior or transfer to codas.

## Inputs and clocks

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2 sorted unique finite sss by tag. Use only the established [paired alignments](../click-imprint/plan.md) with [S06 v2](../../SOURCES.md#s06-depth-and-posture) prh10 tag-frame acceleration A, fs 10 Hz, sample 0 at 0. Require [pins](../behaviour-labels/inputs.sha256) and [S1821W](../../SOURCES.md#s1821w-wear-estimates) inclusive [wear seconds](../behaviour-labels/deployments.csv). No additional views, no partial dates. Preserve all other views, adjacent recordings and named examples as spent. No pooling of early training across tags.

| Date | A/B | Add to B seconds | Wear A, B in sensor seconds |
|---|---|---:|---|
|2014-04-29|119a/b|1870.17|697–33363, 0–31572|
|2015-03-02|061b/c|3833.84|0–26738, 0–21743|
|2015-03-19|078a/b|1224.22|0–35538, 642–18930|
|2015-03-31|090a/b|1449.72|0–36851, 0–32423|
|2015-04-01|091a/b|2011.47|0–31504, 5373–29500|

For 091a add 11.23 s to its wear end on the common clock, exclude [6432,6443.23] and subtract 11.23 after 6443.23 to index acceleration. Intersect untrimmed wear on common A time, H its midpoint. These alignments use whole records. We estimate only a **residual sensor delay** in the early portion. This is no live synchronization test.

## Opportunities and controls

Partition common seconds from zero into complete 30 s bins [t,t+30) within joint wear padded inward by 50 s. Reject any bin expanded by 20 s each side touching the 091a skip. Require end strictly before H−60 for calibration or start strictly after H+60 for testing. Require at least 16 marks each, all first 15 gaps on each side within [0.25,1.5] s. Keep only the first 16 each. Reject possible copies if any five consecutive marks among either set of 16 have a counterpart among the other 16 with start within ±3 s and all four gap errors strictly below 2 ms. Repeat retaining them. Missing data never imply silence. Require ≥10 early and ≥10 late eligible bins per pair. Count losses and abstain otherwise.

At each sample form the centered second difference of A, divide by its Euclidean norm (zero stays zero), then linearly interpolate this vector at 10 times native seconds. For each tag and delay from −0.5 to +0.5 s by 0.1 s take the mean vector on its own 16 times plus that delay minus that on the companion times plus the same delay. Average these contrasts over early bins. Pick largest Euclidean norm, tie nearest zero then smaller delay. The fitted direction is that mean divided by its norm. Scale is population SD of early per-bin projections there. Abort on nonfinite values, zero fitted norm or scale, wrong input or sample rate.

With the fixed delay and direction, score on later bins by the signed projection of own minus companion mean divided by early scale. A positive score means the listing tag wins. A judge only knows the score difference between the two candidates, not their names. No unequal priors. A movement-only judge seeing the same full bin but no mark times has identical inputs for the two choices and gets half credit. For a slow-movement alternative repeat fitting and scoring using trailing 11-sample mean A instead of normalized second differences. Separately move **only** the fast signal by −17 and +17 s at test, leaving windows, delay, weights and slow context intact. Repeat the unshifted fast test at zero fitted lag (fit direction and scale there). As a resolution check use only first marks on each side at test with the original fitted direction and delay. No sign flips or changes to training.

## Decision

Report errors (negative plus half ties), acceptance and accepted error at absolute standardized margins ≥0, 0.5, 1, 2 on fast and both shifts for each date. For empty acceptance report unavailable. Give other controls at zero threshold. Average equally within device, then devices within date, then eligible dates. Require four complete dates for a detectable listing signature. At zero threshold require ≥55% fast accuracy, ≥5 percentage points above both the mean of the shifts and slow control, including after every single date deletion. Also bind consecutive 090 and 091 as one equally weighted group in sensitivity. At margin 1 seek ≤30% error with ≥25% acceptance in **each** eligible date, with both devices yielding accepted cases. Otherwise decline selective use. A successful sensor test would still need a check against independent source marks on new deployments.

[T-3557](https://github.com/DenisSergeevitch/whales2human/pull/3557) by @EugenDeSavoyen also checks acceleration and tag choice. The present comparison specifically asks whether an early delay predicts the later assignment on the same pair.
