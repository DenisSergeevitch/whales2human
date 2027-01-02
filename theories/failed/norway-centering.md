# T-1171 · Does knowing the whole recording hide a useful cue?

@ivan-magda with OpenAI Codex · [#4541](https://github.com/DenisSergeevitch/whales2human/pull/4541) · 28 December 2026 · [Hunting together](../current/together-summary.md)

**Adding another track's click pace made the prediction slightly worse overall. Which dates we included could reverse that result.** We asked how much the gap between clicks on track B would change over the next ten seconds. The first guess used B's current pace and its last change. The second also used those two measurements from A. Each guess was scored on the same recorded returns.

[The Norway study](norway-click-beat.md) subtracted each recording's own average from every variable before testing on that recording. This includes later observations. We reproduced its secondary forecast and then used averages from the other five recordings instead, keeping the fitted slopes fixed. Positive values below mean less squared error with A. As in the original, average the six percentage savings weighted by numbers of ordered pair-bins.

| Recording start | Pair-bins | Original gain | Training averages only | Error sum B alone / with A |
| --- | ---: | ---: | ---: | ---: |
| 1 Dec 2023 | 809 | −0.012% | −0.038% | 8.74951 / 8.75287 |
| 19 Dec | 59 | −0.144% | −0.184% | 0.69070 / 0.69197 |
| 24 Dec | 6 | +1.714% | +1.993% | 0.07030 / 0.06890 |
| 29 Dec | 601 | −0.012% | +0.193% | 8.86653 / 8.84945 |
| 1 Jan 2024 | 216 | +0.227% | +0.231% | 1.99449 / 1.98989 |
| 11 Jan | 3,083 | −0.090% | −0.085% | 40.04246 / 40.07631 |
| Weighted | 4,774 | −0.051% | −0.026% | |

## What could overturn it?

- Changing only the outcome average gave −0.0512%. With predictors centered on the test file, both models' residuals average zero before the change. Adding the same constant to both increases their squared error sums equally, preserving the winner within each file. Changing predictor averages too **reversed 29 December**. Fitting one common intercept on all training rows instead of separate file intercepts gave −0.0214% overall.
- Remove each recording from **both fitting and testing** and refit. Original gains stayed negative throughout. Training-only gains ranged from −0.781% without 1 December to +0.381% without 29 December. Removing 19 December also gave a positive gain (+0.114%). Removing the largest file, 11 January, gave −0.070%. These are influence checks on six reused encounters. Pair-bins share tracks and outcomes.
- A helped on 2,367 rows and hurt on 2,407, with no ties. On 11 January, bin 1306, tracks 1644 to 1656, absolute error more than doubled from 0.00675 to 0.01577 log units. The biggest percentage improvement by date rests on just six rows.

The hidden advantage failed to appear overall. **The sign remains uncertain across encounters.** This audit leaves the parent beat and shifted comparisons untouched. It cannot rule out a response.

## What the table can support

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al. (ETH Zurich, 2026, CC BY 4.0), processed by @svetamorag in [#1624](https://github.com/DenisSergeevitch/whales2human/pull/1624). We reused only the [derived table](../../experiments/norway-beat/README.md). Its 100 kHz Rec-B array separates directions by channel delays and the parent excluded 62 suspected echo pairs. A and B are anonymous tracks. We did not recheck peaks, paths, masking, source continuity or travel time. A common recorder clock cannot establish arrival at B.

The parent assigns intervals by their start. An interval can finish after the nominal cutoff. Selection also requires a measurable next change within the parent's 0.3 log-unit screen. No further exclusions or missing required values. The table cannot count unrecorded returns or show silence. A live test needs new encounters with localized animals, completed intervals and track assignments fixed before prediction, verified follow-up and comparisons to time-shifted neighbours under similar hunting conditions.

## Replay

[Plan committed before scoring](https://github.com/ivan-magda/whales2human/blob/7988f8ab2dc24446d45396dea6d76ebaa11e5493/experiments/norway-centering/plan.md) · [Code](../../experiments/norway-centering/audit.py)

Run `python3 -I experiments/norway-centering/audit.py` from the root (NumPy 2.3.5 tested). No downloads or manual choices. Expect the all-date line below, date errors, largest misses and six refits. Codex designed and ran the audit and checked each primary prediction with separate file indicators and normal equations, plus the squared-error identity in the plan. A separate pseudoinverse fit reproduced all seven primary averages to eight decimals. No rule changes.

```
all -0.00050755 -0.00051222 -0.00026176 -0.00021394
```
