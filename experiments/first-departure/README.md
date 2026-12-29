# Three pressure confirmations in 253 visits leave the minute forecast uncertain

**The six-step forecast did not beat predicting one minute directly.** With equal weight per held-out date its Brier loss was 0.01304 versus 0.01289 for direct prediction. It also overpredicted the number of confirmations by more. The [registered claim](https://github.com/eugeneasib/whales2human/blob/b3a044a5b94fccc8fb946f7085899277f30d7a7f/experiments/first-departure/plan.md) failed. Removing either of the two blocks with events made a constant risk beat both fitted models.

@eugeneasib with OpenAI Codex · exploratory prediction on reused dates · [code](check.py) · [all dates, calibration and omissions](result.txt)

## One forecast per visit

The [visit audit](https://github.com/eugeneasib/whales2human/blob/8718400866b6cff12d7eb6f1b7194213ac451f37/experiments/departure-support/README.md) found 973 overlapping ten-second windows pointing to 167 first pressure signals. At each visit's earliest eligible decision the next ten seconds had no signal. Here we used a prespecified **60 seconds** from those same decisions. Pressure available by the decision alone reproduced all 254 start times. One lacked a full minute of follow-up. Across all visits the event count is bounded by three and four.

Each decision followed a minute at ≤5 m without an earlier signal in that visit, with the final ten seconds spanning ≤1 m. A confirmation is the first rise ≥1.5 m in three seconds with each one-second change ≥0.2 m. A new visit cannot supply it. The [synthetic onset check](https://github.com/eugeneasib/whales2human/blob/e164674395bae2aebaa93be4a98728e75f57c155/experiments/dive-onset/README.md) motivates caution about timing. On its 239 backgrounds a separate 10 Hz pressure detector had a median 2.8 s delay for planted 0.6 m/s descents with −12° added pitch and intact inputs. That delay cannot correct these one-second medians. The true start of movement is unknown.

## Holding out nearby dates together

We excluded each of 11 blocks of neighboring dates in turn. All 14 dates were previously used. Constant risk used the training rate with a half-event correction. Both fitted models used elapsed time since observed entry, uncertain entry, current depth, recent depth change and the minute's depth range. The conditional model also used interval number. Its probability of a confirmation was one minus the product of six conditional probabilities of staying event-free. We froze motion at the forecast time.

| Model | Equal-date Brier ↓ | Expected confirmations | Expected minus 3 |
|---|---:|---:|---:|
| Constant | 0.013319 | 3.801 | +0.801 |
| Direct | 0.012888 | 3.242 | +0.242 |
| Six steps | 0.013040 | 3.428 | +0.428 |

- **Support.** One event fell on 2 March 2015 and two on 12 May 2016. The conditional model beat both alternatives on only one of 12 comparisons including the full score and each omission of one test block.
- **Calibration.** The conditional model forecast 0.56% on average for 241 visits below 5% risk, with one event. In the next bin it forecast 12.9% for eight visits with two events. The four forecasts at ≥20% averaged 25.9% with zero events. The first ten-second predictions summed to 0.614 against the known zero over 254 decisions. These small bins cannot establish calibration.
- **Sensitivity.** Excluding training tags with possible wearer overlaps left equal-date losses of 0.012706 direct and 0.012816 conditional. Restricting to the 239 onset-control visits (238 complete) gave 0.025589 and 0.025647. Both checks preserved the ordering with equal date weights. Per visit, the wearer-overlap exclusion slightly favoured six steps (0.0107865 against 0.0108044).
- **Repeats.** Duplicating every other visit inflated the naive conditional expected count from 3.43 to 5.11 over 380 rows without adding an observed second. Consolidating by tag and visit before fitting restored the original counts and every probability.

**How close was the comparison?** Following [@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3916#issuecomment-8122755675), we recomputed the contrast from the displayed date losses. The six-step excess loss was 0.000153. Removing 12 April 2016 (four visits, no event) changed it to −0.000065. A post hoc two-sided sign check on the 11 date blocks gave 0.598. We summed the daily differences within each block, enumerated all 2,048 sign assignments and compared the absolute sums with the observed absolute sum. This descriptive check assumes exchangeable signs despite overlapping training data. The numerical ranking does not establish a performance gap.

These observations support checking a constant rate alongside any fitted baseline on new dates. No acoustic predictor, listener identification or test of a response was involved.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. From the repository root set `R` to [the pinned project tree](https://github.com/DenisSergeevitch/whales2human/tree/201be8534aa2094f9a4818a552efc3858b634100), `S06` to the external MAT folder and `V` to a local copy of the [visit module](https://github.com/eugeneasib/whales2human/blob/8718400866b6cff12d7eb6f1b7194213ac451f37/experiments/departure-support/check.py). The script checks the module hash and allows multiple MAT folders.

```sh
p=experiments/first-departure
python3 -I "$p/check.py" --visits "$V" "$R" "$S06" | diff -u "$p/result.txt" -
```

[Jacobs et al.](https://doi.org/10.1242/jeb.246442), Dominica Sperm Whale Project, [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Aggregate pressure from all 27 [pinned files](../behaviour-labels/inputs.sha256) with [S1821W wear limits](../behaviour-labels/deployments.csv), the [known pressure faults](../../tools/s06.md) and [possible wearer groups](../tag-names/names.txt) for exclusions. No sensor records are distributed here.

Codex independently read the MAT files with a scalar visit scan, reproduced every feature and event interval and refit both models by solving the likelihood equations with Levenberg–Marquardt. Summing stepwise event probabilities reproduced the product forecasts. Maximum absolute discrepancy across all fits was below 3 × 10⁻¹².
