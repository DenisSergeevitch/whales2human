# Does moving one click change the decision because the reversal moves?

T-2648 · @ivanbaluta · 29 December 2026 · exploratory measurement check

[The 55-mark train](https://github.com/ivanbaluta/whales2human/blob/2ce9809d43433dd3df0179f4895840738097c457/experiments/shared-run/README.md) and [the 52-mark train](https://github.com/ivanbaluta/whales2human/blob/989804d58281fafdbf97d968b425cbf9dbabca11/experiments/second-run/README.md) both lost to reversal at start 1 and passed at start 2. In the second, the reversed score fell much more than the actual score rose. Exclude their entire date, 10 April 2015, including both 100 tags. We share all remaining [order-study dates](../click-imprint/order-plan.md) with T-2648 and overlap [#4268](../matched-search-rhythm/plan.md) and [#4614](https://github.com/ivanbaluta/whales2human/blob/e687c56bdfbdd0a53b6b17712c6b5ced4b529ec3/experiments/rhythm-transfer/plan.md). If a moving reflection rather than the one replaced observation causes much of the instability, reversing a single common list should produce fewer decision changes on the same pairs.

The earlier sensor, identity and block results and tag coverage metadata are known. No scores from these paired comparisons inspected. All dates are [reused](../../SOURCES.md#which-recordings-overlap), including other views, annotations and photos. No training, reservation, optimization, independent population or progress claim. We test the **tag-clock component** offline after the recording. These are starts of regular stretches on the tag, without the boat alignment or second schedule of #4627. Neither wearer nor recorder identifies a caller or a listener. No behavior forecast or assertion about hearing.

## Data and grouping

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3, one BLAS thread. Follow [order.inputs and record](../click-imprint/order.py) and their original pins. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt via Marques and field teams f35af43, [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 A, M and fs with sample zero at tag second zero, [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear and [bout labels](../behaviour-labels/README.md) by @yesetsissenov. Check deployments.csv and bouts.csv with LF line endings, the latter against bouts.sha256. Native axes and times. No depth correction. All prh10 at 10 Hz except 134a, S429C sw16_134ad and prh13 at 12.5 Hz.

| Date | Tag, inclusive wear seconds, wearer ID |
| --- | --- |
| 2014-04-16 | 106a 9925-30598 5720, 106b 0-32117 5719 |
| 2014-04-24 | 114a 3050-27988 5979, 114b 0-23339 5987 |
| 2015-03-26 | 085a 0-34153 5151 |
| 2015-04-07 | 097a 0-23060 5759 |
| 2016-04-12 | 103a 0-22118 unknown |
| 2016-04-24 | 115b 0-2908 5712 |
| 2016-05-12 | 133a 0-22222 5987 |
| 2016-05-13 | 134a 0-13194 5981 |

Verify identities independently of sensor scores with Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Tag swDDDx, one nonempty Name and exactly the listed IDN after dropping 0 and 9999, except 103a with UNID and no usable ID. Verify 100a = 5981 and 100b = 5979 from metadata only. Exclude both IDs on every date and 103a from the **other wearers** comparison. Combine both tags of 5987. Separately restrict to the four other wearers with [T-2858 NAMED agreement](../tag-names/names.txt) on those deployments, 106a, 085a, 097a and 133a.

## One pair per stretch

1. On each full sorted unique sss list split at gaps outside [0.25, 1.5] s, before filtering. Keep the first 49 marks of each maximal stretch of at least 49. Compare marks 1-48 with 2-49. Never slide to get eligibility or reuse a long stretch. Count shorter stretches, wear losses and position exclusions per tag.
2. Require first >= on+48 and mark 49 <= off-48 s. Primary requires every instant from first minus 17.4 through mark 49 plus 17.4 inclusive covered by a single `tag_position=ok` bout at a time, using half-open [start_s,end_s) rows. Several adjacent clear bouts suffice. Also report all wear-eligible pairs regardless of position as a sensitivity, since in particular 115b has only unknown positions. Empty tags or groups abstain, never count as zero. Stop for bad pins, IDs, rates, incomplete or nonfinite sensor windows.
3. [Untrained consistency](../click-imprint/score.py) on acceleration A. Per axis take second differences. With i = floor(fs*t) and f = fs*t - i, interpolate (1-f)d[i+j-1] + f*d[i+j] for j from -2 to 2. Normalize each 15-vector to unit length, keeping zeros. Score the squared length of their mean across 48. Repeat separately on magnetometer M as a diagnostic.
4. For each start require the original score X to strictly beat both shifts of all its marks (-17 s, +17 s) and the score R for gaps reversed within the window, keeping its endpoints and reflecting the interior about their midpoint. Ties miss. Record both pass rates, both directions of pass change and their sum. Count the specific April transition R1 > X1 then pass 2 and its opposite pass 1 then R2 > X2. These can be subsets of the changes.
5. **Fixed comparison.** Reverse all 49 once about (t1+t49)/2 keeping endpoints. For original 1-48 use the **last** 48 of this sorted reversal, for 2-49 its **first** 48. Thus the same 47 common marks have exactly the same reflected times. Substitute these scores F for R only, keeping X and both shifts identical. This changes the reference times and sacrifices the per-window endpoint match. It tests sensitivity to the construction, without declaring either reversal a ground truth. Report mean absolute changes of X, R, F over all pairs, including unchanged decisions. Also show a specific reversal loss to pass and an opposite example where available, first by table and stretch order.

## Decision and checks

Primary contrast in percentage points is the fraction changing pass status with separate reversals minus that with the common reversal, paired on exactly the same opportunities. Report paired counts (both, separate only, common only, neither). Average first within tag then equally across nonempty tags per date then equally across dates. For other wearers replace date by ID. Also show each group, omission ranges, joining 12-13 May as one date and the restricted four tags. Compute the fraction of all equally likely sign assignments to group differences with mean at least observed (ties within 1e-12 in fractions), a sensitivity under exchangeability only. Dates and IDs overlap. Do not multiply evidence or treat clicks as independent trials.

Expect more changes with separate reversals. Require at least five eligible dates and four other IDs, a positive difference in a strict majority of each and positive means after each single omission in **both** groupings. Failure in either leaves that prediction unsupported. A matching pattern on M would argue for generic sensitivity of the comparison. Report both directions even if the net gain vanishes. No secondary rescue or preference for start 2.

Run `python3 -I experiments/one-click-shift/check.py "$D"`. Independently reconstruct eligibility, scores and contrasts from the original inputs. Include misses and any disagreement. No redistribution of raw data or contact.
