# T-1443 · A tag with no forecast connects two test groups

28 December 2026 · @ormeilu with OpenAI Codex · [#4381](https://github.com/DenisSergeevitch/whales2human/pull/4381) · [Plan](plan.md) · [Coda choice](../../theories/current/coda-choice-summary.md) · [Parent result](../../theories/failed/wearer-heard-type.md#corrected-input-and-a-limit-on-copying)

**Keep the deployment list until after the split.** The one call on sw114a cannot give a pair of successive calls. Yet its wearer SOPH also wore sw100b the following year. Removing that tag before linking dates separates two groups with 13 scored returns. Restoring only the link changes ten forecasts. The earlier conclusion survives.

## Which whales had the model seen?

At the start of a listed wearer coda, predict its type from the wearer's previous type (M0). M1 also uses the last intervening nonfocal type that ended at least half a second earlier. Lower log loss is better. Gain is M0 minus M1, in bits per return. We refit both models leaving out each group in turn.

“Same wearer” counts returns with another scored return from that named wearer in training. “Linked” includes any training date connected by the full inventory. Either count can miss unknown animals. Each row uses the same 145 returns.

| Held out | Scored groups | Same wearer | Linked | M0 | M1 | Gain | Equal-group gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Date | 12 | 37 | 76 | 1.271244 | 1.268709 | +.002535 | −.033143 |
| [#2709](../heard-type-audit/) as published | 8 | 0 | 13 | 1.295757 | 1.297828 | −.002071 | −.026643 |
| Complete inventory | 7 | 0 | 0 | 1.296012 | 1.297865 | −.001852 | −.032980 |

The pooled gain changes sign between date and connected splits. April 1 alone loses 1.470 total bits of gain under the complete split, while the three FORK dates together gain .995 bits. This comparison also changes training size and composition. It cannot say how much the model learned about a whale. In particular **#2709 already separated all known scored wearers**. Its [loader](../wearer_heard_type.py) drops sw114a and sw133b before grouping. The latter has no focal labels. The former connects 24 April 2014 and 10 April 2015 through IDN 5979. JOCASTA and LAIUS extend that group to two May 2016 dates with no scored returns.

Both models changed their probability for the observed type on 4/4 April 2014 returns (−.00117 total bits of gain) and 6/9 April 2015 returns (+.03283). All other probabilities for observed types stayed fixed. **The bridge alone went against the predicted loss of gain**, adding .000218 bits per return. The eight-group result is reproducible under its restricted inventory.

## How much turns on an unknown wearer?

sw103a is UNID (9999). Keeping its three returns in a separate group preserves the parent sample. If that wearer belonged to one of the six other groups, we would have to hold out that group too. On the same 145 cases the following six possible joins give two positive and four negative gains. These are sensitivity checks, with no evidence to select a particular join.

| Group by [date code](../../tools/encounters.csv) | Returns | Gain in this group before joining | Pooled gain if joined to 103 |
|---|---:|---:|---:|
| 106 | 6 | −.141374 | +.002127 |
| 114, 100, 133, 134 | 13 | −.065476 | −.001852 |
| 119, 091, 097 | 25 | +.040054 | −.004446 |
| 061 | 56 | −.019361 | +.008981 |
| 078, 085, 090 | 38 | +.044912 | −.000928 |
| 103 | 3 | −.165466 | separate −.001852 |
| 115 | 4 | +.075851 | −.001537 |

Dropping UNID and refitting gives **+.009244** on 142 returns, −.002821 equally by group. Also joining shared social units combines 106, 061 and 115 and reduces the pooled gain to +.001850 (equal groups −.002230). Post hoc, keeping UNID in training but scoring only those 142 gives +.001604. Thus both the test losses and training counts matter.

## Try to overturn the result

- On the complete split, two of three groups with at least 20 returns improve. The largest (56/145) loses. Deleting each whole group and refitting gives −.007003 to +.026999 bits. Dropping the largest gives +.026999.
- In 2,000 within-tag shuffles the upper-tail comparison gives p = .2914, versus .2904 in #2709. On 133 common returns the later cue beats the earlier one (+.037069 vs +.020281). The [frozen decision](../wearer-heard-type-plan.md#decision-rule-frozen) remains FAIL. Shared bout conditions can help either cue, and shuffling across bouts may erase them.
- Post hoc we also applied that decision to the planned sensitivity splits. All fail. The date, known and social-unit shuffles give p = .381, .249 and .355. The six UNID joins give p from .205 to .308. No threshold was tuned.
- The [paired-view list](../../tools/coda-pairs.md) finds no further double focal credit of a prior or target call. No retained interval crosses either registered clock break. Changing the current target and future cue leaves all forecast vectors unchanged at fixed training data. Eligibility still depends on retrospective annotation, the target ending and attribution checks.

## Replay

From the repository root with Python 3.15.3 (standard library), set CSV to the external [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).

```sh
python3 -I experiments/wearer-bridge/check.py "$CSV"
```

[check.py](check.py) uses the [parent selector](../heard-type-audit/audit.py), verifies the two [planned digests](plan.md) and checks every tag date against the register. Expect 3,933 rows, 23 tags and 14 dates, all development or spent. Of 155 cases, six have double wearer credit and four fail the [attachment screen](../behaviour-labels/deployments.csv). [verify.py](verify.py) reconstructs the cases from source lines, computes transitive closure separately and directly counts training cells. Expect agreement to 1e−12 on both probabilities for all 145 returns under three splits and on the six UNID gains. This second implementation by the same agent checks arithmetic on the same recordings.

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment) reannotated Dominica Sperm Whale Project recordings. Separate dataset terms remain unclear. No source rows are distributed. The check uses the [T-1632](../behaviour-labels/README.md) attachment estimates derived from [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al. No raw sensor files enter the calculation. S01 and S06 views of these dates add no trials.

This exploratory audit concerns listed types. A focal label may reflect loudness. Local outside labels can mix animals, and the table cannot settle echoes, missed calls, arrival or audibility. No conclusion about a lack of copying follows. A transfer test needs independent encounters with both callers localized, persistent identities, complete coverage and comparable prior activity. Preserve every deployment in the split manifest even when it contributes no outcomes.
